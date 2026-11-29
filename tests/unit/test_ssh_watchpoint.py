"""R-07 pure predicate, independent transaction and source-link boundaries."""
import copy,json,os,sqlite3,tempfile,unittest,uuid
from pathlib import Path
from unittest.mock import patch
from engine.detection import ssh_rule as r
from engine.detection.ssh_findings_store import Store,event_key,source_digest
from test_ssh_integration import event,row,selection
from api.ssh_view import SshView
from api.ssh_findings_view import FindingView
from api.history_view import ViewError
from api.pilot_sessions import Denied
RULE=json.loads((Path(__file__).resolve().parents[2]/'rules/ssh/invalid-account.json').read_text())
NOW='2026-11-16T00:00:00.000000Z'
def valid(message='Invalid user trial-user from 127.0.0.1 port 12345'):
 e=event();e['fields']['_COMM']='sshd-session';e['fields']['_EXE']='/usr/lib/openssh/sshd-session';e['fields']['MESSAGE']=message;return e
def plan(e):return dict(source=e['source_id'],activation=e['activation_id'],generation='11111111-1111-4111-8111-111111111111',rule=dict(r.REFERENCE))
class PredicateTests(unittest.TestCase):
 def test_exact_source_wording_and_no_extracted_identity(self):
  state,reason,values=r.evaluate(valid(),RULE);self.assertEqual(state,'matched');self.assertEqual(values,dict(predicate=r.PREDICATE,producer=r.PRODUCER));self.assertNotIn('trial-user',json.dumps(values))
 def test_closed_message_boundary_and_unsupported_shapes(self):
  for text in ['Invalid user x from ::1 port 1','Invalid user x from 127.000.0.1 port 2','Invalid user x from 127.0.0.1 port 0','Invalid user x from 127.0.0.1 port 65536','Invalid user x from 127.0.0.1 port 01','Invalid user '+'x'*33+' from 127.0.0.1 port 1','Invalid user ü from 127.0.0.1 port 1','Invalid user x from 127.0.0.1 port 1\n','Invalid user x\u202e from 127.0.0.1 port 1']:
   with self.subTest(text=text):self.assertEqual(r.evaluate(valid(text),RULE)[0],'unable')
 def test_account_address_port_edges(self):
  for account in ('a','a'*32,'A_Z-.@09'):
   for address in ('0.0.0.0','255.255.255.255'):
    for port in (1,65535):self.assertEqual(r.evaluate(valid(f'Invalid user {account} from {address} port {port}'),RULE)[0],'matched')
 def test_ordinary_closed_and_other_producer(self):
  self.assertEqual(r.evaluate(valid('Connection closed by invalid user trial-user 127.0.0.1 port 12345 [preauth]'),RULE)[0],'no_match')
  e=valid();e['fields'].update(_COMM='sshd',_EXE='/usr/sbin/sshd');self.assertEqual(r.evaluate(e,RULE)[0],'unable')
 def test_bad_envelope_not_clean_and_bad_rule_refused(self):
  e=valid();e['event_id']='bad';self.assertEqual(r.evaluate(e,RULE)[0],'error')
  bad=copy.deepcopy(RULE);bad['severity']='high'
  with self.assertRaises(ValueError):r.evaluate(valid(),bad)
class CorpusTests(unittest.TestCase):
 def test_constructed_corpus_preserves_input_and_exact_meaning(self):
  corpus=json.loads((Path(__file__).resolve().parents[1]/'fixtures/journal/ssh-watchpoint-cases.json').read_text())
  self.assertEqual(corpus['format'],'hids.ssh.watchpoint-fixtures/1');self.assertIs(corpus['synthetic_only'],True);self.assertEqual(len(corpus['cases']),30)
  names=set()
  for case in corpus['cases']:
   with self.subTest(case=case['name']):
    self.assertNotIn(case['name'],names);names.add(case['name']);e=valid(case['message'])
    if case['producer']=='sshd':e['fields'].update(_COMM='sshd',_EXE='/usr/sbin/sshd')
    before=r.canonical(e);state,reason,values=r.evaluate(e,RULE)
    self.assertEqual((state,reason),(case['expected_state'],case['expected_reason']));self.assertEqual(r.canonical(e),before)
    self.assertEqual(values,dict(predicate=r.PREDICATE,producer=r.PRODUCER) if state=='matched' else {})

class StoreTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.dir=Path(self.temp.name).resolve();self.dir.chmod(0o700);self.e=valid();self.p=plan(self.e);self.store=Store(self.dir/'store.sqlite',clock=lambda:NOW);self.addCleanup(self.store.close)
 def test_freeze_replay_one_finding_and_read_projection(self):
  self.store.freeze(self.p,[self.e]);self.store.put(self.p,self.e,RULE);self.store.put(self.p,self.e,RULE);self.store.complete(self.p)
  self.assertEqual(self.store.db.execute('SELECT count(*) FROM findings').fetchone()[0],1)
  self.store.db.row_factory=sqlite3.Row;rows=[dict(x) for x in self.store.db.execute('SELECT * FROM findings')];self.store.db.row_factory=None
  view=FindingView(rows,SshView([row(self.e)],selection(self.e)));self.assertEqual(len(view.page('ssh-findings','session')['items']),1)
 def test_snapshot_generation_and_rule_conflict_refuse(self):
  self.store.freeze(self.p,[self.e]);other=copy.deepcopy(self.e);other['fields']['MESSAGE']='ordinary'
  with self.assertRaises(ValueError):self.store.freeze(self.p,[other])
  other=copy.deepcopy(self.p);other['generation']=str(uuid.uuid4())
  with self.assertRaises(sqlite3.IntegrityError):self.store.freeze(other,[self.e])
 def test_transaction_failure_rolls_back_both_rows_and_retry(self):
  self.store.freeze(self.p,[self.e]);self.store.fault=lambda point:(_ for _ in ()).throw(OSError()) if point=='after_insert' else None
  with self.assertRaises(OSError):self.store.put(self.p,self.e,RULE)
  for table in ('evaluations','findings'):self.assertEqual(self.store.db.execute('SELECT count(*) FROM '+table).fetchone()[0],0)
  self.store.fault=lambda _:None;self.store.put(self.p,self.e,RULE);self.store.complete(self.p)
 def test_lost_commit_is_idempotent(self):
  self.store.freeze(self.p,[self.e]);self.store.fault=lambda point:(_ for _ in ()).throw(OSError()) if point=='after_commit' else None
  with self.assertRaises(OSError):self.store.put(self.p,self.e,RULE)
  self.store.fault=lambda _:None;self.store.put(self.p,self.e,RULE);self.assertEqual(self.store.db.execute('SELECT count(*) FROM findings').fetchone()[0],1)
 def test_missing_source_omitted_digest_conflict_unavailable(self):
  self.store.freeze(self.p,[self.e]);self.store.put(self.p,self.e,RULE);self.store.db.row_factory=sqlite3.Row;rows=[dict(x) for x in self.store.db.execute('SELECT * FROM findings')];self.store.db.row_factory=None
  missing=FindingView(rows,SshView([],selection(self.e)));self.assertEqual(missing.omitted,1)
  changed=copy.deepcopy(self.e);changed['fields']['MESSAGE']='ordinary'
  with self.assertRaises(ViewError):FindingView(rows,SshView([row(changed)],selection(self.e)))

