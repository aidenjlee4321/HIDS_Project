#!/usr/bin/env python3
"""Named verified R-07 test tiers; no source collection or package installation."""
import argparse,os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import dev
import m3_workflow as w

def main():
 p=argparse.ArgumentParser();p.add_argument('scope',choices=('offline','filesystem','resources','sustained'));p.add_argument('--expected-manifest',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 assert sys.platform=='linux' and (os.getuid()==0 if a.scope in ('filesystem','resources','sustained') else os.getuid()!=0)
 root=Path(__file__).resolve().parents[1];dev.verify(root,a.expected_manifest);w.ROOT=root;run=w.Run(a.output,'ssh_watchpoint_'+a.scope,a.expected_manifest);error=None
 try:
  if a.scope=='offline':run.phase('ssh_regression',[sys.executable,'-B','-m','unittest','discover','-s','tests/unit','-p','test_ssh*.py'])
  elif a.scope=='sustained':
   run.phase('preservation_regression',[sys.executable,'-B','-m','unittest','discover','-s','tests/unit','-p','test_*source_preservation.py'])
   run.phase('installed_sustained_competing_load',[sys.executable,'-I','-B',str(root/'tests/integration/ssh_watchpoint_resources_ubuntu.py'),'--expected-manifest',a.expected_manifest,'--duration','300','--competing-load'],timeout=480)
  elif a.scope=='resources':run.phase('installed_unit_resources',[sys.executable,'-I','-B',str(root/'tests/integration/ssh_watchpoint_resources_ubuntu.py'),'--expected-manifest',a.expected_manifest],timeout=240)
  else:run.phase('private_ext4',[sys.executable,'-I','-B',str(root/'tests/integration/ssh_watchpoint_filesystem_ubuntu.py'),'--expected-manifest',a.expected_manifest],timeout=180)
  dev.verify(root,a.expected_manifest)
 except Exception as exc:error=str(exc)
 run.finish(error);print('RESULT_DIRECTORY',run.path);return int(error is not None)
if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
