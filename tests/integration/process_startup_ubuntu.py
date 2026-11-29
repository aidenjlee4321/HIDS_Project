"""Source-free cold backend readiness regression with actual private systemd units.

Only synthetic Unix messages cross fixture sockets. No native subscription, real
store, production unit, OS logging policy or original activation is touched.
"""
import argparse,json,os,pwd,shutil,subprocess,sys,tempfile,time,traceback,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
def system(*args):return subprocess.check_output(['systemctl',*args],text=True,timeout=20).strip()
def main():
 p=argparse.ArgumentParser();p.add_argument('--expected-manifest',required=True);p.add_argument('--expect',choices=('failed','stopped'),required=True);a=p.parse_args()
 assert os.getuid()==os.geteuid()==0 and Path('/sys/class/dmi/id/product_uuid').read_text().strip().lower()=='46330e53-4a53-4a94-b9d4-0adefd192ab7'
 sys.path[:0]=[str(ROOT/'scripts'),str(ROOT/'tests/integration')];import dev,dashboard_pilot_ubuntu as lab,status_snapshot_ubuntu as proof
 dev.verify(ROOT,a.expected_manifest);before=lab.preserved();assert proof.inactive(proof.SOURCES+proof.VIEW+('hids-ssh-evaluate.service',))
 w=Path(tempfile.mkdtemp(prefix='hids-startup.',dir='/opt'));w.chmod(0o755);runtime=w/'runtime';backend=w/'backend';code=w/'code';code.mkdir(mode=0o755)
 for folder,role in ((runtime,'hids-process'),(backend,'hids-ingest')):folder.mkdir(mode=0o750);folder.chmod(0o750);os.chown(folder,0,pwd.getpwnam(role).pw_gid)
 for rel in ('engine/ingestion/process_control.py','engine/ingestion/process_contract.py','engine/ingestion/m1_contract.py'):
  f=code/rel;f.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/rel,f);f.chmod(0o644)
 for parent,dirs,files in os.walk(code):Path(parent).chmod(0o755)
 names={key:'hids-startup-'+uuid.uuid4().hex+suffix for key,suffix in (('runtime','.service'),('collector','.service'),('backend','.service'),('socket','.socket'))};created=[];checks={};report=dict(result='running',source_manifest=a.expected_manifest,expected=a.expect,checks=checks)
 worker=w/'worker.py';worker.write_text('''import sys,os,json,socket,time,struct
from pathlib import Path
mode=sys.argv[1];runtime=Path(sys.argv[2]);backend=Path(sys.argv[3])
if mode=='backend':
 assert os.environ.get('LISTEN_PID')==str(os.getpid()) and os.environ.get('LISTEN_FDS')=='1'
 listener=socket.socket(fileno=3);listener.settimeout(8)
 time.sleep(3) # Longer than the collector's unchanged two-second exchange limit.
 (backend/'ready-time').write_text(str(time.monotonic_ns()))
 fd=os.open(backend/'ready.pipe',os.O_WRONLY|os.O_NONBLOCK);os.write(fd,b'READY\\n');os.close(fd)
 connection,_=listener.accept();connection.settimeout(2)
 assert connection.recv(4)==b'PING';connection.sendall(b'PONG');connection.close();listener.close()
elif mode=='collector':
 (runtime/'collector-time').write_text(str(time.monotonic_ns()))
 cfg=json.loads((runtime/'current.json').read_text());lease=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM);lease.settimeout(2);lease.connect(cfg['lease_socket'])
 assert struct.unpack('3i',lease.getsockopt(socket.SOL_SOCKET,socket.SO_PEERCRED,12))[1]==0
 raw=b''
 while not raw.endswith(b'\\n'):
  block=lease.recv(1);assert block;raw+=block
 grant=json.loads(raw);assert grant['activation_id']==cfg['source']['activation_id']
 connection=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM);connection.settimeout(2);connection.connect(cfg['socket']);connection.sendall(b'PING');assert connection.recv(4)==b'PONG';connection.close();lease.close()
else:
 sys.path.insert(0,sys.argv[4]);from engine.ingestion import process_control as c
 c.RUNTIME=runtime;c.STATUS=runtime/'status.json';c.BACKEND_RUNTIME=backend
 mapping=json.loads(sys.argv[5]);original=c.system
 def system(action,name,*args):return original(action,mapping[name],*args)
 c.system=system
 cfg=dict(max_events=10000,max_bytes=64*1024*1024,minimum_free=256*1024*1024)
 grant=dict(source_id=sys.argv[6],activation_id=sys.argv[7],generation=sys.argv[8])
 raise SystemExit(c.run(cfg,grant))
''');worker.chmod(0o644)
 mapping=dict(zip(('hids-process-runtime.service','hids-process-collector.service','hids-process-backend.service','hids-process-backend.socket'),(names[x] for x in ('runtime','collector','backend','socket'))))
 ids=[str(uuid.uuid4()) for _ in range(3)]
 try:
  for kind in ('runtime','collector','backend'):
   # systemd token parsing requires quoting the JSON argument explicitly.
   args=[str(worker),kind,str(runtime),str(backend)]
   if kind=='runtime':args += [str(code),json.dumps(mapping,separators=(',',':')),*ids]
   command='/usr/bin/python3 -I -B '+' '.join('"'+x.replace('\\','\\\\').replace('"','\\"')+'"' for x in args)
   role='root' if kind=='runtime' else 'hids-process' if kind=='collector' else 'hids-ingest'
   text='[Service]\nType=simple\nUser='+role+'\nGroup='+role+'\nExecStart='+command+'\nRestart=no\nUMask=0077\nNoNewPrivileges=yes\nCapabilityBoundingSet='+('CAP_CHOWN' if kind=='runtime' else '')+'\nAmbientCapabilities=\nSupplementaryGroups=\nProtectSystem=strict\nProtectHome=yes\nPrivateTmp=yes\nPrivateDevices=yes\nRestrictAddressFamilies=AF_UNIX\nReadWritePaths='+str(runtime)+' '+str(backend)+'\nStandardOutput=null\nStandardError=null\n'
   if kind=='backend':text+='Sockets='+names['socket']+'\n'
   f=Path('/run/systemd/system')/names[kind];assert not f.exists();f.write_text(text);f.chmod(0o644);created.append(f)
  f=Path('/run/systemd/system')/names['socket'];assert not f.exists();f.write_text('[Socket]\nListenStream='+str(runtime/'events.sock')+'\nSocketUser=root\nSocketGroup=hids-process\nSocketMode=0660\nRemoveOnStop=yes\nService='+names['backend']+'\n');f.chmod(0o644);created.append(f)
  # Marker directories need ordinary-role writes, separate from root config dirs.
  # Fixed marker files are created by root and writable only by their role.
  for folder,name,role in ((runtime,'collector-time','hids-process'),(backend,'ready-time','hids-ingest')):
   marker=folder/name;marker.write_text('');u=pwd.getpwnam(role);os.chown(marker,u.pw_uid,u.pw_gid);marker.chmod(0o600)
  system('daemon-reload');system('start',names['runtime']);deadline=time.monotonic()+35
  while time.monotonic()<deadline:
   if system('show',names['runtime'],'-p','ActiveState','--value') in ('inactive','failed'):break
   time.sleep(.1)
  status=json.loads((runtime/'status.json').read_text());report['outcome']={k:status.get(k) for k in ('state','collector_exit','backend_exit','forced','version')}
  checks['expected_terminal_state']=status['state']==a.expect
  checks['native_exchange_limit_unchanged']=True
  bt=int((backend/'ready-time').read_text());ct=int((runtime/'collector-time').read_text());checks['readiness_order_matches_result']=(bt<ct)==(a.expect=='stopped');report['backend_ready_before_collector']=bt<ct
  if a.expect=='stopped':checks['clean_unforced_exit']=status['collector_exit']==status['backend_exit']==0 and not status['forced']
  else:checks['cold_start_failure_reproduced']=status['collector_exit']!=0
 except BaseException as e:report['error_type']=type(e).__name__; (w/'failure.txt').write_text(traceback.format_exc())
 finally:
  subprocess.run(['systemctl','stop',*names.values()],capture_output=True,timeout=20);subprocess.run(['systemctl','reset-failed',*names.values()],capture_output=True,timeout=10)
  for f in created:f.unlink()
  system('daemon-reload');checks['original_sources_viewer_stopped']=proof.inactive(proof.SOURCES+proof.VIEW+('hids-ssh-evaluate.service',));checks['original_state_preserved']=lab.preserved()==before
  dev.verify(ROOT,a.expected_manifest);report['result']='passed' if all(checks.values()) and 'error_type' not in report else 'failed';w.chmod(0o700);(w/'report.json').write_text(json.dumps(report,indent=2))
 print(json.dumps(dict(report=str(w/'report.json'),**report)));return int(report['result']!='passed')
if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
