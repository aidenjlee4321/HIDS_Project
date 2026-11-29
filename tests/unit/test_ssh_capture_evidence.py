"""R-01b independent latches, real transaction outcomes and read-only scope."""
import copy,json,os,tempfile,unittest,uuid
from pathlib import Path
from unittest.mock import patch
from engine.ingestion.ssh_evidence import Evidence
from engine.database.ssh_evidence_store import EvidenceStore
from api import ssh_capture_evidence as api
from api.pilot_sessions import Denied,Sessions
from api.dashboard_app import make_app
from test_ssh_integration import event
import test_history_http as http_fixture

BOOT='11111111-1111-4111-8111-111111111111'
INV='a'*32
NOW='2026-11-17T00:00:00.000000Z'
def env():return dict(version=1,sample_id=str(uuid.uuid4()),boot_id=BOOT,monotonic=10,snapshot=dict(format=api.FORMAT,checked_at=NOW,valid_for_seconds=30,snapshot_only=True,delivery='reported',gap='unconfirmed',capacity='unconfirmed'))
class LatchTests(unittest.TestCase):
 def setUp(self):
  self.e=event();self.state=Evidence(self.e['source_id'],BOOT,INV,pid=123,clock=lambda:10);self.state.observe('activate',self.e['source_id'],self.e['activation_id'])
 def test_duplicate_rejection_and_non_event_cannot_report_delivery(self):
  for result in ('duplicate','rejected_record','boundary_ack','progress'):
   self.state.observe('put',self.e['source_id'],self.e['activation_id'],dict(result=result));self.assertFalse(self.state.response('b'*32)['delivery'])
 def test_activation_revoke_and_other_activation_reset_or_ignore(self):
  self.state.observe('put',self.e['source_id'],self.e['activation_id'],dict(result='stored'));self.assertTrue(self.state.flags['delivery'])
  self.state.observe('capacity',self.e['source_id'],str(uuid.uuid4()));self.assertFalse(self.state.flags['capacity'])
  self.state.observe('activate',self.e['source_id'],str(uuid.uuid4()));self.assertFalse(any(self.state.flags.values()))
 def test_old_delivery_can_be_sampled_later_without_a_recent_event_time(self):
  self.state.observe('put',self.e['source_id'],self.e['activation_id'],dict(result='stored'));self.state.clock=lambda:1000000
  value=self.state.response('b'*32);self.assertTrue(value['delivery']);self.assertNotIn('event_time',value)
class TransactionTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);p=Path(self.temp.name).resolve();p.chmod(0o700);self.e=event();self.state=Evidence(self.e['source_id'],BOOT,INV,pid=123,clock=lambda:10)
  self.store=EvidenceStore(p/'store.sqlite',max_records=1,max_pages=4096,evidence=self.state);self.addCleanup(self.store.close)
  self.store.activate(self.e['source_id'],self.e['activation_id'],authorized=True);self.store.boundary(self.e['source_id'],self.e['activation_id'],'synthetic-boundary',NOW,NOW)
 def test_boundary_not_delivery_stored_is_delivery_and_later_capacity_preserves_it(self):
  self.assertFalse(self.state.flags['delivery']);self.store.put(self.e,NOW);self.assertTrue(self.state.flags['delivery']);self.store.put(self.e,NOW)
  other=event('second');other['expected_revision']=1
  with self.assertRaises(Exception):self.store.put(other,NOW)
  self.assertEqual(self.state.flags,dict(delivery=True,gap=False,capacity=True))
 def test_post_commit_exception_does_not_invent_delivery_and_replay_does_not_backfill(self):
  self.store.fault=lambda at:(_ for _ in ()).throw(OSError()) if at=='after_commit' else None
  with self.assertRaises(OSError):self.store.put(self.e,NOW)
  self.assertFalse(self.state.flags['delivery']);self.store.fault=lambda _:None;self.store.put(self.e,NOW);self.assertFalse(self.state.flags['delivery'])
 def test_failed_gap_is_unconfirmed_successful_interruption_is_reported(self):
  self.store.fault=lambda at:(_ for _ in ()).throw(OSError()) if at=='before_commit' else None
  with self.assertRaises(OSError):self.store.gap(self.e['source_id'],self.e['activation_id'],'read_failure')
  self.assertFalse(self.state.flags['gap']);self.store.fault=lambda _:None;self.store.note_interruption(self.e['source_id'],self.e['activation_id'],'reader_disconnected');self.assertTrue(self.state.flags['gap'])
 def test_old_capacity_reason_cannot_leak_into_unrelated_failure(self):
  self.store.failure_reason='storage_capacity';self.store.fault=lambda _:(_ for _ in ()).throw(OSError())
  with self.assertRaises(OSError):self.store.put(self.e,NOW)
  self.assertFalse(self.state.flags['capacity'])
 def test_revocation_removes_active_latches(self):
  self.store.put(self.e,NOW);self.store.revoke(self.e['source_id'],self.e['activation_id']);self.assertIsNone(self.state.activation);self.assertFalse(any(self.state.flags.values()))
