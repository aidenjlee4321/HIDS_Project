import copy
from pathlib import Path
import sqlite3
import signal
import subprocess
import sys
import tempfile
import unittest
import uuid
from engine.database.context_store import Store, MIN_FREE, WRITE_RESERVE
from engine.ingestion import context_contract as c
from tests.unit.test_context_contract import sample, source


@unittest.skipUnless(sys.platform=='linux', 'WAL staging acceptance requires the supported Linux SQLite runtime')
class ContextStore(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.path=Path(self.temp.name).resolve()/'store.sqlite'
        self.allowed=True

    def tearDown(self): self.temp.cleanup()

    def authorize(self):
        if not self.allowed: raise PermissionError('revoked')

    def store(self, **kw):
        return Store(self.path,source(),authorize=self.authorize,mode='synthetic',**kw)

    def test_idempotency_conflicts_capacity_and_no_resampling(self):
        db=self.store(max_rows=1)
        try:
            value=sample(); self.assertEqual(db.put(value),('stored',1))
            self.assertEqual(db.put(copy.deepcopy(value)),('duplicate',1))
            value['fields']['real_uid']['value']=99
            with self.assertRaises(c.c.Invalid): db.put(value)
            value=sample(); value['sample_id']=str(uuid.uuid4()); value['cause']['event_id']=str(uuid.uuid4())
            with self.assertRaises(c.c.Invalid): db.put(value)
            self.assertEqual(db.db.execute('SELECT count(*) FROM context_samples').fetchone(),(1,))
        finally: db.close()

    def test_revocation_at_transaction_and_precommit(self):
        def revoke(point):
            if point=='before_commit':self.allowed=False
        db=self.store(fault=revoke)
        try:
            with self.assertRaises(PermissionError):db.put(sample())
            self.assertFalse(db.db.in_transaction)
            self.assertEqual(db.db.execute('SELECT count(*) FROM context_samples').fetchone(),(0,))
        finally:db.close()
        self.allowed=True; db=self.store(); db.put(sample()); self.allowed=False
        try:
            with self.assertRaises(PermissionError):db.put(sample())
            with self.assertRaises(PermissionError):db.committed(sample())
        finally:db.close()

    def test_initialization_fault_recovery_and_authority(self):
        for point in ('init_after_schema','init_before_commit','init_after_commit','init_before_publish','init_after_publish'):
            with self.subTest(point=point), tempfile.TemporaryDirectory() as directory:
                self.path=Path(directory).resolve()/'store.sqlite'
                def fault(stage):
                    if stage==point:raise OSError('controlled fault')
                with self.assertRaises(OSError):self.store(fault=fault)
                db=self.store()
                self.assertEqual(db.db.execute('SELECT count(*) FROM context_samples').fetchone(),(0,))
                db.close()
        with tempfile.TemporaryDirectory() as directory:
            self.path=Path(directory).resolve()/'store.sqlite'
            def fault(stage):
                if stage=='init_before_publish':self.allowed=False
            with self.assertRaises(PermissionError):self.store(fault=fault)
            self.assertFalse(self.path.exists())
            self.assertTrue(Path(str(self.path)+'.initializing').exists())

    def test_unknown_files_and_staged_data_are_preserved(self):
        unknown=self.path.parent/'unknown'; unknown.write_bytes(b'keep'); unknown.chmod(0o600)
        with self.assertRaises(c.c.Invalid):self.store()
        self.assertEqual(unknown.read_bytes(),b'keep')
        with tempfile.TemporaryDirectory() as directory:
            self.path=Path(directory).resolve()/'store.sqlite'; stage=Path(str(self.path)+'.initializing')
            db=sqlite3.connect(stage); db.execute('CREATE TABLE foreign_data (v)');db.execute('INSERT INTO foreign_data VALUES (17)');db.commit();db.close();stage.chmod(0o600)
            before=stage.read_bytes()
            with self.assertRaises(c.c.Invalid):self.store()
            self.assertEqual(stage.read_bytes(),before);self.assertFalse(self.path.exists())

    def test_low_space_and_postcommit_resolution(self):
        free=[MIN_FREE+WRITE_RESERVE+1024*1024]
        def fault(stage):
            if stage=='before_commit':free[0]=0
        db=self.store(space=lambda:free[0],fault=fault)
        try:
            with self.assertRaises(c.c.Invalid):db.put(sample())
            self.assertEqual(db.db.execute('SELECT count(*) FROM context_samples').fetchone(),(0,))
        finally:db.close()

        free[0]=MIN_FREE+WRITE_RESERVE+1024*1024
        def after(stage):
            if stage=='after_commit':raise OSError('after successful commit')
        db=self.store(fault=after)
        try:
            with self.assertRaises(OSError):db.put(sample())
            self.assertEqual(db.committed(sample()),1)
        finally:db.close()
        db=self.store()
        try:
            self.assertIsNone(db.committed(sample()))
            self.assertEqual(db.put(sample()),('duplicate',1))
        finally:db.close()

    def test_interleaving_duplicate_is_rechecked_under_write_lock(self):
        first=self.store();second=self.store();ran=[False]
        def interleave(stage):
            if stage=='before_transaction' and not ran[0]:
                ran[0]=True;self.assertEqual(second.put(sample()),('stored',1))
        first.fault=interleave
        try:
            self.assertEqual(first.put(sample()),('duplicate',1))
            self.assertEqual(first.db.execute('SELECT count(*) FROM context_samples').fetchone(),(1,))
        finally:first.close();second.close()

    def test_actual_sqlite_full_never_claims_uncommitted_success(self):
        db=self.store();value=sample();value['fields']['executable']['value']=c.executable_value(b'x'*4095)
        # Tighten only this disposable connection to force SQLite's real FULL
        # path quickly; production remains 4,096 pages and the ordinary quota.
        db.db.execute('PRAGMA max_page_count=16');stored=[];failed=None
        try:
            for _ in range(30):
                value['sample_id']=str(uuid.uuid4())
                try:db.put(copy.deepcopy(value));stored.append(value['sample_id'])
                except sqlite3.OperationalError as exc:
                    self.assertEqual(exc.sqlite_errorcode,sqlite3.SQLITE_FULL);failed=copy.deepcopy(value);break
            self.assertIsNotNone(failed);self.assertTrue(stored);self.assertIsNone(db.committed(failed))
            self.assertEqual(db.db.execute('SELECT count(*) FROM context_samples').fetchone()[0],len(stored))
            self.assertEqual(db.db.execute('PRAGMA integrity_check').fetchone(),('ok',))
        finally:db.close()
        db=self.store()
        try:self.assertEqual(db.db.execute('SELECT count(*) FROM context_samples').fetchone()[0],len(stored))
        finally:db.close()

    def test_actual_sigkill_initialization_and_commit_recovery(self):
        code='''import os,signal,sys
from engine.database.context_store import Store
from tests.unit.test_context_contract import source,sample
point=sys.argv[2]
def fault(stage):
 if stage==point:os.kill(os.getpid(),signal.SIGKILL)
db=Store(sys.argv[1],source(),mode="synthetic",authorize=lambda:None,fault=fault)
db.put(sample());raise SystemExit(3)
'''
        for point in ('init_after_schema','init_before_commit','init_after_commit','init_before_publish','init_after_publish','before_insert','before_commit','after_commit'):
            with self.subTest(point=point),tempfile.TemporaryDirectory() as directory:
                path=Path(directory).resolve()/'store.sqlite'
                result=subprocess.run([sys.executable,'-B','-c',code,str(path),point],capture_output=True,timeout=10)
                self.assertEqual(result.returncode,-signal.SIGKILL,result.stderr)
                db=Store(path,source(),mode='synthetic',authorize=lambda:None)
                try:
                    self.assertEqual(db.db.execute('SELECT count(*) FROM context_samples').fetchone(),(1 if point=='after_commit' else 0,))
                    self.assertEqual(db.put(sample())[0],'duplicate' if point=='after_commit' else 'stored')
                    self.assertEqual(db.db.execute('PRAGMA integrity_check').fetchone(),('ok',))
                finally:db.close()


if __name__=='__main__':unittest.main()
