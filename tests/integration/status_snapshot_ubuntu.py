"""R-01 installed Linux 2 acceptance. No source activation or record mutation.

Root-only, fixed VM and package digest. Retains a private pre-update backup and
reports without grants, tokens, configuration contents or retained event payloads.
"""
import argparse
import hashlib
import http.client
import json
import os
from pathlib import Path
import pwd
import ssl
import stat
import subprocess
import sys
import tarfile
import tempfile
import time
import uuid

ROOT=Path(__file__).resolve().parents[2]
VM='46330e53-4a53-4a94-b9d4-0adefd192ab7'
SOURCES=('hids-process-runtime.service','hids-process-collector.service','hids-process-backend.service','hids-process-backend.socket','hids-m3.service','hids-m3.socket','hids-m3-health.service','hids-m3-health.timer','hids-ssh-runtime.service','hids-journal.service','hids-ssh-backend.service','hids-ssh-backend.socket')
VIEW=('hids-dashboard.service','hids-dashboard-http.socket','hids-dashboard-control.socket')
def command(*args):return subprocess.run(list(map(str,args)),capture_output=True,text=True,check=True,timeout=45).stdout.strip()
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def hashes(*roots):return {str(p):sha(p) for root in roots for p in Path(root).rglob('*') if p.is_file() and not p.is_symlink() and not p.name.endswith('-shm')}
def inactive(units):return all(command('systemctl','show',u,'-p','ActiveState','--value')=='inactive' for u in units)

