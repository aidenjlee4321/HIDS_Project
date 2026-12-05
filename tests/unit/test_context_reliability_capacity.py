import hashlib
import importlib.util
from pathlib import Path
import sqlite3
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1]/'integration/context_reliability_ubuntu.py'
spec = importlib.util.spec_from_file_location('reliability_capacity_runner', SCRIPT)
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class ReliabilityCapacity(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name).resolve()/'store.sqlite'

    def tearDown(self):
        self.temp.cleanup()

    def database(self):
        db = sqlite3.connect(self.path)
        db.execute('PRAGMA page_size=4096')
        db.execute('CREATE TABLE records (payload BLOB)')
        db.commit()
        return db

    def test_exhausted_real_database_refused_while_row_reserve_still_fits(self):
        # Exercise SQLite's actual fixed page ceiling, rather than mocking its
        # counters. This reproduces the independent limit seen in the lab.
        db = self.database()
        db.execute('PRAGMA max_page_count=4096')
        # Populate most of the real file with one durable transaction, then
        # commit individual boundary inserts. Thousands of fsyncs would slow
        # every future unit run without adding coverage of the page limit.
        db.executemany('INSERT INTO records VALUES (zeroblob(4000))',[()] * 4000)
        db.commit()
        count = 4000
        try:
            while True:
                db.execute('INSERT INTO records VALUES (zeroblob(4000))')
                db.commit()
                count += 1
        except sqlite3.OperationalError as exc:
            self.assertIn('full', str(exc))
        finally:
            db.close()
        before = hashlib.sha256(self.path.read_bytes()).hexdigest()
        metrics = runner.store_capacity('process', path=self.path)
        self.assertEqual(metrics['page_count'],4096)
        self.assertEqual(metrics['available_pages'],0)
        self.assertLessEqual(count+1024,10000)
        self.assertFalse(runner.capacity_headroom({'process':count,'context':0},
                         {'process':metrics,'context':dict(metrics,available_pages=4094)},1))
        self.assertEqual(hashlib.sha256(self.path.read_bytes()).hexdigest(),before)

    def test_read_only_metrics_leave_bytes_modes_and_inventory_unchanged(self):
        self.database().close()
        before = (self.path.read_bytes(),self.path.stat().st_mode,sorted(p.name for p in self.path.parent.iterdir()))
        for kind in ('context','process'):
            value = runner.store_capacity(kind,path=self.path)
            self.assertEqual(value['page_size'],4096)
            self.assertGreater(value['available_pages'],0)
            self.assertEqual(value['page_limit'],4096)
        after = (self.path.read_bytes(),self.path.stat().st_mode,sorted(p.name for p in self.path.parent.iterdir()))
        self.assertEqual(after,before)

    def test_missing_database_is_not_created(self):
        with self.assertRaises(sqlite3.OperationalError):runner.store_capacity('context',path=self.path)
        self.assertFalse(self.path.exists())

    def test_freelist_pages_count_as_existing_usable_budget(self):
        db = self.database()
        for _ in range(40):db.execute('INSERT INTO records VALUES (zeroblob(4000))')
        db.commit();db.execute('DELETE FROM records');db.commit();db.close()
        value = runner.store_capacity('context',path=self.path)
        self.assertGreater(value['freelist_count'],0)
        self.assertEqual(value['available_pages'],4096-value['page_count']+value['freelist_count'])

    def test_row_reserve_and_either_page_budget_independently_refuse(self):
        self.database().close()
        capacity = {k:runner.store_capacity(k,path=self.path) for k in ('context','process')}
        self.assertTrue(runner.capacity_headroom({'context':0,'process':0},capacity,10))
        self.assertTrue(runner.capacity_headroom({'context':8976,'process':8976},capacity,1))
        for kind in capacity:
            with self.subTest(kind=kind):
                rows = {'context':0,'process':0};rows[kind]=8977
                self.assertFalse(runner.capacity_headroom(rows,capacity,1))
                limited = {k:dict(v) for k,v in capacity.items()};limited[kind]['available_pages']=0
                self.assertFalse(runner.capacity_headroom({'context':0,'process':0},limited,1))

    def test_unexpected_page_size_refused_without_rewriting(self):
        db = sqlite3.connect(self.path);db.execute('PRAGMA page_size=1024')
        db.execute('CREATE TABLE records (payload BLOB)');db.commit();db.close()
        before = self.path.read_bytes()
        with self.assertRaises(AssertionError):runner.store_capacity('process',path=self.path)
        self.assertEqual(self.path.read_bytes(),before)


if __name__ == '__main__':unittest.main()
