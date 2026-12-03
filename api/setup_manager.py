"""One-shot UID-0 configuration/activation coordinator. Never used by HTTP."""
import contextlib
import fcntl
import json
import os
from pathlib import Path
import pwd
import select
import signal
import math
import stat
import subprocess
import time
import uuid
from api.setup_contract import require,selected,selection_record,REGISTRY_HASH,canonical,clone,valid_revision
from api.setup_store import root_store,safe_read
from api import setup_preflight

RUNTIME=Path('/run/hids-setup')
HELD=('intent','initialized_delivery_unproven','initialization_unconfirmed','stop_unconfirmed')

@contextlib.contextmanager
def root_lock():
 require(os.getuid()==0 and os.geteuid()==0)
 p=RUNTIME;s=p.lstat();require(p.resolve()==p and s.st_uid==0 and stat.S_IMODE(s.st_mode)==0o700 and stat.S_ISDIR(s.st_mode))
 fd=os.open(p/'control.lock',os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW|os.O_CLOEXEC|os.O_NONBLOCK,0o600)
 try:
  s=os.fstat(fd);require(stat.S_ISREG(s.st_mode) and s.st_uid==0 and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o600);fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB);yield
 finally:os.close(fd)

def ownership_record(value):
 require(type(value) is dict and set(value)=={'version','revision','instances'})
 require(valid_revision(value['version'],value['revision']) and type(value['instances']) is dict and set(value['instances'])<={'audit_exec','proc_lifecycle','journal_auth'})
 for entry in value['instances'].values():
  require(type(entry) is dict and set(entry)=={'activation','source','generation','state'} and entry['state'] in (*HELD,'stopped','initialization_failed'))
  for key in ('activation','source','generation'):
   require(key=='generation' and entry[key] is None or type(entry[key]) is str and str(uuid.UUID(entry[key]))==entry[key])
 return value