def main():
 p=argparse.ArgumentParser();p.add_argument('--package',type=Path,required=True);p.add_argument('--sha256',required=True);p.add_argument('--expected-manifest',required=True);a=p.parse_args()
 assert os.getuid()==os.geteuid()==0 and Path('/sys/class/dmi/id/product_uuid').read_text().strip().lower()==VM
 sys.path[:0]=[str(ROOT/'scripts'),str(ROOT/'tests/integration')]
 import dev,dashboard_pilot_ubuntu as lab
 dev.verify(ROOT,a.expected_manifest)
 assert sha(a.package)==a.sha256 and inactive(SOURCES+VIEW)
 original=lab.preserved();before=hashes('/etc/hids','/var/lib/hids/process');records=hashes('/var/lib/hids/process')
 work=Path(tempfile.mkdtemp(prefix='hids-status-install.',dir='/opt'));work.chmod(0o700)
 with tarfile.open(work/'retained-before.tar','w') as archive:
  for path in ('/etc/hids','/var/lib/hids/process'):archive.add(path,arcname=path.lstrip('/'))
 checks={};report=dict(result='running',source_manifest=a.expected_manifest,package_sha256=a.sha256,checks=checks)
 launch=None
 def check(name,value):
  assert value,name
  checks[name]=True
  (work/'report.json').write_text(json.dumps(report,indent=2))
 try:
  result=subprocess.run(['dpkg','-i',str(a.package)],capture_output=True,text=True,timeout=60)
  (work/'install.log').write_text(result.stdout+result.stderr);assert result.returncode==0
  check('update_preserves_config_and_process_bytes',hashes('/etc/hids','/var/lib/hids/process')==before)
  report['preserved_install_files']=len(before)
  check('package_verified',command('dpkg','--verify','hids-development')=='')
  sys.path.insert(0,'/opt/hids-dashboard/code')
  from api import dashboard_launch as launch,source_status as status
  from api.dashboard_cli import request
  from api.dashboard_service import config
  from api.pilot_sessions import Denied
  selected=launch.recent('process');bindings=launch.recent('history');assert selected and bindings
  certificate=None
  def call(path='/v0/dashboard',token=None,method='GET',value=None):
   ctx=ssl.create_default_context(cafile=str(certificate));conn=http.client.HTTPSConnection('127.0.0.1',18765,context=ctx,timeout=5)
   headers={'Host':'127.0.0.1:18765','Sec-Fetch-Site':'same-origin','Connection':'close'}
   body=None
   if method=='POST':headers.update(Origin='https://127.0.0.1:18765',**{'Content-Type':'application/json'});body=json.dumps(value)
   if token:headers['Authorization']='Bearer '+token
   try:
    conn.request(method,path,body=body,headers=headers);r=conn.getresponse();raw=r.read(65537);assert len(raw)<=65536 and r.getheader('Cache-Control')=='no-store'
    return r.status,json.loads(raw)
   finally:conn.close()
  def mint(scope):
   grant=request('mint').split('#grant=')[1];code,v=call('/v0/auth/redeem',method='POST',value={'grant':grant});assert code==200 and v['scope']==scope
   return v['token']
  old_file=sha(status.FILE) if status.FILE.exists() else None
  certificate=launch.prepare(selected,bindings)
  token=mint('dashboard:read')
  check('plain_open_never_samples_or_grants_status',config()['version']==1 and call('/v0/source-status',token)[0]==403 and (sha(status.FILE) if status.FILE.exists() else None)==old_file)
  check('legacy_history_works',call(token=token)[0]==200)
  launch.stop()
  certificate=launch.prepare(selected,bindings,with_status=True)
  first=config()['status_sample'];token=mint('dashboard:inspect');code,value=call('/v0/source-status',token)
  check('explicit_inspection_fresh',code==200 and value['stale'] is False and 0<=value['sample_age_seconds']<30)
  check('closed_noncollecting_sample',len(value['sources'])==3 and all(s['delivery']=='unconfirmed' and s['gap'] is s['capacity'] is None for s in value['sources']) and next(s for s in value['sources'] if s['id']=='proc_lifecycle')['state']=='stopped')
  info=status.FILE.stat();backend=pwd.getpwnam('hids-ingest');ordinary=pwd.getpwnam('ivy')
  check('root_owned_backend_read_only_file',info.st_uid==0 and info.st_gid==backend.pw_gid and stat.S_IMODE(info.st_mode)==0o440 and info.st_nlink==1)
  def denied_as(user,script):return subprocess.run(['/usr/bin/python3','-I','-B','-c',script],capture_output=True,user=user.pw_uid,group=user.pw_gid,extra_groups=[]).returncode!=0
  check('ordinary_user_cannot_read_sample',denied_as(ordinary,"open('/etc/hids/dashboard-status.json','rb').read()"))
  check('backend_cannot_write_sample',denied_as(backend,"open('/etc/hids/dashboard-status.json','r+b')"))
  pid=command('systemctl','show',VIEW[0],'-p','MainPID','--value');proc=Path('/proc')/pid
  check('backend_zero_capabilities',(proc/'status').read_text().find('CapEff:\t0000000000000000')>=0)
  check('exact_status_read_only_mount',any(line.split(' - ')[0].split()[4]=='/etc/hids/dashboard-status.json' and 'ro' in line.split(' - ')[0].split()[5].split(',') for line in (proc/'mountinfo').read_text().splitlines()))
  check('unauthorized_and_queries_denied',call('/v0/source-status')[0]==403 and call('/v0/source-status?x=y',token)[0]==403 and call('/v0/source-status',token,'POST',{})[0]==404)
  # Real elapsed time, not a fake wall clock. The original same-boot monotonic
  # witness must survive both expiry and a backend restart.
  sample=status.read_file();remaining=30-(time.monotonic()-sample['monotonic'])
  if remaining>0:time.sleep(min(30,remaining)+.1)
  code,old=call('/v0/source-status',token)
  check('real_thirty_second_expiry_keeps_history',code==200 and old['stale'] is True and old['sample_age_seconds']==30 and call(token=token)[0]==200)
  command('systemctl','restart',VIEW[0])
  deadline=time.monotonic()+5
  while True:
   try:fresh_token=mint('dashboard:inspect');break
   except Exception:
    assert time.monotonic()<deadline;time.sleep(.1)
  check('restart_does_not_refresh_sample',call('/v0/source-status',fresh_token)[1]['stale'] is True and call('/v0/source-status',token)[0]==403)
  request('revoke_all');check('root_revocation_denies_status',call('/v0/source-status',fresh_token)[0]==403)
  token=mint('dashboard:inspect');check('logout_revokes_status',call('/v0/auth/logout',token,'POST',{})[0]==200 and call('/v0/source-status',token)[0]==403)
  launch.stop();certificate=launch.prepare(selected,bindings,with_status=True);token=mint('dashboard:inspect')
  check('explicit_reopen_produces_new_fresh_sample',config()['status_sample']!=first and call('/v0/source-status',token)[1]['stale'] is False)
  # Exercise unsafe file checks against private synthetic copies, never alter
  # production history or the installed status sample.
  fixture=work/'sample.json';raw=status.FILE.read_bytes();fixture.write_bytes(raw);os.chown(fixture,0,backend.pw_gid);fixture.chmod(0o440)
  assert status.read_file(fixture)['sample_id']==config()['status_sample']
  def refused():
   try:status.read_file(fixture);return False
   except (Denied,OSError,ValueError):return True
  fixture.chmod(0o640);assert refused();fixture.chmod(0o440)
  os.chown(fixture,0,0);assert refused();os.chown(fixture,0,backend.pw_gid)
  os.link(fixture,work/'linked');assert refused();(work/'linked').unlink()
  fixture.rename(work/'regular');fixture.symlink_to(work/'regular');assert refused();fixture.unlink();(work/'regular').rename(fixture)
  fixture.write_text('{"format":1,"format":2}');assert refused()
  check('unsafe_modes_gid_hardlink_symlink_duplicate_json_refused',True)
  fixture.write_bytes(b'x'*(status.LIMIT+1));assert refused()
  fixture.write_bytes(b'');assert refused()
  from unittest.mock import patch
  fixture.write_bytes(raw);original_read=os.read
  def replaced_during_read(fd,n):
   data=original_read(fd,n);replacement=work/'replacement.json';replacement.write_bytes(raw);os.chown(replacement,0,backend.pw_gid);replacement.chmod(0o440);os.replace(replacement,fixture);return data
  with patch.object(status.os,'read',side_effect=replaced_during_read):assert refused()
  check('empty_oversize_and_replacement_race_refused',True)
  value=json.loads(raw);value['boot_id']=str(uuid.uuid4());fixture.write_text(json.dumps(value))
  with patch.object(status,'FILE',fixture):assert status.load_sample(value['sample_id']) is None
  check('cross_boot_file_unavailable',True)
  check('nonce_mismatch_unavailable',status.load_sample(str(uuid.uuid4())) is None)
  # A failed capture must yield a new unmatched nonce, with history still usable.
  launch.stop()
  run=launch.subprocess.run
  def failed_capture(args,*pos,**kw):
   if args[:4]==['/usr/bin/python3','-I','-B','-c'] and 'source_status import capture' in args[4]:raise subprocess.TimeoutExpired(args,5)
   return run(args,*pos,**kw)
  with patch.object(launch.subprocess,'run',side_effect=failed_capture):certificate=launch.prepare(selected,bindings,with_status=True)
  token=mint('dashboard:inspect')
  check('capture_timeout_preserves_history_without_reusing_sample',call('/v0/source-status',token)[0]==404 and call(token=token)[0]==200)
 except BaseException as exc:
  import traceback
  report['error_type']=type(exc).__name__; (work/'failure.txt').write_text(traceback.format_exc())
 finally:
  if launch:launch.stop()
  checks['sources_and_viewer_stopped']=inactive(SOURCES+VIEW)
  checks['retained_process_bytes_unchanged']=hashes('/var/lib/hids/process')==records
  checks['original_m3_m4_and_logging_preserved']=lab.preserved()==original
  dev.verify(ROOT,a.expected_manifest)
  report['result']='passed' if checks and all(checks.values()) and 'error_type' not in report else 'failed'
  (work/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(dict(result=report['result'],report=str(work/'report.json'),checks=checks,error_type=report.get('error_type'))))
 return int(report['result']!='passed')

if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
