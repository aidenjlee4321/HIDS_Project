"""Linux 2-only controller for an already authenticated, isolated fresh guest.

Preparation/boot provenance and exact QEMU arguments stay in its root-private
work directory. No Mac settings, production services, host keys or sudo policy
are modified. Guest SSH access uses pre-pinned ephemeral host/client keys.
"""
import argparse,hashlib,json,os,pwd,re,shlex,subprocess,sys,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OUTER_VM='46330e53-4a53-4a94-b9d4-0adefd192ab7'
def verify_emulator_observation(value,uid):
 from decimal import Decimal
 props=value['properties'];fields=value['process'];events=value['memory_events']
 assert int(props['MainPID'])>0 and all(int(x)==uid for x in fields['Uid'].split()) and fields['NoNewPrivs']=='1'
 assert all(int(fields[k],16)==0 for k in ('CapInh','CapPrm','CapEff','CapBnd','CapAmb'))
 assert int(props['MemoryMax'])==3072*1024*1024 and props['CPUQuotaPerSecUSec'].endswith('s') and Decimal(props['CPUQuotaPerSecUSec'][:-1])==Decimal('2.5') and props['TasksMax']=='32' and props['NoNewPrivileges']=='yes'
 assert events['oom']==0 and events['oom_kill']==0 and events.get('oom_group_kill',0)==0
 # memory.max is enforced by reclaim/OOM; Linux permits transient overshoot.
 # Keep the actual peak/counters, never reset them to make an observation pass.
 assert int(props['MemoryPeak'])>0
 return max(0,int(props['MemoryPeak'])-int(props['MemoryMax']))

