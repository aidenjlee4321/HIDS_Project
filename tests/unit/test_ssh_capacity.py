"""Actual R-07 lifetime boundaries preserve results and permit exact replay."""
import copy,json,tempfile,unittest,uuid,sqlite3
from pathlib import Path
from engine.detection.ssh_findings_store import Store
from engine.ingestion.m2_contract import event_id
from test_ssh_watchpoint import valid,plan,RULE,NOW
class CapacityTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name).resolve();self.root.chmod(0o700);self.store=Store(self.root/'store.sqlite',clock=lambda:NOW);self.addCleanup(self.store.close)
 def events(self,n):
  values=[]
  for i in range(n):
   e=valid();e['cursor']='synthetic-capacity-'+str(i);e['event_id']=event_id(e['source_id'],e['cursor']);values.append(e)
  return values
 def test_hundred_evaluations_and_findings_refuse_new_work_but_allow_replay(self):
  events=self.events(100);p=plan(events[0]);self.store.freeze(p,events)
  for e in events:self.store.put(p,e,RULE)
  self.store.complete(p)
  before={t:self.store.db.execute('SELECT * FROM '+t+' ORDER BY 1,2').fetchall() for t in ('evaluations','findings')}
  extra=self.events(101)[-1];extra['activation_id']=str(uuid.uuid4());other=plan(extra);self.store.freeze(other,[extra])
  with self.assertRaises(sqlite3.OperationalError):self.store.put(other,extra,RULE)
  for e in events:self.store.put(p,e,RULE)
  for t,rows in before.items():self.assertEqual(self.store.db.execute('SELECT * FROM '+t+' ORDER BY 1,2').fetchall(),rows);self.assertEqual(len(rows),100)
  self.assertEqual(self.store.db.execute("SELECT count(*) FROM bindings WHERE state='pending'").fetchone(),(1,));self.assertEqual(self.store.db.execute('PRAGMA integrity_check').fetchone(),('ok',))
 def test_thirty_two_bindings_preserve_all_prior_plans_on_overflow(self):
  plans=[]
  for i in range(32):
   e=valid();e['activation_id']=str(uuid.uuid4());p=plan(e);plans.append(p);self.store.freeze(p,[]);self.store.complete(p)
  before=self.store.db.execute('SELECT * FROM bindings ORDER BY binding').fetchall();e=valid();e['activation_id']=str(uuid.uuid4())
  with self.assertRaises(ValueError):self.store.freeze(plan(e),[])
  self.store.freeze(plans[0],[]);self.store.complete(plans[0]);self.assertEqual(self.store.db.execute('SELECT * FROM bindings ORDER BY binding').fetchall(),before);self.assertEqual(len(before),32)
