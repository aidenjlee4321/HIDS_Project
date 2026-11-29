"""Fixed Linux 2 controller: synthetic browser permission, cleanup/preservation."""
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
 p=argparse.ArgumentParser();p.add_argument('--expected-manifest',required=True);p.add_argument('--workflow-report',type=Path,required=True);a=p.parse_args()
 sys.path[:0]=[str(ROOT/'scripts'),str(ROOT/'tests/integration')]
 import dev,dashboard_pilot_ubuntu as lab,status_snapshot_ubuntu as acceptance
 assert os.getuid()==os.geteuid()==0 and Path('/sys/class/dmi/id/product_uuid').read_text().strip().lower()==acceptance.VM
 dev.verify(ROOT,a.expected_manifest);assert acceptance.inactive(acceptance.SOURCES+acceptance.VIEW)
 before=lab.preserved();records=acceptance.hashes('/etc/hids','/var/lib/hids/process')
 sys.path.insert(0,'/opt/hids-dashboard/code');from api.dashboard_launch import remove_policy,profile_present
 root=Path(tempfile.mkdtemp(prefix='hids-navigation-ui.',dir='/opt'));root.chmod(0o700);user=pwd.getpwnam('ivy')
 output=Path(tempfile.mkdtemp(prefix='navigation-ui.',dir='/home/ivy/hids-copilot-build.uwa242qg'));os.chown(output,user.pw_uid,user.pw_gid);output.chmod(0o700)
 name='hids-navigation-'+uuid.uuid4().hex;profile=root/'apparmor.profile';profile.write_text('abi <abi/4.0>,\ninclude <tunables/global>\nprofile '+name+' /opt/hids-browser/chrome flags=(unconfined) {\n userns,\n}\n')
 checks={};report=dict(source_manifest=a.expected_manifest,checks=checks);attempted=False
 try:
  attempted=True;subprocess.run(['/usr/sbin/apparmor_parser','--skip-cache','--replace',str(profile)],capture_output=True,check=True,timeout=5)
  child=subprocess.run(['/home/ivy/hids-dashboard-build.zpoci9uz/venv/bin/python','-B',str(ROOT/'scripts/dashboard_accessibility_workflow.py'),'--expected-manifest',a.expected_manifest,'--workflow-report',str(a.workflow_report),'--browser-python','/home/ivy/hids-browser-compare.9z_gnv_e/venv/bin/python','--output',str(output)],capture_output=True,text=True,timeout=90,user=user.pw_uid,group=user.pw_gid,extra_groups=[],env=dict(os.environ,HOME=user.pw_dir))
  (root/'workflow.stdout').write_text(child.stdout);(root/'workflow.stderr').write_text(child.stderr)
  receipt=next(output.glob('run-*/report.json'));result=json.loads(receipt.read_text());checks['synthetic_browser_workflow_passed']=child.returncode==0 and result['status']=='passed';report['workflow_report']=str(receipt)
 except BaseException as exc:
  import traceback
  report['error_type']=type(exc).__name__; (root/'failure.txt').write_text(traceback.format_exc())
 finally:
  if attempted:remove_policy(profile,name)
  checks['temporary_browser_policy_removed']=not profile_present(name)
  checks['sources_and_viewer_unchanged_stopped']=acceptance.inactive(acceptance.SOURCES+acceptance.VIEW)
  checks['configuration_keys_choices_process_preserved']=records==acceptance.hashes('/etc/hids','/var/lib/hids/process')
  checks['m3_m4_logging_preserved']=before==lab.preserved();dev.verify(ROOT,a.expected_manifest)
  report['result']='passed' if checks and all(checks.values()) and 'error_type' not in report else 'failed';(root/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(dict(report=str(root/'report.json'),**report)))
 return int(report['result']!='passed')
if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
