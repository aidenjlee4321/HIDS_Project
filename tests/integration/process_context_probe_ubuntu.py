#!/usr/bin/env python3
"""Pinned Linux 2 controlled C++ context lab, never a product preflight/collector."""
import pathlib,json,sys,subprocess,tempfile,os,pwd,hashlib,shutil
P=pathlib.Path
import argparse
parser=argparse.ArgumentParser();parser.add_argument('--expected-manifest',required=True);parser.add_argument('--expected-probe-sha256',required=True);args=parser.parse_args()
ROOT=P(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'scripts'),str(ROOT/'tests/integration'),'/opt/hids-dashboard/code']
import dev
dev.verify(ROOT,args.expected_manifest)
os.umask(0o077)
import status_snapshot_ubuntu as a,dashboard_pilot_ubuntu as lab
assert P('/sys/class/dmi/id/product_uuid').read_text().strip().lower()==a.VM
assert a.inactive(a.SOURCES+a.VIEW)
role=pwd.getpwnam('hids-process');fixture_user=pwd.getpwnam('nobody')
w=P(tempfile.mkdtemp(prefix='hids-context-probe.',dir='/opt'));w.chmod(0o750);os.chown(w,0,role.pw_gid)
source=w/'probe.cpp';shutil.copyfile(ROOT/'collector/research/process_context_probe.cpp',source);source.chmod(0o600)
assert a.sha(source)==args.expected_probe_sha256
before=lab.preserved();state=a.hashes('/etc/hids','/var/lib/hids/process');checks={};report=dict(source_sha256=a.sha(source),source_manifest=args.expected_manifest,compiler=subprocess.check_output(['/usr/bin/g++','--version'],text=True).splitlines()[0],checks=checks);fixture=None;units=[]
try:
 r=subprocess.run(['/usr/bin/g++','-std=c++20','-O2','-Wall','-Wextra','-Werror',str(source),'-o',str(w/'probe')],capture_output=True,text=True,timeout=30);(w/'compile.txt').write_text(r.stdout+r.stderr);assert r.returncode==0,'native compilation failed'
 binary=w/'probe';binary.chmod(0o550);os.chown(binary,0,role.pw_gid);report['binary_sha256']=a.sha(binary)
 properties=['User=hids-process','Group=hids-process','SupplementaryGroups=','NoNewPrivileges=yes','CapabilityBoundingSet=','AmbientCapabilities=','ProtectSystem=strict','ProtectHome=yes','PrivateTmp=yes','PrivateDevices=yes','ProtectKernelTunables=yes','ProtectKernelModules=yes','ProtectControlGroups=yes','RestrictSUIDSGID=yes','RestrictAddressFamilies=AF_UNIX AF_NETLINK','InaccessiblePaths=-/var/lib/hids -/etc/hids','MemoryMax=128M','TasksMax=8','RuntimeMaxSec=15s','TimeoutStopSec=8s','Restart=no','UMask=0077']
 def run(name,args):
  unit='hids-context-lab-'+w.name.split('.')[-1]+'-'+name;units.append(unit)
  result=subprocess.run(['/usr/bin/systemd-run','--quiet','--wait','--pipe','--collect','--unit',unit,*[v for p in properties for v in ('--property',p)],str(binary),*args],capture_output=True,text=True,timeout=25)
  (w/(name+'.stderr')).write_text(result.stderr);assert result.returncode==0,'native fixture failed'
  value=json.loads(result.stdout);assert value['format']=='hids.context-lab/1' and value['isolated'];return value
 report['owned']=run('owned',[]);checks['owned_controlled_exec_witness']=all(report['owned'].get(k) is True for k in ('owned_exe_readable','owned_uid_readable','stat_parser_handles_parentheses','same_start_ticks_different_executable','pidfd_reports_exit'))
 fixture=subprocess.Popen(['/usr/bin/sleep','20'],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,user=fixture_user.pw_uid,group=fixture_user.pw_gid,extra_groups=[])
 report['other_uid']=run('other',[ '--fixture-pid',str(fixture.pid),str(fixture_user.pw_uid)]);checks['other_uid_fixture_stayed_alive']=fixture.poll() is None and report['other_uid']['target_alive']
except BaseException as exc:
 import traceback
 report['error_type']=type(exc).__name__; (w/'failure.txt').write_text(traceback.format_exc())
finally:
 if fixture is not None:
  if fixture.poll() is None:
   try:fixture.terminate()
   except ProcessLookupError:pass
  fixture.wait(timeout=3)
 for unit in units:subprocess.run(['/usr/bin/systemctl','stop',unit],capture_output=True,timeout=10)
 from engine.ingestion.process_control import GRANT
 checks['no_process_grant']=not GRANT.exists()
 checks['transient_units_not_active']=all(subprocess.run(['/usr/bin/systemctl','is-active',u],capture_output=True,text=True,timeout=3).stdout.strip()!='active' for u in units)
 dev.verify(ROOT,args.expected_manifest)
 checks['sources_viewer_stopped']=a.inactive(a.SOURCES+a.VIEW)
 checks['configuration_keys_choices_process_preserved']=state==a.hashes('/etc/hids','/var/lib/hids/process')
 checks['original_m3_m4_policy_preserved']=before==lab.preserved()
 report['result']='passed' if checks and all(checks.values()) and 'error_type' not in report else 'failed'
 (w/'report.json').write_text(json.dumps(report,indent=2));os.chmod(w/'report.json',0o600);print(json.dumps(dict(report=str(w/'report.json'),**report)))
assert report['result']=='passed'
