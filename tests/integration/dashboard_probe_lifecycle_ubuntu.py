"""Real, source-free proof of the readiness probe's process-group deadline.

Runs as an ordinary Linux user. The replacement probe only sleeps and creates a
sleeping child; it never opens TLS, reads a source or touches a production unit.
"""
import argparse,json,os,signal,subprocess,sys,tempfile,time,traceback
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[2]
def state(pid):
 try:
  fields=Path('/proc',str(pid),'stat').read_text().rsplit(')',1)[1].split()
  return fields[0],fields[19]
 except FileNotFoundError:return None

def main():
 p=argparse.ArgumentParser();p.add_argument('--expected-manifest',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 assert sys.platform=='linux' and os.getuid()==os.geteuid()!=0
 sys.path[:0]=[str(ROOT),str(ROOT/'scripts')];import dev
 dev.verify(ROOT,a.expected_manifest);output=dev.private_dir(a.output);w=Path(tempfile.mkdtemp(prefix='probe-lifecycle.',dir=output));metadata=w/'owned-processes.json'
 from api import dashboard_launch as launch
 original=subprocess.Popen;owned=[];checks={};report=dict(result='running',source_manifest=a.expected_manifest,checks=checks)
 code='''import subprocess,sys,os,json,time
from pathlib import Path
child=subprocess.Popen([sys.executable,'-I','-B','-c','import time;time.sleep(60)'])
fields=Path('/proc',str(child.pid),'stat').read_text().rsplit(')',1)[1].split()
Path(sys.argv[1]).write_text(json.dumps(dict(leader=os.getpid(),child=child.pid,group=os.getpgrp(),child_start=fields[19])))
time.sleep(60)
child.wait()
'''
 def start(args,**kwargs):
  assert kwargs['start_new_session'] is True
  proc=original([sys.executable,'-I','-B','-c',code,str(metadata)],**kwargs);owned.append(proc);return proc
 began=time.monotonic()
 try:
  with patch.object(launch.subprocess,'Popen',side_effect=start):
   try:launch.wait_ready(Path('/unused-synthetic-leaf.pem'))
   except launch.Denied:checks['stalled_probe_refused']=True
   else:raise AssertionError('stalled probe accepted')
  elapsed=time.monotonic()-began;report['elapsed_seconds']=round(elapsed,3);checks['real_twenty_second_deadline_and_bounded_reap']=19.5<=elapsed<26
  values=json.loads(metadata.read_text());checks['dedicated_group_created']=values['leader']==values['group']==owned[0].pid
  checks['owned_leader_reaped']=owned[0].returncode==-signal.SIGKILL
  current=state(values['child']);checks['owned_child_not_running']=current is None or current[1]!=values['child_start'] or current[0]=='Z'
  assert all(checks.values())
  dev.verify(ROOT,a.expected_manifest);report['result']='passed'
 except BaseException as exc:report['error_type']=type(exc).__name__; (w/'failure.txt').write_text(traceback.format_exc())
 finally:
  # Fallback cleanup must also be safe if the implementation regresses.
  for proc in owned:
   if proc.poll() is None:
    try:os.killpg(proc.pid,signal.SIGKILL)
    except ProcessLookupError:pass
    proc.wait(timeout=5)
  if metadata.exists():
   values=json.loads(metadata.read_text());current=state(values['child'])
   if current and current[1]==values['child_start'] and current[0]!='Z' and os.getpgid(values['child'])==values['group']:
    os.killpg(values['group'],signal.SIGKILL)
  (w/'report.json').write_text(json.dumps(report,indent=2))
 print(json.dumps(dict(report=str(w/'report.json'),**report)));return int(report['result']!='passed')
if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