class AuthorityTests(unittest.TestCase):
 def prep(self):return dict(version=1,source=valid()['source_id'],rule=dict(r.REFERENCE),excluded=[valid()['activation_id']],boot='11111111-1111-4111-8111-111111111111',created=100,expires=1900,nonce=str(uuid.uuid4()))
 def test_preparation_expiry_boot_and_boolean_bounds(self):
  from api import ssh_rule_control as c
  with patch.object(c,'boot',return_value=self.prep()['boot']),patch.object(c.time,'monotonic',return_value=200):self.assertEqual(c.validate_preparation(self.prep())['expires'],1900)
  for change in (lambda v:v.update(boot=str(uuid.uuid4())),lambda v:v.update(expires=199),lambda v:v.update(created=True),lambda v:v.update(excluded=v['excluded']*2),lambda v:v['rule'].update(hash='0'*64)):
   value=self.prep();change(value)
   with patch.object(c,'boot',return_value=self.prep()['boot']),patch.object(c.time,'monotonic',return_value=200):
    with self.assertRaises((ValueError,Denied)):c.validate_preparation(value)
 def test_historical_activation_not_eligible(self):
  from api import ssh_rule_control as c
  prep=self.prep();e=valid();entry=dict(source=e['source_id'],activation=e['activation_id'],generation=str(uuid.uuid4()),state='stopped')
  with patch.object(c,'read',return_value=prep),patch.object(c,'boot',return_value=prep['boot']),patch.object(c.time,'monotonic',return_value=200),patch.object(c,'Ownership') as owner,patch.object(c.ssh,'configuration',return_value=dict(source_id=e['source_id'])):
   owner.return_value.load.return_value=dict(instances={'journal_auth':entry})
   with self.assertRaises(Exception):c.new_intent()
 def test_fresh_stopped_owned_activation_selected(self):
  from api import ssh_rule_control as c
  e=valid();prep=self.prep();prep['excluded']=[];entry=dict(source=e['source_id'],activation=e['activation_id'],generation=str(uuid.uuid4()),state='stopped');status=dict(entry,forced=False)
  with patch.object(c,'read',return_value=prep),patch.object(c,'boot',return_value=prep['boot']),patch.object(c.time,'monotonic',return_value=200),patch.object(c,'Ownership') as owner,patch.object(c,'trusted',return_value=json.dumps(status)),patch.object(c.ssh,'configuration',return_value=dict(source_id=e['source_id'])),patch.object(c,'metadata',return_value=dict(identity=[1,2],activations=[[e['source_id'],e['activation_id'],'revoked']])):
   owner.return_value.load.return_value=dict(instances={'journal_auth':entry});self.assertEqual(c.new_intent()['plan']['activation'],e['activation_id'])

