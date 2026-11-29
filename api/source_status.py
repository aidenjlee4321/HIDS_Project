"""R-01 root-sampled status metadata and bounded read-only transport. No sources."""
import datetime
import fcntl
import json
import math
import os
from pathlib import Path
import pwd
import stat
import time
import uuid
from api.pilot_sessions import Denied,closed_json
from api.status_preview import build_preview,SOURCES,REASONS

FILE=Path('/etc/hids/dashboard-status.json')
LIMIT=16384
FORMAT='hids.source-status/1'
ENVELOPE='hids.source-status-envelope/1'

def require(value):
 if not value:raise Denied()
def identifier(value):
 try:return type(value) is str and str(uuid.UUID(value))==value and uuid.UUID(value).version==4
 except (ValueError,AttributeError,TypeError):return False

def validate_snapshot(value):
 require(type(value) is dict and set(value)=={'format','checked_at','valid_for_seconds','snapshot_only','sources'})
 require(value['format']==FORMAT and type(value['valid_for_seconds']) is int and value['valid_for_seconds']==30 and value['snapshot_only'] is True)
 require(type(value['checked_at']) is str)
 try:parsed=datetime.datetime.strptime(value['checked_at'],'%Y-%m-%dT%H:%M:%S.%fZ')
 except ValueError:raise Denied() from None
 require(parsed.strftime('%Y-%m-%dT%H:%M:%S.%fZ')==value['checked_at'])
 require(type(value['sources']) is list and len(value['sources'])==3)
 seen=[]
 for source in value['sources']:
  require(type(source) is dict and set(source)=={'id','label','selected','preflight','state','delivery','gap','capacity'})
  require(type(source['id']) is str and source['id'] in SOURCES and source['label']==SOURCES[source['id']]);seen.append(source['id'])
  require(type(source['selected']) is bool and type(source['preflight']) is str and source['preflight'] in ('eligible','blocked','unknown','unsupported'))
  require(type(source['state']) is str and source['state'] in REASONS and source['delivery'] in ('observed','unconfirmed'))
  require(all(source[k] is None or type(source[k]) is bool for k in ('gap','capacity')))
  # Initial producer cannot certify delivery/gaps/capacity. Do not accept injected
  # positive telemetry just because its root file has a plausible shape.
  require(source['state']!='receiving' and source['delivery']=='unconfirmed' and source['gap'] is None and source['capacity'] is None)
 require(seen==sorted(SOURCES))
 require(len(json.dumps(value,allow_nan=False).encode())<=LIMIT)
 return value

def read_file(path=None):
 path=FILE if path is None else Path(path);require(path.is_absolute() and path.resolve()==path)
 for parent in path.parents:
  s=parent.lstat();require(s.st_uid==0 and stat.S_ISDIR(s.st_mode) and not s.st_mode&0o022)
 fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
 try:
  s=os.fstat(fd);require(stat.S_ISREG(s.st_mode) and s.st_uid==0 and s.st_gid==pwd.getpwnam('hids-ingest').pw_gid and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o440 and 0<s.st_size<=LIMIT)
  raw=os.read(fd,LIMIT+1);require(len(raw)==s.st_size and len(raw)<=LIMIT)
  end=path.lstat();require((end.st_dev,end.st_ino,end.st_size,end.st_mtime_ns)==(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns))
  value=closed_json(raw,{'format','sample_id','boot_id','monotonic','snapshot'})
  require(value['format']==ENVELOPE and identifier(value['sample_id']) and identifier(value['boot_id']))
  require(type(value['monotonic']) in (int,float) and math.isfinite(value['monotonic']) and value['monotonic']>=0)
  validate_snapshot(value['snapshot']);return value
 finally:os.close(fd)

class StatusSample:
 def __init__(self,value,*,clock=time.monotonic,boot_id):
  require(identifier(boot_id) and value['boot_id']==boot_id)
  self.snapshot=json.loads(json.dumps(validate_snapshot(value['snapshot'])));self.sampled=value['monotonic'];self.clock=clock;self.last=clock();self.invalid=False
  require(type(self.sampled) in (int,float) and math.isfinite(self.sampled) and self.sampled>=0)
  require(type(self.last) in (int,float) and math.isfinite(self.last) and self.last>=self.sampled)
 def response(self):
  now=self.clock()
  if self.invalid or type(now) not in (int,float) or not math.isfinite(now) or now<self.last:
   self.invalid=True;raise Denied()
  self.last=now
  # Clamp expired samples to the stale boundary; never re-age them from UTC or
  # startup time. Return a new object so request code cannot modify the sample.
  age=min(30.0,now-self.sampled)
  value=json.loads(json.dumps(self.snapshot));value['sample_age_seconds']=age;value['stale']=age>=30
  return value

