"""Approved isolated-guest R-01b live source/TLS/browser acceptance; never host data."""
import argparse,hashlib,json,os,pathlib,pwd,selectors,socket,ssl,subprocess,sys,tempfile,time,uuid,urllib.request,urllib.error
P=pathlib.Path;EXPECTED='c70939b63f91f6c73735b1ed77528ec1fabd9847d54556f4d50ddd97a55d107d';VERSION='0.1.0~dev20261117.50'
SOURCES=('hids-process-runtime.service','hids-process-collector.service','hids-process-backend.service','hids-process-backend.socket','hids-ssh-runtime.service','hids-journal.service','hids-ssh-backend.service','hids-ssh-backend.socket','hids-ssh-evaluate.service')
VIEW=('hids-dashboard.service','hids-dashboard-http.socket','hids-dashboard-control.socket')
POLICY=('/etc/ssh','/etc/pam.d','/etc/systemd/journald.conf','/etc/systemd/journald.conf.d','/etc/audit')

def hashes(*roots):
 out={}
 for root in roots:
  p=P(root)
  for f in ([p] if p.is_file() else p.rglob('*') if p.is_dir() else []):
   if f.is_file() and not f.is_symlink():out[str(f)]=hashlib.sha256(f.read_bytes()).hexdigest()
 return out

def browser():
 sys.path.insert(0,'/opt/hids-dashboard/code')
 from api import dashboard_browser as b
 command=json.loads(sys.stdin.readline());checks={}
 class CheckedPipe(b.Pipe):
  def evaluate(self,session,expression):
   self.id+=1;key=self.id;raw=json.dumps(dict(id=key,sessionId=session,method='Runtime.evaluate',params=dict(expression=expression,returnByValue=True))).encode()+b'\0'
   while raw:n=os.write(self.write,raw);raw=raw[n:]
   end=time.monotonic()+15
   with selectors.DefaultSelector() as poll:
    poll.register(self.read,selectors.EVENT_READ)
    while time.monotonic()<end:
     while b'\0' in self.buffer:
      part,self.buffer=self.buffer.split(b'\0',1);v=json.loads(part)
      if v.get('id')==key:
       assert 'error' not in v;return v['result']['result'].get('value')
     assert len(self.buffer)<=1024*1024
     if not poll.select(max(0,end-time.monotonic())):break
     data=os.read(self.read,65536);assert data;self.buffer+=data
   raise RuntimeError('browser_check_timeout')
  def call(self,method,params=None):
   value=super().call(method,params)
   if method=='Target.createTarget':
    session=super().call('Target.attachToTarget',dict(targetId=value['targetId'],flatten=True))['sessionId'];end=time.monotonic()+20
    expr="(()=>{const p=document.querySelector('[data-testid=ssh-capture-evidence]');return {authorized:document.querySelector('[data-testid=status]')?.textContent==='Authorized',panel:!!p,positive:p?.textContent.includes('An SSH entry was retained since this activation began.')??false,no_controls:!!p&&p.querySelectorAll('button').length===0,no_ssh_records:!document.getElementById('ssh-history'),no_search:!document.querySelector('[data-testid=search-process]')};})()"
    while time.monotonic()<end:
     result=self.evaluate(session,expr)
     if result and all(result.values()):checks.update(result);break
     time.sleep(.2)
    if not checks or not all(checks.values()):
     # Metadata-only failure evidence: no history text, identifiers or credentials.
     detail=self.evaluate(session,"({evidence:document.querySelector('[data-testid=ssh-capture-evidence]')?.textContent??null,status:document.querySelector('[data-testid=status]')?.textContent??null})")
     raise RuntimeError('capture_evidence_dom_not_confirmed:'+json.dumps(dict(checks=result,detail=detail)))
   return value
 b.Pipe=CheckedPipe;b.run('/opt/hids-browser/chrome','/usr/bin/certutil',command,headless_check=True);print(json.dumps(dict(passed=True,checks=checks)))

