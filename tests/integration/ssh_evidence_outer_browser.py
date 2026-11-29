"""Lab-only split acceptance: isolated guest source/API, native Linux 2 browser.

The guest's fixed localhost TLS origin is forwarded over authenticated SSH.
This does not test a cold browser inside nested emulation or ship a remote mode.
One-use bootstrap travels only through private process pipes, never receipts.
"""
import argparse,hashlib,json,os,pathlib,pwd,re,selectors,shlex,socket,subprocess,sys,tempfile,time,traceback,uuid
P=pathlib.Path
W=P('/opt/hids-fresh-vm.2ynlw6qx')

def main():
 p=argparse.ArgumentParser();p.add_argument('--source',type=P,required=True);p.add_argument('--expected-manifest',required=True);p.add_argument('--boot-record',type=P,required=True);p.add_argument('--guest-script',type=P,required=True);p.add_argument('--guest-sha256',required=True);p.add_argument('--build-report',type=P,required=True);a=p.parse_args()
 assert os.getuid()==os.geteuid()==0 and P('/sys/class/dmi/id/product_uuid').read_text().strip().lower()=='46330e53-4a53-4a94-b9d4-0adefd192ab7'
 os.umask(0o077);sys.path[:0]=[str(a.source/'scripts'),str(a.source/'tests/integration'),'/opt/hids-dashboard/code']
 import dev,dashboard_pilot_ubuntu as lab,status_snapshot_ubuntu as state
 from api import dashboard_launch as launch
 from api.dashboard_browser import reap
 dev.verify(a.source,a.expected_manifest)
 assert a.boot_record.parent==W and a.boot_record.resolve()==a.boot_record
 boot=json.loads(a.boot_record.read_text());unit=boot['unit'];nonce=boot['guest_nonce']
 assert re.fullmatch(r'hids-evidence-vm-[0-9a-f]{32}\.service',unit) and nonce=='957e9492-9f29-4a4d-8127-e9c145095927' and boot['ssh_port']==36603
 build=json.loads(a.build_report.read_text());assert build['result']=='passed' and build['source_manifest']==a.expected_manifest and all(v['exit_code']==0 for v in build['stages'].values())
 artifact=build['artifact'];assert artifact['version']=='0.1.0~dev20261123.59' and hashlib.sha256(P(artifact['artifact']).read_bytes()).hexdigest()==artifact['sha256']
 content=a.guest_script.read_bytes();assert hashlib.sha256(content).hexdigest()==a.guest_sha256
 # Browser plumbing must match the reviewed package; do not substitute a client.
 assert (a.source/'api/dashboard_browser.py').read_bytes()==P('/opt/hids-dashboard/code/api/dashboard_browser.py').read_bytes()
 work=P(tempfile.mkdtemp(prefix='hids-evidence-outer-browser.',dir='/opt'));work.chmod(0o711);private=work/'private';private.mkdir(mode=0o700)
 script=work/'browser.py';script.write_bytes(content);script.chmod(0o644)
 r=dict(result='running',checks={},source_manifest=a.expected_manifest,guest_script_sha256=a.guest_sha256,topology='guest_source_and_api_native_linux2_browser_over_loopback_ssh',guest_unit=unit)
 tunnel=guest=None;policy=None;profile=None;policy_attempted=False;stderr=None
 before=lab.preserved();files=state.hashes('/etc/hids','/var/lib/hids','/run/hids-setup');dpkg=hashlib.sha256(P('/var/lib/dpkg/status').read_bytes()).hexdigest()
 def save():(private/'report.json').write_text(json.dumps(r,indent=2))
 def yes(k,v):assert v,k;r['checks'][k]=True;save()
 args=['ssh','-F','/dev/null','-i',str(W/'client'),'-p',str(boot['ssh_port']),'-o','BatchMode=yes','-o','IdentitiesOnly=yes','-o','UserKnownHostsFile='+str(W/'known-hosts'),'-o','StrictHostKeyChecking=yes','-o','ConnectTimeout=5']
 def ssh(code,*,data=None,timeout=30):return subprocess.run(args+['hidslab@127.0.0.1','sudo -n python3 -I -B -c '+shlex.quote(code)],input=data,capture_output=True,timeout=timeout)
 def line(proc,deadline):
  raw=bytearray()
  with selectors.DefaultSelector() as poll:
   poll.register(proc.stdout,selectors.EVENT_READ)
   while time.monotonic()<deadline:
    if not poll.select(max(0,deadline-time.monotonic())):break
    b=os.read(proc.stdout.fileno(),1)
    if not b:break
    raw.extend(b);assert len(raw)<=65536
    if b==b'\n':return json.loads(raw)
  raise TimeoutError('bounded_guest_protocol')
 save()
 try:
  yes('original_sources_viewer_and_evaluator_stopped',state.inactive(state.SOURCES+state.VIEW+('hids-ssh-evaluate.service',)))
  end=time.monotonic()+600
  while time.monotonic()<end:
   try:q=ssh('from pathlib import Path;print(Path("/sys/class/dmi/id/product_uuid").read_text().strip())',timeout=15)
   except subprocess.TimeoutExpired:continue
   if q.returncode==0:
    assert q.stdout.decode().strip().lower()==nonce;break
   time.sleep(2)
  else:raise TimeoutError('isolated_guest_readiness')
  yes('authenticated_isolated_guest',True)
  target='/opt/hids-evidence-accept-'+str(uuid.uuid4())+'.py'
  deploy='import os,sys,hashlib;data=sys.stdin.buffer.read(1000000);assert hashlib.sha256(data).hexdigest()=='+repr(a.guest_sha256)+';fd=os.open('+repr(target)+',os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600);f=os.fdopen(fd,"wb");f.write(data);f.close()'
  assert ssh(deploy,data=content).returncode==0
  # No original viewer may occupy this fixed origin; binding failure refuses.
  with socket.socket() as probe:probe.bind(('127.0.0.1',18765))
  tunnel=subprocess.Popen(args+['-o','ExitOnForwardFailure=yes','-o','ServerAliveInterval=10','-o','ServerAliveCountMax=2','-N','-L','127.0.0.1:18765:127.0.0.1:18765','hidslab@127.0.0.1'],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
  end=time.monotonic()+10
  while time.monotonic()<end:
   assert tunnel.poll() is None
   try:
    # The remote API is not started yet. Verify only our owned listener exists.
    with socket.create_connection(('127.0.0.1',18765),timeout=.5):break
   except OSError:time.sleep(.05)
  else:raise TimeoutError('owned_tunnel_readiness')
  yes('owned_loopback_only_tunnel',tunnel.poll() is None)
  profile='hids-evidence-outer-'+uuid.uuid4().hex;policy=private/'browser.profile';policy.write_text('abi <abi/4.0>,\ninclude <tunables/global>\nprofile '+profile+' /opt/hids-browser/chrome flags=(unconfined) {\n userns,\n}\n');policy_attempted=True
  subprocess.run(['apparmor_parser','--skip-cache','--replace',str(policy)],capture_output=True,check=True,timeout=10)
  package='/opt/hids-evidence-inputs/hids-development_'+artifact['version']+'_arm64.deb'
  command='sudo -n python3 -I -B '+shlex.quote(target)+' --verify-installed-package --outer-browser --nonce '+shlex.quote(nonce)+' --package-version '+artifact['version']+' --package-sha256 '+artifact['sha256']+' --reviewed-package '+shlex.quote(package)
  stderr=(private/'guest.stderr').open('wb');guest=subprocess.Popen(args+['hidslab@127.0.0.1',command],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=stderr,start_new_session=True)
  r['phase']='guest_source_and_https';save();request=line(guest,time.monotonic()+700)
  assert set(request)=={'format','command'} and request['format']=='hids.lab.ssh-browser/1' and type(request['command']) is dict
  # run() independently validates the exact URL, certificate bounds and sandbox.
  user=pwd.getpwnam('ivy');r['phase']='native_browser';save()
  checked=subprocess.run(['/usr/bin/python3','-I','-B',str(script),'--browser'],input=json.dumps(request['command'])+'\n',user=user.pw_uid,group=user.pw_gid,extra_groups=[],env=dict(os.environ,HOME=user.pw_dir),capture_output=True,text=True,timeout=90);request.clear()
  (private/'browser.stdout').write_text(checked.stdout);(private/'browser.stderr').write_text(checked.stderr)
  passed=checked.returncode==0 and json.loads(checked.stdout).get('passed') is True
  guest.stdin.write(json.dumps(dict(passed=passed)).encode()+b'\n');guest.stdin.flush();guest.stdin.close()
  yes('native_ordinary_sandboxed_browser_positive',passed)
  outcome=line(guest,time.monotonic()+180);assert guest.wait(timeout=30)==0 and outcome['result']=='passed' and all(outcome['checks'].values())
  r['guest_report']=outcome['report'];r['guest_checks']=outcome['checks'];yes('guest_source_https_browser_stop_acceptance',True);r['result']='passed'
 except BaseException as exc:r.update(result='failed',error_type=type(exc).__name__);(private/'failure.txt').write_text(traceback.format_exc())
 finally:
  if guest and guest.poll() is None:
   # Terminate the specific test before any recovery operation can race it.
   try:
    stop_test='import os,signal;from pathlib import Path;target='+repr(target)+';matches=[int(p.name) for p in Path("/proc").iterdir() if p.name.isdigit() and p.joinpath("cmdline").exists() and target.encode() in p.joinpath("cmdline").read_bytes().split(bytes([0]))];[os.kill(pid,signal.SIGINT) for pid in matches]'
    ssh(stop_test,timeout=30);guest.wait(timeout=90)
   except Exception:r['checks']['guest_test_termination_confirmed']=False
  cleanup='from pathlib import Path;import sys;assert Path("/sys/class/dmi/id/product_uuid").read_text().strip().lower()=='+repr(nonce)+';sys.path.insert(0,"/opt/hids-dashboard/code");from api import dashboard_launch as d;d.stop();from api.setup_manager import manager,root_lock;m=manager();\nwith root_lock():m.stop()'
  try:q=ssh(cleanup,timeout=60);r['checks']['guest_scoped_cleanup']=q.returncode==0
  except Exception:r['checks']['guest_scoped_cleanup']=False
  if tunnel:reap(tunnel,timeout=8,group=True)
  if policy and policy_attempted:
   try:launch.remove_policy(policy,profile);r['checks']['temporary_browser_policy_removed']=True
   except Exception:r['checks']['temporary_browser_policy_removed']=False
  if stderr:stderr.close()
  subprocess.run(['systemctl','stop',unit],capture_output=True,timeout=30)
  r['checks']['owned_emulator_stopped']=subprocess.run(['systemctl','show',unit,'-p','MainPID','--value'],capture_output=True,text=True,timeout=10).stdout.strip() in ('0','')
  r['checks']['original_data_package_and_choices_preserved']=before==lab.preserved() and files==state.hashes('/etc/hids','/var/lib/hids','/run/hids-setup') and dpkg==hashlib.sha256(P('/var/lib/dpkg/status').read_bytes()).hexdigest()
  r['checks']['original_sources_and_viewer_ended_stopped']=state.inactive(state.SOURCES+state.VIEW+('hids-ssh-evaluate.service',))
  if not all(r['checks'].values()):r['result']='failed'
  save()
 print(json.dumps(dict(report=str(private/'report.json'),**r)));return int(r['result']!='passed')

if __name__=='__main__':raise SystemExit(main())
