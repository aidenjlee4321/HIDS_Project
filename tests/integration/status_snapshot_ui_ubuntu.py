"""Fixed Linux 2 root controller for the installed R-01 browser acceptance."""
import argparse
import json
import os
from pathlib import Path
import pwd
import subprocess
import sys
import tempfile
import uuid

ROOT=Path(__file__).resolve().parents[2]
def main():
 p=argparse.ArgumentParser();p.add_argument('--expected-manifest',required=True);p.add_argument('--with-search',action='store_true');p.add_argument('--with-ssh',action='store_true');p.add_argument('--with-ssh-findings',action='store_true');a=p.parse_args()
 sys.path[:0]=[str(ROOT/'scripts'),str(ROOT/'tests/integration')]
 import dev,dashboard_pilot_ubuntu as lab,status_snapshot_ubuntu as acceptance
 assert os.getuid()==os.geteuid()==0 and Path('/sys/class/dmi/id/product_uuid').read_text().strip().lower()==acceptance.VM
 dev.verify(ROOT,a.expected_manifest);assert acceptance.inactive(acceptance.SOURCES+acceptance.VIEW)
 baseline=lab.preserved();records=acceptance.hashes('/var/lib/hids/process')
 sys.path.insert(0,'/opt/hids-dashboard/code')
 from api import dashboard_launch as launch
 from api.dashboard_cli import request
 root=Path(tempfile.mkdtemp(prefix='hids-status-ui.',dir='/opt'));root.chmod(0o700)
 user=pwd.getpwnam('ivy');output=Path(tempfile.mkdtemp(prefix='status-ui.',dir='/home/ivy/hids-copilot-build.uwa242qg'));os.chown(output,user.pw_uid,user.pw_gid);output.chmod(0o700)
 profile=root/'apparmor.profile';name='hids-status-'+uuid.uuid4().hex
 profile.write_text('abi <abi/4.0>,\ninclude <tunables/global>\nprofile '+name+' /opt/hids-browser/chrome flags=(unconfined) {\n userns,\n}\n')
 checks={};report=dict(source_manifest=a.expected_manifest,checks=checks);attempted=False
 try:
  attempted=True
  subprocess.run(['/usr/sbin/apparmor_parser','--skip-cache','--replace',str(profile)],check=True,capture_output=True,timeout=5)
  cert=launch.prepare(launch.recent('process'),launch.recent('history'),with_status=True,with_search=a.with_search or a.with_ssh or a.with_ssh_findings,with_ssh=a.with_ssh or a.with_ssh_findings,with_ssh_findings=a.with_ssh_findings)
  child=subprocess.run(['/home/ivy/hids-browser-compare.9z_gnv_e/venv/bin/python','-B',str(ROOT/'tests/integration/status_snapshot_browser.py'),str(output)],input=json.dumps(dict(url=request('mint'),certificate=cert.read_text()))+'\n',capture_output=True,text=True,timeout=65,user=user.pw_uid,group=user.pw_gid,extra_groups=[],env=dict(os.environ,HOME=user.pw_dir))
  (root/'browser.stderr').write_text(child.stderr)
  result=json.loads((output/'report.json').read_text());report['browser_report']=str(output/'report.json');report['browser_checks']=result['checks'];checks['actual_browser_passed']=child.returncode==0 and result['passed']
  if a.with_ssh:checks['actual_ssh_requested_and_checked']=result['checks'].get('bounded_ssh_works') is True
  if a.with_ssh_findings:checks['actual_findings_requested_and_checked']=result['checks'].get('bounded_ssh_findings_work') is True
  if a.with_search:checks['actual_search_requested_and_checked']=result['checks'].get('bounded_search_works') is True
 except BaseException as exc:
  import traceback
  report['error_type']=type(exc).__name__; (root/'failure.txt').write_text(traceback.format_exc())
 finally:
  launch.stop()
  if attempted:launch.remove_policy(profile,name)
  checks['temporary_browser_policy_absent']=not launch.profile_present(name)
  checks['sources_and_viewer_stopped']=acceptance.inactive(acceptance.SOURCES+acceptance.VIEW)
  checks['process_bytes_preserved']=records==acceptance.hashes('/var/lib/hids/process')
  checks['m3_m4_and_logging_preserved']=baseline==lab.preserved()
  dev.verify(ROOT,a.expected_manifest)
  report['result']='passed' if checks and all(checks.values()) and 'error_type' not in report else 'failed';(root/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(dict(report=str(root/'report.json'),**report)))
 return int(report['result']!='passed')
if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
