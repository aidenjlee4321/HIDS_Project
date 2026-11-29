"""Two-phase fixed-VM reboot acceptance; synthetic recovery, real-data preservation.

Reboot is a separate explicit lab action. This test never activates a real source,
creates product evaluation authority, changes boot settings or deletes history.
"""
import argparse,hashlib,json,os,pwd,shutil,signal,stat,subprocess,sys,tempfile,time,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'scripts'),str(ROOT/'tests/integration')]
VM='46330e53-4a53-4a94-b9d4-0adefd192ab7'
INSTALLED=Path('/opt/hids-ssh-pipeline/code')
BOOT=Path('/proc/sys/kernel/random/boot_id')
PATHS=('/etc/hids','/var/lib/hids/process','/var/lib/hids/ssh','/var/lib/hids/ssh-findings')
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def run(*args,**kwargs):return subprocess.run(list(map(str,args)),capture_output=True,text=True,timeout=20,**kwargs)
def save(path,value):
 raw=(json.dumps(value,sort_keys=True,indent=2)+'\n').encode();fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY|os.O_NOFOLLOW,0o600)
 try:
  with os.fdopen(fd,'wb',closefd=False) as out:out.write(raw);out.flush();os.fsync(fd)
 finally:os.close(fd)
 fd=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
 try:os.fsync(fd)
 finally:os.close(fd)
def fixture_worker(phase,work):
 sys.path.insert(0,str(INSTALLED))
 from engine.detection.ssh_findings_store import Store
 from engine.detection import ssh_rule as rule
 role=pwd.getpwnam('hids-ingest');assert os.getuid()==os.geteuid()==role.pw_uid and os.getgroups()==[]
 status=dict(line.split(':',1) for line in Path('/proc/self/status').read_text().splitlines() if ':' in line)
 assert status['NoNewPrivs'].strip()=='1' and all(int(status[k],16)==0 for k in ('CapEff','CapPrm','CapInh','CapBnd','CapAmb'))
 value=json.loads(sys.stdin.readline());events=value['events'];selected=value['plan'];definition=rule.load_rule();path=work/'pending/store.sqlite';initial=work/'initial/store.sqlite'
 if phase=='fixture-prepare':
  store=Store(path)
  try:store.freeze(selected,events);store.put(selected,events[0],definition)
  finally:store.close()
  print(json.dumps(dict(pending_binding=True,committed_evaluations=1,committed_findings=1)),flush=True)
  def crash(point):
   if point=='init_before_publish':os.kill(os.getpid(),signal.SIGKILL)
  Store(initial,fault=crash);raise AssertionError('initializer crash seam was not reached')
 store=Store(path)
 try:
  assert store.db.execute('SELECT state FROM bindings').fetchall()==[('pending',)]
  assert store.db.execute('SELECT count(*) FROM evaluations').fetchone()==(1,) and store.db.execute('SELECT count(*) FROM findings').fetchone()==(1,)
  store.freeze(selected,events)
  for event in events:store.put(selected,event,definition)
  store.complete(selected)
  assert store.db.execute('SELECT state FROM bindings').fetchall()==[('completed',)]
  assert store.db.execute('SELECT count(*) FROM evaluations').fetchone()==(2,) and store.db.execute('SELECT count(*) FROM findings').fetchone()==(1,)
  assert store.db.execute('PRAGMA integrity_check').fetchone()==('ok',)
 finally:store.close()
 store=Store(initial)
 try:
  assert not any(p.exists() for p in store.initial_files());store.freeze(selected,[events[0]]);store.put(selected,events[0],definition);store.complete(selected)
  assert store.db.execute('SELECT count(*) FROM findings').fetchone()==(1,) and store.db.execute('PRAGMA integrity_check').fetchone()==('ok',)
 finally:store.close()
 print(json.dumps(dict(pending_results_survived=True,explicit_retry_exactly_once=True,staged_initialization_recovered=True,ordinary_zero_capability=True)))