def main():
 p=argparse.ArgumentParser();p.add_argument('--upgrade-artifact',type=Path);p.add_argument('--keep-completed-guest',action='store_true');p.add_argument('--keep-failed-guest',action='store_true');p.add_argument('--resume-installed',action='store_true');p.add_argument('--expected-manifest',required=True);p.add_argument('--prepared',type=Path,required=True);a=p.parse_args()
 assert os.getuid()==os.geteuid()==0 and Path('/sys/class/dmi/id/product_uuid').read_text().strip().lower()==OUTER_VM
 sys.path[:0]=[str(ROOT/'scripts'),str(ROOT/'tests/integration')]
 import dev,dashboard_pilot_ubuntu as lab,status_snapshot_ubuntu as preservation
 from lab_source_baseline import capture_live
 from source_preservation import verify_prefixes
 dev.verify(ROOT,a.expected_manifest);W=a.prepared
 assert a.upgrade_artifact is None or a.resume_installed
 assert W.parent==Path('/opt') and re.fullmatch(r'hids-fresh-vm\.[a-z0-9_]+',W.name) and W.resolve()==W and W.stat().st_uid==0 and not W.stat().st_mode&0o022
 boot=json.loads((W/'boot.json').read_text());assert re.fullmatch(r'hids-fresh-vm-[0-9a-f]{32}\.service',boot['unit']) and type(boot['ssh_port']) is int and 1024<=boot['ssh_port']<=65535
 package=boot['package'];assert set(package)=={'version','sha256'} and re.fullmatch(r'0[.]1[.]0~dev[0-9]{8}[.][0-9]+',package['version']) and re.fullmatch('[0-9a-f]{64}',package['sha256'])
 unit=boot['unit'];nonce=boot['guest_nonce'];assert re.fullmatch('[0-9a-f-]{36}',nonce)
 for name in ('client','known-hosts'):
  f=W/name;assert not f.is_symlink() and f.stat().st_uid==0 and f.stat().st_mode&0o777==0o600 and f.stat().st_nlink==1
 if a.resume_installed:
  prior=W/('acceptance-prior-'+str(int(time.time()))+'.json');prior.write_bytes((W/'acceptance.json').read_bytes())
 report=dict(result='running',source_manifest=a.expected_manifest,checks={},guest_nonce=nonce,prepared_work=str(W));checks=report['checks'];started=time.monotonic();done=False
 def save():(W/'acceptance.json').write_text(json.dumps(report,indent=2));(W/'acceptance.json').chmod(0o600)
 def yes(name,value):assert value,name;checks[name]=True;save()
 opts=['-i',str(W/'client'),'-o','BatchMode=yes','-o','IdentitiesOnly=yes','-o','UserKnownHostsFile='+str(W/'known-hosts'),'-o','StrictHostKeyChecking=yes','-o','ConnectTimeout=8']
 def ssh(command,timeout=30):return subprocess.run(['ssh',*opts,'-p',str(boot['ssh_port']),'hidslab@127.0.0.1',command],capture_output=True,text=True,timeout=timeout)
 def root(args,timeout=30):return ssh('sudo -n '+shlex.join(list(map(str,args))),timeout)
 def transfer(local,remote,*,receive=False):
  source,target=(remote,str(local)) if receive else (str(local),remote)
  r=subprocess.run(['scp',*opts,'-P',str(boot['ssh_port']),source,target],capture_output=True,text=True,timeout=60);assert r.returncode==0,r.stderr
 def wait_boot(previous=None):
  deadline=time.monotonic()+600
  code='import pathlib,json;print(json.dumps(dict(nonce=pathlib.Path("/etc/hids-lab-fixture-id").read_text().strip(),boot=pathlib.Path("/proc/sys/kernel/random/boot_id").read_text().strip())))'
  while time.monotonic()<deadline:
   try:
    r=root(['/usr/bin/python3','-I','-B','-c',code],timeout=18)
    if r.returncode==0:
     v=json.loads(r.stdout)
     if v['nonce']==nonce and (previous is None or v['boot']!=previous):return v['boot']
   except (subprocess.TimeoutExpired,ValueError):pass
   time.sleep(3)
  raise TimeoutError('fresh_guest_boot_or_identity_unavailable')
 baseline=lab.preserved();live=capture_live('/var/log/audit');real=preservation.hashes('/etc/hids','/var/lib/hids/process','/var/lib/hids/ssh','/var/lib/hids/ssh-findings','/run/hids/ssh-rule')
 yes('outer_sources_and_viewer_initially_stopped',preservation.inactive(preservation.SOURCES+preservation.VIEW+('hids-ssh-evaluate.service',)))
 try:
  first=wait_boot();yes('authenticated_fresh_guest_reached',True)
  r=root(['cloud-init','status','--wait'],timeout=300);(W/'cloud-init-status.stdout').write_text(r.stdout);(W/'cloud-init-status.stderr').write_text(r.stderr);yes('fresh_guest_cloud_init_completed',r.returncode==0)
  script=ROOT/'tests/integration/fresh_ubuntu_guest.py';transfer(script,'hidslab@127.0.0.1:/home/hidslab/fresh-guest.py')
  digest=hashlib.sha256(script.read_bytes()).hexdigest();code='import pathlib,hashlib,subprocess;p=pathlib.Path("/home/hidslab/fresh-guest.py");b=p.read_bytes();assert hashlib.sha256(b).hexdigest()=='+repr(digest)+';t=pathlib.Path("/opt/fresh-guest.py");import os,time;old=t.with_name(t.name+".prior-"+str(time.time_ns()));t.rename(old) if t.exists() else None;t.write_bytes(b);t.chmod(0o600);f=os.open(t,os.O_RDONLY);os.fsync(f);os.close(f)'
  r=root(['/usr/bin/python3','-I','-B','-c',code]);yes('guest_test_source_verified_and_staged',r.returncode==0)
  if a.upgrade_artifact:
   assert a.upgrade_artifact.is_file() and hashlib.sha256(a.upgrade_artifact.read_bytes()).hexdigest()==package['sha256']
   transfer(a.upgrade_artifact,'hidslab@127.0.0.1:/home/hidslab/upgrade-candidate.deb')
   code='import pathlib,hashlib,os;os.umask(0o077);b=pathlib.Path("/home/hidslab/upgrade-candidate.deb").read_bytes();assert hashlib.sha256(b).hexdigest()=='+repr(package['sha256'])+';d=pathlib.Path("/opt/hids-fresh-acceptance");assert d.stat().st_uid==0 and d.stat().st_mode&511==448;p=d/"upgrade.deb";assert not p.is_symlink() and (not p.exists() or p.is_file() and p.stat().st_uid==0 and p.stat().st_mode&511==384 and p.stat().st_nlink==1);p.rename(d/("upgrade-prior-"+str(__import__("time").time_ns())+".deb")) if p.exists() else None;fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600);f=os.fdopen(fd,"wb");f.write(b);f.flush();os.fsync(f.fileno());f.close()'
   staged=root(['/usr/bin/python3','-I','-B','-c',code]);yes('candidate_upgrade_bytes_staged_and_verified',staged.returncode==0)
  r=root(['/usr/bin/python3','-I','-B','/opt/fresh-guest.py','--package-version',package['version'],'--package-sha256',package['sha256'],'--nonce',nonce,'--phase','upgrade' if a.upgrade_artifact else 'runtime' if a.resume_installed else 'install',*(['--upgrade-package','/opt/hids-fresh-acceptance/upgrade.deb'] if a.upgrade_artifact else [])],timeout=1200);(W/'guest-install.stdout').write_text(r.stdout);(W/'guest-install.stderr').write_text(r.stderr)
  # Root report files are copied through a temporary root-created ordinary-user
  # export; no security-event rows, bootstrap URLs or credentials are exported.
  export='/home/hidslab/acceptance-export.json'
  def report_copy():
   r=root(['/usr/bin/install','-o','hidslab','-g','hidslab','-m','600','/opt/hids-fresh-acceptance/report.json',export]);assert r.returncode==0
   transfer(W/'guest-report.json','hidslab@127.0.0.1:'+export,receive=True)
   return json.loads((W/'guest-report.json').read_text())
  guest=report_copy();report['guest_install_exit']=r.returncode
  for name in ('failure.txt','start-process.terminal','stop.terminal'):
   remote='/home/hidslab/export-'+name;src='/opt/hids-fresh-acceptance/'+name
   found=root(['/usr/bin/test','-f',src])
   if found.returncode==0:
    copied=root(['/usr/bin/install','-o','hidslab','-g','hidslab','-m','600',src,remote]);assert copied.returncode==0
    transfer(W/('guest-'+name),'hidslab@127.0.0.1:'+remote,receive=True)
  yes('fresh_install_live_source_https_and_browser_passed',r.returncode==0 and guest['result']=='ready_for_reboot')
  report['before_guest_reboot']=first;save();r=root(['systemctl','reboot']);assert r.returncode in (0,255)
  second=wait_boot(first);yes('second_actual_guest_boot_reached',second!=first)
  r=root(['/usr/bin/python3','-I','-B','/opt/fresh-guest.py','--package-version',package['version'],'--package-sha256',package['sha256'],'--nonce',nonce,'--phase','postboot'],timeout=120);(W/'guest-postboot.stdout').write_text(r.stdout);(W/'guest-postboot.stderr').write_text(r.stderr);guest=report_copy();report['guest_checks']=guest['checks'];report['guest_environment']=guest['environment'];report['guest_identity_hashes']=guest['identity_hashes'];yes('guest_reboot_acceptance_passed',r.returncode==0 and guest['result']=='passed')
  current_ids={k:json.loads(Path(path).read_text())[key] for k,path,key in [('installation','/var/lib/hids/install.json','installation_id'),('process','/etc/hids/process.json','source_id'),('ssh','/etc/hids/ssh.json','source_id')]}
  yes('fresh_guest_identities_differ_from_outer_installation',all(hashlib.sha256(v.encode()).hexdigest()!=guest['identity_hashes'][k] for k,v in current_ids.items()))
  stats=subprocess.run(['systemctl','show',unit,'-p','MainPID','-p','MemoryPeak','-p','CPUUsageNSec','-p','MemoryMax','-p','CPUQuotaPerSecUSec','-p','NoNewPrivileges','-p','TasksMax','-p','ControlGroup'],capture_output=True,text=True,check=True).stdout;report['emulator_stats']=dict(line.split('=',1) for line in stats.splitlines());pid=int(report['emulator_stats']['MainPID']);fields=dict(line.split(':',1) for line in Path('/proc/'+str(pid)+'/status').read_text().splitlines() if ':' in line)
  cg=Path('/sys/fs/cgroup')/report['emulator_stats']['ControlGroup'].lstrip('/');observation=dict(properties=report['emulator_stats'],process={k:fields[k].strip() for k in ('Uid','NoNewPrivs','CapInh','CapPrm','CapEff','CapBnd','CapAmb')},memory_events={k:int(v) for k,v in (line.split() for line in (cg/'memory.events').read_text().splitlines())});report['emulator_observation']=observation;report['emulator_peak_overshoot_bytes']=verify_emulator_observation(observation,pwd.getpwnam('ivy').pw_uid);yes('emulator_unprivileged_and_capped',True)
  if not a.keep_completed_guest:
   r=root(['systemctl','poweroff']);assert r.returncode in (0,255)
  done=True;report['result']='passed'
 except BaseException as exc:
  report.update(result='failed',error_type=type(exc).__name__);(W/'acceptance-failure.txt').write_text(traceback.format_exc())
 finally:
  # This unit is the test emulator only; preserve its guest disk and all logs.
  if done and a.keep_completed_guest:
   checks['owned_emulator_retained_for_context_followup']=True
  elif done or not a.keep_failed_guest:
   try:
    root(['/usr/bin/sync'],timeout=60);root(['systemctl','poweroff'],timeout=20)
   except (OSError,subprocess.TimeoutExpired):pass
   deadline=time.monotonic()+30
   while time.monotonic()<deadline:
    state=subprocess.run(['systemctl','show',unit,'-p','MainPID','--value'],capture_output=True,text=True).stdout.strip()
    if state in ('','0'):break
    time.sleep(.5)
   stop=subprocess.run(['systemctl','stop',unit],capture_output=True,text=True,timeout=30);checks['owned_emulator_stopped']=stop.returncode==0
  else:checks['owned_emulator_retained_for_bounded_diagnosis']=True
  checks['outer_source_viewer_units_stopped']=preservation.inactive(preservation.SOURCES+preservation.VIEW+('hids-ssh-evaluate.service',))
  try:verify_prefixes(live);checks['outer_accepted_archive_live_interval_and_policy_preserved']=lab.preserved()==baseline and baseline==boot['outer_baseline']
  except Exception:checks['outer_accepted_archive_live_interval_and_policy_preserved']=False
  checks['outer_real_hids_state_unchanged']=real==preservation.hashes('/etc/hids','/var/lib/hids/process','/var/lib/hids/ssh','/var/lib/hids/ssh-findings','/run/hids/ssh-rule') and real==boot['outer_files']
  checks['outer_package_inventory_unchanged']=hashlib.sha256(Path('/var/lib/dpkg/status').read_bytes()).hexdigest()==boot['outer_dpkg_sha256']
  checks['outer_installed_package_clean']=subprocess.run(['dpkg','--verify','hids-development'],capture_output=True,text=True).stdout.strip()==''
  if not done or not all(checks.values()):report['result']='failed'
  report['elapsed_seconds']=round(time.monotonic()-started,3);save();dev.verify(ROOT,a.expected_manifest)
 print(json.dumps(dict(report=str(W/'acceptance.json'),result=report['result'],checks=checks)))
 return int(report['result']!='passed')
if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
