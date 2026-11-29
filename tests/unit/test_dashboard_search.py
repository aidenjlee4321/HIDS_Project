"""R-03 whole-view filtering, exact query/cursor/authorization boundaries."""
import base64,copy,json,unittest
from urllib.parse import urlencode
from api import snapshot_search as s
from api.dashboard_app import make_app
from api.process_view import ProcessView
from api.history_view import FrozenView
from api.pilot_sessions import Sessions
from test_process_view import rows
from test_history_view import fixture
import test_combined_dashboard_http as combined

class QueryTests(unittest.TestCase):
 def test_normalizes_order_and_rejects_unsafe_or_inapplicable(self):
  self.assertEqual(s.query(b'action=exec&pid=42','process')[0],dict(action='exec',pid='42'))
  bad=[b'pid=0',b'pid=01',b'pid=-1',b'pid=2147483648',b'pid=1&pid=1',b'%70id=1',b'pid=%ff',b'pid=%xx',b'pid=%00',b'pid=',b'q=1',b'pid=1&&action=exec',b'action=EXEC',b'evaluation=matched',b'from=2026-02-30T00:00:00.000000Z',b'from=2026-01-01T00:00:00Z',b'cursor=',b'cursor='+b'a'*513,b'x'*1025,b'from=2026-01-02T00:00:00.000000Z&before=2026-01-01T00:00:00.000000Z']
  for value in bad:
   with self.subTest(value=value[:80]),self.assertRaises(s.InvalidSearch):s.query(value,'process')
  self.assertEqual(s.query(b'pid=4294967295&evaluation=unable','events')[0]['pid'],'4294967295')
  with self.assertRaises(s.InvalidSearch):s.query(b'action=exec','findings')
 def test_time_boundaries_and_full_snapshot_paging(self):
  raw,selected=rows(128);view=ProcessView(raw,selected)
  full=s.page(view,'process','session');self.assertEqual((full['matched'],len(full['items'])),(128,20))
  seen=[];q=b''
  while True:
   page=s.page(view,'process','session',q);seen += [v['event_id'] for v in page['items']]
   if page['next_cursor'] is None:break
   q=urlencode(dict(cursor=page['next_cursor'])).encode()
  self.assertEqual(seen,view._event_order);self.assertEqual(len(set(seen)),128)
  # A row beyond the first visible page must remain searchable.
  target=view._events[view._event_order[-1]]['envelope'];wanted=target['normalized']['event']['action'];result=s.page(view,'process','session',urlencode(dict(action=wanted)).encode());self.assertEqual(result['matched'],sum(v['envelope']['normalized']['event']['action']==wanted for v in view._events.values()))
  stamp=target['timestamps']['observed_at'];self.assertEqual(s.page(view,'process','session',urlencode({'from':stamp}).encode())['matched'],128);self.assertEqual(s.page(view,'process','session',urlencode({'before':stamp}).encode())['matched'],0)
 def test_cursor_bound_to_filter_session_family_view_and_legacy(self):
  raw,selected=rows(128);view=ProcessView(raw,selected);cursor=s.page(view,'process','a')['next_cursor']
  for other,session,family,q in [(view,'b','process',dict(cursor=cursor)),(view,'a','process',dict(cursor=cursor,action='exec')),(ProcessView(raw,selected),'a','process',dict(cursor=cursor)),(view,'a','process',dict(cursor=cursor[:-1]+('A' if cursor[-1]!='A' else 'B')))]:
   with self.assertRaises(s.InvalidSearch):s.page(other,family,session,urlencode(q).encode())
  with self.assertRaises(s.InvalidSearch):s.page(view,'process','a',urlencode(dict(cursor=view.page('process','a')['next_cursor'])).encode())
  with self.assertRaises(Exception):view.page('process','a',cursor)
  self.assertEqual(s.page(view,'process','a',urlencode(dict(cursor=cursor)).encode())['matched'],128)
 def test_canonical_filter_order_and_cross_family_cursor(self):
  raw,selected=rows(128);view=ProcessView(raw,selected)
  first=s.page(view,'process','a',b'pid=41&action=exec');self.assertIsNotNone(first['next_cursor'])
  second=s.page(view,'process','a',urlencode(dict(action='exec',cursor=first['next_cursor'],pid='41')).encode());self.assertEqual(second['matched'],first['matched'])
  with self.assertRaises(s.InvalidSearch):s.page(FrozenView(fixture()),'events','a',urlencode(dict(cursor=first['next_cursor'])).encode())
 def test_pid_match_does_not_merge_selected_activation_identity(self):
  import uuid,hashlib
  raw,selected=rows(1);other,other_selected=rows(1);activation=str(uuid.uuid4());event=other['events'][0];envelope=json.loads(event['envelope']);envelope['source']['activation_id']=activation
  event.update(ordinal=2,activation_id=activation,envelope=json.dumps(envelope,sort_keys=True,separators=(',',':'),ensure_ascii=True))
  event['digest']=hashlib.sha256(event['envelope'].encode()).hexdigest();other['intervals'][0]['activation_id']=activation;other_selected[0]['activation_id']=activation
  view=ProcessView(dict(events=raw['events']+other['events'],intervals=raw['intervals']+other['intervals']),selected+other_selected)
  result=s.page(view,'process','a',b'pid=41');self.assertEqual(result['matched'],2);self.assertEqual(len(result['coverage']['selected_activations']),2)
 def test_audit_and_finding_trigger_filters_and_copy_isolation(self):
  view=FrozenView(fixture());first=s.page(view,'events','a');event=view._events[first['items'][0]['event_id']]
  self.assertEqual(s.page(view,'events','a',urlencode(dict(pid=event['execution']['pid'])).encode())['matched'],sum(v['execution']['pid']==event['execution']['pid'] for v in view._events.values()))
  finding=s.page(view,'findings','a');self.assertEqual(finding['matched'],1);trigger=view._events[finding['items'][0]['event_id']]
  self.assertEqual(s.page(view,'findings','a',urlencode(dict(pid=trigger['execution']['pid'],evaluation=trigger['evaluation_state'])).encode())['matched'],1)
  self.assertEqual(s.page(view,'findings','a',b'pid=4294967295')['matched'],0)
  finding['items'][0]['explanation']='changed';self.assertNotEqual(s.page(view,'findings','a')['items'][0]['explanation'],'changed')
  raw,selected=rows();process=ProcessView(raw,selected);response=s.page(process,'process','a');response['coverage']['selected_activations'].clear();self.assertEqual(len(process._selected),1)

