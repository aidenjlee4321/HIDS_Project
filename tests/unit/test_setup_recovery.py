"""Non-deleting interrupted-choice recovery and source-idle guards."""
import os
import contextlib
import io
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch,Mock
from api import setup_recovery as recovery
from api.setup_contract import Denied,MAX_PENDING
from api.setup_store import _Store
from test_setup_capacity import populate,hashes
from test_setup import fixture

class RecoveryTests(unittest.TestCase):
 def setUp(self):
  t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.root=Path(t.name).resolve();self.choices=self.root/'choices';self.choices.mkdir(mode=0o750);self.choices.chmod(0o750);self.archive=self.root/'archives';self.store=_Store(self.choices,os.getuid(),os.getgid());populate(self.choices,16)
  for n in range(MAX_PENDING):
   p=self.choices/('pending-'+format(n,'032x')+'.tmp');p.write_bytes(('interrupted '+str(n)).encode());p.chmod(0o600)
 def test_archive_retains_all_bytes_and_reopens_pending_capacity(self):
  before=hashes(self.choices);inodes={p.name:p.stat().st_ino for p in self.choices.glob('pending-*')}
  with self.assertRaises(Denied):self.store.require_capacity()
  result=recovery._archive(self.store,self.archive);self.assertEqual(result['archived'],16);self.store.require_capacity()
  job=Path(result['archive']);self.assertTrue((job/'manifest.json').is_file())
  for name,h in before.items():
   file=(job if name.startswith('pending-') else self.choices)/name
   self.assertEqual(recovery.digest(file),h)
   if name in inodes:self.assertEqual(file.stat().st_ino,inodes[name])
  self.assertEqual(self.store.save([],16)['revision'],17)
 def test_interruption_preserves_each_file_in_one_location_and_retry(self):
  before=hashes(self.choices)
  def fault(at):
   if at=='after_archive_move':raise OSError('simulated interruption')
  with self.assertRaises(OSError):recovery._archive(self.store,self.archive,fault=fault)
  for name,h in before.items():
   matches=list(self.choices.glob(name))+list(self.archive.glob('archive-*/'+name));self.assertEqual(len(matches),1);self.assertEqual(recovery.digest(matches[0]),h)
  self.assertEqual(self.store.load()['revision'],16);self.assertEqual(recovery._archive(self.store,self.archive)['archived'],15)
 def test_archive_capacity_or_unsafe_parent_never_prunes(self):
  self.archive.mkdir(mode=0o700)
  for n in range(recovery.MAX_ARCHIVES):(self.archive/('archive-'+format(n,'032x'))).mkdir(mode=0o700)
  before=hashes(self.choices)
  with self.assertRaises(Denied):recovery._archive(self.store,self.archive)
  self.assertEqual(hashes(self.choices),before);self.assertEqual(len(list(self.archive.iterdir())),16)
 def test_active_or_unconfirmed_source_refuses_recovery(self):
  view=fixture();recovery.idle(view,dict(instances={}))
  for state in ('active','unknown'):
   view['sources'][0]['checks']['hids_collection']=state
   with self.assertRaises(Denied):recovery.idle(view,dict(instances={}))
  view=fixture()
  with self.assertRaises(Denied):recovery.idle(view,dict(instances={'proc_lifecycle':dict(state='stop_unconfirmed')}))
 def test_no_pending_files_produce_no_archive_directory(self):
  result=recovery._archive(self.store,self.archive);empty_archive=self.root/'unused'
  self.assertEqual(recovery._archive(self.store,empty_archive)['archived'],0);self.assertFalse(empty_archive.exists())
 def test_cancel_or_changed_activity_never_reaches_archival(self):
  for answer,changed in [('CANCEL',False),('ARCHIVE',True)]:
   first=fixture();second=fixture()
   if changed:second['sources'][0]['checks']['hids_collection']='active'
   before=hashes(self.choices)
   with contextlib.ExitStack() as stack:
    stack.enter_context(contextlib.redirect_stdout(io.StringIO()));stack.enter_context(contextlib.redirect_stderr(io.StringIO()))
    for name in ('stdin','stdout'):stack.enter_context(patch('api.setup_recovery.sys.'+name+'.isatty',return_value=True))
    stack.enter_context(patch('api.setup_recovery.os.getuid',return_value=0));stack.enter_context(patch('api.setup_recovery.os.geteuid',return_value=0))
    stack.enter_context(patch('api.setup_manager.root_lock',return_value=contextlib.nullcontext()));stack.enter_context(patch('api.setup_store.root_store',return_value=self.store));stack.enter_context(patch('api.setup_manager.Ownership',return_value=Mock(load=Mock(return_value={'instances':{}}))))
    stack.enter_context(patch('api.setup_preflight.assess',side_effect=[first,second]));stack.enter_context(patch('builtins.input',return_value=answer));archive=stack.enter_context(patch.object(recovery,'_archive'))
    self.assertEqual(recovery.main(),1);archive.assert_not_called()
   self.assertEqual(hashes(self.choices),before)
 def test_ordinary_user_cannot_enter_recovery(self):
  with patch.object(recovery.os,'getuid',return_value=1000),patch.object(recovery,'_archive') as archive,contextlib.redirect_stderr(io.StringIO()):
   self.assertEqual(recovery.main(),1);archive.assert_not_called()

if __name__=='__main__':unittest.main()
