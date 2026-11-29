"""Managed SSH real SQLite resource failures with private synthetic records."""
import copy
import hashlib
import json
from pathlib import Path
import sqlite3
import unittest
from engine.database.ssh_store import MAX_BYTES
from api.ssh_view import _load
import test_ssh_integration as fixture
event=fixture.event
selection=fixture.selection
NOW='2026-11-15T00:00:00.000000Z'
class SshResourceTests(unittest.TestCase):
    setUp=fixture.SshStorageTests.setUp
    tearDown=fixture.SshStorageTests.tearDown
    def anchor(self):self.store.boundary(self.e['source_id'],self.e['activation_id'],'boundary',NOW,NOW)
    def test_full_main_database_rolls_back_without_losing_old_record(self):
        self.anchor();self.store.put(self.e,NOW);before=self.store.conn.execute('SELECT canonical FROM dispositions').fetchall()
        self.store.conn.execute('PRAGMA max_page_count=16')
        large=event('large');large['expected_revision']=1;large['fields']['MESSAGE']='\x01'*4096
        with self.assertRaises(sqlite3.OperationalError):self.store.put(large,NOW)
        self.assertEqual(self.store.conn.execute('SELECT canonical FROM dispositions').fetchall(),before)
    def test_readonly_transaction_cannot_advance_checkpoint(self):
        self.anchor();before=self.store.progress(self.e['source_id'],self.e['activation_id'])
        self.store.conn.execute('PRAGMA query_only=ON')
        with self.assertRaises(sqlite3.OperationalError):self.store.put(self.e,NOW)
        self.assertEqual(self.store.progress(self.e['source_id'],self.e['activation_id']),before)
    def test_writer_contention_has_no_commit_or_acknowledgment(self):
        self.anchor();other=sqlite3.connect(self.path);other.execute('BEGIN IMMEDIATE')
        try:
            with self.assertRaises(sqlite3.OperationalError):self.store.put(self.e,NOW)
            self.assertEqual(self.store.conn.execute('SELECT count(*) FROM dispositions').fetchone()[0],0)
        finally:other.rollback();other.close()
    def test_hundred_large_valid_records_fit_and_remain_readable(self):
        self.anchor();peak=0
        for index in range(100):
            e=event(str(index).zfill(3)+'x'*509);e['expected_revision']=index;e['fields']['MESSAGE']='\x01'*4096;e['fields']['_SYSTEMD_UNIT']='\x02'*256
            self.store.put(e,NOW)
            size=sum(p.stat().st_size for p in self.path.parent.iterdir());peak=max(peak,size)
        self.assertLess(peak,MAX_BYTES);self.assertLessEqual(self.store.conn.execute('PRAGMA page_count').fetchone()[0],4096)
        before=self.store.conn.execute('SELECT event_id,canonical FROM dispositions ORDER BY event_id').fetchall()
        e=event('over-cap');e['expected_revision']=100
        with self.assertRaises(sqlite3.OperationalError):self.store.put(e,NOW)
        self.assertEqual(self.store.failure_reason,'record_capacity');self.assertEqual(self.store.conn.execute('SELECT event_id,canonical FROM dispositions ORDER BY event_id').fetchall(),before)
        info=self.path.stat();view=_load(self.path,selection(self.e),[info.st_dev,info.st_ino]);self.assertEqual(view.summary()['counts']['events'],100)