def main():
 p=argparse.ArgumentParser();p.add_argument('--nonce');p.add_argument('--package-sha256',default=EXPECTED);p.add_argument('--package-version',default=VERSION);p.add_argument('--reviewed-package');p.add_argument('--verify-installed-package',action='store_true');p.add_argument('--outer-browser',action='store_true');p.add_argument('--browser',action='store_true');a=p.parse_args()
 if a.browser:browser();return
 import re
 assert re.fullmatch('[0-9a-f]{64}',a.package_sha256) and re.fullmatch(r'0\.1\.0~dev[0-9]{8}\.[0-9]{1,3}',a.package_version)
 assert os.getuid()==os.geteuid()==0 and P('/sys/class/dmi/id/product_uuid').read_text().strip().lower()==a.nonce
 os.umask(0o077);work=P(tempfile.mkdtemp(prefix='hids-evidence-live.',dir='/opt'));work.chmod(0o711);private=work/'private';private.mkdir(mode=0o700)
 report=dict(result='running',checks={},guest_nonce=a.nonce);manager=launch=None;attempted=False;profile=None;profile_name=None
 def save():(private/'report.json').write_text(json.dumps(report,indent=2))
 def yes(name,value):assert value,name;report['checks'][name]=True;save()
 def run(name,args,timeout=60,**kwargs):
  r=subprocess.run(list(map(str,args)),capture_output=True,text=True,timeout=timeout,**kwargs);(private/(name+'.stdout')).write_text(r.stdout);(private/(name+'.stderr')).write_text(r.stderr);assert r.returncode==0,name;return r.stdout
 def inactive(names):
  r=subprocess.run(['systemctl','show',*names,'--property=ActiveState','--value'],capture_output=True,text=True,timeout=15);return r.returncode==0 and all(v in ('inactive','failed') for v in r.stdout.split())
 before=hashes(*POLICY);old=hashes('/etc/hids','/var/lib/hids/process','/var/lib/hids/install.json');report['policy_before']=before
 try:
  yes('initial_sources_and_viewer_stopped',inactive(SOURCES+VIEW))
  if a.reviewed_package:
   import stat
   artifact=P(a.reviewed_package);assert artifact.is_absolute() and artifact.resolve()==artifact and artifact.parent==P('/opt/hids-evidence-inputs') and artifact.name=='hids-development_'+a.package_version+'_arm64.deb'
   for parent in artifact.parents:
    info=parent.lstat();assert info.st_uid==0 and stat.S_ISDIR(info.st_mode) and not info.st_mode&0o022
   info=artifact.lstat();assert stat.S_ISREG(info.st_mode) and info.st_uid==0 and stat.S_IMODE(info.st_mode)==0o600 and info.st_nlink==1 and 0<info.st_size<16*1024*1024
   report['input_origin']='root_private_checksum_copy'
  else:
   mount=work/'inputs';mount.mkdir();device=P('/dev/disk/by-label/HIDSINPUTS').resolve();run('mount',['mount','-o','ro,nosuid,nodev',device,mount]);artifact=mount/'hids.deb';assert os.statvfs(mount).f_flag&os.ST_RDONLY;report['input_origin']='read_only_input_iso'
  yes('exact_reviewed_package_input',hashlib.sha256(artifact.read_bytes()).hexdigest()==a.package_sha256)
  if a.verify_installed_package:
   # Installation and functional trials can have separate environment receipts.
   # This path verifies exact installed bytes; it never claims another upgrade.
   yes('exact_existing_installation',subprocess.check_output(['dpkg-query','-W','-f=${Version}','hids-development'],text=True)==a.package_version and not run('verify-installed',['dpkg','--verify','hids-development']).strip())
  else:
   run('upgrade',['dpkg','-i',artifact],timeout=180);yes('normal_preserved_upgrade',subprocess.check_output(['dpkg-query','-W','-f=${Version}','hids-development'],text=True)==a.package_version and all(P(k).is_file() and hashlib.sha256(P(k).read_bytes()).hexdigest()==v for k,v in old.items()))
  sys.path.insert(0,'/opt/hids-dashboard/code')
  from api import dashboard_launch as launch
  from api.dashboard_cli import request
  from api.setup_manager import manager as make_manager,root_lock
  from api.setup_preflight import assess
  from engine.ingestion import ssh_control
  from api import ssh_capture_evidence as evidence
  manager=make_manager()
  def choose(values):
   nonlocal attempted
   with root_lock():
    record=manager.store.load();view=assess(record);attempted=True
    return manager.confirm(dict(assessment_id=view['assessment_id'],fingerprint=view['fingerprint'],confirmed=record,selected=values))
  selected=choose(['journal_auth']);report['start_response']=selected;save()
  assert selected['states'].get('journal_auth') in ('initialized_delivery_unproven','initialization_unconfirmed')
  # The manager's unchanged five-second check may honestly return unconfirmed
  # while the bounded coordinator is still initializing on a cold emulated OS.
  end=time.monotonic()+16;initialized=False
  while time.monotonic()<end:
   try:
    status=json.loads(ssh_control.trusted(ssh_control.STATUS,4096,0o600))
    if status['state']=='initialized_delivery_unproven':initialized=True;break
    if status['state'] in ('failed','stopped'):break
   except FileNotFoundError:pass
   time.sleep(.1)
  report['runtime_after_start']=status if 'status' in locals() else None;save();yes('explicit_guest_ssh_start',initialized)
  entry=manager.ownership.load()['instances']['journal_auth'];started=time.monotonic()
  import datetime
  evidence.capture(str(uuid.uuid4()),started=started,checked_at=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%fZ'),boot=P('/proc/sys/kernel/random/boot_id').read_text().strip(),entry=entry,selected=['journal_auth'])
  empty=evidence.read_file()['snapshot'];yes('initialized_reader_is_not_delivery',empty['delivery']=='unconfirmed')
  backend=pwd.getpwnam('hids-ingest')
  for unit,user in [('hids-journal.service','hids-journal'),('hids-ssh-backend.service','hids-ingest')]:
   pid=int(subprocess.check_output(['systemctl','show',unit,'-p','MainPID','--value'],text=True));fields=dict(line.split(':',1) for line in P('/proc',str(pid),'status').read_text().splitlines() if ':' in line);yes('zero_capabilities_'+user,int(fields['Uid'].split()[0])==pwd.getpwnam(user).pw_uid and fields['NoNewPrivs'].strip()=='1' and all(int(fields[k],16)==0 for k in ('CapInh','CapPrm','CapEff','CapBnd','CapAmb')))
  public=P('/etc/ssh/ssh_host_ed25519_key.pub').read_text().split();known=private/'known-hosts';known.write_text('127.0.0.1 '+public[0]+' '+public[1]+'\n')
  attempt=subprocess.run(['ssh','-F','/dev/null','-o','BatchMode=yes','-o','IdentityAgent=none','-o','IdentitiesOnly=yes','-o','IdentityFile=/dev/null','-o','StrictHostKeyChecking=yes','-o','GlobalKnownHostsFile=/dev/null','-o','UserKnownHostsFile='+str(known),'-o','ConnectTimeout=3','-o','HostKeyAlgorithms=ssh-ed25519','hids-evidence-no-account@127.0.0.1','true'],capture_output=True,text=True,timeout=15);yes('controlled_loopback_negative_auth_only',attempt.returncode==255)
  end=time.monotonic()+15;positive=False
  while time.monotonic()<end:
   try:
    value=evidence.collect(entry,['journal_auth'],P('/proc/sys/kernel/random/boot_id').read_text().strip(),time.monotonic()+4)
    if value['delivery']=='reported':positive=True;break
   except Exception:pass
   time.sleep(.2)
  yes('actual_ssh_entry_committed_and_bound_to_live_backend',positive)
  def http(cert,path,token=None,body=None):
   ctx=ssl.create_default_context(cafile=str(cert));opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPSHandler(context=ctx));headers={'Sec-Fetch-Site':'same-origin'}
   if token:headers['Authorization']='Bearer '+token
   if body is not None:headers.update(Origin='https://127.0.0.1:18765',**{'Content-Type':'application/json'})
   req=urllib.request.Request('https://127.0.0.1:18765'+path,headers=headers,data=json.dumps(body).encode() if body is not None else None)
   try:
    with opener.open(req,timeout=10) as r:raw=r.read(4097);assert len(raw)<=4096;return r.status,json.loads(raw)
   except urllib.error.HTTPError as e:return e.code,None
  def token(cert):
   code,v=http(cert,'/v0/auth/redeem',body=dict(grant=request('mint').split('#grant=')[1]));assert code==200;return v
  cert=launch.prepare(launch.recent('process'),[],with_status=True);old_token=token(cert);yes('old_scope_cannot_read_new_evidence',old_token['scope']=='dashboard:inspect' and http(cert,'/v0/ssh-capture-evidence',old_token['token'])[0]==403);launch.stop()
  # Prepare fixed browser test inputs before starting the short evidence clock.
  profile=private/'browser.profile';profile_name='hids-evidence-live-'+uuid.uuid4().hex;profile.write_text('abi <abi/4.0>,\ninclude <tunables/global>\nprofile '+profile_name+' /opt/hids-browser/chrome flags=(unconfined) {\n userns,\n}\n');run('browser-policy',['apparmor_parser','--skip-cache','--replace',profile],timeout=10)
  script=work/'browser.py';script.write_bytes(P(__file__).read_bytes());script.chmod(0o644)
  report['evidence_attempts']=[]
  for attempt_number in range(3):
   cert=launch.prepare(launch.recent('process'),[],with_status=True,with_ssh_evidence=True);t=token(cert);yes('new_explicit_scope',t['scope']==evidence.SCOPE)
   code,v=http(cert,'/v0/ssh-capture-evidence',t['token'])
   cfg=json.loads(P('/etc/hids/dashboard.json').read_text())
   try:
    witness=evidence.read_file();file_state=dict(matches_config=witness['sample_id']==cfg['evidence_sample'],same_boot=witness['boot_id']==P('/proc/sys/kernel/random/boot_id').read_text().strip(),age=round(time.monotonic()-witness['monotonic'],3),flags={k:witness['snapshot'][k] for k in evidence.FIELDS})
   except Exception as exc:file_state=dict(error_type=type(exc).__name__)
   report['evidence_attempts'].append(dict(attempt=attempt_number+1,http_code=code,snapshot=v,file=file_state));save()
   if code==200 and v['delivery']=='reported' and not v['stale']:break
   launch.stop()
  yes('actual_protected_https_positive_evidence',code==200 and v['delivery']=='reported' and not v['stale'] and set(v)=={'format','checked_at','valid_for_seconds','snapshot_only','delivery','gap','capacity','sample_age_seconds','stale'})
  yes('new_scope_gains_no_ssh_payload_search_or_controls',all(http(cert,path,t['token'])[0] in (403,404) for path in ('/v0/ssh/events','/v0/ssh/findings','/v0/search/process','/v0/ssh-capture-evidence?x=1')))
  pid=int(subprocess.check_output(['systemctl','show','hids-dashboard.service','-p','MainPID','--value'],text=True));yes('view_sees_read_only_evidence_file',bool(os.statvfs('/proc/'+str(pid)+'/root/etc/hids/dashboard-ssh-evidence.json').f_flag&os.ST_RDONLY))
  # Open the real browser in this same fresh authorized view; do not restart it.
  command=dict(url=request('mint'),certificate=cert.read_text())
  if a.outer_browser:
   # Root-to-root private SSH pipe, consumed by the fixed lab controller only.
   # Never include this one-use bootstrap in receipts or browser arguments.
   print(json.dumps(dict(format='hids.lab.ssh-browser/1',command=command)),flush=True);command.clear()
   with selectors.DefaultSelector() as poll:
    poll.register(sys.stdin,selectors.EVENT_READ);assert poll.select(100),'outer_browser_timeout'
    reply=sys.stdin.buffer.readline(129);assert len(reply)<=128 and json.loads(reply)==dict(passed=True)
   yes('actual_sandboxed_outer_browser_renders_positive_scoped_evidence',True)
  else:
   user=pwd.getpwnam('hidslab');output=run('ordinary-browser',['/usr/bin/python3','-I','-B',script,'--browser'],input=json.dumps(command)+'\n',user=user.pw_uid,group=user.pw_gid,extra_groups=[],env=dict(os.environ,HOME=user.pw_dir),timeout=90);command.clear();yes('actual_sandboxed_browser_renders_positive_scoped_evidence',json.loads(output)['passed'])
  launch.stop();yes('temporary_view_mount_removed_on_stop',not evidence.MOUNT_DIR.exists())
  with root_lock():stopped=manager.stop()
  yes('guest_source_stop_confirmed',stopped.get('journal_auth')=='stopped' and inactive(SOURCES));choose([]);attempted=False
  cert=launch.prepare(launch.recent('process'),[],with_status=True,with_ssh_evidence=True);v=token(cert);code,sample=http(cert,'/v0/ssh-capture-evidence',v['token']);yes('stopped_source_never_reuses_delivery_latch',code==200 and all(sample[k]=='unconfirmed' for k in evidence.FIELDS));launch.stop()
  yes('saved_choices_empty_without_restart_authority',manager.store.load()['selected']==[] and not ssh_control.GRANT.exists())
  yes('policy_and_previous_guest_history_preserved',hashes(*POLICY)==before and all(P(k).is_file() and hashlib.sha256(P(k).read_bytes()).hexdigest()==v for k,v in old.items() if k.startswith('/var/lib/hids/process/') or k=='/var/lib/hids/install.json'))
  yes('package_clean',not subprocess.check_output(['dpkg','--verify','hids-development'],text=True).strip());report['result']='passed'
 except BaseException as e:
  import traceback
  report.update(result='failed',error_type=type(e).__name__);(private/'failure.txt').write_text(traceback.format_exc())
 finally:
  if launch:
   try:launch.stop()
   except Exception:report['checks']['viewer_cleanup']=False;report['result']='failed'
  if profile is not None and launch:
   try:launch.remove_policy(profile,profile_name)
   except Exception:report['checks']['policy_cleanup']=False;report['result']='failed'
  if attempted and manager:
   try:
    from api.setup_manager import root_lock
    with root_lock():manager.stop()
    record=manager.store.load()
    if record['selected']:choose([])
   except Exception:report['checks']['source_cleanup']=False;report['result']='failed'
  report['checks']['all_guest_product_units_stopped']=inactive(SOURCES+VIEW);report['checks']['logging_policy_preserved']=hashes(*POLICY)==before
  if not all(report['checks'].values()):report['result']='failed'
  save();os.sync()
 print(json.dumps(dict(report=str(private/'report.json'),result=report['result'],checks=report['checks'])))
 return int(report['result']!='passed')
if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
