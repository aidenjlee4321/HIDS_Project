"""Synthetic SSH privacy, storage, projection and old-scope boundary checks."""
import copy
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
from engine.database.ssh_store import ManagedStore,MAX_GAPS,MAX_ACTIVATIONS
from engine.ingestion import m2_contract as c
from api.ssh_view import SshView,_load
from api.history_view import ViewError
from api.setup_contract import ACCEPTED_REGISTRY_HASHES,LEGACY_REGISTRY_HASH,PROCESS_REGISTRY_HASH,REGISTRY_HASH

FIXTURE=Path(__file__).resolve().parents[1]/'fixtures/journal/ssh-event.json'

def event(cursor='synthetic-cursor-1'):
    value=json.loads(FIXTURE.read_text());value['cursor']=cursor;value['event_id']=c.event_id(value['source_id'],cursor);return value

def row(value,revision=1):
    return dict(event_id=value['event_id'],source=value['source_id'],cursor=value['cursor'],kind=value['message_type'],canonical=c.canonical(value),envelope=c.frame(value)[:-1].decode(),revision=revision,received_at='2026-11-15T00:00:00.000000Z',stored_at='2026-11-15T00:00:00.000000Z')

def selection(e):return [dict(source_id=e['source_id'],activation_id=e['activation_id'])]

class SshProjectionTests(unittest.TestCase):
    def test_worst_valid_detail_complete(self):
        e=event('\"'*512);e['fields']['MESSAGE']='\x01'*4096;e['fields']['_SYSTEMD_UNIT']='\x02'*256;e['fields']['_TRANSPORT']='\x03'*32;e['fields']['_PID']='2147483647';e['fields']['_UID']='4294967295';e['fields']['_GID']='4294967295';e['fields']['MESSAGE_ID']='f'*32;e['fields']['PRIORITY']='7';e['journal']['realtime_us']=e['journal']['monotonic_us']=str(2**64-1)
        view=SshView([row(e)],selection(e));key=hashlib.sha256(e['event_id'].encode()).hexdigest()
        value=view.detail('ssh',key);self.assertEqual(value['envelope'],e)
        self.assertLessEqual(len(json.dumps(value,ensure_ascii=True,separators=(',',':')).encode()),32768)
        self.assertEqual(view.page('ssh','session')['items'][0]['event_key'],key)
    def test_cursor_binds_session_view_and_family(self):
        e=event();rows=[]
        for i in range(25):rows.append(row(event('synthetic-'+str(i)),i+1))
        a=SshView(rows,selection(e));b=SshView(rows,selection(e));first=a.page('ssh','a');cursor=first['next_cursor']
        self.assertEqual(len(first['items']),20);self.assertEqual(len(a.page('ssh','a',cursor)['items']),5)
        for view,session,kind in [(a,'b','ssh'),(b,'a','ssh'),(a,'a','process')]:
            with self.assertRaises(ViewError):view.page(kind,session,cursor)
    def test_stored_tampering_rejected(self):
        e=event();r=row(e);r['canonical']+=' '
        with self.assertRaises(ViewError):SshView([r],selection(e))
        with self.assertRaises(ViewError):SshView([row(e)],selection(event())+[selection(e)[0]])
    def test_all_old_catalog_hashes_preserved(self):
        self.assertEqual(len(ACCEPTED_REGISTRY_HASHES),3)
        self.assertEqual(ACCEPTED_REGISTRY_HASHES,frozenset((LEGACY_REGISTRY_HASH,PROCESS_REGISTRY_HASH,REGISTRY_HASH)))

class SshStorageTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.path=Path(self.tmp.name).resolve()/'store.sqlite';self.path.parent.chmod(0o700)
        self.store=ManagedStore(self.path,max_records=100,max_pages=4096);self.e=event();self.store.activate(self.e['source_id'],self.e['activation_id'],authorized=True)
    def tearDown(self):self.store.close();self.tmp.cleanup()
    def test_restart_revokes_without_deleting(self):
        self.store.boundary(self.e['source_id'],self.e['activation_id'],'old','2026-11-15T00:00:00.000000Z','2026-11-15T00:00:00.000000Z')
        self.store.put(self.e,'2026-11-15T00:00:00.000000Z');self.store.expire_authority()
        self.assertEqual(self.store.conn.execute('SELECT count(*) FROM dispositions').fetchone()[0],1)
        self.assertEqual(self.store.conn.execute('SELECT authorized,state FROM progress').fetchone(),(0,'revoked'))
        with self.assertRaises(Exception):self.store.put(self.e,'2026-11-15T00:00:00.000000Z')
    def test_free_space_refusal(self):
        with patch('engine.database.ssh_store.shutil.disk_usage',return_value=type('Space',(),{'free':0})()):
            with self.assertRaises(sqlite3.OperationalError):self.store.expire_authority()
    def test_readonly_frozen_load_and_handles_closed(self):
        self.store.boundary(self.e['source_id'],self.e['activation_id'],'old','2026-11-15T00:00:00.000000Z','2026-11-15T00:00:00.000000Z');self.store.put(self.e,'2026-11-15T00:00:00.000000Z')
        info=self.path.stat();v=_load(self.path,selection(self.e),[info.st_dev,info.st_ino]);self.assertEqual(v.summary()['counts']['events'],1)
        self.store.revoke(self.e['source_id'],self.e['activation_id']);self.assertEqual(v.summary()['counts']['events'],1)
    def test_record_budget_no_eviction(self):
        self.store.max_records=1;self.store.boundary(self.e['source_id'],self.e['activation_id'],'old','2026-11-15T00:00:00.000000Z','2026-11-15T00:00:00.000000Z');self.store.put(self.e,'2026-11-15T00:00:00.000000Z')
        other=event('other');other['expected_revision']=1
        with self.assertRaises(sqlite3.OperationalError):self.store.put(other,'2026-11-15T00:00:00.000000Z')
        self.assertEqual(self.store.conn.execute('SELECT count(*) FROM dispositions').fetchone()[0],1)

class SshHTTPTests(unittest.TestCase):
    def setUp(self):
        from api.dashboard_app import make_app
        from api.pilot_sessions import Sessions
        from test_history_http import HistoryHTTPTest
        self.call=HistoryHTTPTest.call.__get__(self);self.get=HistoryHTTPTest.get.__get__(self);self.token=HistoryHTTPTest.token.__get__(self)
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.assets=Path(self.tmp.name);(self.assets/'assets').mkdir();(self.assets/'dashboard.html').write_text('<html>locked</html>')
        self.scheme='https';self.clock=[0.0];self.make=make_app;self.sessions=Sessions
        self.e=event();self.view=SshView([row(self.e)],selection(self.e));self.app=self.state=None
    def app_scope(self,scope,view=True):
        self.state=self.sessions(scope=scope,clock=lambda:self.clock[0]);self.app,_=self.make('127.0.0.1:18765',self.assets,None,None,self.state,ssh=self.view if view else None)
        return self.token()
    def test_old_scopes_get_no_ssh_data_or_rights(self):
        for scope in ('dashboard:read','dashboard:inspect','dashboard:search','dashboard:inspect-search'):
            token=self.app_scope(scope)
            for path in ('/v0/ssh','/v0/ssh/events','/v0/ssh/events/'+'a'*64):self.assertEqual(self.get(path,token)[0],403)
            self.assertNotIn('ssh',json.loads(self.get('/v0/dashboard',token)[2]))
    def test_fresh_scope_list_detail_logout_and_expiry(self):
        t=self.app_scope('dashboard:ssh');page=json.loads(self.get('/v0/ssh/events',t)[2]);key=page['items'][0]['event_key']
        self.assertEqual(self.get('/v0/ssh/events/'+key,t)[0],200)
        for query in (b'limit=1',b'cursor=bad',b'cursor=x&cursor=y'):self.assertIn(self.get('/v0/ssh/events',t,query)[0],(403,404))
        self.assertEqual(self.get('/v0/ssh/events/nope',t)[0],404)
        self.clock[0]=300;self.assertEqual(self.get('/v0/ssh',t)[0],403)
    def test_aggregate_budget_drops_only_ssh(self):
        self.view.serialized_bytes=8*1024*1024
        t=self.app_scope('dashboard:ssh');self.assertEqual(self.get('/v0/ssh/events',t)[0],404);self.assertEqual(self.get('/v0/dashboard',t)[0],200)
    def test_missing_family_preserves_authorization(self):
        t=self.app_scope('dashboard:ssh',False);self.assertEqual(self.get('/v0/ssh/events',t)[0],404);self.assertEqual(self.get('/v0/dashboard',t)[0],200)

