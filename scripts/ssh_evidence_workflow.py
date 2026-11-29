#!/usr/bin/env python3
"""Named verified R-01b checks; synthetic source/store only, no install/collection."""
import argparse,os,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent));import dev,m3_workflow as w

def main():
 p=argparse.ArgumentParser();p.add_argument('scope',choices=('offline','ipc'));p.add_argument('--expected-manifest',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();assert sys.platform=='linux' and (os.getuid()==0 if a.scope=='ipc' else os.getuid()!=0)
 root=Path(__file__).resolve().parents[1];dev.verify(root,a.expected_manifest);w.ROOT=root;run=w.Run(a.output,'ssh_evidence_'+a.scope,a.expected_manifest);error=None
 try:
  if a.scope=='offline':run.phase('evidence_boundaries',[sys.executable,'-B','-m','unittest','discover','-s','tests/unit','-p','test_ssh_capture_evidence.py'])
  else:run.phase('private_backend_ipc',[sys.executable,'-I','-B',str(root/'tests/integration/ssh_evidence_ubuntu.py'),'--expected-manifest',a.expected_manifest],timeout=180)
  dev.verify(root,a.expected_manifest)
 except Exception as e:error=str(e)
 run.finish(error);print('RESULT_DIRECTORY',run.path);return int(error is not None)
if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