class DerivedBoundaryTests(StoreTests):
 def projection(self):
  from api.ssh_findings_view import _load
  s=self.store.path.stat()
  return _load(self.store.path,[s.st_dev,s.st_ino],SshView([row(self.e)],selection(self.e)))
 def test_real_reader_preserves_database_and_reports_pending(self):
  import hashlib
  self.store.freeze(self.p,[self.e]);self.store.put(self.p,self.e,RULE)
  before={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in self.dir.iterdir() if not p.name.endswith('-shm')}
  v=self.projection();self.assertEqual(v.incomplete_bindings,1);self.assertEqual(v.evaluation_counts,{'matched':1})
  after={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in self.dir.iterdir() if not p.name.endswith('-shm')};self.assertEqual(before,after)
  self.store.complete(self.p);self.assertEqual(self.projection().incomplete_bindings,0)
 def test_reader_refuses_inconsistent_completed_or_orphan_result(self):
  self.store.freeze(self.p,[self.e]);self.store.db.execute("UPDATE bindings SET state='completed'")
  with self.assertRaises(ViewError):self.projection()
  self.store.db.execute("UPDATE bindings SET state='pending'");self.store.put(self.p,self.e,RULE);self.store.db.execute('DELETE FROM evaluations')
  with self.assertRaises(ViewError):self.projection()
 def test_oversized_and_changed_schema_are_unavailable(self):
  self.store.freeze(self.p,[self.e]);self.store.put(self.p,self.e,RULE);self.store.db.execute('UPDATE findings SET value=?',('x'*8193,))
  with self.assertRaises(ViewError):self.projection()
  self.store.db.execute('CREATE TABLE unexpected(value TEXT)')
  with self.assertRaises(ViewError):self.projection()
 def test_capacity_failure_keeps_pending_input_and_existing_results(self):
  self.store.freeze(self.p,[self.e])
  with patch('engine.detection.ssh_findings_store.shutil.disk_usage') as space:
   space.return_value.free=259*1024*1024
   with self.assertRaises(sqlite3.OperationalError):self.store.put(self.p,self.e,RULE)
  self.assertEqual(self.store.db.execute('SELECT state FROM bindings').fetchone()[0],'pending');self.assertEqual(self.store.db.execute('SELECT count(*) FROM evaluations').fetchone()[0],0)
  self.store.put(self.p,self.e,RULE);self.store.complete(self.p)
 def test_unknown_file_is_not_silently_excluded_from_capacity(self):
  self.store.freeze(self.p,[self.e]);extra=self.dir/'unexpected';extra.write_text('synthetic')
  with self.assertRaises(ValueError):self.store.put(self.p,self.e,RULE)
  self.assertEqual(self.store.db.execute('SELECT count(*) FROM evaluations').fetchone()[0],0)
 def test_initial_capacity_refusal_leaves_no_database_to_obstruct_retry(self):
  directory=self.dir/'new';directory.mkdir(mode=0o700);path=directory/'store.sqlite'
  with patch('engine.detection.ssh_findings_store.shutil.disk_usage') as space:
   space.return_value.free=259*1024*1024
   with self.assertRaises(sqlite3.OperationalError):Store(path)
  self.assertFalse(path.exists());store=Store(path,clock=lambda:NOW)
  try:store.freeze(self.p,[self.e]);store.put(self.p,self.e,RULE);store.complete(self.p)
  finally:store.close()
 def test_lock_contention_and_reopen_retry(self):
  self.store.freeze(self.p,[self.e]);other=sqlite3.connect(self.store.path,timeout=.01,isolation_level=None);self.addCleanup(other.close)
  self.store.db.execute('PRAGMA busy_timeout=10');other.execute('BEGIN IMMEDIATE')
  with self.assertRaises(sqlite3.OperationalError):self.store.put(self.p,self.e,RULE)
  other.execute('ROLLBACK');self.store.close();self.store=Store(self.dir/'store.sqlite',clock=lambda:NOW);self.addCleanup(self.store.close);self.store.put(self.p,self.e,RULE);self.store.complete(self.p)
 def test_read_only_mode_refused_without_changing_derived_bytes(self):
  import hashlib
  self.store.freeze(self.p,[self.e]);self.store.close();path=self.dir/'store.sqlite';before=hashlib.sha256(path.read_bytes()).hexdigest();path.chmod(0o400)
  try:
   with self.assertRaises(Exception):Store(path)
   self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),before)
  finally:path.chmod(0o600)
 @unittest.skipUnless(hasattr(os,'fork'),'requires process crash support')
 def test_process_kill_before_and_after_commit_recovers_exactly_once(self):
  import signal
  for point in ('after_insert','before_commit','after_commit'):
   directory=self.dir/point;directory.mkdir(mode=0o700);path=directory/'store.sqlite';store=Store(path,clock=lambda:NOW);store.freeze(self.p,[self.e]);store.close()
   pid=os.fork()
   if pid==0:
    def crash(boundary):
     if boundary==point:os.kill(os.getpid(),signal.SIGKILL)
    try:
     child=Store(path,clock=lambda:NOW,fault=crash);child.put(self.p,self.e,RULE)
    except BaseException:os._exit(2)
    os._exit(3)
   _,status=os.waitpid(pid,0);self.assertEqual(os.waitstatus_to_exitcode(status),-signal.SIGKILL)
   with self.subTest(point=point):
    store=Store(path,clock=lambda:NOW)
    try:
     expected=1 if point=='after_commit' else 0
     for table in ('evaluations','findings'):self.assertEqual(store.db.execute('SELECT count(*) FROM '+table).fetchone()[0],expected)
     store.put(self.p,self.e,RULE);store.complete(self.p);self.assertEqual(store.db.execute('SELECT count(*) FROM findings').fetchone()[0],1)
    finally:store.close()
 def test_cross_session_and_tampered_cursors_refused(self):
  from engine.ingestion.m2_contract import event_id
  events=[]
  for i in range(33):
   e=copy.deepcopy(self.e);e['cursor']='watchpoint-'+str(i);e['event_id']=event_id(e['source_id'],e['cursor']);events.append(e)
  self.store.freeze(self.p,events)
  for e in events:self.store.put(self.p,e,RULE)
  self.store.complete(self.p);self.store.db.row_factory=sqlite3.Row;rows=[dict(x) for x in self.store.db.execute('SELECT * FROM findings')];self.store.db.row_factory=None
  view=FindingView(rows,SshView([row(e,i+1) for i,e in enumerate(events)],selection(self.e)));first=view.page('ssh-findings','session');self.assertEqual(len(first['items']),20);self.assertTrue(first['truncated']);self.assertEqual(len(view.page('ssh-findings','session',first['next_cursor'])['items']),12)
  for cursor,session in ((first['next_cursor'],'another'),('x'+first['next_cursor'][1:],'session')):
   with self.assertRaises(ViewError):view.page('ssh-findings',session,cursor)

class InitializationTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name).resolve();self.root.chmod(0o700)
 def test_initial_exception_retries_without_publishing_incomplete_schema(self):
  for point in ('init_after_schema','init_before_commit','init_after_commit','init_before_publish','init_after_publish'):
   directory=self.root/point;directory.mkdir(mode=0o700);path=directory/'store.sqlite'
   def fault(boundary):
    if boundary==point:raise OSError('synthetic initialization interruption')
   with self.assertRaises(OSError):Store(path,fault=fault)
   self.assertEqual(path.exists(),point=='init_after_publish')
   store=Store(path,clock=lambda:NOW)
   try:
    self.assertTrue(path.exists());self.assertFalse(any(p.exists() for p in store.initial_files()));e=valid();p=plan(e);store.freeze(p,[e]);store.put(p,e,RULE);store.complete(p);self.assertEqual(store.db.execute('SELECT count(*) FROM findings').fetchone()[0],1)
   finally:store.close()
 @unittest.skipUnless(hasattr(os,'fork'),'requires process crash support')
 def test_initial_process_kills_recover_without_deleting_staged_data(self):
  import signal
  for point in ('init_after_schema','init_before_commit','init_after_commit','init_before_publish','init_after_publish'):
   directory=self.root/point;directory.mkdir(mode=0o700);path=directory/'store.sqlite';pid=os.fork()
   if pid==0:
    def crash(boundary):
     if boundary==point:os.kill(os.getpid(),signal.SIGKILL)
    try:Store(path,fault=crash)
    except BaseException:os._exit(2)
    os._exit(3)
   _,status=os.waitpid(pid,0);self.assertEqual(os.waitstatus_to_exitcode(status),-signal.SIGKILL)
   store=Store(path)
   try:self.assertEqual(store.db.execute('PRAGMA integrity_check').fetchone(),('ok',));self.assertEqual(store.db.execute('SELECT count(*) FROM bindings').fetchone(),(0,));self.assertFalse(any(p.exists() for p in store.initial_files()))
   finally:store.close()
 def test_unknown_staging_bytes_are_retained_and_refused(self):
  path=self.root/'store.sqlite';stage=Path(str(path)+'.initializing');stage.write_bytes(b'unknown synthetic content');stage.chmod(0o600)
  with self.assertRaises(sqlite3.DatabaseError):Store(path)
  self.assertFalse(path.exists());self.assertEqual(stage.read_bytes(),b'unknown synthetic content')
 def test_staging_with_results_is_never_republished(self):
  path=self.root/'store.sqlite';store=Store(path,clock=lambda:NOW);e=valid();store.freeze(plan(e),[e]);store.put(plan(e),e,RULE);store.close();stage=Path(str(path)+'.initializing');path.rename(stage);before=stage.read_bytes()
  with self.assertRaises(ValueError):Store(path)
  self.assertFalse(path.exists());self.assertEqual(stage.read_bytes(),before)
 def test_competing_initializer_refused_without_new_files(self):
  import fcntl
  fd=os.open(self.root,os.O_RDONLY|os.O_DIRECTORY)
  try:
   fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
   with self.assertRaises(BlockingIOError):Store(self.root/'store.sqlite')
   self.assertEqual(list(self.root.iterdir()),[])
  finally:os.close(fd)
 def test_orphan_public_sidecars_are_preserved_without_initialization(self):
  for suffix in ('-wal','-shm'):
   directory=self.root/suffix[1:];directory.mkdir(mode=0o700);path=directory/'store.sqlite';sidecar=Path(str(path)+suffix);sidecar.write_bytes(b'unknown sidecar');sidecar.chmod(0o600)
   with self.assertRaises(ValueError):Store(path)
   self.assertFalse(path.exists());self.assertEqual(list(directory.iterdir()),[sidecar]);self.assertEqual(sidecar.read_bytes(),b'unknown sidecar')
 def test_sidecar_appearing_before_publish_refuses_and_retains_stage(self):
  path=self.root/'store.sqlite';sidecar=Path(str(path)+'-wal')
  def fault(point):
   if point=='init_before_publish':sidecar.write_bytes(b'unknown sidecar');sidecar.chmod(0o600)
  with self.assertRaises(ValueError):Store(path,fault=fault)
  self.assertFalse(path.exists());self.assertTrue(Path(str(path)+'.initializing').is_file());self.assertEqual(sidecar.read_bytes(),b'unknown sidecar')

