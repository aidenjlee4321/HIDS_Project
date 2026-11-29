"""Fixed-VM synthetic load of the installed evaluator in private transient units.

No live source, product scope/grant, OS policy, package update or history deletion.
Measures configured limits, not proposed universal release-performance thresholds.
"""
import argparse,hashlib,json,os,pwd,selectors,shutil,sqlite3,stat,subprocess,sys,tempfile,time,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'scripts'),str(ROOT/'tests/integration')]
INSTALLED=Path('/opt/hids-ssh-pipeline/code')
VM='46330e53-4a53-4a94-b9d4-0adefd192ab7'
MIB=1024**2
NOW='2026-11-16T00:00:00.000000Z'
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def run(*args,**kwargs):return subprocess.run(list(map(str,args)),capture_output=True,text=True,timeout=130,**kwargs)
def private_json(path,value,gid=0,mode=0o600):
 fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,mode)
 try:
  os.fchown(fd,0,gid);os.fchmod(fd,mode)
  with os.fdopen(fd,'w',closefd=False) as out:json.dump(value,out);out.flush();os.fsync(fd)
 finally:os.close(fd)
def logical(db):return {t:db.execute('SELECT * FROM '+t+' ORDER BY 1,2').fetchall() for t in ('bindings','evaluations','findings')}
def worker(phase,case,profile):
 sys.path.insert(0,str(INSTALLED))
 from engine.database.ssh_store import ManagedStore
 from engine.ingestion import m2_contract as c
 from engine.detection import ssh_rule as rule
 from engine.detection.ssh_findings_store import Store
 role=pwd.getpwnam('hids-ingest');assert os.getuid()==os.geteuid()==role.pw_uid and os.getgroups()==[]
 fields=dict(line.split(':',1) for line in Path('/proc/self/status').read_text().splitlines() if ':' in line)
 assert fields['NoNewPrivs'].strip()=='1' and all(int(fields[k],16)==0 for k in ('CapEff','CapPrm','CapInh','CapBnd','CapAmb'))
 source=case/'source/store.sqlite';derived=case/'derived/store.sqlite'
 if phase=='setup':
  fixture=json.loads((ROOT/'tests/fixtures/journal/ssh-event.json').read_text());source_id=str(uuid.uuid4());activation=str(uuid.uuid4());generation=str(uuid.uuid4())
  store=ManagedStore(source,max_records=100,max_pages=4096,clock=lambda:NOW)
  try:
   store.activate(source_id,activation,authorized=True);store.boundary(source_id,activation,'synthetic-boundary',NOW,NOW)
   for i in range(100):
    e=json.loads(json.dumps(fixture));e.update(source_id=source_id,activation_id=activation,cursor=('synthetic-load-'+str(i)) if profile=='match' else str(i).zfill(3)+'"'*509,expected_revision=i);e['event_id']=c.event_id(source_id,e['cursor']);e['fields'].update(_COMM='sshd-session',_EXE='/usr/lib/openssh/sshd-session',MESSAGE='Invalid user fixture-user from 192.0.2.10 port 12345')
    if profile=='max-fields':
     prefix='Invalid user ';e['fields'].update(MESSAGE=prefix+'\x01'*(4096-len(prefix)),_SYSTEMD_UNIT='\x02'*256,_TRANSPORT='x'*32,_PID='2147483647',_UID='4294967295',_GID='4294967295',MESSAGE_ID='f'*32,PRIORITY='7');e['journal'].update(realtime_us=str(2**64-1),monotonic_us=str(2**64-1))
    store.put(c.validate_event(e),NOW)
   store.revoke(source_id,activation)
  finally:store.close()
  s=source.stat();print(json.dumps(dict(plan=dict(source=source_id,activation=activation,generation=generation,rule=dict(rule.REFERENCE)),source_identity=[s.st_dev,s.st_ino],source_sha256=sha(source),source_records=100)));return
 # Open ordinary read-only-preparation handles before the bounded frozen loaders,
 # as the existing explicit-root launch path does for WAL/SHM identity stability.
 from api.ssh_view import _load as source_load
 from api.ssh_findings_view import _load as finding_load
 db=sqlite3.connect(derived,isolation_level=None);held=sqlite3.connect(source,isolation_level=None)
 try:
  db.execute('SELECT count(*) FROM bindings').fetchone();held.execute('SELECT count(*) FROM dispositions').fetchone();data=json.loads(sys.stdin.readline());p=data['plan'];s=source.stat();d=derived.stat()
  values=logical(db);counts={state:n for state,n in db.execute('SELECT state,count(*) FROM evaluations GROUP BY state')};expected={'matched':100} if profile=='match' else {'unable':100}
  assert counts==expected and len(values['bindings'])==1 and values['bindings'][0][-1]=='completed' and len(values['findings'])==(100 if profile=='match' else 0)
  assert db.execute('PRAGMA integrity_check').fetchone()==('ok',) and db.execute('PRAGMA page_count').fetchone()[0]<=512
  selected=[dict(source_id=p['source'],activation_id=p['activation'])];source_view=source_load(source,selected,[s.st_dev,s.st_ino]);view=finding_load(derived,[d.st_dev,d.st_ino],source_view)
  assert source_view.summary()['counts']['events']==100 and view.summary()['counts']['findings']==(32 if profile=='match' else 0) and view.truncated==(profile=='match') and view.evaluation_counts==expected
  pages=[];cursor=None
  while True:
   page=view.page('ssh-findings','synthetic-session',cursor);pages.append(len(page['items']));assert len(json.dumps(page,separators=(',',':')).encode())<=65536
   for item in page['items']:assert source_view.detail('ssh',item['event_key'])['event_key']==item['event_key']
   cursor=page['next_cursor']
   if cursor is None:break
  assert pages==([20,12] if profile=='match' else [0])
  digest=hashlib.sha256(json.dumps(values,sort_keys=True,separators=(',',':')).encode()).hexdigest()
  print(json.dumps(dict(logical_sha256=digest,evaluation_counts=counts,findings=len(values['findings']),displayed_findings=view.summary()['counts']['findings'],page_items=pages,source_view_bytes=source_view.serialized_bytes,finding_view_bytes=view.serialized_bytes,main_pages=db.execute('PRAGMA page_count').fetchone()[0],source_sha256=sha(source))))
 finally:db.close();held.close()