class SshCleanupTests(unittest.TestCase):
    def test_failed_stop_does_not_skip_remaining_components(self):
        from engine.ingestion import ssh_control as control
        calls=[]
        def stop(*args):
            calls.append(args)
            if args[1]=='reader':raise OSError('synthetic stop failure')
        with patch.object(control,'system',side_effect=stop):
            self.assertTrue(control.stop_parts(['socket','backend','reader']))
        self.assertEqual(calls,[('stop','reader'),('stop','backend'),('stop','socket')])

class SshLifecycleBudgetTests(unittest.TestCase):
    setUp=SshStorageTests.setUp
    tearDown=SshStorageTests.tearDown
    def test_lifecycle_cap_still_allows_revoke(self):
        with patch('engine.database.ssh_store.MAX_ACTIVATIONS',1):
            self.store.revoke(self.e['source_id'],self.e['activation_id'])
            import uuid
            with self.assertRaises(sqlite3.OperationalError):self.store.activate(self.e['source_id'],str(uuid.uuid4()),authorized=True)
        self.assertEqual(self.store.conn.execute('SELECT authorized FROM progress').fetchone()[0],0)
    def test_gap_cap_does_not_accumulate_or_prevent_stop(self):
        self.store.note_interruption(self.e['source_id'],self.e['activation_id'],'lease_expired')
        with patch('engine.database.ssh_store.MAX_GAPS',1):
            with self.assertRaises(sqlite3.OperationalError):self.store.note_interruption(self.e['source_id'],self.e['activation_id'],'lease_expired')
            self.store.revoke(self.e['source_id'],self.e['activation_id'])
        self.assertEqual(self.store.conn.execute('SELECT count(*) FROM gaps').fetchone()[0],1)

class SshFailedPartTests(unittest.TestCase):
    def test_failed_stopped_part_marker_clears_without_starting_or_signalling(self):
        from engine.ingestion import ssh_control as control
        calls=[]
        def system(*args):
            calls.append(args)
            return '0' if args[0]=='show' else ''
        with patch.object(control,'unit_state',return_value='failed'),patch.object(control,'system',side_effect=system):
            self.assertFalse(control.clear_failed_parts(['reader','backend']))
        self.assertEqual(calls,[('show','reader','-p','MainPID','--value'),('reset-failed','reader'),('show','backend','-p','MainPID','--value'),('reset-failed','backend')])
    def test_live_pid_cannot_be_cleared_as_stopped(self):
        from engine.ingestion import ssh_control as control
        with patch.object(control,'unit_state',return_value='failed'),patch.object(control,'system',return_value='9') as run:
            self.assertTrue(control.clear_failed_parts(['reader']))
            self.assertEqual(run.call_count,1)

class SshCompletionEvidenceTests(unittest.TestCase):
    def test_sync_precedes_clearing_stopped_failure_markers(self):
        from engine.ingestion import ssh_control as control
        order=[]
        with patch.object(control,'publish',side_effect=lambda _:order.append('durable')),patch.object(control,'clear_failed_parts',side_effect=lambda _:order.append('clear') or False):
            control.persist_completion({'state':'failed'},['reader'])
        self.assertEqual(order,['durable','clear'])
    def test_failed_publication_preserves_failure_markers(self):
        from engine.ingestion import ssh_control as control
        with patch.object(control,'publish',side_effect=OSError('synthetic sync failure')),patch.object(control,'clear_failed_parts') as clear:
            with self.assertRaises(OSError):control.persist_completion({'state':'failed'},['reader'])
            clear.assert_not_called()