class SearchHTTPTests(unittest.TestCase):
 setUp=combined.CombinedHTTPTests.setUp
 call=combined.CombinedHTTPTests.call
 get=combined.CombinedHTTPTests.get
 token=combined.CombinedHTTPTests.token
 # Reuse HTTP helpers, without inheriting unrelated tests in this class.
 def test_scope_paths_semantic_errors_and_boundaries(self):
  for scope in ('dashboard:read','dashboard:inspect','dashboard:search','dashboard:inspect-search'):
   self.state=Sessions(scope=scope);self.app,_=make_app('127.0.0.1:18765',self.assets,self.process,self.history,self.state);token=self.token()
   enabled=scope in s.SCOPES
   for path in s.PATHS.values():self.assertEqual(self.get(path,token)[0],200 if enabled else 403)
   if not enabled:continue
   self.assertEqual(self.get(s.PATHS['process'],token,b'pid=0')[0],400)
   self.assertEqual(self.get('/v0/process/events',token,b'pid=42')[0],404)
   self.assertEqual(self.get('/v0/process/events',token,b'cursor='+b'a'*513)[0],403)
   self.assertEqual(self.get(s.PATHS['process'],token,b'cursor='+b'a'*513)[0],400)
   self.assertEqual(self.get(s.PATHS['process'],token,b'x'*1025)[0],403)
   self.assertEqual(self.get('/v0/dashboard',token)[0],200)
   self.assertEqual(self.get(s.PATHS['process'],self.token(),b'pid=42')[0],200)
 def test_unavailable_search_isolated_and_scope_logout(self):
  self.state=Sessions(scope='dashboard:search');self.app,_=make_app('127.0.0.1:18765',self.assets,None,self.history,self.state);t=self.token()
  self.assertEqual(self.get(s.PATHS['process'],t)[0],404);self.assertEqual(self.get(s.PATHS['events'],t)[0],200)
  self.assertEqual(self.get('/v0/source-status',t)[0],403)
  self.assertEqual(self.call('/v0/auth/logout','POST',b'{}',[(b'authorization',('Bearer '+t).encode())])[0],200);self.assertEqual(self.get(s.PATHS['events'],t)[0],403)