class SampleTests(unittest.TestCase):
 def test_stale_redacts_positive_and_restart_does_not_refresh(self):
  v=api.Sample(env(),BOOT,clock=lambda:40).response();self.assertTrue(v['stale']);self.assertEqual(v['delivery'],'unconfirmed')
 def test_future_crossboot_and_clock_rollback_refused(self):
  for now,boot in ((9,BOOT),(float('nan'),BOOT),(10,str(uuid.uuid4()))):
   with self.assertRaises(Denied):api.Sample(env(),boot,clock=lambda:now)
  now=[10];s=api.Sample(env(),BOOT,clock=lambda:now[0]);now[0]=9
  with self.assertRaises(Denied):s.response()
  now[0]=20
  with self.assertRaises(Denied):s.response()
 def test_reply_bound_to_each_identity_challenge_and_exchange_window(self):
  expected=dict(source=str(uuid.uuid4()),activation=str(uuid.uuid4()),boot=BOOT,invocation=INV,pid=123);v=dict(version=1,challenge='b'*32,monotonic=10.1,delivery=True,gap=False,capacity=False,**expected)
  self.assertEqual(api.validate_reply(v,expected,'b'*32,10,10.2)['delivery'],'reported')
  for k,val in [('source',str(uuid.uuid4())),('activation',str(uuid.uuid4())),('boot',str(uuid.uuid4())),('invocation','c'*32),('pid',True),('challenge','d'*32),('monotonic',9),('monotonic',10.3),('capacity',None),('monotonic',float('nan'))]:
   bad=dict(v);bad[k]=val
   with self.assertRaises(Denied):api.validate_reply(bad,expected,'b'*32,10,10.2)
  with self.assertRaises(Denied):api.validate_reply(v,expected,'b'*32,10,10.6)
class AccessTests(unittest.TestCase):
 call=http_fixture.HistoryHTTPTest.call;get=http_fixture.HistoryHTTPTest.get;token=http_fixture.HistoryHTTPTest.token
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.assets=Path(self.tmp.name);(self.assets/'assets').mkdir();(self.assets/'dashboard.html').write_text('<html>locked</html>');self.scheme='https'
 def scope_app(self,scope,provider=True):
  self.state=Sessions(scope=scope);self.app,_=make_app('127.0.0.1:18765',self.assets,None,None,self.state,evidence_sample=api.Sample(env(),BOOT,clock=lambda:10) if provider else None)
 def test_every_old_scope_denied_even_when_new_provider_is_present(self):
  for scope in ('dashboard:read','dashboard:inspect','dashboard:search','dashboard:inspect-search','dashboard:ssh','dashboard:ssh-findings'):
   self.scope_app(scope);self.assertEqual(self.get('/v0/ssh-capture-evidence',self.token())[0],403)
 def test_new_scope_reads_only_exact_surface_and_preserves_old_data_access(self):
  self.scope_app(api.SCOPE);token=self.token();self.assertEqual(self.get('/v0/ssh-capture-evidence',token)[0],200);self.assertEqual(self.get('/v0/dashboard',token)[0],200)
  for path in ('/v0/ssh','/v0/ssh/events','/v0/ssh/findings','/v0/search/process'):self.assertEqual(self.get(path,token)[0],403)
  self.assertEqual(self.get('/v0/ssh-capture-evidence',token,b'x=1')[0],403)
 def test_missing_evidence_keeps_session_and_history_usable(self):
  self.scope_app(api.SCOPE,False);token=self.token();self.assertEqual(self.get('/v0/ssh-capture-evidence',token)[0],404);self.assertEqual(self.get('/v0/dashboard',token)[0],200)

