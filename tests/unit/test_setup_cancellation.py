from contextlib import nullcontext
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from api.setup_manager import ProcessAdapter
from api.pilot_sessions import Denied
from engine.ingestion import process_control as p

ENTRY=dict(source='11111111-1111-4111-8111-111111111111',activation='22222222-2222-4222-8222-222222222222',generation='33333333-3333-4333-8333-333333333333',state='stop_unconfirmed')

class CancellationTests(unittest.TestCase):
 def exercise(self,foreign=False,active=False,expired=False):
  with tempfile.TemporaryDirectory() as directory:
   root=Path(directory).resolve();grant=root/'next-start.json'
   value=dict(version=1,source_id=ENTRY['source'],activation_id='foreign' if foreign else ENTRY['activation'],generation=ENTRY['generation'],expires=1 if expired else 1000000000)
   raw=json.dumps(value).encode();grant.write_bytes(raw)
   adapter=ProcessAdapter()
   with patch.object(adapter,'owner_lock',return_value=nullcontext()),patch.object(p,'RUNTIME',root),patch.object(p,'GRANT',grant),patch.object(p,'trusted',side_effect=lambda path,*args:Path(path).read_bytes()),patch('api.setup_manager.setup_preflight.unit',return_value={'ActiveState':'active' if active else 'inactive'}),patch('api.setup_manager.subprocess.run') as command:
    if foreign:
     with self.assertRaises(Denied):adapter.cancel_pending(ENTRY)
    else:self.assertEqual(adapter.cancel_pending(ENTRY),not active)
    command.assert_not_called()
   if foreign:self.assertEqual(grant.read_bytes(),raw)
   else:self.assertFalse(grant.exists())
 def test_exact_unconsumed_grant_revoked_without_status(self):self.exercise()
 def test_expired_exact_grant_can_be_revoked(self):self.exercise(expired=True)
 def test_foreign_grant_preserved(self):self.exercise(foreign=True)
 def test_unknown_active_component_does_not_retain_grant_or_confirm_stop(self):self.exercise(active=True)
 def test_legacy_active_status_never_signals_runtime(self):
  adapter=ProcessAdapter();state=dict(ENTRY,version=1,backend_exit=None,collector_exit=None)
  with patch.object(adapter,'cancel_pending',return_value=False),patch.object(p,'trusted',return_value=json.dumps(state).encode()),patch.object(p,'runtime_scope',return_value=dict(ActiveState='active',MainPID=123,InvocationID='a'*32)),patch('api.setup_manager.os.pidfd_open',create=True) as open_pid:
   with self.assertRaises(Denied):adapter.stop(ENTRY)
   open_pid.assert_not_called()
 def test_foreign_live_invocation_never_signalled(self):
  adapter=ProcessAdapter();state=dict(ENTRY,version=2,runtime_pid=123,runtime_invocation='a'*32)
  with patch.object(adapter,'cancel_pending',return_value=False),patch.object(p,'trusted',return_value=json.dumps(state).encode()),patch.object(p,'runtime_scope',return_value=dict(ActiveState='active',MainPID=123,InvocationID='b'*32)),patch('api.setup_manager.os.pidfd_open',create=True) as open_pid:
   with self.assertRaises(Denied):adapter.stop(ENTRY)
   open_pid.assert_not_called()
 def test_unknown_leftover_parts_never_stopped(self):
  adapter=ProcessAdapter();state=dict(ENTRY,version=2,state='stopped',forced=False)
  with patch.object(adapter,'cancel_pending',return_value=False),patch.object(adapter,'owner_lock',return_value=nullcontext()),patch.object(p,'trusted',return_value=json.dumps(state).encode()),patch.object(p,'runtime_scope',return_value=dict(ActiveState='inactive',MainPID=0,InvocationID='a'*32)),patch('api.setup_manager.setup_preflight.unit',return_value={'ActiveState':'active'}),patch('api.setup_manager.subprocess.run') as command:
   with self.assertRaises(Denied):adapter.stop(ENTRY)
   command.assert_not_called()