class Ownership:
 def __init__(self,*,fault=lambda _:None):self.fault=fault
 def load(self):
  path=RUNTIME/'owned.json'
  try:path.lstat()
  except FileNotFoundError:return dict(version=1,revision=0,instances={})
  from api.pilot_sessions import closed_json
  value=closed_json(safe_read(path,0,0,0o600,4096),{'version','revision','instances'})
  return ownership_record(value)
 def write(self,value):
  raw=canonical(ownership_record(value)).encode();require(len(raw)<=4096)
  # One reserved, non-authoritative scratch slot replaces per-write random
  # stages. Under root_lock, retry may overwrite this slot, never the saved
  # journal or any older legacy pending file. Kill cannot accumulate new slots.
  p=RUNTIME/'owned-stage-v1.pending';created=False
  try:fd=os.open(p,os.O_WRONLY|os.O_EXCL|os.O_CREAT|os.O_NOFOLLOW|os.O_CLOEXEC|os.O_NONBLOCK,0o600);created=True
  except FileExistsError:fd=os.open(p,os.O_WRONLY|os.O_NOFOLLOW|os.O_CLOEXEC|os.O_NONBLOCK)
  try:
   if created:os.fchmod(fd,0o600)
   info=os.fstat(fd)
   require(stat.S_ISREG(info.st_mode) and info.st_uid==os.geteuid() and info.st_gid==os.getegid() and stat.S_IMODE(info.st_mode)==0o600 and info.st_nlink==1 and info.st_size<=4096)
   fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB);self.fault('after_owned_stage_open');os.ftruncate(fd,0)
   offset=0
   while offset<len(raw):n=os.write(fd,raw[offset:]);require(n>0);offset+=n
   self.fault('before_owned_stage_sync');os.fsync(fd);self.fault('after_owned_stage_sync');os.replace(p,RUNTIME/'owned.json');self.fault('after_owned_publish');d=os.open(RUNTIME,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
   try:os.fsync(d)
   finally:os.close(d)
   self.fault('after_owned_directory_sync')
  finally:
   os.close(fd)

class AuditAdapter:
 def command(self,*args):return subprocess.run(['/usr/bin/systemctl',*args],check=True,capture_output=True,timeout=8)
 def active(self,name):return setup_preflight.unit(name).get('ActiveState')!='inactive'
 def prepare(self):
  # Configuration only; no receiver constructor, socket or source initialization.
  from engine.ingestion.m3_service import load_config
  return dict(activation=str(uuid.uuid4()),source=load_config('/etc/hids/m3.json')['source_id'],generation=None,state='intent')
 def initialize(self,entry):
  from engine.ingestion.m3_control import request
  require(all(not self.active(u) for u in setup_preflight.AUDIT_UNITS))
  self.command('start','hids-m3.socket','hids-m3.service')
  status=request(dict(version=3,command='status'));require(status.get('result')=='status' and status.get('source')==entry['source'])
  interval=status.get('interval');require(interval is None or interval.get('state') in ('interrupted','revoked'))
  result=request(dict(version=3,command='activate',source=entry['source'],activation=entry['activation']));require(result==dict(version=3,result='activated',activation=entry['activation']))
  status=request(dict(version=3,command='status'));interval=status.get('interval');require(status.get('result')=='status' and status.get('source')==entry['source'] and interval and interval.get('activation')==entry['activation'])
  entry['generation']=interval['generation'];require(str(uuid.UUID(entry['generation']))==entry['generation']);self.command('start','hids-m3-health.timer');return 'initialized_delivery_unproven'
 def owned_readers_absent(self,entry):
  # Post-confirmation cleanup of this exact HIDS activation only. No unrelated
  # process arguments are read/retained; no source payload, signal or remediation.
  uid=pwd.getpwnam('hids-audit').pw_uid
  for p in Path('/proc').iterdir():
   if not p.name.isdigit():continue
   try:
    if p.stat().st_uid!=uid:continue
    if os.readlink(p/'exe') not in ('/usr/lib/hids/hids-audit-plugin','/usr/lib/hids/hids-audit-plugin (deleted)'):continue
    with (p/'cmdline').open('rb') as f:raw=f.read(2049)
    require(len(raw)<=2048);args=raw.split(b'\0')
    if len(args)>3 and args[2].decode('ascii')==entry['activation']:return False
   except (FileNotFoundError,ProcessLookupError):continue
  return True
 def stop(self,entry):
  from engine.ingestion.m3_control import request
  # Inactive units alone cannot prove this activation was revoked. Do not
  # start a backend, touch unknown components or turn missing proof into Stop.
  if not self.active('hids-m3.service'):return False
  status=request(dict(version=3,command='status'));interval=status.get('interval')
  require(status.get('result')=='status' and status.get('source')==entry['source'])
  if interval is not None and interval.get('activation')==entry['activation']:
   require(entry['generation'] is None or interval.get('generation')==entry['generation'])
   response=request(dict(version=3,command='deactivate',source=entry['source'],activation=entry['activation']));require(response==dict(version=3,result='deactivated',activation=entry['activation']))
   status=request(dict(version=3,command='status'));require(status.get('result')=='status' and status.get('source')==entry['source'] and status.get('reader_connected') is False and status.get('interval',{}).get('activation')==entry['activation'] and status['interval'].get('state')=='revoked')
   require(entry['generation'] is None or status['interval'].get('generation')==entry['generation'])
  else:
   # An unmatched interval is not ours to stop, even if currently inactive.
   raise ValueError('owned source outcome unconfirmed')
  end=time.monotonic()+3
  while not self.owned_readers_absent(entry):
   require(time.monotonic()<end);time.sleep(.05)
  self.command('stop','hids-m3-health.timer','hids-m3-health.service','hids-m3.service','hids-m3.socket')
  return all(not self.active(u) for u in setup_preflight.AUDIT_UNITS)

class ProcessAdapter:
 def __init__(self,with_context=False):self.with_context=with_context
 @contextlib.contextmanager
 def owner_lock(self):
  from engine.ingestion import process_control as p
  require(os.getuid()==os.geteuid()==0);p.runtime_directory()
  fd=os.open(p.RUNTIME/'owner.lock',os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW|os.O_CLOEXEC,0o600)
  try:
   s=os.fstat(fd);require(s.st_uid==0 and stat.S_ISREG(s.st_mode) and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o600)
   fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB);yield
  finally:os.close(fd)
 def cancel_pending(self,entry):
  from engine.ingestion import process_control as p
  with self.owner_lock():
   from engine.ingestion import context_control
   context_control.cancel_pending(entry)
   try:grant=p.c.decode(p.trusted(p.GRANT,4096,0o600))
   except FileNotFoundError:return False
   p.c.keys(grant,'version source_id activation_id generation expires')
   require(type(grant['version']) is int and grant['version']==1 and type(grant['expires']) in (int,float) and math.isfinite(grant['expires']) and grant['expires']>0)
   require(all(grant[k]==entry[e] for k,e in (('source_id','source'),('activation_id','activation'),('generation','generation'))))
   p.GRANT.unlink() # Revoke only this unconsumed one-use authorization, not history.
   fd=os.open(p.RUNTIME,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
   try:os.fsync(fd)
   finally:os.close(fd)
   # Revocation is safe under the consuming runtime's lock even if an unknown
   # component is active/failed. That does not prove those components stopped.
   return all(setup_preflight.unit(u).get('ActiveState')=='inactive' for u in (p.UNIT,*p.PARTS))
 def prepare(self):
  from engine.ingestion.process_control import configuration
  return dict(activation=str(uuid.uuid4()),source=configuration()['source_id'],generation=str(uuid.uuid4()),state='intent')
 def initialize(self,entry):
  from engine.ingestion import process_control as p
  require(setup_preflight.unit(p.UNIT).get('ActiveState')=='inactive')
  if self.with_context:
   from engine.ingestion import context_control
   context_control.authorize(entry)
  p.authorize(entry)
  subprocess.run(['/usr/bin/systemctl','start',p.UNIT],check=True,capture_output=True,timeout=8)
  end=time.monotonic()+5
  while time.monotonic()<end:
   try:
    state=json.loads(p.trusted(p.STATUS,4096,0o600))
    if not all(state[k]==entry[k] for k in ('source','activation','generation')):
     require(state['state'] in ('stopped','failed'))
     time.sleep(.05);continue
    if state['state']=='initialized_delivery_unproven':return 'initialized_delivery_unproven'
    if state['state'] in ('failed','stopped'):return 'initialization_failed'
   except FileNotFoundError:pass
   time.sleep(.05)
  return 'initialization_unconfirmed'
 def stop(self,entry):
  from engine.ingestion import process_control as p
  from engine.ingestion import context_control
  try:
   if self.cancel_pending(entry):return True
  except BlockingIOError:pass # An active owner is checked by live invocation below.
  state=json.loads(p.trusted(p.STATUS,4096,0o600))
  require(all(state[k]==entry[k] for k in ('source','activation','generation')))
  scope=p.runtime_scope()
  if scope['ActiveState']=='active':
   import re
   require(state.get('version') in (2,3,4) and type(state.get('runtime_pid')) is int and state['runtime_pid']>0 and type(state.get('runtime_invocation')) is str and re.fullmatch('[0-9a-f]{32}',state['runtime_invocation']))
   require(state['runtime_pid']==scope['MainPID'] and state['runtime_invocation']==scope['InvocationID'])
   fd=os.pidfd_open(scope['MainPID'])
   try:
    require(p.runtime_scope()==scope)
    signal.pidfd_send_signal(fd,signal.SIGTERM)
    require(bool(select.select([fd],[],[],30 if state.get('context_activation') else 15)[0]))
   finally:os.close(fd)
  with self.owner_lock():
   deadline=time.monotonic()+2;scope=p.runtime_scope()
   while scope['ActiveState'] not in ('inactive','failed'):
    require(scope['InvocationID']==state.get('runtime_invocation') and time.monotonic()<deadline)
    time.sleep(.02);scope=p.runtime_scope()
   require(scope['MainPID']==0)
   # A failed, exited child retains systemd's failed state after stop. Confirm
   # closure separately from delivery: acknowledge only nonrunning fixed parts
   # after the exact failed runtime has published its terminal outcome. Never
   # signal unknown leftovers, clear retained interval diagnostics, or infer
   # successful delivery from clearing a service manager failure latch.
   parts={u:setup_preflight.unit(u).get('ActiveState') for u in p.PARTS}
   require(all(v in ('inactive','failed') for v in parts.values()))
   state=json.loads(p.trusted(p.STATUS,4096,0o600));require(all(state[k]==entry[k] for k in ('source','activation','generation')))
   if scope['ActiveState']=='failed':
    require(state.get('runtime_invocation')==scope['InvocationID'])
   failed=[u for u,v in parts.items() if v=='failed']
   if failed:
    require(scope['ActiveState']=='failed' and state.get('version') in (3,4) and state['state']=='failed')
    import re
    witnesses=state.get('part_invocations');require(type(witnesses) is dict and set(witnesses)<=set(p.PARTS))
    require(all(type(v) is str and re.fullmatch('[0-9a-f]{32}',v) for v in witnesses.values()))
    require(all(u in witnesses and p.part_scope(u)==dict(ActiveState='failed',MainPID=0,InvocationID=witnesses[u]) for u in failed))
    require(p.runtime_scope()==scope)
    subprocess.run(['/usr/bin/systemctl','reset-failed',*failed],check=True,capture_output=True,timeout=3)
   require(all(setup_preflight.unit(u).get('ActiveState')=='inactive' for u in p.PARTS))
   if scope['ActiveState']=='failed':
    subprocess.run(['/usr/bin/systemctl','reset-failed',p.UNIT],check=True,capture_output=True,timeout=3)
   context_control.cancel_pending(entry)
   return state['state'] in ('stopped','failed') and not state.get('forced',True) and context_control.stopped_for(entry['activation'],required=bool(state.get('context_activation')))

class SshAdapter:
 @contextlib.contextmanager
 def owner_lock(self):
  from engine.ingestion import ssh_control as p
  require(os.getuid()==os.geteuid()==0);p.runtime_directory()
  fd=os.open(p.RUNTIME/'owner.lock',os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW|os.O_CLOEXEC,0o600)
  try:
   s=os.fstat(fd);require(s.st_uid==0 and stat.S_ISREG(s.st_mode) and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o600)
   fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB);yield
  finally:os.close(fd)
 def cancel_pending(self,entry):
  from engine.ingestion import ssh_control as p
  with self.owner_lock():
   try:grant=p.c.decode(p.trusted(p.GRANT,4096,0o600))
   except FileNotFoundError:return False
   p.c.keys(grant,'version source_id activation_id generation expires')
   require(type(grant['version']) is int and grant['version']==1 and type(grant['expires']) in (int,float) and math.isfinite(grant['expires']) and grant['expires']>0)
   require(all(grant[k]==entry[e] for k,e in (('source_id','source'),('activation_id','activation'),('generation','generation'))))
   p.GRANT.unlink() # Revoke only this unconsumed one-use authorization, not history.
   fd=os.open(p.RUNTIME,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
   try:os.fsync(fd)
   finally:os.close(fd)
   # Revocation is safe under the consuming runtime's lock even if an unknown
   # component is active/failed. That does not prove those components stopped.
   return all(setup_preflight.unit(u).get('ActiveState')=='inactive' for u in (p.UNIT,*p.PARTS))
 def prepare(self):
  from engine.ingestion.ssh_control import configuration
  return dict(activation=str(uuid.uuid4()),source=configuration()['source_id'],generation=str(uuid.uuid4()),state='intent')
 def initialize(self,entry):
  from engine.ingestion import ssh_control as p
  require(setup_preflight.unit(p.UNIT).get('ActiveState')=='inactive')
  p.authorize(entry)
  subprocess.run(['/usr/bin/systemctl','start',p.UNIT],check=True,capture_output=True,timeout=8)
  end=time.monotonic()+5
  while time.monotonic()<end:
   try:
    state=json.loads(p.trusted(p.STATUS,4096,0o600))
    if not all(state[k]==entry[k] for k in ('source','activation','generation')):
     require(state['state'] in ('stopped','failed'))
     time.sleep(.05);continue
    if state['state']=='initialized_delivery_unproven':return 'initialized_delivery_unproven'
    if state['state'] in ('failed','stopped'):return 'initialization_failed'
   except FileNotFoundError:pass
   time.sleep(.05)
  return 'initialization_unconfirmed'
 def stop(self,entry):
  from engine.ingestion import ssh_control as p
  try:
   if self.cancel_pending(entry):return True
  except BlockingIOError:pass # An active owner is checked by live invocation below.
  state=json.loads(p.trusted(p.STATUS,4096,0o600))
  require(all(state[k]==entry[k] for k in ('source','activation','generation')))
  scope=p.runtime_scope()
  if scope['ActiveState']=='active':
   import re
   require(state.get('version')==2 and type(state.get('runtime_pid')) is int and state['runtime_pid']>0 and type(state.get('runtime_invocation')) is str and re.fullmatch('[0-9a-f]{32}',state['runtime_invocation']))
   require(state['runtime_pid']==scope['MainPID'] and state['runtime_invocation']==scope['InvocationID'])
   fd=os.pidfd_open(scope['MainPID'])
   try:
    require(p.runtime_scope()==scope)
    signal.pidfd_send_signal(fd,signal.SIGTERM)
    require(bool(select.select([fd],[],[],45)[0]))
   finally:os.close(fd)
  with self.owner_lock():
   deadline=time.monotonic()+2;scope=p.runtime_scope()
   while scope['ActiveState'] not in ('inactive','failed'):
    require(scope['InvocationID']==state.get('runtime_invocation') and time.monotonic()<deadline)
    time.sleep(.02);scope=p.runtime_scope()
   require(scope['MainPID']==0)
   # A failed, exited child retains systemd's failed state after stop. Confirm
   # closure separately from delivery: acknowledge only nonrunning fixed parts
   # after the exact failed runtime has published its terminal outcome. Never
   # signal unknown leftovers, clear retained interval diagnostics, or infer
   # successful delivery from clearing a service manager failure latch.
   parts={u:setup_preflight.unit(u).get('ActiveState') for u in p.PARTS}
   require(all(v in ('inactive','failed') for v in parts.values()))
   state=json.loads(p.trusted(p.STATUS,4096,0o600));require(all(state[k]==entry[k] for k in ('source','activation','generation')))
   if scope['ActiveState']=='failed':
    require(state.get('runtime_invocation')==scope['InvocationID'])
   failed=[u for u,v in parts.items() if v=='failed']
   if failed:
    require(scope['ActiveState']=='failed' and state.get('version')==3 and state['state']=='failed')
    import re
    witnesses=state.get('part_invocations');require(type(witnesses) is dict and set(witnesses)<=set(p.PARTS))
    require(all(type(v) is str and re.fullmatch('[0-9a-f]{32}',v) for v in witnesses.values()))
    require(all(u in witnesses and p.part_scope(u)==dict(ActiveState='failed',MainPID=0,InvocationID=witnesses[u]) for u in failed))
    require(p.runtime_scope()==scope)
    subprocess.run(['/usr/bin/systemctl','reset-failed',*failed],check=True,capture_output=True,timeout=3)
   require(all(setup_preflight.unit(u).get('ActiveState')=='inactive' for u in p.PARTS))
   if scope['ActiveState']=='failed':
    subprocess.run(['/usr/bin/systemctl','reset-failed',p.UNIT],check=True,capture_output=True,timeout=3)
   return state['state'] in ('stopped','failed') and not state.get('forced',True)

class _Manager:
 # Internal injected dependencies are for synthetic tests only. Production CLI
 # fixes root store, fresh assessor, ownership journal and Audit implementation.
 def __init__(self,store,ownership,assess,adapters):self.store=store;self.ownership=ownership;self.assess=assess;self.adapters=adapters
 def confirm(self,draft):
  require(type(draft) is dict and set(draft)=={'assessment_id','fingerprint','confirmed','selected'})
  current=self.store.load();require(selection_record(draft['confirmed'])==current)
  owned=self.ownership.load();require(not any(e['state'] in (*HELD,'initialization_failed') for e in owned['instances'].values()))
  view=self.assess(current);require(view['fingerprint']==draft['fingerprint'])
  # Metadata guard prevents takeover even for an empty proposed selection.
  audit=next(s for s in view['sources'] if s['id']=='audit_exec');require(audit['checks'].get('hids_collection')=='inactive')
  values=selected(draft['selected']);eligible={s['id'] for s in view['sources'] if s['preflight']=='eligible'};require(set(values)<=eligible and set(values)<=set(self.adapters))
  record=self.store.save(values,current['revision'])
  owned=dict(version=record['version'],revision=record['revision'],instances={});self.ownership.write(owned)
  states={}
  for source in values:
   adapter=self.adapters[source]
   try:entry=adapter.prepare()
   except Exception:states[source]='initialization_failed';continue
   owned['instances'][source]=entry;self.ownership.write(owned)
   try:entry['state']=adapter.initialize(entry)
   except Exception:entry['state']='initialization_unconfirmed'
   require(entry['state'] in ('initialized_delivery_unproven','initialization_unconfirmed','initialization_failed'));self.ownership.write(owned);states[source]=entry['state']
  return dict(confirmed=record,states=states,collecting='not_collecting' if not values else 'initialization_reported')
 def stop(self):
  owned=self.ownership.load()
  for source,entry in owned['instances'].items():
   if entry['state'] not in (*HELD,'initialization_failed'):continue
   entry['state']='stop_unconfirmed';self.ownership.write(owned)
   try:confirmed=self.adapters[source].stop(entry) is True
   except Exception:confirmed=False
   entry['state']='stopped' if confirmed else 'stop_unconfirmed';self.ownership.write(owned)
  return {s:e['state'] for s,e in owned['instances'].items()}

def manager(*,with_context=False):
 require(os.getuid()==0 and os.geteuid()==0)
 return _Manager(root_store(),Ownership(),setup_preflight.assess,{'audit_exec':AuditAdapter(),'proc_lifecycle':ProcessAdapter(with_context=with_context),'journal_auth':SshAdapter()})