def load_sample(sample_id):
 try:
  require(identifier(sample_id));value=read_file();require(value['sample_id']==sample_id)
  boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip()
  return StatusSample(value,boot_id=boot)
 except Exception:return None

def unit_snapshot(deadline):
 """One fixed metadata read for the new mode; never starts units or reads events."""
 import subprocess
 from api.setup_preflight import UNITS
 remaining=deadline-time.monotonic();require(remaining>0)
 result=subprocess.run(['/usr/bin/systemctl','show',*UNITS,'--property=Id,LoadState,ActiveState,FragmentPath,DropInPaths,MainPID,InvocationID','--no-pager'],capture_output=True,text=True,check=True,timeout=remaining)
 require(len(result.stdout)<=8192*len(UNITS) and time.monotonic()<=deadline);values={}
 for block in result.stdout.strip().split('\n\n'):
  value={}
  for line in block.splitlines():
   key,sep,item=line.partition('=');require(sep and key not in value and key in {'Id','LoadState','ActiveState','FragmentPath','DropInPaths','MainPID','InvocationID'});value[key]=item
  require({'Id','LoadState','ActiveState'}<=set(value) and value['Id'] in UNITS and value['Id'] not in values)
  values[value['Id']]=value
 require(set(values)==set(UNITS));return values

def unit_fields(values):
 return {name:{key:v.get(key,'') for key in ('LoadState','ActiveState','FragmentPath','DropInPaths')} for name,v in values.items()}

def runtime_fields(value):
 require(value.get('MainPID','').isdigit())
 return dict(ActiveState=value['ActiveState'],MainPID=int(value['MainPID']),InvocationID=value.get('InvocationID',''))

def capture(sample_id,evidence_id=None):
 """Fixed root entry, called only by an explicit root --with-status reopen."""
 require(os.getuid()==os.geteuid()==0 and identifier(sample_id) and (evidence_id is None or identifier(evidence_id)))
 from api.setup_store import root_store
 from api.setup_manager import root_lock,Ownership
 from api.setup_preflight import facts,unit
 from engine.ingestion import process_control as p
 started=time.monotonic();checked=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%fZ')
 boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip();require(identifier(boot))
 with root_lock():
  record=root_store().load();owned=Ownership().load()
  if evidence_id is not None:
   # The opt-in producer must not depend on another source's preflight completing.
   # Its proof and the original status assessment share the same four-second
   # window; failure in either remains unknown and cannot reuse an old nonce.
   try:
    from api.ssh_capture_evidence import capture as capture_evidence
    capture_evidence(evidence_id,started=started,checked_at=checked,boot=boot,entry=owned['instances'].get('journal_auth'),selected=record['selected'])
   except Exception:pass
  process_names=(p.UNIT,*p.PARTS)
  if evidence_id is None:
   metadata=facts();first=p.runtime_scope();current={name:unit(name) for name in process_names};last=p.runtime_scope()
  else:
   # Preserve the original mode. The new mode batches the same fixed metadata,
   # leaving time for its additional proof inside the unchanged shared window.
   initial=unit_snapshot(started+4);metadata=facts(unit_values=unit_fields(initial));final=unit_snapshot(started+4)
   first=runtime_fields(initial[p.UNIT]);last=runtime_fields(final[p.UNIT]);current=unit_fields(final)
  def state(name,values=metadata['witness']['units']):
   value=values[name].get('ActiveState');return value if value in ('inactive','active','activating','deactivating','failed') else 'unknown'
  process_units=dict(zip(('runtime','collector','backend','socket'),[state(name,current) for name in process_names]));ownership='unconfirmed'
  stable=first==last and all(current[name].get('ActiveState')==metadata['witness']['units'][name].get('ActiveState') for name in process_names)
  if not stable:process_units=dict.fromkeys(process_units,'unknown')
  entry=owned['instances'].get('proc_lifecycle')
  if stable and entry and last['ActiveState']=='active':
   try:
    status=p.c.decode(p.trusted(p.STATUS,4096,0o600))
    if status.get('version') in (2,3) and all(status[k]==entry[k] for k in ('source','activation','generation')) and status.get('runtime_pid')==last['MainPID'] and status.get('runtime_invocation')==last['InvocationID'] and last['InvocationID']:ownership='matched'
   except Exception:pass
  # No Audit reader PID/control probe is approved for this first producer.
  # Its health timer is not a reader; unknown remains visible even when the
  # service/socket are inactive. Do not claim an unobserved reader stopped.
  audit_units=dict(runtime=state('hids-m3.service'),collector='unknown',backend=state('hids-m3.service'),socket=state('hids-m3.socket'))
  from engine.ingestion import ssh_control as ssh
  ssh_names=(ssh.UNIT,*ssh.PARTS)
  if evidence_id is None:ssh_first=ssh.runtime_scope();ssh_current={name:unit(name) for name in ssh_names};ssh_last=ssh.runtime_scope()
  else:ssh_first=runtime_fields(initial[ssh.UNIT]);ssh_current=unit_fields(final);ssh_last=runtime_fields(final[ssh.UNIT])
  journal_units=dict(zip(('runtime','collector','backend','socket'),[state(name,ssh_current) for name in ssh_names]));journal_owner='unconfirmed'
  ssh_stable=ssh_first==ssh_last and all(ssh_current[name].get('ActiveState')==metadata['witness']['units'][name].get('ActiveState') for name in ssh_names)
  if not ssh_stable:journal_units=dict.fromkeys(journal_units,'unknown')
  ssh_entry=owned['instances'].get('journal_auth')
  if ssh_stable and ssh_entry and ssh_last['ActiveState']=='active':
   try:
    status=ssh.c.decode(ssh.trusted(ssh.STATUS,4096,0o600))
    if status.get('version')==2 and all(status[k]==ssh_entry[k] for k in ('source','activation','generation')) and status.get('runtime_pid')==ssh_last['MainPID'] and status.get('runtime_invocation')==ssh_last['InvocationID'] and ssh_last['InvocationID']:journal_owner='matched'
   except Exception:pass
  values=[]
  for name,supported,units,owner in [('audit_exec',True,audit_units,'unconfirmed'),('journal_auth',True,journal_units,journal_owner),('proc_lifecycle',True,process_units,ownership)]:
   values.append(dict(id=name,selected=name in record['selected'],supported=supported,preflight=metadata[name]['preflight'],units=units,ownership=owner,delivery='unconfirmed',gap=None,capacity=None))
  snapshot=build_preview(values,checked);snapshot['format']=FORMAT;validate_snapshot(snapshot)
  require(time.monotonic()-started<=4)
  envelope=dict(format=ENVELOPE,sample_id=sample_id,boot_id=boot,monotonic=started,snapshot=snapshot)
  publish(envelope)