class CollectBindingTests(unittest.TestCase):
 def setUp(self):
  from engine.ingestion import ssh_control as ssh
  self.ssh=ssh;self.entry=dict(source=str(uuid.uuid4()),activation=str(uuid.uuid4()),generation=str(uuid.uuid4()),state='initialized_delivery_unproven')
  self.scopes={n:dict(Id=n,InvocationID=INV,ActiveState='active',**(dict(MainPID=100+i) if n.endswith('.service') else {})) for i,n in enumerate((ssh.UNIT,*ssh.PARTS))}
  self.control=dict(version=2,source=self.entry['source'],activation=self.entry['activation'],generation=self.entry['generation'],state='initialized_delivery_unproven',runtime_pid=100,runtime_invocation=INV)
 def collect(self,after=None,reply=None,control=None):
  with patch.object(api,'scopes',side_effect=[self.scopes,self.scopes if after is None else after]),patch.object(api,'exchange',return_value=reply or dict.fromkeys(api.FIELDS,'reported')) as request,patch.object(self.ssh,'trusted',return_value=json.dumps(control or self.control).encode()),patch.object(self.ssh,'configuration',return_value=dict(source_id=self.entry['source'])),patch.object(api.time,'monotonic',return_value=10):
   result=api.collect(self.entry,['journal_auth'],BOOT,14);return result,request
 def test_exact_active_binding_produces_only_projected_evidence(self):
  result,request=self.collect();self.assertEqual(result,dict.fromkeys(api.FIELDS,'reported'));expected=request.call_args.args[0];self.assertEqual(expected['activation'],self.entry['activation']);self.assertEqual(expected['pid'],self.scopes['hids-ssh-backend.service']['MainPID'])
 def test_changed_backend_or_runtime_identity_after_exchange_is_unavailable(self):
  for unit,field in [('hids-ssh-backend.service','InvocationID'),(self.ssh.UNIT,'InvocationID'),('hids-journal.service','MainPID')]:
   after=copy.deepcopy(self.scopes);after[unit][field]='b'*32 if field=='InvocationID' else 999
   with self.assertRaises(Denied):self.collect(after)
 def test_unselected_source_never_connects_or_starts_anything(self):
  with patch.object(api,'scopes') as scopes,patch.object(api,'exchange') as exchange:
   with self.assertRaises(Denied):api.collect(self.entry,[],BOOT,14)
   scopes.assert_not_called();exchange.assert_not_called()
 def test_foreign_control_generation_cannot_authorize_diagnostics(self):
  value=dict(self.control,generation=str(uuid.uuid4()))
  with self.assertRaises(Denied):self.collect(control=value)

class MountPolicyTests(unittest.TestCase):
 def test_disabled_mount_with_no_owned_dropin_does_nothing(self):
  with tempfile.TemporaryDirectory() as t,patch.object(api,'MOUNT_DIR',Path(t)/'missing'),patch.object(api.subprocess,'run') as run:
   api.configure_mount(False);run.assert_not_called()
 def test_old_viewer_modes_do_not_invoke_new_capture_or_mount(self):
  # The public new mode rejects incompatible rights before any service action.
  from api import dashboard_launch as launch
  with patch.object(launch.os,'getuid',return_value=0),patch.object(launch.os,'geteuid',return_value=0),patch.object(launch,'stop') as stop:
   for kwargs in (dict(with_ssh_evidence=True),dict(with_ssh_evidence=True,with_status=True,with_search=True),dict(with_ssh_evidence=True,with_status=True,with_ssh=True)):
    with self.assertRaises(Denied):launch.prepare([],[],**kwargs)
   stop.assert_not_called()

class ReadinessTests(unittest.TestCase):
 def test_backend_notifies_pid1_only_after_explicit_notify_environment(self):
  from engine.ingestion import ssh_service as service
  with patch.dict(service.os.environ,{},clear=True),patch.object(service.socket,'socket') as sock:
   service.notify_ready();sock.assert_not_called()
  with patch.dict(service.os.environ,{'NOTIFY_SOCKET':'@synthetic-notify'},clear=True),patch.object(service.socket,'socket') as sock:
   service.notify_ready();instance=sock.return_value.__enter__.return_value;instance.connect.assert_called_once_with('\0synthetic-notify');instance.sendall.assert_called_once_with(b'READY=1')
 def test_unconfirmed_manager_label_does_not_override_exact_live_identity(self):
  fixture=CollectBindingTests();fixture.setUp();fixture.entry['state']='initialization_unconfirmed';values,_=fixture.collect();self.assertEqual(values['delivery'],'reported')

class UnitMetadataTests(unittest.TestCase):
 def output(self):
  from engine.ingestion import ssh_control as ssh
  return '\n\n'.join('Id='+n+'\nActiveState=active\nInvocationID='+INV+('\nMainPID=123' if n.endswith('.service') else '') for n in (ssh.UNIT,*ssh.PARTS))
 def test_socket_has_no_mainpid_but_keeps_invocation_binding(self):
  from types import SimpleNamespace
  with patch.object(api.subprocess,'run',return_value=SimpleNamespace(stdout=self.output())),patch.object(api.time,'monotonic',return_value=10):
   values=api.scopes(14);self.assertNotIn('MainPID',values['hids-ssh-backend.socket']);self.assertEqual(values['hids-ssh-backend.socket']['InvocationID'],INV)
 def test_missing_service_pid_or_socket_invocation_is_denied(self):
  from types import SimpleNamespace
  for raw in (self.output().replace('MainPID=123','MainPID='),self.output().replace('InvocationID='+INV,'InvocationID=',1)):
   with patch.object(api.subprocess,'run',return_value=SimpleNamespace(stdout=raw)),patch.object(api.time,'monotonic',return_value=10):
    with self.assertRaises(Denied):api.scopes(14)

