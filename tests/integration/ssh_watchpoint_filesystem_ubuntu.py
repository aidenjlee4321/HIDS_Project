"""Fenced synthetic R-07 ext4 pressure/FULL/readonly recovery; no real source reads.

Only a retained 512 MiB image is filled/remounted, inside a private mount namespace.
The ordinary worker has zero capabilities/groups and hidden production HIDS paths.
"""
import argparse,errno,fcntl,hashlib,json,os,pwd,shutil,sqlite3,stat,subprocess,sys,tempfile,time,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts'),str(ROOT/'tests/integration')]
import dev
from m3_filesystem_ubuntu import send,receive
MIB=1024**2
SIZE=512*MIB
VM='46330e53-4a53-4a94-b9d4-0adefd192ab7'
def command(*args):return subprocess.check_output(list(map(str,args)),stderr=subprocess.PIPE,text=True,timeout=30).strip()
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def available(path):
 s=os.statvfs(path);return s.f_bavail*s.f_frsize

def worker(work):
 from engine.detection.ssh_findings_store import Store
 from engine.detection import ssh_rule as rule
 from engine.ingestion.m1_contract import utc_now
 me=pwd.getpwnam('hids-ingest');assert os.getuid()==os.geteuid()==me.pw_uid and os.getgroups()==[]
 fields=dict(line.split(':',1) for line in Path('/proc/self/status').read_text().splitlines() if ':' in line)
 assert fields['NoNewPrivs'].strip()=='1' and all(int(fields[k],16)==0 for k in ('CapEff','CapPrm','CapInh','CapBnd','CapAmb'))
 assert all(not list(Path(p).iterdir()) for p in ('/etc/hids','/var/lib/hids','/run/hids'))
 source=work/'source/events.json';before=sha(source);events=json.loads(source.read_text());assert len(events)==3
 assert os.statvfs(source).f_flag&os.ST_RDONLY
 try:source.open('ab').close()
 except OSError as exc:assert exc.errno==errno.EROFS
 else:raise AssertionError('synthetic source is writable')
 # This lab's code lives below sticky /var/tmp, outside the production loader's
 # root-only parent policy. Pin the same definition by content, without relaxing
 # that production filesystem policy or claiming to test its trusted loader here.
 selected=dict(source=events[0]['source_id'],activation=events[0]['activation_id'],generation='11111111-1111-4111-8111-111111111111',rule=dict(rule.REFERENCE));definition=rule.validate_rule(json.loads((ROOT/'rules/ssh/invalid-account.json').read_text()))
 path=work/'mount/state/store.sqlite';store=healthy=None
 def saved():return {table:store.db.execute('SELECT * FROM '+table+' ORDER BY 1,2').fetchall() for table in ('bindings','evaluations','findings')}
 def check(count):
  assert store.db.execute('PRAGMA integrity_check').fetchone()==('ok',)
  assert all(store.db.execute('SELECT count(*) FROM '+table).fetchone()==(count,) for table in ('evaluations','findings'))
  assert sha(source)==before
 try:
  initial_path=work/'mount/initial/store.sqlite';initial_failure=None
  def initial_race(point):
   if point=='init_before_commit':send(sys.stdout,dict(stage='initial_admitted_before_full'));assert receive(sys.stdin)==dict(command='filled')
  try:Store(initial_path,fault=initial_race)
  except sqlite3.Error as exc:initial_failure=dict(code=exc.sqlite_errorcode,name=exc.sqlite_errorname)
  assert initial_failure and initial_failure['code'] in (sqlite3.SQLITE_FULL,sqlite3.SQLITE_IOERR_WRITE,sqlite3.SQLITE_IOERR_FSYNC),initial_failure
  assert not initial_path.exists() and Path(str(initial_path)+'.initializing').exists()
  send(sys.stdout,dict(stage='initial_full',failure=initial_failure,incomplete_schema_unpublished=True));assert receive(sys.stdin)==dict(command='recover')
  initial=Store(initial_path)
  try:initial.freeze(selected,[events[0]]);initial.put(selected,events[0],definition);initial.complete(selected);assert initial.db.execute('SELECT count(*) FROM findings').fetchone()==(1,)
  finally:initial.close()
  send(sys.stdout,dict(stage='initial_recovered',staged_schema_recovered=True))
  store=Store(path);store.freeze(selected,events);store.put(selected,events[0],definition);check(1);original=saved()
  send(sys.stdout,dict(stage='initial',ordinary_zero_capability=True,source_readonly=True,production_paths_hidden=True))
  assert receive(sys.stdin)==dict(command='pressure')
  try:store.put(selected,events[1],definition)
  except sqlite3.OperationalError as exc:assert str(exc)=='derived_capacity'
  else:raise AssertionError('low-space write admitted')
  assert saved()==original
  healthy=Store(work/'healthy/store.sqlite');healthy.freeze(selected,[events[0]]);healthy.put(selected,events[0],definition);healthy.complete(selected)
  assert healthy.db.execute('SELECT count(*) FROM findings').fetchone()==(1,)
  healthy.close();healthy=None
  send(sys.stdout,dict(stage='pressure_blocked',existing_results_preserved=True,independent_store_writable=True))
  assert receive(sys.stdin)==dict(command='release')
  original_admission=store.admission
  def race():
   original_admission();send(sys.stdout,dict(stage='admitted_before_full'));assert receive(sys.stdin)==dict(command='filled')
  store.admission=race;failure=None
  try:store.put(selected,events[1],definition)
  except sqlite3.Error as exc:failure=dict(code=exc.sqlite_errorcode,name=exc.sqlite_errorname)
  finally:store.admission=original_admission
  assert failure and failure['code'] in (sqlite3.SQLITE_FULL,sqlite3.SQLITE_IOERR_WRITE,sqlite3.SQLITE_IOERR_FSYNC),failure
  assert not store.db.in_transaction and saved()==original;check(1)
  send(sys.stdout,dict(stage='sqlite_full',failure=failure,atomic_rollback=True))
  assert receive(sys.stdin)==dict(command='recover')
  store.close();store=Store(path);store.freeze(selected,events);store.put(selected,events[1],definition);check(2);original=saved()
  def commit_race(point):
   if point=='after_insert':send(sys.stdout,dict(stage='inserted_before_commit_full'));assert receive(sys.stdin)==dict(command='filled')
  store.fault=commit_race;failure=None
  try:store.put(selected,events[2],definition)
  except sqlite3.Error as exc:failure=dict(code=exc.sqlite_errorcode,name=exc.sqlite_errorname)
  finally:store.fault=lambda _:None
  assert failure and failure['code'] in (sqlite3.SQLITE_FULL,sqlite3.SQLITE_IOERR_WRITE,sqlite3.SQLITE_IOERR_FSYNC),failure
  assert not store.db.in_transaction and saved()==original;check(2)
  send(sys.stdout,dict(stage='commit_full',failure=failure,both_rows_rolled_back=True))
  assert receive(sys.stdin)==dict(command='recover')
  store.close();store=Store(path);store.freeze(selected,events);store.put(selected,events[2],definition);store.put(selected,events[2],definition);store.complete(selected);check(3);store.close();store=None
  old=sha(path);names=sorted(p.name for p in path.parent.iterdir());send(sys.stdout,dict(stage='closed_for_readonly',findings=3))
  assert receive(sys.stdin)==dict(command='readonly');assert os.statvfs(path).f_flag&os.ST_RDONLY
  try:store=Store(path)
  except (OSError,sqlite3.Error):pass
  else:raise AssertionError('readonly destination admitted writer')
  assert sha(path)==old and sorted(p.name for p in path.parent.iterdir())==names
  send(sys.stdout,dict(stage='readonly_refused',bytes_and_files_preserved=True));assert receive(sys.stdin)==dict(command='writable')
  store=Store(path);store.freeze(selected,events)
  for event in events:store.put(selected,event,definition)
  store.complete(selected);check(3)
  send(sys.stdout,dict(stage='recovered',findings=3,evaluations=3,source_bytes_preserved=True,replay_exactly_once=True))
 finally:
  if store:store.close()
  if healthy:healthy.close()