def guarded(work):
 assert work.parent==Path('/opt') and work.name.startswith('hids-ssh-reboot.') and work.resolve()==work
 s=work.lstat();assert stat.S_ISDIR(s.st_mode) and s.st_uid==0 and stat.S_IMODE(s.st_mode)==0o711
 path=work/'manifest.json';s=path.lstat();assert stat.S_ISREG(s.st_mode) and s.st_uid==0 and stat.S_IMODE(s.st_mode)==0o600 and s.st_nlink==1 and s.st_size<2*1024*1024
 return json.loads(path.read_text())
def main():
 p=argparse.ArgumentParser();p.add_argument('phase',choices=('prepare','verify','fixture-prepare','fixture-verify'));p.add_argument('--expected-manifest');p.add_argument('--state',type=Path);a=p.parse_args()
 if a.phase.startswith('fixture-'):
  assert a.state is not None;fixture_worker(a.phase,a.state);return
 assert os.getuid()==os.geteuid()==0 and Path('/sys/class/dmi/id/product_uuid').read_text().strip().lower()==VM
 import dev,dashboard_pilot_ubuntu as lab,status_snapshot_ubuntu as check
 dev.verify(ROOT,a.expected_manifest);sys.path.insert(0,str(INSTALLED))
 from api.setup_manager import root_lock,manager
 from engine.ingestion.process_control import role_command
 from api import ssh_rule_control as control
 from engine.detection import ssh_rule,ssh_worker
 units=check.SOURCES+check.VIEW+(control.UNIT,);assert check.inactive(units)
 assert all(run('/usr/bin/systemctl','is-enabled',unit).stdout.strip() in ('static','disabled','indirect','not-found') for unit in units)
 assert run('/usr/bin/dpkg-query','-W','-f=${Version}','hids-development').stdout=='0.1.0~dev20261116.37'
 assert run('/usr/bin/dpkg','--verify','hids-development').stdout.strip()==''
 role=pwd.getpwnam('hids-ingest')
 with root_lock():
  if a.phase=='prepare':
   assert manager().store.load()['selected']==[] and not control.PREPARATION.exists()
   baseline=lab.preserved();files=check.hashes(*PATHS);work=Path(tempfile.mkdtemp(prefix='hids-ssh-reboot.',dir='/opt'));work.chmod(0o711)
   code=work/ROOT.name;shutil.copytree(ROOT,code)
   for parent,dirs,names in os.walk(code):Path(parent).chmod(0o755)
   dev.verify(code,a.expected_manifest)
   for name in ('pending','initial'):
    directory=work/name;directory.mkdir(mode=0o700);os.chown(directory,role.pw_uid,role.pw_gid)
   from engine.ingestion.m2_contract import event_id,validate_event
   fixture=json.loads((ROOT/'tests/fixtures/journal/ssh-event.json').read_text());events=[]
   for index,message in enumerate(('Invalid user fixture-user from 192.0.2.10 port 12345','Connection closed by invalid user fixture-user 192.0.2.10 port 12345 [preauth]')):
    e=json.loads(json.dumps(fixture));e['cursor']='synthetic-reboot-'+str(index);e['event_id']=event_id(e['source_id'],e['cursor']);e['fields'].update(_COMM='sshd-session',_EXE='/usr/lib/openssh/sshd-session',MESSAGE=message);events.append(validate_event(e))
   selected=dict(source=events[0]['source_id'],activation=events[0]['activation_id'],generation=str(uuid.uuid4()),rule=dict(ssh_rule.REFERENCE));payload=dict(events=events,plan=selected)
   worker=work/ROOT.name/'tests/integration/ssh_watchpoint_reboot_ubuntu.py'
   child=run(*role_command(role,sys.executable,'-I','-B',worker,'fixture-prepare','--state',work),input=json.dumps(payload)+'\n')
   (work/'prepare.stderr').write_text(child.stderr);assert child.returncode==-signal.SIGKILL and json.loads(child.stdout)['pending_binding'] is True
   assert not (work/'initial/store.sqlite').exists() and (work/'initial/store.sqlite.initializing').is_file()
   fixture_files=check.hashes(work/'pending',work/'initial')
   now=int(time.monotonic());boot=BOOT.read_text().strip()
   preparation=dict(version=1,source=selected['source'],rule=dict(ssh_rule.REFERENCE),excluded=[],boot=boot,created=now,expires=now+1800,nonce=str(uuid.uuid4()))
   decision=dict(version=1,plan=selected,source_identity=[1,2],boot=boot,expires=now+120,invocation=str(uuid.uuid4()))
   value=dict(format='hids.ssh.reboot-lab/1',source_manifest=a.expected_manifest,vm=VM,boot=boot,baseline=baseline,files=files,fixture_files=fixture_files,payload=payload,preparation=preparation,decision=decision,choice=manager().store.load())
   assert baseline==lab.preserved() and files==check.hashes(*PATHS) and check.inactive(units)
   save(work/'manifest.json',value);save(work/'prepared.json',dict(result='prepared',sources_stopped=True,production_preserved=True,synthetic_only=True))
   print(json.dumps(dict(result='prepared',state=str(work),manifest_sha256=sha(work/'manifest.json'))));return
  assert a.state is not None;work=a.state;value=guarded(work);assert value['format']=='hids.ssh.reboot-lab/1' and value['source_manifest']==a.expected_manifest and value['vm']==VM
  checks={};report=dict(source_manifest=a.expected_manifest,checks=checks)
  def yes(name,condition):
   assert condition,name
   checks[name]=True
  try:
   yes('actual_kernel_boot_changed',BOOT.read_text().strip()!=value['boot'])
   yes('all_managed_units_stopped_without_manual_cleanup',check.inactive(units))
   yes('production_files_and_history_preserved_before_opening',value['files']==check.hashes(*PATHS))
   yes('original_policy_and_source_prefixes_preserved',value['baseline']==lab.preserved())
   yes('immutable_choices_preserved',value['choice']==manager().store.load() and value['choice']['selected']==[])
   info=control.RUNTIME.lstat();yes('rule_runtime_directory_provisioned_at_boot',info.st_uid==0 and info.st_gid==role.pw_gid and stat.S_IMODE(info.st_mode)==0o750)
   yes('old_runtime_rule_authority_absent',not any(path.exists() for path in (control.PREPARATION,control.INTENT,control.WORKER)))
   yes('no_source_grants',not any(Path(path).exists() for path in ('/run/hids/ssh/grant.json','/run/hids/process/grant.json')))
   denied=False
   try:control.validate_preparation(value['preparation'],fresh=False)
   except Exception:denied=True
   yes('previous_boot_preparation_refused',denied)
   decision=dict(value['decision'],expires=int(time.monotonic())+120);denied=False
   try:ssh_worker.decision(decision)
   except ValueError:denied=True
   yes('previous_boot_worker_refused_even_with_fresh_timeout',denied)
   denied=False
   try:control.evaluate()
   except FileNotFoundError:denied=True
   yes('actual_root_evaluation_without_fresh_authority_refused',denied)
   yes('synthetic_disk_state_survived_before_recovery',value['fixture_files']==check.hashes(work/'pending',work/'initial'))
   worker=work/ROOT.name/'tests/integration/ssh_watchpoint_reboot_ubuntu.py';dev.verify(work/ROOT.name,a.expected_manifest)
   child=run(*role_command(role,sys.executable,'-I','-B',worker,'fixture-verify','--state',work),input=json.dumps(value['payload'])+'\n');(work/'verify.stderr').write_text(child.stderr)
   assert child.returncode==0,child.stderr;out=json.loads(child.stdout)
   for name,condition in out.items():yes(name,condition is True)
   yes('production_untouched_after_refusal_and_fixture_retry',value['files']==check.hashes(*PATHS) and value['baseline']==lab.preserved())
   yes('all_managed_units_remain_stopped',check.inactive(units))
   report['result']='passed'
  except BaseException as exc:
   import traceback
   report.update(result='failed',error_type=type(exc).__name__);(work/'failure.txt').write_text(traceback.format_exc())
  save(work/'report.json',report);print(json.dumps(dict(report=str(work/'report.json'),**report)));assert report['result']=='passed'
if __name__=='__main__':os.umask(0o077);main()
