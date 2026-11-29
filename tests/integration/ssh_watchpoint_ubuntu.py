"""Owner-approved R-07 Linux 2 acceptance; private evidence, explicit future interval.

Installs a digest-pinned package only after external fresh/upgrade acceptance.
Preserves existing source rows and M3/M4 state. No OS policy changes or deletion.
"""
import argparse,hashlib,http.client,json,os,pwd,sqlite3,ssl,subprocess,sys,tarfile,tempfile,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def main():
 p=argparse.ArgumentParser();p.add_argument('--expected-manifest',required=True);p.add_argument('--package',type=Path,required=True);p.add_argument('--sha256',required=True);a=p.parse_args()
 sys.path[:0]=[str(ROOT/'scripts'),str(ROOT/'tests/integration')]
 import dev,dashboard_pilot_ubuntu as lab,status_snapshot_ubuntu as check
 assert os.getuid()==os.geteuid()==0 and Path('/sys/class/dmi/id/product_uuid').read_text().strip().lower()==check.VM
 dev.verify(ROOT,a.expected_manifest);assert check.sha(a.package)==a.sha256 and check.inactive(check.SOURCES+check.VIEW+('hids-ssh-evaluate.service',))
 work=Path(tempfile.mkdtemp(prefix='hids-ssh-watchpoint.',dir='/opt'));work.chmod(0o700)
 original=lab.preserved();files=check.hashes('/etc/hids','/var/lib/hids/process');checks={};report=dict(source_manifest=a.expected_manifest,package_sha256=a.sha256,checks=checks)
 def save():(work/'report.json').write_text(json.dumps(report,indent=2))
 def yes(name,value):
  assert value,name
  checks[name]=True;save()
 def run(*args,**kwargs):return subprocess.run(list(map(str,args)),capture_output=True,text=True,timeout=130,**kwargs)
 def db(path):
  conn=sqlite3.connect('file:'+path+'?mode=ro',uri=True,timeout=.1);conn.execute('PRAGMA query_only=ON');return conn
 def source_rows():
  with db('/var/lib/hids/ssh/store.sqlite') as conn:return dict(conn.execute('SELECT event_id,canonical FROM dispositions'))
 old_rows=source_rows();old_count=len(old_rows);launch=manager=None;changed=False
 with tarfile.open(work/'before.tar','w') as archive:
  for path in ('/etc/hids','/var/lib/hids/process','/var/lib/hids/ssh'):archive.add(path,arcname=path.lstrip('/'))
 try:
  result=run('/usr/bin/dpkg','-i',a.package);(work/'install.log').write_text(result.stdout+result.stderr);assert result.returncode==0
  yes('package_clean',run('/usr/bin/dpkg','--verify','hids-development').stdout.strip()=='')
  yes('existing_state_preserved_at_install',all(Path(path).is_file() and check.sha(path)==digest for path,digest in files.items()) and source_rows()==old_rows)
  sys.path.insert(0,'/opt/hids-dashboard/code')
  from api import ssh_rule_control as control,dashboard_launch as launch
  from engine.ingestion import ssh_control as source
  from api.setup_manager import manager as make_manager,root_lock
  from api.setup_preflight import assess
  from engine.detection import ssh_rule as rule
  manager=make_manager()
  yes('default_off_no_preparation_or_derived_database',not control.PREPARATION.exists() and not control.INTENT.exists() and not Path('/var/lib/hids/ssh-findings/store.sqlite').exists())
  with root_lock():prep=control.prepare()
  yes('preparation_excludes_all_old_activations',set(prep['excluded'])=={x[1] for x in control.metadata()['activations']} and len(prep['excluded'])>=1)
  yes('prepare_starts_nothing',check.inactive(check.SOURCES+check.VIEW+(control.UNIT,)) and source_rows()==old_rows and not Path('/var/lib/hids/ssh-findings/store.sqlite').exists())
  refused=False
  try:
   with root_lock():control.evaluate()
  except Exception:refused=True
  yes('old_or_unowned_interval_refused',refused and not control.INTENT.exists() and control.PREPARATION.exists())
  def select(values):
   nonlocal changed
   with root_lock():
    record=manager.store.load();view=assess(record);result=manager.confirm(dict(assessment_id=view['assessment_id'],fingerprint=view['fingerprint'],confirmed=record,selected=values));changed=True;return result
  start=select(['journal_auth']);entry=manager.ownership.load()['instances']['journal_auth']
  yes('new_explicit_source_started',start['states'].get('journal_auth')=='initialized_delivery_unproven' and entry['activation'] not in prep['excluded'])
  refused=False
  try:
   with root_lock():control.evaluate()
  except Exception:refused=True
  yes('running_source_evaluation_refused',refused and not control.INTENT.exists())
  known=work/'known-hosts';public=Path('/etc/ssh/ssh_host_ed25519_key.pub').read_text().split();known.write_text('127.0.0.1 '+public[0]+' '+public[1]+'\n');known.chmod(0o600)
  for attempt in range(3):
   result=run('/usr/bin/ssh','-F','/dev/null','-o','BatchMode=yes','-o','IdentityAgent=none','-o','IdentitiesOnly=yes','-o','IdentityFile=/dev/null','-o','StrictHostKeyChecking=yes','-o','GlobalKnownHostsFile=/dev/null','-o','UserKnownHostsFile='+str(known),'-o','ConnectTimeout=3','-o','HostKeyAlgorithms=ssh-ed25519','hids-acceptance-no-account@127.0.0.1','true');assert result.returncode==255
   (work/('ssh-attempt-'+str(attempt)+'.log')).write_text(result.stdout+result.stderr)
   deadline=time.monotonic()+3
   while time.monotonic()<deadline and len(source_rows())==old_count:time.sleep(.1)
   if len(source_rows())>old_count:break
  with root_lock():stopped=manager.stop()
  yes('confirmed_stop_before_evaluation',stopped.get('journal_auth')=='stopped' and check.inactive(check.SOURCES) and not source.GRANT.exists())
  before_eval=source_rows();yes('new_interval_collected_only',old_count<len(before_eval)<=100 and all(before_eval.get(k)==v for k,v in old_rows.items()))
  source_hashes=check.hashes('/var/lib/hids/ssh')
  with root_lock():outcome=control.evaluate()
  yes('ordinary_isolated_worker_completed',outcome['state']=='completed' and check.inactive((control.UNIT,)))
  yes('evaluation_consumes_preparation_and_preserves_source',not control.PREPARATION.exists() and source_hashes==check.hashes('/var/lib/hids/ssh') and source_rows()==before_eval)
  with db('/var/lib/hids/ssh-findings/store.sqlite') as conn:
   bindings=conn.execute('SELECT source,activation,generation,rule_hash,state FROM bindings').fetchall();evaluations=conn.execute('SELECT event_key,state FROM evaluations').fetchall();findings=conn.execute('SELECT value FROM findings').fetchall()
  yes('exact_future_binding_and_pinned_rule',bindings==[(entry['source'],entry['activation'],entry['generation'],rule.RULE_HASH,'completed')])
  expected_new={hashlib.sha256(k.encode('ascii')).hexdigest() for k in before_eval.keys()-old_rows.keys()};old_keys={hashlib.sha256(k.encode('ascii')).hexdigest() for k in old_rows}
  yes('older_ssh_history_unevaluated',{k for k,state in evaluations}==expected_new and not old_keys.intersection(k for k,state in evaluations))
  yes('informational_match_and_nonmatch_separate',len(findings)==1 and sum(state=='matched' for k,state in evaluations)==1 and sum(state=='no_match' for k,state in evaluations)>=1)
  value=json.loads(findings[0][0]);yes('finding_retains_no_extracted_identity',value['matched_values']==dict(predicate=rule.PREDICATE,producer=rule.PRODUCER) and value['severity']=='informational' and value['manual_evaluation'] is True)
  refused=False
  try:
   with root_lock():control.evaluate()
  except Exception:refused=True
  yes('completed_authority_not_reused',refused and not control.PREPARATION.exists())
  empty=select([]);yes('fresh_empty_choices_no_collection',empty['confirmed']['selected']==[] and check.inactive(check.SOURCES))
  certificate=None
  def call(path,token=None,body=None):
   conn=http.client.HTTPSConnection('127.0.0.1',18765,context=ssl.create_default_context(cafile=str(certificate)),timeout=5);headers={'Host':'127.0.0.1:18765','Sec-Fetch-Site':'same-origin'}
   if token:headers['Authorization']='Bearer '+token
   if body is not None:headers.update(Origin='https://127.0.0.1:18765',**{'Content-Type':'application/json'})
   try:
    conn.request('POST' if body is not None else 'GET',path,json.dumps(body) if body is not None else None,headers);response=conn.getresponse();raw=response.read(65537);assert len(raw)<=65536 and response.getheader('Cache-Control')=='no-store';return response.status,json.loads(raw)
   finally:conn.close()
  def token(scope):
   from api.dashboard_cli import request
   grant=request('mint').split('#grant=')[1];code,value=call('/v0/auth/redeem',body=dict(grant=grant));assert code==200 and value['scope']==scope;return value['token']
  certificate=launch.prepare(launch.recent('process'),launch.recent('history'),with_status=True,with_search=True,with_ssh=True);t=token('dashboard:ssh')
  yes('existing_ssh_scope_has_no_finding_rights',call('/v0/ssh/findings',t)[0]==403 and 'ssh_findings' not in call('/v0/dashboard',t)[1] and call('/v0/ssh/events',t)[0]==200);launch.stop()
  certificate=launch.prepare(launch.recent('process'),launch.recent('history'),with_status=True,with_search=True,with_ssh=True,with_ssh_findings=True);t=token('dashboard:ssh-findings')
  code,page=call('/v0/ssh/findings',t);yes('fresh_scope_frozen_findings',code==200 and len(page['items'])==1 and page['evaluation_counts'].get('matched')==1 and page['incomplete_bindings']==0)
  f=page['items'][0];code,detail=call('/v0/ssh/findings/'+f['finding_id'],t);source_code,source_detail=call('/v0/ssh/events/'+f['event_key'],t)
  from engine.detection.ssh_findings_store import source_digest
  yes('exact_present_source_link',code==source_code==200 and source_digest(source_detail['envelope'])==detail['source_digest'])
  yes('existing_families_usable',all(call(path,t)[0]==200 for path in ('/v0/process/events','/v0/history/events','/v0/history/findings','/v0/source-status')))
  yes('logout_revokes_findings',call('/v0/auth/logout',t,{})[0]==200 and call('/v0/ssh/findings',t)[0]==403)
  report.update(old_ssh_records=old_count,new_ssh_records=len(before_eval)-old_count,evaluations=len(evaluations),findings=len(findings))
 except BaseException as exc:
  import traceback
  report['error_type']=type(exc).__name__; (work/'failure.txt').write_text(traceback.format_exc())
 finally:
  if launch:
   try:launch.stop()
   except Exception:checks['viewer_cleanup_failed']=False
  if manager and changed:
   try:
    from api.setup_manager import root_lock
    with root_lock():manager.stop()
   except Exception:checks['source_cleanup_failed']=False
  checks['sources_viewer_evaluator_stopped']=check.inactive(check.SOURCES+check.VIEW+('hids-ssh-evaluate.service',))
  checks['m3_m4_policy_preserved']=original==lab.preserved();checks['process_bytes_preserved']=all(check.sha(path)==digest for path,digest in files.items() if path.startswith('/var/lib/hids/process/'))
  checks['all_old_ssh_rows_preserved']=all(source_rows().get(k)==v for k,v in old_rows.items());dev.verify(ROOT,a.expected_manifest)
  report['result']='passed' if checks and all(checks.values()) and 'error_type' not in report else 'failed';save();print(json.dumps(dict(report=str(work/'report.json'),**report)))
 return int(report['result']!='passed')
if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
