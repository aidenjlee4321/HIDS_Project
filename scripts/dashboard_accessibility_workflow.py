#!/usr/bin/env python3
"""Named synthetic browser checks against an already verified frontend build."""
import argparse
import json
import os
from pathlib import Path
import sys
import dev
import m3_workflow as w

def main():
 p=argparse.ArgumentParser();p.add_argument('--expected-manifest',required=True);p.add_argument('--workflow-report',type=Path,required=True);p.add_argument('--browser-python',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 if sys.platform!='linux' or os.getuid()==0:raise RuntimeError('ordinary_linux_user_required')
 root=Path(__file__).resolve().parents[1];dev.verify(root,a.expected_manifest);w.ROOT=root
 previous=json.loads(a.workflow_report.read_text());assert previous['status']=='passed' and previous['source_sha256']==a.expected_manifest
 assets=a.workflow_report.parent/'frontend-build/dist-dashboard';assert assets.is_dir()
 run=w.Run(a.output,'dashboard_accessibility_browser',a.expected_manifest);error=None
 try:
  for name,script in [('readability','dashboard_usability_browser.py'),('navigation','dashboard_navigation_browser.py'),('setup','setup_usability_browser.py'),('search','snapshot_search_browser.py'),('ssh','ssh_snapshot_browser.py'),('ssh_findings','ssh_findings_browser.py'),('ssh_evidence','ssh_evidence_browser.py'),('process_context','context_browser.py'),('process_investigation','investigation_browser.py')]:
   run.phase(name,[str(a.browser_python),'-B',str(root/'tests/integration'/script),'--expected-manifest',a.expected_manifest,'--assets',str(a.workflow_report.parent/'frontend-build/dist-setup' if name=='setup' else assets),'--output',str(run.path)])
  dev.verify(root,a.expected_manifest)
 except Exception as exc:error=str(exc)
 run.finish(error);print('RESULT_DIRECTORY',run.path);return int(error is not None)
if __name__=='__main__':raise SystemExit(main())
