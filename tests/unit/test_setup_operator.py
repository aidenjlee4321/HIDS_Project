"""Operator access, fixed dispatch and pre-consent refusal regressions."""
import contextlib
import copy
import io
import sys
import unittest
from unittest.mock import patch,Mock
from api import operator_menu as menu,sources_cli as cli
from test_setup import fixture

class OperatorTests(unittest.TestCase):
 def run_menu(self,choices,**changes):
  with contextlib.ExitStack() as stack:
   stack.enter_context(contextlib.redirect_stdout(io.StringIO()));stack.enter_context(contextlib.redirect_stderr(io.StringIO()))
   for target,value in [('sys.argv',['hids-menu']),('os.getuid',1000),('os.geteuid',1000),('sys.stdin.isatty',True),('sys.stdout.isatty',True)]:
    value=changes.get(target,value)
    stack.enter_context(patch.object(menu.sys,'argv',value) if target=='sys.argv' else patch('api.operator_menu.'+target,return_value=value))
   stack.enter_context(patch('builtins.input',side_effect=choices))
   run=stack.enter_context(patch.object(menu.subprocess,'run',return_value=Mock(returncode=0)))
   rc=menu.main();return rc,run
 def test_untrusted_input_cannot_select_command(self):
  rc,run=self.run_menu(['1; touch /synthetic','--help','/bin/sh','0']);self.assertEqual(rc,0);run.assert_not_called()
 def test_root_setuid_extra_arguments_and_nonterminal_refused(self):
  for change in ({'os.getuid':0,'os.geteuid':0},{'os.geteuid':0},{'sys.argv':['hids-menu','1']},{'sys.stdin.isatty':False},{'sys.stdout.isatty':False}):
   rc,run=self.run_menu([],**change);self.assertEqual(rc,1);run.assert_not_called()
 def test_open_is_explicit_status_history_root_operation(self):
  rc,run=self.run_menu(['1','0']);self.assertEqual(rc,0)
  self.assertEqual(run.call_args.args[0],['/usr/bin/sudo','-p',menu.PROMPT,'--','/usr/bin/hids-dashboard','open','--recent-process','--retained-audit','--with-status','--temporary-browser-userns']);self.assertEqual(run.call_args.kwargs,{'check':False})
 def test_search_open_is_separate_fresh_root_operation(self):
  rc,run=self.run_menu(['8','0']);self.assertEqual(rc,0);self.assertIn('--with-search',run.call_args.args[0]);self.assertIn('--with-status',run.call_args.args[0])
 def test_source_actions_handoff_only_fixed_operations(self):
  for choice,op in [('2','overview'),('3','start-process'),('4','stop'),('6','archive-pending'),('7','choose')]:
   rc,run=self.run_menu([choice,'0']);self.assertEqual(rc,0);self.assertEqual(run.call_args.args[0][-2:],['/usr/bin/hids-sources',op]);self.assertNotIn('shell',run.call_args.kwargs)
 def test_information_quit_eof_and_interrupt_never_authorize(self):
  for choices,expected in [(['5','0'],0),([EOFError()],0),([KeyboardInterrupt()],130)]:
   rc,run=self.run_menu(choices);self.assertEqual(rc,expected);run.assert_not_called()