class WorkerAuthorityTests(unittest.TestCase):
 def test_closed_worker_decision_rejects_expired_crossboot_and_typed_forgery(self):
  from engine.detection import ssh_worker as worker
  boot='11111111-1111-4111-8111-111111111111';value=dict(version=1,plan=plan(valid()),source_identity=[1,2],boot=boot,expires=220,invocation=str(uuid.uuid4()))
  with patch.object(worker.Path,'read_text',return_value=boot),patch.object(worker.time,'monotonic',return_value=100):
   self.assertEqual(worker.decision(value)['plan'],value['plan'])
   for change in (lambda v:v.update(expires=100),lambda v:v.update(expires=221),lambda v:v.update(boot=str(uuid.uuid4())),lambda v:v.update(source_identity=[True,2]),lambda v:v.update(version=True),lambda v:v.update(extra='unexpected')):
    bad=copy.deepcopy(value);change(bad)
    with self.assertRaises(ValueError):worker.decision(bad)
 def test_invalid_authority_cannot_open_source_or_derived_store(self):
  from engine.detection import ssh_worker as worker
  with patch.object(worker,'load_view') as source,patch.object(worker,'Store') as store:
   with self.assertRaises(ValueError):worker.run({})
   source.assert_not_called();store.assert_not_called()

class FindingHTTPTests(unittest.TestCase):
 def setUp(self):
  from test_history_http import HistoryHTTPTest
  self.call=HistoryHTTPTest.call.__get__(self);self.get=HistoryHTTPTest.get.__get__(self);self.token=HistoryHTTPTest.token.__get__(self)
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.assets=Path(self.temp.name);(self.assets/'assets').mkdir();(self.assets/'dashboard.html').write_text('<html>locked</html>');self.scheme='https';self.clock=[0.0]
  self.e=valid();self.ssh=SshView([row(self.e)],selection(self.e));self.derived=Path(self.temp.name)/'derived';self.derived.mkdir(mode=0o700)
  self.store=Store(self.derived/'store.sqlite',clock=lambda:NOW);self.addCleanup(self.store.close);self.p=plan(self.e);self.store.freeze(self.p,[self.e]);self.store.put(self.p,self.e,RULE);self.store.complete(self.p)
  self.store.db.row_factory=sqlite3.Row;rows=[dict(x) for x in self.store.db.execute('SELECT * FROM findings')];self.store.db.row_factory=None;self.findings=FindingView(rows,self.ssh)
 def scope(self,scope,findings=True):
  from api.dashboard_app import make_app
  from api.pilot_sessions import Sessions
  self.state=Sessions(scope=scope,clock=lambda:self.clock[0]);self.app,_=make_app('127.0.0.1:18765',self.assets,None,None,self.state,ssh=self.ssh,ssh_findings=self.findings if findings else None);return self.token()
 def test_all_earlier_scopes_refuse_new_family(self):
  for scope in ('dashboard:read','dashboard:inspect','dashboard:search','dashboard:inspect-search','dashboard:ssh'):
   t=self.scope(scope)
   for path in ('/v0/ssh/findings','/v0/ssh/findings/'+'a'*64):self.assertEqual(self.get(path,t)[0],403)
   self.assertNotIn('ssh_findings',json.loads(self.get('/v0/dashboard',t)[2]))
 def test_new_scope_link_and_expiry(self):
  t=self.scope('dashboard:ssh-findings');code,headers,raw=self.get('/v0/ssh/findings',t);self.assertEqual(code,200);fid=json.loads(raw)['items'][0]['finding_id']
  self.assertEqual(self.get('/v0/ssh/findings/'+fid,t)[0],200);self.assertEqual(self.get('/v0/ssh/events/'+event_key(self.e),t)[0],200)
  self.assertEqual(self.get('/v0/ssh/findings',t,b'limit=1')[0],404);self.clock[0]=300;self.assertEqual(self.get('/v0/ssh/findings',t)[0],403)
 def test_derived_failure_preserves_source_and_session(self):
  t=self.scope('dashboard:ssh-findings',False);self.assertEqual(self.get('/v0/ssh/findings',t)[0],404);self.assertEqual(self.get('/v0/ssh/events',t)[0],200)


class DeadlineTransactionTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.dir=Path(self.temp.name).resolve();self.dir.chmod(0o700);self.e=valid();self.p=plan(self.e);self.now=100
  self.store=Store(self.dir/'store.sqlite',clock=lambda:NOW,authorize=self.authorize);self.addCleanup(self.store.close)
 def authorize(self):r.require(self.now<220)
 def expire(self,point):
  if point=='before_commit':self.now=220
 def test_expired_admission_does_not_create_binding(self):
  self.now=220
  with self.assertRaises(ValueError):self.store.freeze(self.p,[])
  self.assertEqual(self.store.db.execute('SELECT count(*) FROM bindings').fetchone()[0],0)
 def test_freeze_crossing_deadline_rolls_back(self):
  self.store.fault=self.expire
  with self.assertRaises(ValueError):self.store.freeze(self.p,[self.e])
  self.assertEqual(self.store.db.execute('SELECT count(*) FROM bindings').fetchone()[0],0)
 def test_final_event_crossing_deadline_rolls_back_evaluation_and_finding(self):
  self.store.freeze(self.p,[self.e]);self.store.fault=self.expire
  with self.assertRaises(ValueError):self.store.put(self.p,self.e,RULE)
  self.assertEqual(self.store.db.execute('SELECT state FROM bindings').fetchone(),('pending',))
  for table in ('evaluations','findings'):self.assertEqual(self.store.db.execute('SELECT count(*) FROM '+table).fetchone()[0],0)
 def test_empty_completion_crossing_deadline_stays_pending(self):
  self.store.freeze(self.p,[]);self.store.fault=self.expire
  with self.assertRaises(ValueError):self.store.complete(self.p)
  self.assertEqual(self.store.db.execute('SELECT state FROM bindings').fetchone(),('pending',))
 def test_committed_result_preserved_and_fresh_retry_completes(self):
  self.store.freeze(self.p,[self.e]);self.store.put(self.p,self.e,RULE);before=self.store.db.execute('SELECT * FROM findings').fetchall();self.now=220
  with self.assertRaises(ValueError):self.store.complete(self.p)
  self.assertEqual(self.store.db.execute('SELECT * FROM findings').fetchall(),before)
  self.now=100;self.store.put(self.p,self.e,RULE);self.store.complete(self.p)
  self.assertEqual(self.store.db.execute('SELECT * FROM findings').fetchall(),before);self.assertEqual(self.store.db.execute('SELECT state FROM bindings').fetchone(),('completed',))
 def test_expiry_before_initial_schema_commit_keeps_unpublished_stage(self):
  self.store.close();other=self.dir/'other';other.mkdir(mode=0o700)
  def fault(point):
   if point=='init_before_commit':self.now=220
  with self.assertRaises(ValueError):Store(other/'store.sqlite',fault=fault,authorize=self.authorize)
  self.assertFalse((other/'store.sqlite').exists());self.now=100
  retry=Store(other/'store.sqlite',authorize=self.authorize);retry.close()
 def test_worker_empty_snapshot_cannot_complete_after_freeze_expiry(self):
  from engine.detection import ssh_worker as worker
  from types import SimpleNamespace
  self.store.close();boot='11111111-1111-4111-8111-111111111111';value=dict(version=1,plan=self.p,source_identity=[1,2],boot=boot,expires=220,invocation=str(uuid.uuid4()))
  def fault(point):
   if point=='after_commit':self.now=220
  def make(**kwargs):return Store(self.dir/'store.sqlite',clock=lambda:NOW,fault=fault,**kwargs)
  with patch.object(worker.Path,'read_text',return_value=boot),patch.object(worker.time,'monotonic',side_effect=lambda:self.now),patch.object(worker.r,'load_rule',return_value=RULE),patch.object(worker,'load_view',return_value=SimpleNamespace(truncated=False,_events={})),patch.object(worker,'Store',side_effect=make):
   with self.assertRaises(ValueError):worker.run(value)
  retry=Store(self.dir/'store.sqlite');self.addCleanup(retry.close);self.assertEqual(retry.db.execute('SELECT state FROM bindings').fetchone(),('pending',))
