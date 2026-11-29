"""Standalone fresh Ubuntu guest acceptance. Never run on the development VM.

The outer controller must authenticate the guest SSH host key and exact seed nonce.
No original VM data or credentials enter the guest. This explicitly starts only
its new process source and verifies an owned /bin/true child, then confirms Stop.
"""
import argparse,re,fcntl,hashlib,json,os,pty,pwd,select,sqlite3,subprocess,sys,time,traceback,uuid
from pathlib import Path
P=Path
ROOT=P('/opt/hids-fresh-acceptance')
SOURCES=('hids-process-runtime.service','hids-process-collector.service','hids-process-backend.service','hids-process-backend.socket','hids-ssh-runtime.service','hids-journal.service','hids-ssh-backend.service','hids-ssh-backend.socket','hids-ssh-evaluate.service')
VIEW=('hids-dashboard.service','hids-dashboard-http.socket','hids-dashboard-control.socket')

def sha(p):return hashlib.sha256(P(p).read_bytes()).hexdigest()
def command(name,args,*,timeout=180):
 r=subprocess.run(args,capture_output=True,text=True,timeout=timeout,env=dict(os.environ,DEBIAN_FRONTEND='noninteractive',NEEDRESTART_MODE='l'))
 (ROOT/(name+'.stdout')).write_text(r.stdout);(ROOT/(name+'.stderr')).write_text(r.stderr)
 assert r.returncode==0,(name,r.returncode)
 return r.stdout.strip()