class SourceConsentTests(unittest.TestCase):
 def setUp(self):
  self.view=fixture();self.current=copy.deepcopy(self.view['confirmed']);self.owned={'instances':{}}
  proc=next(s for s in self.view['sources'] if s['id']=='proc_lifecycle');proc.update(preflight='eligible');proc['checks'].update(installed_runtime='present',hids_collection='inactive')
 def call(self,op,answer='cancel',no_room=False):
  with contextlib.ExitStack() as stack:
   out=stack.enter_context(contextlib.redirect_stdout(io.StringIO()));stack.enter_context(contextlib.redirect_stderr(io.StringIO()))
   for target,value in [('sys.argv',['hids-sources',op]),('os.getuid',0),('os.geteuid',0),('sys.stdin.isatty',True),('sys.stdout.isatty',True)]:
    stack.enter_context(patch.object(cli.sys,'argv',value) if target=='sys.argv' else patch('api.sources_cli.'+target,return_value=value))
   stack.enter_context(patch('api.setup_manager.root_lock',return_value=contextlib.nullcontext()))
   from api.pilot_sessions import Denied
   stack.enter_context(patch('api.setup_store.root_store',return_value=Mock(load=Mock(return_value=self.current),require_capacity=Mock(side_effect=Denied() if no_room else None))))
   stack.enter_context(patch('api.setup_preflight.assess',return_value=self.view))
   stack.enter_context(patch('api.setup_manager.Ownership',return_value=Mock(load=Mock(return_value=self.owned))))
   manager=Mock(confirm=Mock(return_value={'collecting':'initialization_reported'}),stop=Mock(return_value={'proc_lifecycle':'stopped'}));stack.enter_context(patch('api.setup_manager.manager',return_value=manager))
   ask=stack.enter_context(patch('builtins.input',return_value=answer))
   rc=cli.main();return rc,manager,ask,out.getvalue()
 def test_full_capacity_explained_before_confirmation(self):
  self.current.update(version=2,revision=1024);rc,m,ask,out=self.call('start-process','START');self.assertEqual(rc,1);ask.assert_not_called();m.confirm.assert_not_called();self.assertIn('full',out);self.assertIn('retained',out)
 def test_ineligible_or_unconfirmed_owner_refuses_before_consent(self):
  for state in ('ineligible','owned','unknown_components'):
   view=copy.deepcopy(self.view)
   if state=='ineligible':next(s for s in self.view['sources'] if s['id']=='proc_lifecycle')['preflight']='blocked'
   elif state=='owned':self.owned={'instances':{'proc_lifecycle':{'state':'stop_unconfirmed'}}}
   else:next(s for s in self.view['sources'] if s['id']=='audit_exec')['checks']['hids_collection']='active'
   rc,m,ask,_=self.call('start-process','START');self.assertEqual(rc,1);ask.assert_not_called();m.confirm.assert_not_called();self.view=view;self.owned={'instances':{}}
 def test_cancelled_start_never_mutates(self):
  rc,m,ask,_=self.call('start-process');self.assertEqual(rc,1);ask.assert_called_once();m.confirm.assert_not_called();m.stop.assert_not_called()
 def test_interrupted_write_capacity_refuses_before_consent(self):
  rc,m,ask,out=self.call('start-process','START',no_room=True);self.assertEqual(rc,1);ask.assert_not_called();m.confirm.assert_not_called();self.assertIn('interrupted write',out)
 def test_confirmed_start_reuses_manager_freshness_checks(self):
  rc,m,ask,_=self.call('start-process','START');self.assertEqual(rc,0);m.confirm.assert_called_once();draft=m.confirm.call_args.args[0];self.assertEqual(draft['fingerprint'],self.view['fingerprint']);self.assertEqual(draft['selected'],['proc_lifecycle']);m.stop.assert_not_called()
 def test_stop_remains_available_when_choices_full(self):
  self.current.update(version=2,revision=1024);rc,m,ask,_=self.call('stop','STOP');self.assertEqual(rc,0);ask.assert_called_once();m.stop.assert_called_once();m.confirm.assert_not_called()
 def test_legacy_start_and_stop_prompts_release_source_lock(self):
  for op in ('start-process','stop'):
   depth=[0]
   @contextlib.contextmanager
   def lock():
    depth[0]+=1
    try:yield
    finally:depth[0]-=1
   def ask(prompt):self.assertEqual(depth[0],0);return 'CANCEL'
   # Main's fixed root/terminal gate remains in force; only dependencies are fixtures.
   with patch('api.setup_manager.root_lock',lock),patch('builtins.input',side_effect=ask),patch.object(cli.os,'getuid',return_value=0),patch.object(cli.os,'geteuid',return_value=0),patch.object(cli.sys,'argv',['hids-sources',op]),patch.object(cli.sys.stdin,'isatty',return_value=True),patch.object(cli.sys.stdout,'isatty',return_value=True),patch('api.setup_store.root_store',return_value=Mock(load=Mock(return_value=self.current))),patch('api.setup_preflight.assess',return_value=self.view),patch('api.setup_manager.Ownership',return_value=Mock(load=Mock(return_value=self.owned))),contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):self.assertEqual(cli.main(),1)
 def test_overview_is_metadata_only_and_does_not_claim_delivery(self):
  rc,m,ask,out=self.call('overview');self.assertEqual(rc,0);ask.assert_not_called();m.confirm.assert_not_called();m.stop.assert_not_called();self.assertIn('Current event delivery is not confirmed',out);self.assertIn('Audit reader is not assessed',out);self.assertNotIn(self.view['fingerprint'],out)

if __name__=='__main__':unittest.main()


class EvidenceMenuTests(unittest.TestCase):
 run_menu=OperatorTests.run_menu
 def test_evidence_is_a_separate_fixed_authorized_mode(self):
  rc,run=self.run_menu(['12','0']);self.assertEqual(rc,0);args=run.call_args.args[0]
  self.assertIn('--with-status',args);self.assertIn('--with-ssh-evidence',args)
  for flag in ('--with-search','--with-ssh','--with-ssh-findings'):self.assertNotIn(flag,args)
