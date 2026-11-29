"""R-01b stopped-source acceptance on the original lab; no collection or evaluation."""
import hashlib,http.client,json,os,pathlib,pwd,ssl,stat,subprocess,sys,tempfile,time,traceback
P=pathlib.Path

def main():
 assert os.getuid()==os.geteuid()==0 and P('/sys/class/dmi/id/product_uuid').read_text().strip().lower()=='46330e53-4a53-4a94-b9d4-0adefd192ab7'
 sys.path[:0]=['/opt/hids-dashboard/code',str(P(__file__).resolve().parent)]
 import dashboard_pilot_ubuntu as lab,status_snapshot_ubuntu as state
 from api import dashboard_launch as launch,ssh_capture_evidence as e
 from api.dashboard_cli import request
 from engine.ingestion import ssh_control
 os.umask(0o077);w=P(tempfile.mkdtemp(prefix='hids-evidence-installed.',dir='/opt'));w.chmod(0o700)
 before=state.hashes('/var/lib/hids','/etc/hids/setup');original=lab.preserved();r=dict(result='running',checks={});certificate=None
 def save():(w/'report.json').write_text(json.dumps(r,indent=2))
 def yes(k,v):assert v,k;r['checks'][k]=True;save()
 def call(path,token=None,body=None):
  c=http.client.HTTPSConnection('127.0.0.1',18765,context=ssl.create_default_context(cafile=str(certificate)),timeout=5)
  headers={'Sec-Fetch-Site':'same-origin','Connection':'close'}
  if token:headers['Authorization']='Bearer '+token
  if body is not None:headers.update(Origin='https://127.0.0.1:18765',**{'Content-Type':'application/json'})
  try:
   c.request('GET' if body is None else 'POST',path,body=None if body is None else json.dumps(body),headers=headers);response=c.getresponse();raw=response.read(65537);assert len(raw)<=65536 and response.getheader('Cache-Control')=='no-store';return response.status,json.loads(raw)
  finally:c.close()
 def token(scope):
  code,v=call('/v0/auth/redeem',body=dict(grant=request('mint').split('#grant=')[1]));assert code==200 and v['scope']==scope;return v['token']
 try:
  yes('initial_sources_viewer_and_evaluator_stopped',state.inactive(state.SOURCES+state.VIEW+('hids-ssh-evaluate.service',)))
  selected=launch.recent('process');bindings=launch.recent('history');assert selected and bindings
  certificate=launch.prepare(selected,bindings,with_status=True);old=token('dashboard:inspect');yes('old_scope_denied_new_endpoint',call('/v0/ssh-capture-evidence',old)[0]==403);launch.stop()
  certificate=launch.prepare(selected,bindings,with_status=True,with_ssh_evidence=True);t=token(e.SCOPE);code,v=call('/v0/ssh-capture-evidence',t)
  yes('fresh_stopped_sample_all_unconfirmed',code==200 and not v['stale'] and all(v[k]=='unconfirmed' for k in e.FIELDS))
  yes('closed_metadata_only_response',set(v)=={'format','checked_at','valid_for_seconds','snapshot_only',*e.FIELDS,'sample_age_seconds','stale'} and len(json.dumps(v).encode())<=4096)
  yes('existing_main_history_available',call('/v0/dashboard',t)[0]==200)
  yes('no_ssh_history_findings_search_or_query_rights',all(call(p,t)[0] in (403,404) for p in ('/v0/ssh/events','/v0/ssh/findings','/v0/search/process','/v0/ssh-capture-evidence?x=1')))
  yes('unauthorized_denied',call('/v0/ssh-capture-evidence')[0]==403)
  s=e.FILE.lstat();backend=pwd.getpwnam('hids-ingest');yes('sample_root_owned_backend_read_only',stat.S_ISREG(s.st_mode) and (s.st_uid,s.st_gid,stat.S_IMODE(s.st_mode),s.st_nlink)==(0,backend.pw_gid,0o440,1))
  def denied(user,mode):return subprocess.run(['/usr/bin/python3','-I','-B','-c',"open('/etc/hids/dashboard-ssh-evidence.json',"+repr(mode)+").read(1)"],user=user.pw_uid,group=user.pw_gid,extra_groups=[],capture_output=True,timeout=5).returncode!=0
  yes('ordinary_cannot_read_backend_cannot_write',denied(pwd.getpwnam('ivy'),'rb') and denied(backend,'r+b'))
  pid=subprocess.check_output(['systemctl','show','hids-dashboard.service','-p','MainPID','--value'],text=True).strip();yes('actual_read_only_mount',bool(os.statvfs('/proc/'+pid+'/root/etc/hids/dashboard-ssh-evidence.json').f_flag&os.ST_RDONLY))
  yes('view_does_not_start_ssh_backend_or_issue_authority',state.inactive(('hids-ssh-runtime.service','hids-journal.service','hids-ssh-backend.service','hids-ssh-backend.socket')) and not ssh_control.GRANT.exists())
  sample=e.read_file();remaining=30-(time.monotonic()-sample['monotonic'])
  if remaining>0:time.sleep(remaining+.1)
  code,v=call('/v0/ssh-capture-evidence',t);yes('real_expiry_suppresses_evidence_preserves_history',code==200 and v['stale'] and v['sample_age_seconds']==30 and all(v[k]=='unconfirmed' for k in e.FIELDS) and call('/v0/dashboard',t)[0]==200)
  launch.stop();yes('owned_mount_removed_on_stop',not e.MOUNT_DIR.exists());r['result']='passed'
 except BaseException as exc:r.update(result='failed',error_type=type(exc).__name__);(w/'failure.txt').write_text(traceback.format_exc())
 finally:
  try:launch.stop()
  except Exception:r['checks']['viewer_cleanup']=False
  r['checks']['original_source_derived_and_choices_preserved']=before==state.hashes('/var/lib/hids','/etc/hids/setup') and original==lab.preserved()
  r['checks']['all_product_units_ended_stopped']=state.inactive(state.SOURCES+state.VIEW+('hids-ssh-evaluate.service',))
  if not all(r['checks'].values()):r['result']='failed'
  save()
 print(json.dumps(dict(report=str(w/'report.json'),**r)));return int(r['result']!='passed')
if __name__=='__main__':raise SystemExit(main())
