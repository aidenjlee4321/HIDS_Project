"""Synthetic archive integrity and in-run mutation checks for the lab baseline."""
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'integration'))
from lab_source_baseline import verify_archive,capture_live
from source_preservation import verify_prefixes,PreservationError

class ApprovedArchiveTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name).resolve();self.root.chmod(0o700);self.archive=self.root/'current-log-prefixes';self.archive.mkdir(mode=0o700);self.file=self.archive/'audit.log';self.file.write_bytes(b'accepted original');self.file.chmod(0o600);self.manifest=self.root/'accepted-baseline.json'
  self.value=dict(format='hids.lab.audit-baseline/1',archive_directory='current-log-prefixes',rows=[dict(name='audit.log',bytes=self.file.stat().st_size,sha256=hashlib.sha256(self.file.read_bytes()).hexdigest())]);self.write()
 def write(self):
  raw=json.dumps(self.value).encode();self.manifest.write_bytes(raw);self.manifest.chmod(0o600);self.digest=hashlib.sha256(raw).hexdigest()
 def check(self):return verify_archive(self.manifest,self.digest,owner=os.getuid())
 def rejected(self):
  with self.assertRaises((PreservationError,OSError)):self.check()
 def test_pinned_archive(self):self.assertEqual(len(self.check()['rows']),1)
 def test_manifest_mutation_refused(self):self.manifest.write_text('{}');self.rejected()
 def test_archive_mutation_refused(self):self.file.write_bytes(b'altered original!');self.rejected()
 def test_archive_appended_bytes_refused(self):
  with self.file.open('ab') as out:out.write(b'extra')
  self.rejected()
 def test_missing_archive_refused(self):self.file.unlink();self.rejected()
 def test_unsafe_archive_permissions_refused(self):self.file.chmod(0o644);self.rejected()
 def test_unsafe_parent_permissions_refused(self):self.archive.chmod(0o755);self.rejected()
 def test_symlink_refused(self):
  saved=self.root/'saved';self.file.rename(saved);self.file.symlink_to(saved);self.rejected()
 def test_hardlink_refused(self):os.link(self.file,self.root/'alias');self.rejected()
 def test_duplicate_rows_refused(self):self.value['rows']*=2;self.write();self.rejected()
 def test_path_escape_refused(self):self.value['rows'][0]['name']='../saved';self.write();self.rejected()
 def test_oversized_or_boolean_length_refused(self):
  for size in (True,64*1024*1024+1):
   self.value['rows'][0]['bytes']=size;self.write();self.rejected()
 def test_manifest_symlink_refused(self):
  saved=self.root/'saved';self.manifest.rename(saved);self.manifest.symlink_to(saved);self.rejected()

class LiveIntervalTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name).resolve();self.root.chmod(0o700);self.file=self.root/'audit.log';self.file.write_bytes(b'live original');self.file.chmod(0o600)
 def test_append_and_rename_preserve_original_prefix(self):
  rows=capture_live(self.root,owner=os.getuid());self.file.rename(self.root/'audit.log.1')
  with (self.root/'audit.log.1').open('ab') as out:out.write(b' later')
  self.file.write_bytes(b'new current');self.file.chmod(0o600);verify_prefixes(rows,owner=os.getuid())
 def test_live_mutation_never_falls_back_to_archive(self):
  rows=capture_live(self.root,owner=os.getuid());self.file.write_bytes(b'other content')
  with self.assertRaises(PreservationError):verify_prefixes(rows,owner=os.getuid())
 def test_lost_live_inode_refused(self):
  rows=capture_live(self.root,owner=os.getuid());self.file.rename(self.root/'outside_namespace');self.file.write_bytes(b'live original');self.file.chmod(0o600)
  with self.assertRaises(PreservationError):verify_prefixes(rows,owner=os.getuid())
 def test_empty_live_directory_refused(self):
  self.file.unlink()
  with self.assertRaises(PreservationError):capture_live(self.root,owner=os.getuid())

if __name__=='__main__':unittest.main()
