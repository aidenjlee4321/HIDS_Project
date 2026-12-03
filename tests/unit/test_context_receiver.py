import copy
import unittest
from engine.ingestion import context_contract as c
from engine.ingestion.context_receiver import Pending
from tests.unit.test_context_contract import source,request,sample


class Store:
    def __init__(self):self.rows={};self.fail=False
    def committed(self,_):return None
    def put(self,value):
        if self.fail:raise OSError('controlled_failure')
        self.rows[value['sample_id']]=copy.deepcopy(value);return 'stored',1


class ContextPending(unittest.TestCase):
    def setUp(self):
        self.clock=1_000_000_000;self.allowed=True
        def authority():
            if not self.allowed:raise PermissionError('revoked')
        self.pending=Pending(source(),authority,mode='synthetic',now=lambda:self.clock)

    def test_slot_is_not_durable_success(self):
        p=self.pending;s=Store();self.assertTrue(p.admit(request()));self.assertEqual(p.counts['committed'],0)
        self.assertEqual(p.take(),request());self.clock+=10
        s.fail=True
        with self.assertRaises(OSError):p.finish(sample(),s)
        self.assertEqual(len(p.items),1);self.assertIsNotNone(p.active)
        self.assertEqual(p.counts['committed'],0)
        s.fail=False;ack=p.finish(sample(),s)
        self.assertEqual(ack['result'],'stored');self.assertEqual(len(p.items),0)

    def test_rate_and_queue_bounds_have_aggregate_diagnostics(self):
        p=self.pending
        for i in range(32):
            v=request();v['sample_id']=f'{i:08x}-aaaa-4aaa-8aaa-aaaaaaaaaaaa';self.assertTrue(p.admit(v))
        v=request();self.assertFalse(p.admit(v));self.assertEqual(p.counts['rate_rejected'],1)
        self.clock+=1_000_000_000
        self.assertFalse(p.admit(v));self.assertEqual(p.counts['queue_rejected'],1)
        self.assertEqual(len(p.items),32);self.assertEqual(len(p.queue),32)

    def test_revoke_queue_admission_take_and_commit(self):
        p=self.pending;p.admit(request());self.allowed=False
        for action in (lambda:p.admit(request()),p.take,lambda:p.finish(sample(),Store())):
            with self.assertRaises(PermissionError):action()
        self.assertEqual(len(p.items),1)

    def test_no_resample_or_changed_cause_and_timing(self):
        p=self.pending;p.admit(request())
        with self.assertRaises(c.c.Invalid):p.admit(request())
        p.take();self.clock+=10
        for change in ('cause','future','before_dispatch'):
            value=sample()
            if change=='cause':value['cause']['pid']=18
            if change=='future':value['timing']['end_ns']=str(self.clock+1)
            if change=='before_dispatch':value['timing']['begin_ns']='999999999'
            with self.assertRaises(c.c.Invalid):p.finish(value,Store())
        self.assertEqual(len(p.items),1)

if __name__=='__main__':unittest.main()
