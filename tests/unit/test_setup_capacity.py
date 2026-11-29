"""Extended immutable history: compatibility, bounds, recovery and consent."""
import hashlib
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from api.setup_contract import *
from api.setup_store import _Store
from api.setup_manager import _Manager,Ownership,ownership_record
from test_setup import fixture,MemoryOwnership,FakeAdapter

def populate(path,count,*,padded=False):
 for n in range(1,count+1):
  value=dict(version=revision_version(n),revision=n,selected=[],registry_sha256=LEGACY_REGISTRY_HASH if n<=16 else REGISTRY_HASH)
  raw=canonical(value).encode();raw=raw+b' '*(RECORD_BYTES-len(raw)) if padded else raw
  p=path/f'selection-{n:04d}.json';p.write_bytes(raw);p.chmod(0o440)

def hashes(path):return {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in path.iterdir()}

class CapacityTests(unittest.TestCase):
 def setUp(self):
  t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);self.path=Path(t.name).resolve();self.path.chmod(0o750);self.store=_Store(self.path,os.getuid(),os.getgid())
 def test_sixteen_to_seventeen_preserves_every_legacy_byte(self):
  populate(self.path,16);before=hashes(self.path);value=self.store.save(['proc_lifecycle'],16)
  self.assertEqual(value['version'],2);self.assertEqual(self.store.load(),value)
  self.assertEqual(before,{p:hashes(self.path)[p] for p in before});self.assertEqual(value['registry_sha256'],REGISTRY_HASH)
 def test_old_records_and_empty_store_do_not_migrate_on_read(self):
  self.assertEqual(self.store.load()['version'],1);populate(self.path,8);before=hashes(self.path)
  self.assertEqual(self.store.load()['revision'],8);self.store.require_capacity();self.assertEqual(hashes(self.path),before)
  self.assertEqual(self.store.save([],8)['version'],1)
 def test_version_ranges_are_closed_and_not_coerced(self):
  for version,revision in [(True,1),(1,True),(1,17),(2,16),(2,0),(2,1025),(3,17),(2,17.0),('2',17)]:
   value=dict(version=version,revision=revision,selected=[],registry_sha256=REGISTRY_HASH)
   with self.assertRaises(Denied):selection_record(value)
   with self.assertRaises(Denied):ownership_record(dict(version=version,revision=revision,instances={}))
  for revision in (0,16,17,1024):
   version=revision_version(revision);selection_record(dict(version=version,revision=revision,selected=[],registry_sha256=REGISTRY_HASH));ownership_record(dict(version=version,revision=revision,instances={}))
 def test_padded_maximum_history_is_readable_and_full_not_pruned(self):
  populate(self.path,MAX_REVISIONS,padded=True);before=hashes(self.path)
  self.assertEqual(self.store.load()['revision'],MAX_REVISIONS)
  with self.assertRaises(Denied):self.store.require_capacity()
  with self.assertRaises(Denied):self.store.save([],MAX_REVISIONS)
  self.assertEqual(hashes(self.path),before)
 def test_pending_budget_reserves_room_before_creating_another_file(self):
  populate(self.path,16)
  for n in range(MAX_PENDING):
   p=self.path/('pending-'+format(n,'032x')+'.tmp');p.write_bytes(b'{interrupted');p.chmod(0o600)
  before=hashes(self.path);self.assertEqual(self.store.load()['revision'],16)
  with self.assertRaises(Denied):self.store.require_capacity()
  with self.assertRaises(Denied):self.store.save([],16)
  self.assertEqual(hashes(self.path),before)
 def test_readonly_pending_is_not_a_choice_and_unsafe_mode_refuses(self):
  p=self.path/('pending-'+'f'*32+'.tmp');p.write_bytes(b'{incomplete');p.chmod(0o440)
  self.assertEqual(self.store.load(),empty_record());self.store.save([],0);self.assertTrue(p.exists())
  p.chmod(0o640)
  with self.assertRaises(Denied):self.store.load()
 def test_holes_malformed_legacy_and_extra_entries_refuse(self):
  populate(self.path,17);p=self.path/'selection-0016.json';original=p.read_bytes();p.rename(self.path/'selection-0018.json')
  with self.assertRaises(Denied):self.store.load()
  (self.path/'selection-0018.json').rename(p)
  value=dict(version=1,revision=17,selected=[],registry_sha256=REGISTRY_HASH);invalid=self.path/'selection-0017.json';invalid.chmod(0o600);invalid.write_text(canonical(value));invalid.chmod(0o440)
  with self.assertRaises(Denied):self.store.load()
  self.assertEqual(p.read_bytes(),original)
 def test_boundary_fault_never_initializes_before_durable_selection(self):
  populate(self.path,16);before=hashes(self.path);view=fixture(record=self.store.load());adapter=FakeAdapter();owned=MemoryOwnership();manager=_Manager(self.store,owned,lambda _:clone(view),{'audit_exec':adapter})
  draft=dict(assessment_id=view['assessment_id'],fingerprint=view['fingerprint'],confirmed=view['confirmed'],selected=['audit_exec'])
  self.store.fault=lambda point:(_ for _ in ()).throw(OSError('simulated publish interruption')) if point=='after_publish' else None
  with self.assertRaises(OSError):manager.confirm(draft)
  self.assertEqual(self.store.load()['revision'],17);self.assertEqual(adapter.calls,[]);self.assertEqual({p:hashes(self.path)[p] for p in before},before)
  self.store.fault=lambda _:None;view=fixture(record=self.store.load());draft.update(confirmed=view['confirmed'],assessment_id=view['assessment_id'],fingerprint=view['fingerprint'])
  result=manager.confirm(draft);self.assertEqual(result['confirmed']['version'],2);self.assertEqual(owned.load()['version'],2);self.assertEqual(adapter.calls,['start'])
 def test_ownership_v2_roundtrip_and_invalid_writer_refusal(self):
  from api import setup_manager as m
  # File identity/mode are exercised as root on Linux. This ordinary-user seam
  # tests the version parser/writer without pretending the temporary UID is root.
  with patch.object(m,'RUNTIME',self.path),patch.object(m,'safe_read',side_effect=lambda path,*args:Path(path).read_bytes()):
   owned=Ownership();value=dict(version=2,revision=17,instances={});owned.write(value);self.assertEqual(owned.load(),value)
   before=(self.path/'owned.json').read_bytes()
   with self.assertRaises(Denied):owned.write(dict(version=1,revision=17,instances={}))
   self.assertEqual((self.path/'owned.json').read_bytes(),before)
   with patch.object(m.os,'write',return_value=0):
    with self.assertRaises(Denied):owned.write(dict(version=2,revision=18,instances={}))
   self.assertEqual((self.path/'owned.json').read_bytes(),before)
 def test_draft_contract_accepts_extended_revision_without_new_access(self):
  from api.setup_sessions import SetupSessions
  view=fixture(record=dict(version=2,revision=17,selected=[],registry_sha256=REGISTRY_HASH));state=SetupSessions(view);token=state.redeem(state.mint())
  ref=state.stage(token,dict(assessment_id=view['assessment_id'],confirmed_revision=17,selected=[]))['reference'];self.assertEqual(state.review(ref)['confirmed']['revision'],17)
 def test_ownership_retry_reuses_one_stage_and_preserves_legacy_temporary(self):
  from api import setup_manager as m
  legacy=self.path/('pending-'+'d'*32);legacy.write_bytes(b'old interrupted stage')
  with patch.object(m,'RUNTIME',self.path),patch.object(m,'safe_read',side_effect=lambda path,*args:Path(path).read_bytes()):
   owned=Ownership();old=dict(version=1,revision=16,instances={});owned.write(old);before=(self.path/'owned.json').read_bytes()
   owned.fault=lambda at:(_ for _ in ()).throw(OSError('interrupted')) if at=='after_owned_stage_sync' else None
   for _ in range(20):
    with self.assertRaises(OSError):owned.write(dict(version=2,revision=17,instances={}))
    self.assertEqual(owned.load(),old);self.assertEqual((self.path/'owned.json').read_bytes(),before)
   self.assertEqual(len(list(self.path.glob('owned-stage-*'))),1);self.assertEqual(legacy.read_bytes(),b'old interrupted stage')
   owned.fault=lambda _:None;owned.write(dict(version=2,revision=17,instances={}));self.assertEqual(owned.load()['revision'],17);self.assertFalse((self.path/'owned-stage-v1.pending').exists())
 def test_unsafe_ownership_stage_refuses_before_modification(self):
  from api import setup_manager as m
  with patch.object(m,'RUNTIME',self.path):
   stage=self.path/'owned-stage-v1.pending';stage.write_bytes(b'unsafe');stage.chmod(0o640)
   with self.assertRaises(Denied):Ownership().write(dict(version=1,revision=0,instances={}))
   self.assertEqual(stage.read_bytes(),b'unsafe');stage.unlink();stage.symlink_to(self.path/'missing')
   with self.assertRaises(OSError):Ownership().write(dict(version=1,revision=0,instances={}))
   self.assertFalse((self.path/'missing').exists());stage.unlink();os.mkfifo(stage,0o600)
   with self.assertRaises(OSError):Ownership().write(dict(version=1,revision=0,instances={}))
 def test_dangling_ownership_journal_is_not_an_empty_journal(self):
  from api import setup_manager as m
  with patch.object(m,'RUNTIME',self.path):
   self.assertEqual(Ownership().load(),dict(version=1,revision=0,instances={}))
   journal=self.path/'owned.json';journal.symlink_to(self.path/'missing')
   with self.assertRaises(Denied):Ownership().load()
   self.assertTrue(journal.is_symlink());self.assertFalse((self.path/'missing').exists())

if __name__=='__main__':unittest.main()
