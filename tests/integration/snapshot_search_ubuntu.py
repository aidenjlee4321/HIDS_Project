"""Fixed Linux 2 installed search scopes and frozen-data acceptance. No collection."""
import argparse,json,os,sys,tempfile,ssl,http.client
from pathlib import Path
from urllib.parse import urlencode
ROOT=Path(__file__).resolve().parents[2]
def main():
 p=argparse.ArgumentParser();p.add_argument('--expected-manifest',required=True);a=p.parse_args();assert os.getuid()==os.geteuid()==0
 sys.path[:0]=[str(ROOT/'scripts'),str(ROOT/'tests/integration'),'/opt/hids-dashboard/code']
 import dev,status_snapshot_ubuntu as old,dashboard_pilot_ubuntu as lab
 from api import dashboard_launch as launch
 from api.dashboard_cli import request
 from api.dashboard_service import config
 assert Path('/sys/class/dmi/id/product_uuid').read_text().strip().lower()==old.VM;dev.verify(ROOT,a.expected_manifest);assert old.inactive(old.SOURCES+old.VIEW)
 work=Path(tempfile.mkdtemp(prefix='hids-search-install.',dir='/opt'));work.chmod(0o700);checks={};report=dict(source_manifest=a.expected_manifest,checks=checks)
 baseline=lab.preserved();records=old.hashes('/var/lib/hids/process','/etc/hids/setup');cert=None
 def call(path,token=None,method='GET',value=None):
  c=http.client.HTTPSConnection('127.0.0.1',18765,context=ssl.create_default_context(cafile=str(cert)),timeout=5);h={'Host':'127.0.0.1:18765','Sec-Fetch-Site':'same-origin','Connection':'close'}
  if token:h['Authorization']='Bearer '+token
  if method=='POST':h.update(Origin='https://127.0.0.1:18765',**{'Content-Type':'application/json'})
  try:
   c.request(method,path,body=json.dumps(value) if value is not None else None,headers=h);r=c.getresponse();raw=r.read(65537);assert len(raw)<=65536 and r.getheader('Cache-Control')=='no-store';return r.status,json.loads(raw)
  finally:c.close()
 def check(name,condition):assert condition,name;checks[name]=True
 try:
  for status,search in ((False,False),(True,False),(False,True),(True,True)):
   cert=launch.prepare(launch.recent('process'),launch.recent('history'),with_status=status,with_search=search)
   grant=request('mint').split('#grant=')[1];code,value=call('/v0/auth/redeem',method='POST',value=dict(grant=grant));assert code==200;token=value['token'];expected='dashboard:inspect-search' if status and search else 'dashboard:search' if search else 'dashboard:inspect' if status else 'dashboard:read'
   check('exact_'+expected.replace(':','_'),value['scope']==expected and config()['version']==(2 if status else 1)+(2 if search else 0))
   check('status_rights_'+str(status)+'_'+str(search),call('/v0/source-status',token)[0]==(200 if status else 403))
   check('search_rights_'+str(status)+'_'+str(search),call('/v0/search/process',token)[0]==(200 if search else 403))
   if search:
    for family,total in (('process',6),('audit-events',19),('findings',1)):
     code,page=call('/v0/search/'+family,token);assert code==200 and page['matched']==page['snapshot_count']==total
    check('retained_counts_'+str(status),True)
    code,empty=call('/v0/search/process?pid=2147483647',token);check('empty_is_not_unavailable_'+str(status),code==200 and empty['matched']==0 and empty['items']==[])
    check('bad_query_keeps_session_'+str(status),call('/v0/search/process?pid=0',token)[0]==400 and call('/v0/dashboard',token)[0]==200 and call('/v0/search/process?pid=1&pid=2',token)[0]==400)
    check('legacy_cursor_only_'+str(status),call('/v0/process/events?pid=1',token)[0]==404)
    call('/v0/auth/logout',token,method='POST',value={});check('logout_search_denied_'+str(status),call('/v0/search/process',token)[0]==403)
   launch.stop()
  # Last opening has search disabled even after a combined search session.
  cert=launch.prepare(launch.recent('process'),launch.recent('history'));check('plain_reopen_drops_search',config()['version']==1)
 except BaseException as exc:
  import traceback
  report['error_type']=type(exc).__name__; (work/'failure.txt').write_text(traceback.format_exc())
 finally:
  launch.stop();checks['sources_viewer_stopped']=old.inactive(old.SOURCES+old.VIEW);checks['process_and_choices_preserved']=records==old.hashes('/var/lib/hids/process','/etc/hids/setup');checks['m3_m4_policy_preserved']=baseline==lab.preserved();dev.verify(ROOT,a.expected_manifest)
  report['result']='passed' if checks and all(checks.values()) and 'error_type' not in report else 'failed';(work/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(dict(report=str(work/'report.json'),**report)))
 return int(report['result']!='passed')
if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
