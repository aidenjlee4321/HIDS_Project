"""Owner-approved fixed-VM SSH trial. Root orchestration; native journal collection.

Private evidence only; no authentication settings, OS policy or permanent groups
are changed. Existing stores/keys/choice revisions are preserved. Ends stopped with
new immutable empty choices after exercising the real manager.
"""
import argparse,hashlib,http.client,json,os,pwd,grp,ssl,subprocess,sys,tarfile,tempfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def main():
 p=argparse.ArgumentParser();p.add_argument('--expected-manifest',required=True);p.add_argument('--package',type=Path,required=True);p.add_argument('--sha256',required=True);a=p.parse_args()
 sys.path[:0]=[str(ROOT/'scripts'),str(ROOT/'tests/integration')]
 import dev,dashboard_pilot_ubuntu as lab,status_snapshot_ubuntu as check
 assert os.getuid()==os.geteuid()==0 and Path('/sys/class/dmi/id/product_uuid').read_text().strip().lower()==check.VM
 dev.verify(ROOT,a.expected_manifest);assert check.sha(a.package)==a.sha256 and check.inactive(check.SOURCES+check.VIEW)
 work=Path(tempfile.mkdtemp(prefix='hids-ssh-acceptance.',dir='/opt'));work.chmod(0o700)
 before=lab.preserved();old=check.hashes('/etc/hids','/var/lib/hids/process','/var/lib/hids/ssh');old_ssh=check.hashes('/var/lib/hids/ssh');checks={};report=dict(source_manifest=a.expected_manifest,package_sha256=a.sha256,checks=checks)
 with tarfile.open(work/'before.tar','w') as t:
  for path in ('/etc/hids','/var/lib/hids/process'):t.add(path,arcname=path.lstrip('/'))
 launch=control=manager=None;selection_changed=False;install_ok=False
 def yes(name,value):
  assert value,name
  checks[name]=True;(work/'report.json').write_text(json.dumps(report,indent=2))
 def run(*args,**kw):return subprocess.run(list(map(str,args)),capture_output=True,text=True,timeout=45,**kw)
 def totals():
  script='import sqlite3;db=sqlite3.connect("file:/var/lib/hids/ssh/store.sqlite?mode=ro",uri=True);print(db.execute("SELECT count(*) FROM dispositions").fetchone()[0]);db.close()'
  result=run('/usr/bin/setpriv','--reuid',str(backend.pw_uid),'--regid',str(backend.pw_gid),'--clear-groups','--bounding-set=-all','--no-new-privs','/usr/bin/python3','-I','-B','-c',script)
  assert result.returncode==0;return int(result.stdout)
 try:
  result=run('dpkg','-i',a.package);(work/'install.log').write_text(result.stdout+result.stderr);assert result.returncode==0;install_ok=True
  yes('package_clean',run('dpkg','--verify','hids-development').stdout.strip()=='')
  yes('preexisting_files_preserved_at_install',all(Path(path).is_file() and check.sha(path)==digest for path,digest in old.items()))
  sys.path.insert(0,'/opt/hids-dashboard/code')
  from api import dashboard_launch as launch
  from engine.ingestion import ssh_control as control
  from api.setup_manager import manager as make_manager,root_lock
  from api.setup_contract import selection_record
  from api.setup_preflight import assess
  backend=pwd.getpwnam('hids-ingest');reader=pwd.getpwnam('hids-journal');manager=make_manager()
  yes('no_permanent_journal_membership',grp.getgrnam('systemd-journal').gr_gid not in os.getgrouplist(reader.pw_name,reader.pw_gid))
  yes('install_preserves_ssh_store_and_keeps_stopped',old_ssh==check.hashes('/var/lib/hids/ssh') and check.inactive(check.SOURCES+check.VIEW))
  original_choices=check.hashes('/etc/hids/setup')
  def select(values):
   nonlocal selection_changed
   with root_lock():
    record=manager.store.load();view=assess(record)
    result=manager.confirm(dict(assessment_id=view['assessment_id'],fingerprint=view['fingerprint'],confirmed=record,selected=values));selection_changed=True;return result
  response=select(['journal_auth']);yes('managed_selected_start',response['states'].get('journal_auth')=='initialized_delivery_unproven')
  entry=manager.ownership.load()['instances']['journal_auth'];status=control.request('status')
  yes('native_boundary_and_peer',status['state'] in ('anchored','empty_unanchored') and status['activation_id']==entry['activation'] and status['reader_connected'])
  pid=int(control.system('show','hids-journal.service','-p','MainPID','--value'));proc=Path('/proc')/str(pid);meta={k:v.strip() for line in (proc/'status').read_text().splitlines() if ':' in line for k,v in [line.split(':',1)]}
  yes('intended_reader_zero_capabilities',proc.stat().st_uid==reader.pw_uid and all(int(meta[k],16)==0 for k in ('CapEff','CapPrm','CapBnd','CapInh','CapAmb')) and meta['NoNewPrivs']=='1')
  backend_pid=int(control.system('show','hids-ssh-backend.service','-p','MainPID','--value'));backend_root=Path('/proc')/str(backend_pid)/'root'
  yes('backend_sees_only_own_config_and_store',{p.name for p in (backend_root/'etc/hids').iterdir()}=={'ssh.json'} and {p.name for p in (backend_root/'var/lib/hids').iterdir()}=={'ssh'})
  yes('service_only_exact_groups',set(map(int,meta['Groups'].split()))|{reader.pw_gid}=={reader.pw_gid,grp.getgrnam('hids-ipc').gr_gid,grp.getgrnam('systemd-journal').gr_gid})
  # Explicitly authorized loopback SSH negative authentication: no key/agent,
  # password, account creation, server configuration or personal identity file.
  known=work/'known-hosts';public=Path('/etc/ssh/ssh_host_ed25519_key.pub').read_text().split();known.write_text('127.0.0.1 '+public[0]+' '+public[1]+'\n');known.chmod(0o600)
  initial=totals()
  for attempt in range(3):
   r=run('/usr/bin/ssh','-F','/dev/null','-o','BatchMode=yes','-o','IdentityAgent=none','-o','IdentitiesOnly=yes','-o','IdentityFile=/dev/null','-o','StrictHostKeyChecking=yes','-o','GlobalKnownHostsFile=/dev/null','-o','UserKnownHostsFile='+str(known),'-o','ConnectTimeout=3','-o','HostKeyAlgorithms=ssh-ed25519','hids-acceptance-no-account@127.0.0.1','true')
   (work/('ssh-attempt-'+str(attempt)+'.log')).write_text(r.stdout+r.stderr)
   assert r.returncode==255
   deadline=time.monotonic()+3
   while time.monotonic()<deadline and totals()==initial:time.sleep(.1)
   if totals()>initial:break
  yes('real_selected_ssh_delivery',initial<totals()<=100)
  with root_lock():stopped=manager.stop()
  yes('owned_stop_confirmed',stopped.get('journal_auth')=='stopped' and check.inactive(check.SOURCES))
  yes('no_reusable_grant',not control.GRANT.exists())
  # Root's explicit restart attempt must fail without a new grant and leave parts off.
  result=run('systemctl','start',control.UNIT);time.sleep(.2)
  yes('no_grant_restart_refused',control.unit_state(control.UNIT)=='failed' and all(control.unit_state(u)=='inactive' for u in control.PARTS))
  control.system('reset-failed',control.UNIT)
  yes('old_choice_revisions_preserved',all(Path(path).is_file() and check.sha(path)==digest for path,digest in original_choices.items()))
  empty=select([]);yes('fresh_empty_choices_no_collection',empty['confirmed']['selected']==[] and check.inactive(check.SOURCES))
  certificate=None
  def call(path,token=None,body=None):
   conn=http.client.HTTPSConnection('127.0.0.1',18765,context=ssl.create_default_context(cafile=str(certificate)),timeout=5)
   headers={'Host':'127.0.0.1:18765','Sec-Fetch-Site':'same-origin'}
   if token:headers['Authorization']='Bearer '+token
   if body is not None:headers.update(Origin='https://127.0.0.1:18765',**{'Content-Type':'application/json'})
   try:
    conn.request('POST' if body is not None else 'GET',path,json.dumps(body) if body is not None else None,headers);r=conn.getresponse();raw=r.read(65537);assert len(raw)<=65536 and r.getheader('Cache-Control')=='no-store';return r.status,json.loads(raw)
   finally:conn.close()
  def token(scope):
   from api.dashboard_cli import request
   grant=request('mint').split('#grant=')[1];code,value=call('/v0/auth/redeem',body=dict(grant=grant));assert code==200 and value['scope']==scope;return value['token']
  for scope,search in [('dashboard:inspect',False),('dashboard:inspect-search',True)]:
   certificate=launch.prepare(launch.recent('process'),launch.recent('history'),with_status=True,with_search=search)
   t=token(scope);yes('old_'+scope.rsplit(':',1)[1]+'_denied_ssh',all(call(path,t)[0]==403 for path in ('/v0/ssh','/v0/ssh/events','/v0/ssh/events/'+'a'*64)) and 'ssh' not in call('/v0/dashboard',t)[1]);launch.stop()
  certificate=launch.prepare(launch.recent('process'),launch.recent('history'),with_status=True,with_search=True,with_ssh=True);t=token('dashboard:ssh')
  code,page=call('/v0/ssh/events',t);yes('fresh_ssh_frozen_list',code==200 and 1<=len(page['items'])<=20)
  key=page['items'][0]['event_key'];code,detail=call('/v0/ssh/events/'+key,t)
  from engine.ingestion.m2_contract import validate_event
  yes('validated_complete_native_detail',code==200 and bool(validate_event(detail['envelope'])))
  yes('existing_families_independent',all(call(path,t)[0]==200 for path in ('/v0/process/events','/v0/history/events','/v0/history/findings','/v0/source-status')))
  yes('old_cursor_not_authority',call('/v0/ssh/events?cursor=bad',t)[0]==404)
  yes('logout_revokes_ssh',call('/v0/auth/logout',t,{})[0]==200 and call('/v0/ssh',t)[0]==403)
 except BaseException as exc:
  import traceback
  report['error_type']=type(exc).__name__; (work/'failure.txt').write_text(traceback.format_exc())
 finally:
  if launch:
   try:launch.stop()
   except Exception:checks['viewer_cleanup_failed']=False
  if manager and selection_changed:
   try:
    from api.setup_manager import root_lock
    with root_lock():manager.stop()
   except Exception:checks['source_cleanup_failed']=False
  checks['sources_viewer_stopped']=check.inactive(check.SOURCES+check.VIEW)
  checks['original_m3_m4_policy_preserved']=before==lab.preserved()
  checks['process_bytes_preserved']=all(Path(path).is_file() and check.sha(path)==digest for path,digest in old.items() if path.startswith('/var/lib/hids/process/'))
  dev.verify(ROOT,a.expected_manifest);report['result']='passed' if checks and all(checks.values()) and 'error_type' not in report else 'failed';(work/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(dict(report=str(work/'report.json'),**report)))
 return int(report['result']!='passed')
if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
