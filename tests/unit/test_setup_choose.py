"""Guided terminal consent and lock boundaries; no real sources or choice writes."""
import contextlib
import io
import unittest
from unittest.mock import Mock,patch
from api import sources_cli as cli
from api.setup_contract import clone,Denied
from test_setup import fixture

class ChooseTests(unittest.TestCase):
 def setUp(self):
  self.view=fixture();self.current=clone(self.view['confirmed']);self.owned=dict(instances={});self.depth=0
  for source in self.view['sources']:
   source['preflight']='eligible' if source['id']=='proc_lifecycle' else 'blocked'
  next(s for s in self.view['sources'] if s['id']=='audit_exec')['checks']['hids_collection']='inactive'
 def run_choice(self,answers,*,failure=None,capacity=True,state='initialized_delivery_unproven'):
  self.store=Mock();self.store.load.return_value=self.current
  if not capacity:self.store.require_capacity.side_effect=Denied()
  self.manager=Mock()
  def confirm(draft):
   self.assertEqual(self.depth,1)
   if failure:raise failure
   return dict(confirmed=dict(self.current,revision=self.current['revision']+1,selected=draft['selected']),states={s:state for s in draft['selected']})
  self.manager.confirm.side_effect=confirm
  @contextlib.contextmanager
  def lock():
   self.depth+=1
   try:yield
   finally:self.depth-=1
  values=iter(answers)
  def answer(prompt):self.assertEqual(self.depth,0,'human prompt holds source lock');return next(values)
  out=io.StringIO()
  with contextlib.redirect_stdout(out),patch('api.setup_manager.root_lock',lock),patch('api.setup_store.root_store',return_value=self.store),patch('api.setup_preflight.assess',return_value=self.view),patch('api.setup_manager.Ownership') as ownership,patch('api.setup_manager.manager',return_value=self.manager),patch('builtins.input',side_effect=answer) as ask:
   ownership.return_value.load.return_value=self.owned
   result=cli.choose_sources()
  return result,ask,out.getvalue()
 def test_fixed_choices_reject_injection_duplicates_and_unavailable(self):
  self.assertEqual(cli.source_choices('1',{'proc_lifecycle'}),['proc_lifecycle'])
  self.assertEqual(cli.source_choices('none',set()),[])
  self.assertEqual(cli.source_choices('2,1',{'proc_lifecycle','audit_exec'}),['audit_exec','proc_lifecycle'])
  for value in ('1,1','0','4','1,2,3,1','1;id','process','none,1','1, 2','2','3',''):
   with self.subTest(value=value),self.assertRaises(Denied):cli.source_choices(value,{'proc_lifecycle'})
 def test_initial_or_final_cancel_never_confirms(self):
  for answers in ([''],['cancel'],['1','CANCEL'],['none','START']):
   with self.subTest(answers=answers):
    result,ask,out=self.run_choice(answers);self.assertEqual(result,0);self.manager.confirm.assert_not_called();self.store.save.assert_not_called()
 def test_invalid_and_disabled_input_never_reaches_confirmation(self):
  for value in ('2','1,1','1;id'):
   result,ask,out=self.run_choice([value]);self.assertEqual(result,1);self.assertEqual(ask.call_count,1);self.manager.confirm.assert_not_called()
 def test_capacity_and_unknown_ownership_refuse_before_prompt(self):
  result,ask,out=self.run_choice([],capacity=False);self.assertEqual(result,1);ask.assert_not_called();self.manager.confirm.assert_not_called()
  self.owned=dict(instances=dict(proc_lifecycle=dict(state='stop_unconfirmed')))
  result,ask,out=self.run_choice([]);self.assertEqual(result,1);ask.assert_not_called();self.manager.confirm.assert_not_called()
 def test_failed_instance_requires_scoped_cleanup_before_any_choice(self):
  self.owned=dict(instances=dict(proc_lifecycle=dict(state='initialization_failed')))
  result,ask,out=self.run_choice([]);self.assertEqual(result,1);ask.assert_not_called();self.manager.confirm.assert_not_called()
 def test_full_history_and_unconfirmed_components_refuse_before_prompt(self):
  self.current.update(version=2,revision=1024)
  result,ask,out=self.run_choice([]);self.assertEqual(result,1);ask.assert_not_called()
  self.current.update(version=1,revision=0);next(s for s in self.view['sources'] if s['id']=='audit_exec')['checks']['hids_collection']='active'
  result,ask,out=self.run_choice([]);self.assertEqual(result,1);ask.assert_not_called()
 def test_explicit_start_uses_original_review_and_fresh_manager_check(self):
  result,ask,out=self.run_choice(['1','START']);self.assertEqual(result,0)
  self.manager.confirm.assert_called_once_with(dict(assessment_id=self.view['assessment_id'],fingerprint=self.view['fingerprint'],confirmed=self.current,selected=['proc_lifecycle']))
  self.assertIn('event delivery unconfirmed',out);self.manager.stop.assert_not_called();self.store.save.assert_not_called()
 def test_empty_choices_require_save_none_and_never_call_stop(self):
  result,ask,out=self.run_choice(['none','SAVE NONE']);self.assertEqual(result,0);self.assertEqual(self.manager.confirm.call_args.args[0]['selected'],[]);self.assertIn('No source initialized',out);self.manager.stop.assert_not_called()
 def test_changed_metadata_or_revision_refuses_without_retry(self):
  with self.assertRaises(Denied):self.run_choice(['1','START'],failure=Denied())
  self.manager.confirm.assert_called_once();self.manager.stop.assert_not_called()
 def test_failed_or_unconfirmed_initialization_is_not_reported_as_success(self):
  for state in ('initialization_failed','initialization_unconfirmed'):
   result,ask,out=self.run_choice(['1','START'],state=state);self.assertEqual(result,1);self.assertIn('check source status',out);self.manager.confirm.assert_called_once();self.manager.stop.assert_not_called()
 def test_confirmed_flow_uses_actual_store_and_manager_with_fixture_adapter(self):
  import tempfile,os
  from pathlib import Path
  from api.setup_store import _Store
  from api.setup_manager import _Manager
  from test_setup import MemoryOwnership,FakeAdapter
  with tempfile.TemporaryDirectory() as directory:
   path=Path(directory).resolve();path.chmod(0o750);store=_Store(path,os.geteuid(),os.getegid());owned=MemoryOwnership();adapter=FakeAdapter()
   view=fixture(record=store.load())
   for source in view['sources']:
    source['preflight']='eligible' if source['id']=='proc_lifecycle' else 'blocked'
   next(s for s in view['sources'] if s['id']=='audit_exec')['checks']['hids_collection']='inactive'
   manager=_Manager(store,owned,lambda _:view,{'proc_lifecycle':adapter})
   with contextlib.redirect_stdout(io.StringIO()),patch('api.setup_manager.root_lock',contextlib.nullcontext),patch('api.setup_store.root_store',return_value=store),patch('api.setup_preflight.assess',return_value=view),patch('api.setup_manager.Ownership',return_value=owned),patch('api.setup_manager.manager',return_value=manager),patch('builtins.input',side_effect=['1','START']):self.assertEqual(cli.choose_sources(),0)
   self.assertEqual(store.load()['selected'],['proc_lifecycle']);self.assertEqual(adapter.calls,['start']);self.assertEqual(owned.load()['instances']['proc_lifecycle']['state'],'initialized_delivery_unproven')
 def test_saved_ineligible_choices_are_explicitly_removed_only_after_consent(self):
  self.current['selected']=['audit_exec']
  result,ask,out=self.run_choice(['none','SAVE NONE']);self.assertEqual(result,0);self.assertIn('Saved choices: Audit execution',out);self.assertIn('Will remove from saved choices: Audit execution',out)

if __name__=='__main__':unittest.main()
