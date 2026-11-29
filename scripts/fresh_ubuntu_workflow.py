#!/usr/bin/env python3
"""Named fresh-kernel/OS guest acceptance inside Linux 2; no Mac operations."""
import argparse,os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import dev
import m3_workflow as w

def main():
 p=argparse.ArgumentParser();p.add_argument('--upgrade-artifact',type=Path);p.add_argument('--keep-failed-guest',action='store_true');p.add_argument('--resume-installed',action='store_true');p.add_argument('--expected-manifest',required=True);p.add_argument('--prepared',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 assert sys.platform=='linux' and os.getuid()==os.geteuid()==0
 root=Path(__file__).resolve().parents[1];dev.verify(root,a.expected_manifest);w.ROOT=root;run=w.Run(a.output,'fresh_ubuntu_full_guest',a.expected_manifest);error=None
 try:
  run.phase('fresh_guest_install_collection_stop_browser_reboot',[sys.executable,'-I','-B',str(root/'tests/integration/fresh_ubuntu_controller.py'),'--expected-manifest',a.expected_manifest,'--prepared',a.prepared,*(['--upgrade-artifact',str(a.upgrade_artifact)] if a.upgrade_artifact else []),*(['--resume-installed'] if a.resume_installed else []),*(['--keep-failed-guest'] if a.keep_failed_guest else [])],timeout=2400)
  dev.verify(root,a.expected_manifest)
 except Exception as exc:error=str(exc)
 run.finish(error);print('RESULT_DIRECTORY',run.path);return int(error is not None)
if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