def publish(envelope,*,fault=lambda _:None):
 # Internal fixed-path publisher. Production capture holds root_lock through
 # publication, so retry uses one reserved slot, never an old sample as input.
 require(os.getuid()==os.geteuid()==0)
 raw=json.dumps(envelope,separators=(',',':'),allow_nan=False).encode();require(len(raw)<=LIMIT)
 require(FILE.resolve()==FILE)
 for parent in FILE.parents:
  info=parent.lstat();require(info.st_uid==0 and stat.S_ISDIR(info.st_mode) and not info.st_mode&0o022)
 try:FILE.lstat()
 except FileNotFoundError:pass
 else:read_file()
 gid=pwd.getpwnam('hids-ingest').pw_gid;pending=FILE.with_name('dashboard-status-stage-v1.pending');created=False
 flags=os.O_WRONLY|os.O_NOFOLLOW|os.O_CLOEXEC|os.O_NONBLOCK
 try:fd=os.open(pending,flags|os.O_CREAT|os.O_EXCL,0o600);created=True
 except FileExistsError:fd=os.open(pending,flags)
 try:
  if created:os.fchmod(fd,0o600)
  info=os.fstat(fd);mode=stat.S_IMODE(info.st_mode)
  require(stat.S_ISREG(info.st_mode) and info.st_uid==0 and info.st_nlink==1 and info.st_size<=LIMIT)
  require(mode in (0o600,0o440) and (info.st_gid==gid or mode==0o600 and info.st_gid==0))
  fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB);fault('after_status_stage_open');os.ftruncate(fd,0);offset=0
  while offset<len(raw):
   written=os.write(fd,raw[offset:]);require(written>0);offset+=written
  os.fchown(fd,0,gid);os.fchmod(fd,0o440);fault('before_status_stage_sync');os.fsync(fd);fault('after_status_stage_sync')
  os.replace(pending,FILE);fault('after_status_publish')
  directory=os.open(FILE.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
  try:os.fsync(directory)
  finally:os.close(directory)
  fault('after_status_directory_sync')
 finally:os.close(fd)