class BatchedStatusTests(unittest.TestCase):
 def output(self):
  from api.setup_preflight import UNITS
  return '\n\n'.join('Id='+n+'\nLoadState=loaded\nActiveState=inactive\nFragmentPath=/synthetic/'+n+'\nDropInPaths=\nInvocationID='+('\nMainPID=0' if n.endswith('.service') else '') for n in UNITS)
 def test_one_batch_keeps_fixed_unit_metadata_and_socket_shape(self):
  from api import source_status as s
  from api.setup_preflight import UNITS
  from types import SimpleNamespace
  with patch('subprocess.run',return_value=SimpleNamespace(stdout=self.output())) as run,patch.object(s.time,'monotonic',return_value=10):
   values=s.unit_snapshot(14);self.assertEqual(set(values),set(UNITS));self.assertEqual(s.runtime_fields(values['hids-ssh-runtime.service'])['MainPID'],0);self.assertNotIn('MainPID',values['hids-ssh-backend.socket']);self.assertEqual(set(s.unit_fields(values)['hids-journal.service']),{'LoadState','ActiveState','FragmentPath','DropInPaths'});self.assertEqual(run.call_count,1);self.assertLessEqual(run.call_args.kwargs['timeout'],4)
 def test_foreign_duplicate_missing_and_oversize_batches_refused(self):
  from api import source_status as s
  from types import SimpleNamespace
  for raw in (self.output().replace('Id=auditd.service','Id=foreign.service'),self.output()+'\n\n'+self.output().split('\n\n')[0],self.output().split('\n\n',1)[1],self.output()+'x'*200000):
   with patch('subprocess.run',return_value=SimpleNamespace(stdout=raw)),patch.object(s.time,'monotonic',return_value=10):
    with self.assertRaises(Denied):s.unit_snapshot(14)
 def test_expired_batch_never_queries(self):
  from api import source_status as s
  with patch('subprocess.run') as run,patch.object(s.time,'monotonic',return_value=14):
   with self.assertRaises(Denied):s.unit_snapshot(14)
   run.assert_not_called()
 def test_unavailable_capture_publishes_only_unconfirmed(self):
  with patch.object(api.os,'getuid',return_value=0),patch.object(api.os,'geteuid',return_value=0),patch.object(api.time,'monotonic',return_value=10),patch.object(api,'collect',side_effect=TimeoutError()),patch.object(api,'publish') as publish:
   api.capture(str(uuid.uuid4()),started=10,checked_at=NOW,boot=BOOT,entry={},selected=['journal_auth']);self.assertTrue(all(publish.call_args.args[0]['snapshot'][k]=='unconfirmed' for k in api.FIELDS))

class CaptureOrderingTests(unittest.TestCase):
 def invoke(self,evidence_id):
  import contextlib
  from types import SimpleNamespace
  from api import source_status as status,setup_store,setup_manager,setup_preflight
  with patch.object(status.os,'getuid',return_value=0),patch.object(status.os,'geteuid',return_value=0),patch.object(status.time,'monotonic',return_value=10),patch.object(Path,'read_text',return_value=BOOT),patch.object(setup_store,'root_store',return_value=SimpleNamespace(load=lambda:dict(selected=[]))),patch.object(setup_manager,'Ownership',return_value=SimpleNamespace(load=lambda:dict(instances={}))),patch.object(setup_manager,'root_lock',return_value=contextlib.nullcontext()),patch.object(status,'unit_snapshot',side_effect=TimeoutError()),patch.object(setup_preflight,'facts',side_effect=TimeoutError()),patch.object(api,'capture') as probe:
   with self.assertRaises(TimeoutError):status.capture(str(uuid.uuid4()),evidence_id)
   return probe
 def test_opt_in_probe_is_attempted_before_broader_metadata_failure(self):
  probe=self.invoke(str(uuid.uuid4()));probe.assert_called_once();self.assertEqual(probe.call_args.kwargs['started'],10);self.assertEqual(probe.call_args.kwargs['selected'],[])
 def test_original_mode_never_invokes_new_producer(self):self.invoke(None).assert_not_called()