def fill(fd,mount,target,host_device):
 s=os.fstat(fd);assert stat.S_ISREG(s.st_mode) and s.st_nlink==1 and s.st_dev==mount.stat().st_dev!=host_device
 started=time.monotonic();chunk=MIB
 while available(mount)>target:
  assert time.monotonic()-started<30
  amount=min(chunk,(available(mount)-target)//4096*4096)
  if not amount:break
  size=os.fstat(fd).st_size;assert size+amount<=SIZE
  try:os.posix_fallocate(fd,size,amount)
  except OSError as exc:
   if exc.errno!=errno.ENOSPC:raise
   if amount<=4096:break
   chunk=max(4096,amount//2//4096*4096)
 os.fsync(fd);return available(mount)

def namespace(work,parent):
 assert os.readlink('/proc/self/ns/mnt') not in (parent,os.readlink('/proc/1/ns/mnt'))
 assert work.parent==Path('/var/tmp') and work.name.startswith('hids-ssh-filesystem.') and work.resolve()==work and work.stat().st_uid==0
 image=work/'filesystem.ext4';s=dev.regular(image);assert s.st_uid==0 and stat.S_IMODE(s.st_mode)==0o600 and s.st_size==SIZE
 mount=work/'mount';assert mount.resolve()==mount and mount.is_dir() and not os.path.ismount(mount)
 report=dict(result='running',scope='ssh_watchpoint_synthetic_private_ext4',image_bytes=SIZE,stages=[]);mounted=[];child=None;filler=None
 def save():(work/'report.json').write_text(json.dumps(report,indent=2))
 def item(stage):
  value=receive(child.stdout);assert value['stage']==stage,value;report['stages'].append(value);save();return value
 try:
  command('mount','-o','loop,nodev,nosuid,noexec',image,mount);mounted.append(mount)
  device=command('findmnt','-n','-o','SOURCE','--target',mount);assert device.startswith('/dev/loop') and device[9:].isdigit() and device in command('losetup','--associated',image,'--noheadings','--output','NAME').splitlines()
  mount.chmod(0o711);account=pwd.getpwnam('hids-ingest')
  for p in (mount/'state',mount/'initial',work/'healthy',work/'source'):
   p.mkdir(mode=0o700);os.chown(p,account.pw_uid,account.pw_gid)
  # Constructed fixtures only; no host source, authentication attempt or journal API.
  fixture=json.loads((ROOT/'tests/fixtures/journal/ssh-event.json').read_text());events=[]
  from engine.ingestion.m2_contract import event_id,validate_event
  for n in range(3):
   e=json.loads(json.dumps(fixture));e['cursor']='synthetic-filesystem-'+str(n);e['event_id']=event_id(e['source_id'],e['cursor']);e['fields'].update(_COMM='sshd-session',_EXE='/usr/lib/openssh/sshd-session',MESSAGE='Invalid user fixture-user from 192.0.2.10 port 12345');events.append(validate_event(e))
  source=work/'source/events.json';source.write_text(json.dumps(events));source.chmod(0o600);os.chown(source,account.pw_uid,account.pw_gid)
  command('mount','--bind',work/'source',work/'source');mounted.append(work/'source');command('mount','-o','remount,bind,ro',work/'source')
  for p in ('/etc/hids','/var/lib/hids','/run/hids'):
   assert Path(p).is_dir();command('mount','-t','tmpfs','-o','ro,mode=755,nosuid,nodev,noexec','tmpfs',p);mounted.append(Path(p))
  filler=os.open(mount/'filler',os.O_CREAT|os.O_EXCL|os.O_RDWR|os.O_NOFOLLOW,0o600)
  from engine.ingestion.process_control import role_command
  stderr=open(work/'worker.stderr','w')
  child=subprocess.Popen(role_command(account,sys.executable,'-I','-B',__file__,'--worker',work),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=stderr,text=True)
  item('initial_admitted_before_full');free=fill(filler,mount,0,work.stat().st_dev);assert free<4096;report['initial_full_available_bytes']=free;send(child.stdin,dict(command='filled'));item('initial_full')
  os.ftruncate(filler,0);os.fsync(filler);send(child.stdin,dict(command='recover'));item('initial_recovered')
  item('initial');free=fill(filler,mount,259*MIB,work.stat().st_dev);assert 258*MIB<=free<260*MIB
  report['pressure_available_bytes']=free;send(child.stdin,dict(command='pressure'));item('pressure_blocked')
  os.ftruncate(filler,0);os.fsync(filler);send(child.stdin,dict(command='release'));item('admitted_before_full')
  free=fill(filler,mount,0,work.stat().st_dev);assert free<4096;report['full_available_bytes']=free;send(child.stdin,dict(command='filled'));item('sqlite_full')
  os.ftruncate(filler,0);os.fsync(filler);send(child.stdin,dict(command='recover'));item('inserted_before_commit_full')
  free=fill(filler,mount,0,work.stat().st_dev);assert free<4096;report['commit_full_available_bytes']=free;send(child.stdin,dict(command='filled'));item('commit_full')
  os.ftruncate(filler,0);os.fsync(filler);send(child.stdin,dict(command='recover'));item('closed_for_readonly');os.close(filler);filler=None
  command('mount','-o','remount,ro',mount);send(child.stdin,dict(command='readonly'));item('readonly_refused')
  command('mount','-o','remount,rw',mount);send(child.stdin,dict(command='writable'));item('recovered');assert child.wait(timeout=5)==0
  report['result']='passed'
 except BaseException as exc:
  report.update(result='failed',error_type=type(exc).__name__);(work/'failure.txt').write_text(traceback.format_exc());raise
 finally:
  if child:
   if child.poll() is None:child.kill()
   child.wait(timeout=5);child.stdin.close();child.stdout.close();stderr.close()
  if filler is not None:os.close(filler)
  for target in reversed(mounted):command('umount',target)
  report['mounts_released']=True;save()

def main():
 p=argparse.ArgumentParser();p.add_argument('--expected-manifest');p.add_argument('--namespace',nargs=2);p.add_argument('--worker',type=Path);a=p.parse_args()
 if a.worker:worker(a.worker);return
 assert sys.platform=='linux' and os.getuid()==os.geteuid()==0 and Path('/sys/class/dmi/id/product_uuid').read_text().strip().lower()==VM
 dev.verify(ROOT,a.expected_manifest)
 if a.namespace:namespace(Path(a.namespace[0]),a.namespace[1]);return
 import dashboard_pilot_ubuntu as lab,status_snapshot_ubuntu as check
 units=check.SOURCES+check.VIEW+('hids-ssh-evaluate.service',);assert check.inactive(units)
 lock=os.open('/run/lock/hids-m3-workflow.lock',os.O_RDWR|os.O_NOFOLLOW);fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 from api.setup_manager import root_lock
 # Fixed private lab lock + the product operation lock prevent concurrent starts.
 with root_lock():
  baseline=lab.preserved();paths=('/etc/hids','/var/lib/hids/process','/var/lib/hids/ssh','/var/lib/hids/ssh-findings','/run/hids/ssh-rule');before=check.hashes(*paths)
  assert available(Path('/var/tmp'))>SIZE+2048*MIB
  work=Path(tempfile.mkdtemp(prefix='hids-ssh-filesystem.',dir='/var/tmp'));work.chmod(0o711)
  code=work/ROOT.name;shutil.copytree(ROOT,code)
  for parent,dirs,files in os.walk(code):
   Path(parent).chmod(0o755)
   for name in files:(Path(parent)/name).chmod(0o644)
  dev.verify(code,a.expected_manifest)
  image=work/'filesystem.ext4';fd=os.open(image,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600);os.ftruncate(fd,SIZE);os.close(fd)
  command('mkfs.ext4','-q','-F','-m','0','-E','lazy_itable_init=0,lazy_journal_init=0',image)
  mount=work/'mount';mount.mkdir(mode=0o700);parent=os.readlink('/proc/self/ns/mnt');result=None
  try:
   result=subprocess.run(['unshare','--mount','--propagation','private',sys.executable,'-I','-B',str(code/'tests/integration/ssh_watchpoint_filesystem_ubuntu.py'),'--expected-manifest',a.expected_manifest,'--namespace',str(work),parent],timeout=120,capture_output=True,text=True)
   (work/'namespace.stderr').write_text(result.stderr);(work/'namespace.stdout').write_text(result.stdout)
  finally:
   assert os.readlink('/proc/self/ns/mnt')==parent and mount.stat().st_dev==work.stat().st_dev
   for device in command('losetup','--associated',image,'--noheadings','--output','NAME').splitlines():
    assert device.startswith('/dev/loop') and device[9:].isdigit();command('losetup','--detach',device)
   assert not command('losetup','--associated',image,'--noheadings','--output','NAME')
   report=json.loads((work/'report.json').read_text()) if (work/'report.json').exists() else dict(result='failed',stages=[])
   report.update(source_manifest=a.expected_manifest,vm_uuid=VM,cleanup='verified',production_preserved=before==check.hashes(*paths) and baseline==lab.preserved(),all_units_stopped=check.inactive(units))
   if result is None or result.returncode or not report['production_preserved'] or not report['all_units_stopped']:report['result']='failed'
   (work/'report.json').write_text(json.dumps(report,indent=2));os.close(lock);print(json.dumps(dict(result=report['result'],report=str(work/'report.json'),cleanup=report['cleanup'],production_preserved=report['production_preserved'])))
  assert report['result']=='passed'
if __name__=='__main__':os.umask(0o077);main()
