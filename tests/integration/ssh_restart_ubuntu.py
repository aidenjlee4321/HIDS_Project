"""Fixed-VM managed SSH restart and denied-role acceptance; ends stopped."""
import argparse,json,os,pwd,subprocess,sys,tempfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def main():
 p=argparse.ArgumentParser();p.add_argument('--expected-manifest',required=True);a=p.parse_args()
 sys.path[:0]=[str(ROOT/'scripts'),str(ROOT/'tests/integration')]
 import dev,status_snapshot_ubuntu as check,dashboard_pilot_ubuntu as lab
 assert os.getuid()==os.geteuid()==0 and Path('/sys/class/dmi/id/product_uuid').read_text().strip().lower()==check.VM
 dev.verify(ROOT,a.expected_manifest);assert check.inactive(check.SOURCES+check.VIEW)
 sys.path.insert(0,'/opt/hids-dashboard/code')
 from api.setup_manager import manager as make_manager,root_lock
 from api.setup_preflight import assess
 from engine.ingestion import ssh_control as c
 m=make_manager();assert m.store.load()['selected']==[]
 before=lab.preserved();process=check.hashes('/var/lib/hids/process');choices=check.hashes('/etc/hids/setup');w=Path(tempfile.mkdtemp(prefix='hids-ssh-restart.',dir='/opt'));w.chmod(0o700)
 checks={};report=dict(source_manifest=a.expected_manifest,checks=checks)
 def select(values):
  with root_lock():
   record=m.store.load();view=assess(record);return m.confirm(dict(assessment_id=view['assessment_id'],fingerprint=view['fingerprint'],confirmed=record,selected=values))
 def test(name,value):assert value,name;checks[name]=True
 try:
  reader=pwd.getpwnam('hids-journal')
  denied=subprocess.run(['/usr/bin/setpriv','--reuid',str(reader.pw_uid),'--regid',str(reader.pw_gid),'--clear-groups','--bounding-set=-all','--inh-caps=-all','--ambient-caps=-all','--no-new-privs','/opt/hids-ssh-pipeline/journal-reader','--managed'],capture_output=True,timeout=5)
  test('reader_without_service_groups_refused',denied.returncode!=0 and check.inactive(check.SOURCES))
  result=select(['journal_auth']);test('fresh_owned_activation',result['states'].get('journal_auth')=='initialized_delivery_unproven');entry=m.ownership.load()['instances']['journal_auth']
  status=c.request('status');pid=int(c.system('show','hids-journal.service','-p','MainPID','--value'));test('reader_peer_is_intended_service_pid',status['reader_pid']==pid and pid>0)
  user=pwd.getpwnam('ivy');script='import socket; s=socket.socket(socket.AF_UNIX); s.connect("/run/hids/ssh/control.sock")'
  denied=subprocess.run(['/usr/bin/python3','-I','-B','-c',script],user=user.pw_uid,group=user.pw_gid,extra_groups=[],capture_output=True,timeout=3)
  test('ordinary_control_client_refused',denied.returncode!=0)
  c.system('restart','hids-ssh-backend.service')
  deadline=time.monotonic()+12
  while time.monotonic()<deadline and c.unit_state(c.UNIT) not in ('inactive','failed'):time.sleep(.05)
  test('backend_restart_stops_owned_runtime',c.unit_state(c.UNIT) in ('inactive','failed') and all(c.unit_state(u)=='inactive' for u in c.PARTS))
  backend=pwd.getpwnam('hids-ingest')
  script='import sqlite3,json;d=sqlite3.connect("file:/var/lib/hids/ssh/store.sqlite?mode=ro",uri=True);print(json.dumps(d.execute("SELECT authorized,state FROM progress").fetchall()));d.close()'
  result=subprocess.run(['/usr/bin/python3','-I','-B','-c',script],user=backend.pw_uid,group=backend.pw_gid,extra_groups=[],capture_output=True,text=True,timeout=3)
  test('backend_restart_durably_revokes_authority',result.returncode==0 and json.loads(result.stdout)==[[0,'revoked']])
  with root_lock():stopped=m.stop()
  test('matching_failed_invocation_cleanup_confirmed',stopped.get('journal_auth')=='stopped')
  test('no_grant_or_automatic_restart',not c.GRANT.exists() and check.inactive(check.SOURCES))
  result=select([]);test('new_empty_choices',result['confirmed']['selected']==[])
 except BaseException as exc:
  import traceback
  report['error_type']=type(exc).__name__; (w/'failure.txt').write_text(traceback.format_exc())
 finally:
  try:
   with root_lock():m.stop()
  except Exception:checks['cleanup_failed']=False
  checks['sources_viewer_stopped']=check.inactive(check.SOURCES+check.VIEW)
  checks['old_choices_preserved']=all(Path(path).is_file() and check.sha(path)==digest for path,digest in choices.items())
  checks['process_preserved']=process==check.hashes('/var/lib/hids/process');checks['m3_m4_policy_preserved']=before==lab.preserved()
  dev.verify(ROOT,a.expected_manifest);report['result']='passed' if checks and all(checks.values()) and 'error_type' not in report else 'failed';(w/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(dict(report=str(w/'report.json'),**report)))
 return int(report['result']!='passed')
if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
