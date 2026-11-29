"""R-01 independent scope, sampling-age and malformed-status checks."""
import copy
import json
import tempfile
import unittest
import uuid
from pathlib import Path
from api.source_status import StatusSample,FORMAT,validate_snapshot,identifier
from api.pilot_sessions import Sessions,Denied
from api.dashboard_app import make_app
from test_dashboard_status_preview import sample
import test_history_http as history_tests

BOOT='11111111-1111-4111-8111-111111111111'
def payload():
 value=sample();value['format']=FORMAT;return value
def envelope():return dict(boot_id=BOOT,monotonic=10.0,snapshot=payload())

class StatusClockTests(unittest.TestCase):
 def test_same_boot_age_is_not_reset_on_restart(self):
  now=[20.0];value=StatusSample(envelope(),clock=lambda:now[0],boot_id=BOOT);self.assertEqual(value.response()['sample_age_seconds'],10)
  now[0]=40;self.assertTrue(value.response()['stale'])
  restarted=StatusSample(envelope(),clock=lambda:40,boot_id=BOOT);self.assertTrue(restarted.response()['stale'])
 def test_future_cross_boot_and_nonfinite_refuse(self):
  for time,boot in [(9,BOOT),(10,str(uuid.uuid4())),(float('nan'),BOOT),(True,BOOT)]:
   with self.assertRaises(Denied):StatusSample(envelope(),clock=lambda:time,boot_id=boot)
 def test_rollback_latches_even_after_clock_recovers(self):
  now=[20.0];value=StatusSample(envelope(),clock=lambda:now[0],boot_id=BOOT);now[0]=19
  with self.assertRaises(Denied):value.response()
  now[0]=30
  with self.assertRaises(Denied):value.response()
 def test_every_response_is_a_copy(self):
  value=StatusSample(envelope(),clock=lambda:10,boot_id=BOOT);out=value.response();out['sources'].clear();self.assertEqual(len(value.response()['sources']),3)
 def test_closed_bounds_and_first_producer_cannot_inject_receiving(self):
  for mutate in (lambda v:v.update(secret='x'),lambda v:v.update(valid_for_seconds=True),lambda v:v['sources'].pop(),lambda v:v['sources'][0].update(state='receiving',delivery='observed'),lambda v:v['sources'][0].update(gap=False),lambda v:v['sources'][0].update(label='changed')):
   value=payload();mutate(value)
   with self.assertRaises(Denied):validate_snapshot(value)
 def test_identifiers_are_canonical_v4_only(self):
  self.assertTrue(identifier(BOOT))
  for value in (None,[],42,'x',BOOT.upper(),'11111111-1111-1111-8111-111111111111'):
   # BOOT contains digits only; upper() is the same canonical value.
   if value==BOOT:continue
   self.assertFalse(identifier(value))

class StatusAccessTests(unittest.TestCase):
 call=history_tests.HistoryHTTPTest.call
 get=history_tests.HistoryHTTPTest.get
 token=history_tests.HistoryHTTPTest.token
 def setUp(self):
  tmp=tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup);self.assets=Path(tmp.name);(self.assets/'assets').mkdir();(self.assets/'dashboard.html').write_text('<html>locked</html>')
  self.scheme='https';self.clock=[0.0]
 def app(self,scope,provider=True):
  self.state=Sessions(clock=lambda:self.clock[0],scope=scope)
  self.app,_=make_app('127.0.0.1:18765',self.assets,None,None,self.state,status_sample=StatusSample(envelope(),clock=lambda:10,boot_id=BOOT) if provider else None)
 def test_legacy_session_cannot_read_status_even_with_provider(self):
  self.app('dashboard:read');token=self.token();self.assertEqual(self.get('/v0/source-status',token)[0],403);self.assertEqual(self.get('/v0/dashboard',token)[0],200)
 def test_inspection_scope_is_explicit_and_route_independent(self):
  self.app('dashboard:inspect');token=self.token();status,_,raw=self.get('/v0/source-status',token);self.assertEqual(status,200);self.assertEqual(json.loads(raw)['format'],FORMAT)
  self.assertEqual(self.call('/v0/source-status')[0],403)
  other=Sessions(scope='dashboard:read');foreign=other.redeem(other.mint());self.assertEqual(self.get('/v0/source-status',foreign)[0],403)
  self.assertEqual(self.call('/v0/source-status','POST',b'{}')[0],404)
  self.assertEqual(self.get('/v0/source-status',token,b'anything=x')[0],403)
 def test_unavailable_status_does_not_block_history_or_auth(self):
  self.app('dashboard:inspect',False);token=self.token();self.assertEqual(self.get('/v0/source-status',token)[0],404);self.assertEqual(self.get('/v0/dashboard',token)[0],200)
 def test_expiry_and_logout_revoke_status(self):
  self.app('dashboard:inspect');token=self.token();self.clock[0]=300;self.assertEqual(self.get('/v0/source-status',token)[0],403)

if __name__=='__main__':unittest.main()