def wait_package_idle(timeout=600):
 # Observe POSIX package-manager locks; never stop an OS updater or remove locks.
 deadline=time.monotonic()+timeout
 while time.monotonic()<deadline:
  descriptors=[]
  try:
   for name in ('/var/lib/dpkg/lock-frontend','/var/lib/dpkg/lock'):
    fd=os.open(name,os.O_RDWR|os.O_CLOEXEC|os.O_NOFOLLOW);descriptors.append(fd)
    fcntl.lockf(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
   return
  except BlockingIOError:pass
  finally:
   for fd in descriptors:os.close(fd)
  time.sleep(1)
 raise TimeoutError('os_package_manager_still_busy')

def inactive(units):return all(subprocess.run(['systemctl','show',u,'-p','ActiveState','--value'],capture_output=True,text=True).stdout.strip()=='inactive' for u in units)
def hashes(*names):
 result={}
 for name in names:
  p=P(name)
  if p.is_file() and not p.is_symlink():result[str(p)]=sha(p)
  elif p.is_dir():
   for f in p.rglob('*'):
    if f.is_file() and not f.is_symlink() and not f.name.endswith('-shm'):result[str(f)]=sha(f)
 return result
POLICY=('/etc/systemd/journald.conf','/etc/systemd/journald.conf.d','/etc/audit','/etc/pam.d')
def tty_action(action,reply):
 master,slave=pty.openpty();proc=subprocess.Popen(['/usr/bin/hids-sources',action],stdin=slave,stdout=slave,stderr=slave,close_fds=True);os.close(slave);data=b'';sent=False;deadline=time.monotonic()+90
 try:
  while time.monotonic()<deadline:
   if select.select([master],[],[],.1)[0]:
    try:block=os.read(master,8192)
    except OSError:break
    if not block:break
    data+=block;assert len(data)<=65536
    if not sent and ('Type '+reply+':').encode() in data:os.write(master,(reply+'\n').encode());sent=True
   elif proc.poll() is not None:break
  assert proc.wait(timeout=5)==0 and sent,(action,'prompt or operation refused')
 finally:
  if proc.poll() is None:proc.terminate();proc.wait(timeout=10)
  os.close(master)
  with (ROOT/(action+'.terminal')).open('wb') as out:out.write(data);out.flush();os.fsync(out.fileno())
 parsed=[json.loads(line) for line in data.decode().splitlines() if line.strip().startswith('{') and line.strip().endswith('}')];assert parsed;return parsed[-1]
def rows():
 # A read-only SQLite handle may create WAL/SHM. Always use the actual DB owner.
 from engine.ingestion.process_control import role_command
 code='import sqlite3,json;c=sqlite3.connect("file:/var/lib/hids/process/store.sqlite?mode=ro",uri=True,timeout=.2);c.execute("PRAGMA query_only=ON");r=c.execute("SELECT envelope FROM process_events ORDER BY ordinal").fetchall();c.close();print(json.dumps(r))'
 role=pwd.getpwnam('hids-ingest');r=subprocess.run(role_command(role,'/usr/bin/python3','-I','-B','-c',code),capture_output=True,text=True,timeout=15)
 if r.returncode:raise sqlite3.OperationalError('owner-only source read unavailable')
 return json.loads(r.stdout)
def main():
 p=argparse.ArgumentParser();p.add_argument('--upgrade-package',type=P);p.add_argument('--package-version',required=True);p.add_argument('--package-sha256',required=True);p.add_argument('--nonce',required=True);p.add_argument('--phase',choices=('install','runtime','upgrade','postboot'),required=True);a=p.parse_args();assert str(uuid.UUID(a.nonce))==a.nonce and re.fullmatch(r'0[.]1[.]0~dev[0-9]{8}[.][0-9]+',a.package_version) and re.fullmatch('[0-9a-f]{64}',a.package_sha256)
 assert os.getuid()==os.geteuid()==0 and P('/etc/hids-lab-fixture-id').read_text().strip()==a.nonce
 assert P('/etc/machine-id').read_text().strip() and 'VERSION_ID="26.04"' in P('/etc/os-release').read_text() and os.uname().machine=='aarch64' and sys.version_info[:2]==(3,14)
 if a.phase=='install':ROOT.mkdir(mode=0o700)
 else:assert ROOT.is_dir() and ROOT.stat().st_uid==0 and ROOT.stat().st_mode&0o777==0o700
 report=json.loads((ROOT/'report.json').read_text()) if a.phase in ('runtime','upgrade','postboot') else dict(checks={},guest_nonce=a.nonce,environment=dict(kernel=os.uname().release,machine=os.uname().machine,python=sys.version.split()[0]))
 expected_package=dict(version=a.package_version,sha256=a.package_sha256)
 assert a.phase in ('install','upgrade') or report['package']==expected_package
 if a.phase=='install':report['package']=expected_package
 checks=report['checks'];attempted=False;launch=None
 def save():
  with (ROOT/'report.json').open('w') as out:json.dump(report,out,indent=2);out.flush();os.fsync(out.fileno())
 def yes(name,value):assert value,name;checks[name]=True;save()
 try:
  if a.phase=='upgrade':
   assert report['guest_nonce']==a.nonce and a.upgrade_package==ROOT/'upgrade.deb' and inactive(SOURCES+VIEW)
   assert not a.upgrade_package.is_symlink() and a.upgrade_package.stat().st_uid==0 and a.upgrade_package.stat().st_mode&0o777==0o600 and a.upgrade_package.stat().st_nlink==1
   yes('upgrade_input_exact',sha(a.upgrade_package)==a.package_sha256)
   old=report['package'];assert command('version-before-upgrade',['dpkg-query','-W','-f=${Version}','hids-development'])==old['version'] and command('verify-before-upgrade',['dpkg','--verify','hids-development'])==''
   command('newer-upgrade',['dpkg','--compare-versions',a.package_version,'gt',old['version']])
   prior=ROOT/('before-upgrade-'+str(uuid.uuid4())+'.json');prior.write_bytes((ROOT/'report.json').read_bytes());os.sync()
   retained=hashes('/etc/hids','/var/lib/hids/install.json','/var/lib/hids/process','/var/lib/hids/ssh','/var/lib/hids/ssh-findings')
   wait_package_idle();command('candidate-upgrade',['apt-get','-o','DPkg::Lock::Timeout=600','-y','--no-install-recommends','install',str(a.upgrade_package)],timeout=600)
   yes('candidate_upgrade_keeps_config_ids_and_failed_history',hashes('/etc/hids','/var/lib/hids/install.json','/var/lib/hids/process','/var/lib/hids/ssh','/var/lib/hids/ssh-findings')==retained and inactive(SOURCES+VIEW) and not P('/run/hids/process/next-start.json').exists())
   yes('upgraded_package_clean',command('version-after-upgrade',['dpkg-query','-W','-f=${Version}','hids-development'])==a.package_version and command('verify-after-upgrade',['dpkg','--verify','hids-development'])=='')
   report.setdefault('prior_packages',[]).append(old);report['package']=expected_package;save()
  if a.phase=='install':
   yes('fresh_os_has_no_hids_state',not P('/etc/hids').exists() and not P('/var/lib/hids').exists() and not P('/opt/hids-dashboard').exists() and subprocess.run(['dpkg-query','-s','hids-development'],capture_output=True).returncode!=0)
   wait_package_idle();yes('os_package_manager_idle_before_product_baseline',True)
   before=hashes(*POLICY);report['policy_before']=before;save()
   P('/mnt/hids-inputs').mkdir(exist_ok=True)
   if not os.path.ismount('/mnt/hids-inputs'):
    command('mount',['mount','-t','iso9660','-o','ro,nosuid,nodev','/dev/disk/by-label/HIDSINPUTS','/mnt/hids-inputs'])
   device,kind,options=command('verify-input-mount',['findmnt','-n','-M','/mnt/hids-inputs','-o','SOURCE,FSTYPE,OPTIONS']).split()
   yes('exact_read_only_input_mount',P(device).resolve()==P('/dev/disk/by-label/HIDSINPUTS').resolve() and kind=='iso9660' and {'ro','nosuid','nodev'}<=set(options.split(',')))
   artifact=P('/mnt/hids-inputs/hids.deb');yes('exact_reviewed_package_input',sha(artifact)==a.package_sha256)
   command('apt-update',['apt-get','update'],timeout=600)
   command('install',['apt-get','-o','DPkg::Lock::Timeout=600','-y','--no-install-recommends','install',str(artifact)],timeout=600)
   yes('normal_fresh_install_and_package_clean',command('version',['dpkg-query','-W','-f=${Version}','hids-development'])==a.package_version and command('verify',['dpkg','--verify','hids-development'])=='')
   yes('install_never_collects_or_grants',inactive(SOURCES+VIEW) and not P('/var/lib/hids/process/store.sqlite').exists() and not P('/run/hids/process/next-start.json').exists())
   states=subprocess.run(['systemctl','is-enabled',*SOURCES,*VIEW],capture_output=True,text=True).stdout.splitlines()
   yes('source_and_view_units_not_enabled',bool(states) and all(s in ('disabled','static','not-found') for s in states))
   sys.path.insert(0,'/opt/hids-dashboard/code')
   from api.development_install import preflight
   preflight();yes('installed_preflight_on_new_os',True)
   from api.setup_store import root_store
   choice=root_store().load();yes('new_install_choices_empty',choice['selected']==[])
   ids={k:json.loads(P(path).read_text())[key] for k,path,key in [('installation','/var/lib/hids/install.json','installation_id'),('process','/etc/hids/process.json','source_id'),('ssh','/etc/hids/ssh.json','source_id')]}
   yes('new_independent_valid_identities',len(set(ids.values()))==3 and all(str(uuid.UUID(v))==v for v in ids.values()));report['identity_hashes']={k:hashlib.sha256(v.encode()).hexdigest() for k,v in ids.items()};save()
   # Browser libraries are an external-browser prerequisite, not HIDS logging setup.
   missing=subprocess.run(['ldd','/mnt/hids-inputs/browser/chrome'],capture_output=True,text=True)
   (ROOT/'browser-ldd-before.txt').write_text(missing.stdout+missing.stderr)
   if 'not found' in missing.stdout:
    deps=['libatk1.0-0t64','libatk-bridge2.0-0t64','libcups2t64','libdrm2','libx11-6','libxcomposite1','libxdamage1','libxext6','libxfixes3','libxrandr2','libgbm1','libxcb1','libxkbcommon0','libasound2t64','libpango-1.0-0','libcairo2','libatspi2.0-0t64']
    command('browser-libraries',['apt-get','-o','DPkg::Lock::Timeout=600','-y','--no-install-recommends','install',*deps],timeout=600);report['external_browser_library_packages']=deps;save()
   command('browser-prepare',['hids-browser-prepare','--from','/mnt/hids-inputs/browser'],timeout=180)
   yes('external_browser_prepared_without_global_trust',P('/opt/hids-browser/chrome').is_file())
  if a.phase in ('install','runtime','upgrade'):
   sys.path.insert(0,'/opt/hids-dashboard/code');before=report['policy_before']
   from api.setup_store import root_store
   if a.phase in ('runtime','upgrade'):
    prior=ROOT/('prior-attempt-'+str(uuid.uuid4())+'.json');prior.write_bytes((ROOT/'report.json').read_bytes());os.sync()
    assert report['guest_nonce']==a.nonce and all(checks.get(k) for k in ('fresh_os_has_no_hids_state','exact_reviewed_package_input','normal_fresh_install_and_package_clean','new_independent_valid_identities','external_browser_prepared_without_global_trust'))
    assert command('verify-resume',['dpkg','--verify','hids-development'])=='' and inactive(SOURCES+VIEW)
    report.pop('error_type',None);report['result']='running';report['resumed_test_attempt']=str(prior);save()
   # Keep installation/upgrade evidence, but never present old live-check passes
   # as the result of a new activation. The prior complete report is retained.
   for name in ('explicit_start_request_accepted','source_runtime_reported_initialized','fresh_kernel_owned_child_fork_exec_exit','zero_capabilities_hids-process','zero_capabilities_hids-ingest','explicit_stop_scoped_and_confirmed','unauthorized_history_refused','actual_https_activity_on_fresh_guest','ordinary_sandboxed_headless_browser_launch','viewer_stopped_after_browser','os_logging_and_pam_policy_unchanged','no_rule_source_grants_or_ssh_collection'):checks.pop(name,None)
   for name in ('source_start_result','source_stop_result','runtime_after_start','runtime_after_probe','runtime_after_stop','observed_child_kinds','observed_process_record_count','before_reboot'):report.pop(name,None)
   save()
   attempted=True;start_result=tty_action('start-process','START');report['source_start_result']=start_result;save();yes('explicit_start_request_accepted',start_result.get('states',{}).get('proc_lifecycle') in ('initialized_delivery_unproven','initialization_unconfirmed'))
   from engine.ingestion import process_control as control
   status=control.STATUS;deadline=time.monotonic()+20;initialized=False;observed=None
   while time.monotonic()<deadline:
    scope=control.runtime_scope()
    if status.exists():
     observed=json.loads(status.read_text())
     if observed.get('runtime_pid')==scope['MainPID'] and observed.get('runtime_invocation')==scope['InvocationID']:
      if observed['state']=='initialized_delivery_unproven':initialized=True;break
      if observed['state'] in ('stopped','failed'):break
    time.sleep(.2)
   report['runtime_after_start']=observed;save();yes('source_runtime_reported_initialized',initialized)
   # READY describes backend initialization, not a kernel ACK. Allow native
   # startup to run before creating the single owned-child observation.
   time.sleep(1)
   from engine.ingestion.process_control import role_command
   role=pwd.getpwnam('hids-process');script='import subprocess;child=subprocess.Popen(["/bin/true"]);print(child.pid,flush=True);assert child.wait()==0'
   child=int(command('owned-child',role_command(role,'/usr/bin/python3','-I','-B','-c',script)))
   deadline=time.monotonic()+20;found=set()
   while time.monotonic()<deadline:
    try:events=[json.loads(x[0]) for x in rows()];found={e['native']['what'] for e in events if e['source']['activation_id']==observed['activation'] and e['native']['tgid']==child and e['native']['tid']==child}
    except (OSError,sqlite3.Error):pass
    if found=={'PROC_EVENT_FORK','PROC_EVENT_EXEC','PROC_EVENT_EXIT'}:break
    time.sleep(.2)
   report['observed_child_kinds']=sorted(found);report['observed_process_record_count']=len(events) if 'events' in locals() else None
   status=P('/run/hids/process/status.json');report['runtime_after_probe']=json.loads(status.read_text()) if status.exists() else None;save()
   yes('fresh_kernel_owned_child_fork_exec_exit',found=={'PROC_EVENT_FORK','PROC_EVENT_EXEC','PROC_EVENT_EXIT'})
   for unit,user in [('hids-process-collector.service','hids-process'),('hids-process-backend.service','hids-ingest')]:
    pid=int(command('pid-'+user,['systemctl','show',unit,'-p','MainPID','--value']));values=dict(line.split(':',1) for line in P('/proc/'+str(pid)+'/status').read_text().splitlines() if ':' in line)
    yes('zero_capabilities_'+user,pid>0 and int(values['Uid'].split()[1])==pwd.getpwnam(user).pw_uid and values['NoNewPrivs'].strip()=='1' and all(int(values[k],16)==0 for k in ('CapEff','CapPrm','CapInh','CapBnd','CapAmb')))
   stop_result=tty_action('stop','STOP');report['source_stop_result']=stop_result;report['runtime_after_stop']=json.loads(status.read_text()) if status.exists() else None;save();yes('explicit_stop_scoped_and_confirmed',stop_result.get('proc_lifecycle')=='stopped' and inactive(SOURCES));attempted=False
   from api import dashboard_launch as launch
   from api.dashboard_cli import request
   import ssl,urllib.request,urllib.error
   cert=launch.prepare(launch.recent('process'),[],with_status=True)
   ctx=ssl.create_default_context(cafile=str(cert));opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPSHandler(context=ctx))
   def http(path,token=None,body=None):
    headers={'Sec-Fetch-Site':'same-origin'}
    if token:headers['Authorization']='Bearer '+token
    if body is not None:headers.update(Origin='https://127.0.0.1:18765',**{'Content-Type':'application/json'})
    req=urllib.request.Request('https://127.0.0.1:18765'+path,headers=headers,data=json.dumps(body).encode() if body is not None else None)
    with opener.open(req,timeout=10) as r:return json.loads(r.read(65537))
   try:http('/v0/dashboard')
   except urllib.error.HTTPError as exc:yes('unauthorized_history_refused',exc.code==403)
   else:raise AssertionError('unauthorized history access')
   token=http('/v0/auth/redeem',body=dict(grant=request('mint').split('#grant=')[1]))['token'];view=http('/v0/dashboard',token);page=http('/v0/process/events',token)
   yes('actual_https_activity_on_fresh_guest',view['process']['available'] and view['process']['snapshot']['counts']['events']>=3 and len(page['items'])>=3 and all(e['activity_wall_time'] is None for e in page['items']))
   launch.browser(pwd.getpwnam('hidslab'),P('/opt/hids-browser/chrome'),P('/usr/bin/certutil'),cert,temporary_userns=True,headless_check=True)
   yes('ordinary_sandboxed_headless_browser_launch',True);launch.stop();yes('viewer_stopped_after_browser',inactive(VIEW))
   yes('os_logging_and_pam_policy_unchanged',hashes(*POLICY)==before)
   yes('no_rule_source_grants_or_ssh_collection',not P('/run/hids/process/next-start.json').exists() and not P('/var/lib/hids/ssh/store.sqlite').exists() and not P('/var/lib/hids/ssh-findings/store.sqlite').exists())
   retained=rows();report['before_reboot']=dict(logical_sha256=hashlib.sha256(json.dumps(retained,separators=(',',':')).encode()).hexdigest(),boot=P('/proc/sys/kernel/random/boot_id').read_text().strip(),files=hashes('/etc/hids','/var/lib/hids/install.json','/var/lib/hids/process/store.sqlite'),event_count=len(retained),choice=root_store().load());report['result']='ready_for_reboot';save()
  else:
   sys.path.insert(0,'/opt/hids-dashboard/code');before=report['before_reboot']
   yes('actual_fresh_guest_reboot',P('/proc/sys/kernel/random/boot_id').read_text().strip()!=before['boot'])
   yes('reboot_preserves_ids_config_tls_and_process_history',hashes('/etc/hids','/var/lib/hids/install.json','/var/lib/hids/process/store.sqlite')==before['files'] and len(rows())==before['event_count'] and hashlib.sha256(json.dumps(rows(),separators=(',',':')).encode()).hexdigest()==before['logical_sha256'])
   from api.setup_store import root_store
   yes('reboot_keeps_choices_without_authority',root_store().load()==before['choice'] and inactive(SOURCES+VIEW) and not P('/run/hids/process/next-start.json').exists())
   yes('tmpfiles_runtime_directories_recreated',P('/run/hids/process').is_dir() and P('/run/hids-setup').is_dir())
   yes('reboot_logging_policy_unchanged',hashes(*POLICY)==report['policy_before'])
   yes('reboot_package_clean',command('verify-postboot',['dpkg','--verify','hids-development'])=='')
   report['result']='passed';save()
 except BaseException as exc:
  report.update(result='failed',error_type=type(exc).__name__);(ROOT/'failure.txt').write_text(traceback.format_exc());save()
 finally:
  if launch:
   try:launch.stop()
   except Exception:report['viewer_cleanup_failed']=True;report['result']='failed'
  if attempted:
   try:tty_action('stop','STOP')
   except Exception:report['source_cleanup_failed']=True;report['result']='failed'
  save();os.sync()
 print(json.dumps(dict(result=report['result'],checks=checks,report=str(ROOT/'report.json'))))
 return int(report['result'] not in ('ready_for_reboot','passed'))
if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