class FailedExitedStopTests(unittest.TestCase):
 def exercise(self,*,foreign=False,live_part=False,forced=False,part_pid=0,legacy=False,foreign_part=False):
  adapter=ProcessAdapter();state=dict(ENTRY,version=2 if legacy else 3,part_invocations={p.PARTS[0]:'c'*32},state='failed',forced=forced,runtime_pid=123,runtime_invocation='a'*32,collector_exit=1,backend_exit=0)
  scope=dict(ActiveState='failed',MainPID=0,InvocationID=('b' if foreign else 'a')*32);reset=[]
  def unit(name):return dict(ActiveState=('active' if live_part else 'failed') if name==p.PARTS[0] and name not in reset else 'inactive')
  def command(args,**kwargs):reset.extend(args[2:])
  with patch.object(adapter,'cancel_pending',return_value=False),patch.object(adapter,'owner_lock',return_value=nullcontext()),patch.object(p,'trusted',return_value=json.dumps(state).encode()),patch.object(p,'runtime_scope',return_value=scope),patch.object(p,'part_scope',return_value=dict(ActiveState='failed',MainPID=part_pid,InvocationID=('d' if foreign_part else 'c')*32)),patch('api.setup_manager.setup_preflight.unit',side_effect=unit),patch('api.setup_manager.subprocess.run',side_effect=command):
   if foreign or live_part or part_pid or legacy or foreign_part:
    with self.assertRaises(Denied):adapter.stop(ENTRY)
    self.assertEqual(reset,[])
   else:
    self.assertEqual(adapter.stop(ENTRY),not forced)
    self.assertIn(p.PARTS[0],reset);self.assertIn(p.UNIT,reset)
    self.assertEqual(state['collector_exit'],1);self.assertEqual(state['state'],'failed')
 def test_exited_failed_part_can_be_acknowledged_without_hiding_failure(self):self.exercise()
 def test_foreign_runtime_failure_never_acknowledged(self):self.exercise(foreign=True)
 def test_running_part_never_stopped_or_acknowledged(self):self.exercise(live_part=True)
 def test_foreign_failed_child_never_acknowledged(self):self.exercise(foreign_part=True)
 def test_nonzero_part_pid_never_acknowledged(self):self.exercise(part_pid=45)
 def test_legacy_unbound_failure_never_acknowledged(self):self.exercise(legacy=True)
 def test_forced_stop_still_unconfirmed(self):self.exercise(forced=True)

class StatusCompatibility(unittest.TestCase):
 def test_typed_v3_and_legacy_v2_presentation(self):
  from api.sources_cli import process_runtime
  owned=dict(instances={'proc_lifecycle':ENTRY})
  value=dict(ENTRY,version=3,state='failed',runtime_pid=123,runtime_invocation='a'*32,collector_exit=1,backend_exit=0,forced=False,part_invocations={p.PARTS[0]:'c'*32})
  for version in (3,2):
   value['version']=version
   if version==2:value.pop('part_invocations')
   with patch.object(p,'trusted',return_value=json.dumps(value).encode()):
    answer=process_runtime(owned);self.assertTrue(answer['available']);self.assertEqual(answer['collector_exit'],1)
 def test_invalid_v3_part_witness_not_presented_as_valid(self):
  from api.sources_cli import process_runtime
  value=dict(ENTRY,version=3,state='failed',runtime_pid=123,runtime_invocation='a'*32,collector_exit=1,backend_exit=0,part_invocations={'foreign.service':'c'*32})
  with patch.object(p,'trusted',return_value=json.dumps(value).encode()):self.assertFalse(process_runtime(dict(instances={'proc_lifecycle':ENTRY}))['available'])

class PartWitnessCapture(unittest.TestCase):
 def test_socket_witness_does_not_require_a_service_pid(self):
  state=dict(part_invocations={})
  with patch.object(p,'system',return_value='c'*32) as query:
   p.remember_part(state,p.PARTS[2])
  self.assertEqual(state['part_invocations'],{p.PARTS[2]:'c'*32})
  query.assert_called_once_with('show',p.PARTS[2],'-p','InvocationID','--value')

if __name__=='__main__':unittest.main()