def main():
 p=argparse.ArgumentParser();p.add_argument('--duration',type=int,choices=(0,300),default=0);p.add_argument('--competing-load',action='store_true');p.add_argument('--expected-manifest');p.add_argument('--worker',choices=('setup','verify'));p.add_argument('--case',type=Path);p.add_argument('--profile',choices=('match','max-fields'));a=p.parse_args()
 if a.worker:worker(a.worker,a.case,a.profile);return
 assert a.competing_load==bool(a.duration)
 assert os.getuid()==os.geteuid()==0 and Path('/sys/class/dmi/id/product_uuid').read_text().strip().lower()==VM
 import dev,dashboard_pilot_ubuntu as lab,status_snapshot_ubuntu as check
 dev.verify(ROOT,a.expected_manifest);sys.path.insert(0,str(INSTALLED))
 from engine.ingestion.process_control import role_command
 from api.setup_manager import root_lock
 from api.dashboard_launch import PREP
 units=check.SOURCES+check.VIEW+('hids-ssh-evaluate.service',);assert check.inactive(units) and run('/usr/bin/dpkg','--verify','hids-development').stdout.strip()==''
 assert run('/usr/bin/dpkg-query','-W','-f=${Version}','hids-development').stdout=='0.1.0~dev20261117.48'
 role=pwd.getpwnam('hids-ingest');work=Path(tempfile.mkdtemp(prefix='hids-ssh-resources.',dir='/opt'));work.chmod(0o711);code=work/ROOT.name;shutil.copytree(ROOT,code)
 for parent,dirs,names in os.walk(code):Path(parent).chmod(0o755)
 dev.verify(code,a.expected_manifest);script=code/'tests/integration/ssh_watchpoint_resources_ubuntu.py'
 report=dict(result='running',source_manifest=a.expected_manifest,profiles={},installed_version='0.1.0~dev20261117.48',requested_seconds=a.duration,competing_load=a.competing_load,source_preservation_policy='approved fixed archive plus strict per-process live prefixes',checks={});created=[];holder=None;report['transient_units']=created
 def save():
  (work/'report.json').write_text(json.dumps(report,indent=2));(work/'report.json').chmod(0o600)
 def stats(unit):
  keys=('ActiveState','SubState','Result','MainPID','CPUUsageNSec','MemoryPeak','MemoryMax','IOReadBytes','IOWriteBytes','ControlGroup')
  r=run('/usr/bin/systemctl','show',unit,*[arg for key in keys for arg in ('-p',key)]);assert r.returncode==0
  return dict(line.split('=',1) for line in r.stdout.splitlines())
 def stop(unit):
  run('/usr/bin/systemctl','stop',unit);run('/usr/bin/systemctl','reset-failed',unit)
 with root_lock():
  baseline=lab.preserved();real_paths=('/etc/hids','/var/lib/hids/process','/var/lib/hids/ssh','/var/lib/hids/ssh-findings','/run/hids/ssh-rule');before=check.hashes(*real_paths)
  experiment_started=time.monotonic();pressure=None
  try:
   if a.competing_load:
    pressure='hids-ssh-resource-pressure-'+uuid.uuid4().hex+'.service';created.append(pressure)
    props=['Type=exec','DynamicUser=yes','NoNewPrivileges=yes','CapabilityBoundingSet=','AmbientCapabilities=','UMask=0077','LimitCORE=0','ProtectSystem=strict','ProtectHome=yes','PrivateTmp=yes','PrivateDevices=yes','PrivateNetwork=yes','ProtectKernelTunables=yes','ProtectKernelModules=yes','ProtectControlGroups=yes','RestrictSUIDSGID=yes','RestrictAddressFamilies=AF_UNIX','InaccessiblePaths=/opt /root /home /etc/hids /var/lib/hids /run/hids','MemoryMax=96M','MemorySwapMax=0','TasksMax=2','CPUQuota=100%','CPUAccounting=yes','MemoryAccounting=yes','IOAccounting=yes','RuntimeMaxSec=480','TimeoutStopSec=5','StandardOutput=null','StandardError=null']
    pressure_code="import hashlib;data=bytearray(64*1024*1024);data[::4096]=b'x'*(len(data)//4096)\nwhile True: hashlib.sha256(data).digest()"
    result=run('/usr/bin/systemd-run','--unit',pressure,*[arg for prop in props for arg in ('--property',prop)],'/usr/bin/python3','-I','-B','-c',pressure_code)
    assert result.returncode==0,result.stderr
   report['environment']=dict(kernel=os.uname().release,machine=os.uname().machine,cpus=os.cpu_count(),memory_total_kib=int(next(line.split()[1] for line in Path('/proc/meminfo').read_text().splitlines() if line.startswith('MemTotal:'))))
   for profile in ('match','max-fields'):
    case=work/profile;case.mkdir(mode=0o711);case.chmod(0o711)
    for name in ('source','derived'):
     directory=case/name;directory.mkdir(mode=0o700);os.chown(directory,role.pw_uid,role.pw_gid)
    result=run(*role_command(role,sys.executable,'-I','-B',script,'--worker','setup','--case',case,'--profile',profile));(work/(profile+'-setup.stderr')).write_text(result.stderr);assert result.returncode==0,result.stderr;data=json.loads(result.stdout)
    holder=subprocess.Popen(role_command(role,sys.executable,'-I','-B','-c',PREP,case/'source/store.sqlite'),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
    with selectors.DefaultSelector() as poll:poll.register(holder.stdout,selectors.EVENT_READ);assert poll.select(3) and holder.stdout.readline()=='prepared\n'
    measurements=[];previous=None;peak=0
    index=0;profile_started=time.monotonic();deadline=profile_started+a.duration/2 if a.duration else None
    while index<10 or deadline is not None and time.monotonic()<deadline:
     assert index<200
     iteration_started=time.monotonic()
     config=case/('worker-'+str(index)+'.json');decision=dict(version=1,plan=data['plan'],source_identity=data['source_identity'],boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip(),expires=int(time.monotonic())+120,invocation=str(uuid.uuid4()));private_json(config,decision,role.pw_gid,0o440)
     unit='hids-ssh-resource-'+uuid.uuid4().hex+'.service';created.append(unit)
     properties=['Type=oneshot','RemainAfterExit=yes','RuntimeMaxSec=120','TimeoutStartSec=120','TimeoutStopSec=8','User=hids-ingest','Group=hids-ingest','SupplementaryGroups=','NoNewPrivileges=yes','CapabilityBoundingSet=','AmbientCapabilities=','UMask=0077','LimitCORE=0','ProtectSystem=strict','ProtectHome=yes','PrivateTmp=yes','PrivateDevices=yes','ProtectKernelTunables=yes','ProtectKernelModules=yes','ProtectControlGroups=yes','RestrictSUIDSGID=yes','RestrictAddressFamilies=AF_UNIX','TemporaryFileSystem=/etc/hids:ro /var/lib/hids:ro /run/hids:ro','BindReadOnlyPaths='+str(case/'source')+':/var/lib/hids/ssh '+str(config)+':/run/hids/ssh-rule/worker.json','BindPaths='+str(case/'derived')+':/var/lib/hids/ssh-findings','ReadWritePaths=/var/lib/hids/ssh-findings','MemoryMax=128M','TasksMax=8','CPUAccounting=yes','MemoryAccounting=yes','IOAccounting=yes','StandardOutput=null','StandardError=null']
     command=['/usr/bin/systemd-run','--unit',unit,*[arg for prop in properties for arg in ('--property',prop)],'/usr/bin/python3','-I','-B','-c','import sys;sys.path.insert(0,"/opt/hids-ssh-pipeline/code");from engine.detection.ssh_worker import main;raise SystemExit(main())']
     started=time.monotonic();result=run(*command,stdin=subprocess.DEVNULL);elapsed=time.monotonic()-started;state=stats(unit);(work/(profile+'-'+str(index)+'.stderr')).write_text(result.stderr)
     assert result.returncode==0 and state['ActiveState']=='active' and state['SubState']=='exited' and state['Result']=='success' and state['MainPID']=='0',state
     mem=int(state['MemoryPeak']);cpu=int(state['CPUUsageNSec']);assert 0<mem<=128*MIB and 0<=cpu<120*10**9 and elapsed<125
     if index==0:
      time.sleep(2);idle=stats(unit);assert idle['CPUUsageNSec']==state['CPUUsageNSec'] and idle['MainPID']=='0'
     stop(unit)
     result=run(*role_command(role,sys.executable,'-I','-B',script,'--worker','verify','--case',case,'--profile',profile),input=json.dumps(data)+'\n');(work/(profile+'-'+str(index)+'-verify.stderr')).write_text(result.stderr);assert result.returncode==0,result.stderr;projection=json.loads(result.stdout)
     assert projection['source_sha256']==data['source_sha256'] and (previous is None or previous==projection['logical_sha256']);previous=projection['logical_sha256']
     size=sum(p.stat().st_size for p in (case/'derived').iterdir());assert size+65536+4*MIB<=16*MIB;peak=max(peak,size)
     measurements.append(dict(index=index,wall_seconds=round(elapsed,4),cpu_seconds=round(cpu/10**9,6),memory_peak_bytes=mem,io_read_bytes=state['IOReadBytes'],io_write_bytes=state['IOWriteBytes'],derived_bytes=size))
     report['profiles'][profile]=dict(measurements=measurements,projection=projection,derived_peak_bytes=peak,first_run_is_initialization=True,explicit_replays=len(measurements)-1,observation_seconds=round(time.monotonic()-profile_started,3),completed_idle_cpu_unchanged=True);save()
     index+=1
     if deadline is not None:
      pause=min(max(0,3-(time.monotonic()-iteration_started)),max(0,deadline-time.monotonic()))
      if pause:time.sleep(pause)
    holder.stdin.close();assert holder.wait(timeout=3)==0;holder=None
   report['experiment_seconds']=round(time.monotonic()-experiment_started,3)
   if pressure:
    state=stats(pressure);report['pressure_stats']=state;assert state['ActiveState']=='active' and state['SubState']=='running' and int(state['MainPID'])>0 and 64*MIB<=int(state['MemoryPeak'])<=96*MIB and int(state['CPUUsageNSec'])>0
    assert report['experiment_seconds']>=a.duration
   report['result']='passed'
  except BaseException as exc:
   import traceback
   report.update(result='failed',error_type=type(exc).__name__);(work/'failure.txt').write_text(traceback.format_exc())
  finally:
   for unit in created:stop(unit)
   if holder:
    holder.stdin.close()
    try:holder.wait(timeout=3)
    except subprocess.TimeoutExpired:holder.kill();holder.wait(timeout=3)
   active=run('/usr/bin/systemctl','list-units','hids-ssh-resource-*','--state=active,activating,deactivating','--no-legend','--plain').stdout.strip()
   report['checks'].update(real_state_preserved=before==check.hashes(*real_paths) and baseline==lab.preserved(),product_units_stopped=check.inactive(units),transient_units_stopped=not active,installed_package_clean=run('/usr/bin/dpkg','--verify','hids-development').stdout.strip()=='')
   if not all(report['checks'].values()):report['result']='failed'
   save();print(json.dumps(dict(result=report['result'],report=str(work/'report.json'),checks=report['checks'])))
  assert report['result']=='passed'
if __name__=='__main__':os.umask(0o077);main()
