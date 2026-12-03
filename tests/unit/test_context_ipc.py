"""Real private stream/SQLite boundary with synthetic requests only; no proc reads."""
import json
import os
from pathlib import Path
import socket
import sqlite3
import sys
import tempfile
import threading
import time
import unittest
from contextlib import closing
from unittest.mock import patch
from engine.ingestion.context_receiver import serve
from engine.ingestion import context_contract as c
from tests.unit.test_context_contract import source,request,sample


@unittest.skipUnless(sys.platform=='linux','Linux SO_PEERCRED and SQLite acceptance')
class ContextIPC(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name).resolve()
        self.path=self.root/'data'/'store.sqlite';self.path.parent.mkdir(mode=0o700)
        self.listeners=[];self.clients=[];self.allowed=True;self.stop=False;self.errors=[];self.states=[];self.ready=threading.Event()
        for name in ('producer','reader'):
            sock=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM);sock.bind(str(self.root/name));sock.listen(1);self.listeners.append(sock)

    def tearDown(self):
        self.stop=True
        if hasattr(self,'thread'):self.thread.join(2);self.assertFalse(self.thread.is_alive())
        for s in self.clients+self.listeners:s.close()
        self.temp.cleanup()

    def start(self,**options):
        def authority():
            if not self.allowed:raise PermissionError('revoked')
        def run():
            old=os.umask(0o077)
            try:serve(*self.listeners,self.path,source(),os.getuid(),authority,mode='synthetic',
                      stopped=lambda:self.stop,ready=self.ready.set,diagnostics=self.states.append,**options)
            except Exception as exc:self.errors.append(type(exc).__name__)
            finally:os.umask(old)
        self.thread=threading.Thread(target=run);self.thread.start();self.assertTrue(self.ready.wait(2))
        for name in ('producer','reader'):
            s=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM);s.settimeout(1);s.connect(str(self.root/name));self.clients.append(s)
        return self.clients

    def send(self,sock,value):sock.sendall(c.c.dump(value).encode()+b'\n')
    def read(self,sock):
        raw=bytearray()
        while not raw.endswith(b'\n'):
            chunk=sock.recv(1)
            if not chunk:raise EOFError()
            raw.extend(chunk)
            self.assertLessEqual(len(raw),c.RESULT_LIMIT)
        return json.loads(raw)
    def result(self,req):
        value=sample();value['sample_id']=req['sample_id'];value['cause']=req['cause']
        now=time.monotonic_ns();value['timing'].update(queued_ns=req['queued_ns'],begin_ns=str(now),end_ns=str(now))
        return value
    def count(self):
        with closing(sqlite3.connect(self.path.as_uri()+'?mode=ro',uri=True)) as db:return db.execute('SELECT count(*) FROM context_samples').fetchone()[0]

    def test_real_stream_commit_ack_duplicate_request_never_resampled(self):
        producer,reader=self.start();req=request();req['queued_ns']=str(time.monotonic_ns());self.send(producer,req)
        job=self.read(reader);self.assertEqual(job,req);self.send(reader,self.result(job));ack=self.read(reader)
        self.assertEqual(ack,c.acknowledgement(req['sample_id'],'stored'));self.assertEqual(self.count(),1)
        self.send(producer,req);self.thread.join(1);self.assertFalse(self.thread.is_alive());self.assertEqual(self.count(),1)
        self.assertEqual(self.errors,['Invalid']);self.assertEqual(self.states[-1]['state'],'failed')

    def test_precommit_fault_has_no_durable_ack_or_success(self):
        def fault(point):
            if point=='before_commit':raise sqlite3.OperationalError('controlled_full')
        producer,reader=self.start(store_options={'fault':fault});req=request();req['queued_ns']=str(time.monotonic_ns());self.send(producer,req)
        job=self.read(reader);self.send(reader,self.result(job))
        with self.assertRaises(EOFError):self.read(reader)
        self.thread.join(1);self.assertEqual(self.count(),0);self.assertEqual(self.states[-1]['counts']['committed'],0)

    def test_confirmed_slow_commit_is_acknowledged_without_claimed_cancellation(self):
        def fault(point):
            if point=='before_commit':time.sleep(.07)
        producer,reader=self.start(store_options={'fault':fault})
        req=request();req['queued_ns']=str(time.monotonic_ns());self.send(producer,req)
        job=self.read(reader);self.send(reader,self.result(job))
        self.assertEqual(self.read(reader),c.acknowledgement(req['sample_id'],'stored'))
        self.assertEqual(self.count(),1);self.assertEqual(self.errors,[])

    def test_revocation_after_commit_keeps_row_without_reusing_authority_for_ack(self):
        def fault(point):
            if point=='after_commit':self.allowed=False
        producer,reader=self.start(store_options={'fault':fault})
        req=request();req['queued_ns']=str(time.monotonic_ns());self.send(producer,req)
        job=self.read(reader);self.send(reader,self.result(job))
        with self.assertRaises(EOFError):self.read(reader)
        self.thread.join(1);self.assertFalse(self.thread.is_alive())
        self.assertEqual(self.errors,['PermissionError']);self.assertEqual(self.count(),1)
        self.assertEqual(self.states[-1]['reason'],'authority_refused')
        # Absence of an ACK does not roll back an already confirmed COMMIT.
        self.assertEqual(self.states[-1]['counts']['committed'],0)

    def slow_backend_validation(self,stage):
        # Advance the injected monotonic clock only after select returned a
        # timely readable reply. No scheduler sleep or timing luck is involved.
        clock=[1_000_000_000];original=getattr(c,stage)
        def work(*args,**kwargs):
            value=original(*args,**kwargs)
            if (value if stage=='decode' else args[0]).get('message_type')=='sample':
                clock[0]=1_050_000_001
            return value
        with patch.object(c,stage,side_effect=work):
            producer,reader=self.start(now=lambda:clock[0]);req=request();self.send(producer,req)
            self.assertEqual(self.read(reader),req);clock[0]+=10;self.send(reader,sample())
            self.assertEqual(self.read(reader),c.acknowledgement(req['sample_id'],'stored'))
            self.assertEqual(self.count(),1);self.assertEqual(self.errors,[])

    def test_timely_reply_slow_backend_decode_can_commit(self):
        self.slow_backend_validation('decode')

    def test_timely_reply_slow_backend_validation_can_commit(self):
        self.slow_backend_validation('validate')

    def frame_receipt_boundary(self,*,late):
        clock=[1_000_000_000];original=c.c.Framer.feed
        def feed(framer,data):
            for raw in original(framer,data):
                if b'"message_type":"sample"' in raw:
                    clock[0]=1_050_000_000+(1 if late else 0)
                yield raw
        with patch.object(c.c.Framer,'feed',feed):
            producer,reader=self.start(now=lambda:clock[0]);req=request();self.send(producer,req)
            self.assertEqual(self.read(reader),req);self.send(reader,sample())
            if late:
                with self.assertRaises(EOFError):self.read(reader)
                self.thread.join(1);self.assertFalse(self.thread.is_alive())
                self.assertEqual(self.errors,['TimeoutError']);self.assertEqual(self.count(),0)
                self.assertEqual(self.states[-1]['reason'],'supervision_target_exceeded')
                self.assertEqual(self.states[-1]['counts']['committed'],0)
            else:
                self.assertEqual(self.read(reader),c.acknowledgement(req['sample_id'],'stored'))
                self.assertEqual(self.count(),1);self.assertEqual(self.errors,[])

    def test_frame_completion_past_target_is_not_stored(self):
        self.frame_receipt_boundary(late=True)

    def test_frame_completion_at_exact_target_can_commit(self):
        self.frame_receipt_boundary(late=False)

    def test_sample_cannot_end_after_its_complete_reply_was_received(self):
        clock=[1_000_000_000];original=c.validate
        def validate(*args,**kwargs):
            value=original(*args,**kwargs);clock[0]=1_000_000_030;return value
        with patch.object(c,'validate',side_effect=validate):
            producer,reader=self.start(now=lambda:clock[0]);req=request();self.send(producer,req);self.read(reader)
            value=sample();value['timing']['end_ns']='1000000020'
            clock[0]=1_000_000_010;self.send(reader,value)
            with self.assertRaises(EOFError):self.read(reader)
            self.thread.join(1);self.assertFalse(self.thread.is_alive())
            self.assertEqual(self.errors,['Invalid']);self.assertEqual(self.count(),0)

    def test_inflight_reader_is_not_starved_by_new_producer_admission(self):
        from engine.ingestion.context_receiver import Pending
        events=[];original=Pending.admit
        def admission(pending,value):
            events.append(('admit',value['sample_id']));return original(pending,value)
        def fault(point):
            if point=='before_commit':events.append(('commit',None))
        with patch.object(Pending,'admit',admission):
            producer,reader=self.start(store_options={'fault':fault})
            first=request();first['queued_ns']=str(time.monotonic_ns());self.send(producer,first);job=self.read(reader)
            for i in range(5):
                value=request();value['sample_id']=f'{i:08x}-aaaa-4aaa-8aaa-aaaaaaaaaaaa';value['queued_ns']=str(time.monotonic_ns());self.send(producer,value)
            self.send(reader,self.result(job));self.assertEqual(self.read(reader)['result'],'stored')
            before=events[:events.index(('commit',None))]
            self.assertEqual(before,[('admit',first['sample_id'])])

    def test_revocation_closes_existing_endpoints_without_a_result(self):
        producer,reader=self.start();req=request();req['queued_ns']=str(time.monotonic_ns());self.send(producer,req)
        self.read(reader);self.allowed=False;self.thread.join(1)
        self.assertFalse(self.thread.is_alive());self.assertEqual(self.errors,['PermissionError']);self.assertEqual(self.count(),0)
        with self.assertRaises(EOFError):self.read(reader)

    def test_stuck_reader_target_disables_only_optional_backend(self):
        producer,reader=self.start();req=request();req['queued_ns']=str(time.monotonic_ns());self.send(producer,req);self.read(reader)
        self.thread.join(1);self.assertFalse(self.thread.is_alive());self.assertEqual(self.errors,['TimeoutError'])
        self.assertEqual(self.count(),0);self.assertEqual(self.states[-1]['counts']['failed'],1)

if __name__=='__main__':unittest.main()
