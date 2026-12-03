import json
from pathlib import Path
import tempfile
import unittest
from api.dashboard_app import make_app
from api.pilot_sessions import Sessions,Denied
from api.investigation_view import InvestigationView,PREFIX
from test_investigation_view import fixture
import test_history_http as existing

class InvestigationHTTP(unittest.TestCase):
    call=existing.HistoryHTTPTest.call
    token=existing.HistoryHTTPTest.token
    get=existing.HistoryHTTPTest.get
    def setUp(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup);self.assets=Path(temp.name);(self.assets/'assets').mkdir();(self.assets/'dashboard.html').write_text('<html>locked</html>')
        self.clock=[0.];self.scheme='https';self.state=Sessions(scope='process-investigation:read',clock=lambda:self.clock[0])
        p,c=fixture();self.view=InvestigationView(p,c);self.app,_=make_app('127.0.0.1:18765',self.assets,None,None,self.state,investigation=self.view)
    def test_new_routes_require_exclusive_scope_and_old_routes_remain_denied(self):
        for scope in ('dashboard:read','dashboard:inspect','dashboard:search','dashboard:inspect-search','dashboard:ssh','dashboard:ssh-findings','dashboard:ssh-evidence','process-context:read'):
            state=Sessions(scope=scope);app,_=make_app('127.0.0.1:18765',self.assets,None,None,state);original=self.app;self.app=app
            token=state.redeem(state.mint())
            for path in (PREFIX,PREFIX+'/events',PREFIX+'/samples',PREFIX+'/groups',PREFIX+'/relationships',PREFIX+'/unlinked'):self.assertEqual(self.get(path,token)[0],403)
            self.assertNotIn('investigation',json.loads(self.get('/v0/dashboard',token)[2]));self.app=original
        token=self.token()
        for path in ('/v0/process/events','/v0/process-context','/v0/process-context/samples','/v0/history','/v0/ssh/events','/v0/search/process','/v0/source-status'):
            self.assertEqual(self.get(path,token)[0],403)
        with self.assertRaises(Denied):self.state.authorize(token,'process-context:read')
    def test_frozen_event_sample_group_navigation_and_session_bound_cursors(self):
        token=self.token();summary=json.loads(self.get('/v0/dashboard',token)[2]);self.assertEqual(set(summary),{'format','history_only','monitoring_status','investigation'})
        page=json.loads(self.get(PREFIX+'/events',token)[2]);self.assertEqual(len(page['items']),20)
        cursor=page['next_cursor'];self.assertEqual(self.get(PREFIX+'/page',token,b'cursor='+cursor.encode())[0],200)
        self.assertEqual(self.get(PREFIX+'/page',self.token(),b'cursor='+cursor.encode())[0],404)
        item=next(v for v in self.view.events if self.view.event_samples[v]);detail=json.loads(self.get(PREFIX+'/events/'+item,token)[2]);self.assertEqual(detail['sample_count'],25)
        samples=json.loads(self.get(PREFIX+'/events/'+item+'/samples',token)[2]);sample=json.loads(self.get(PREFIX+'/samples/'+samples['items'][0]['sample_id'],token)[2]);self.assertEqual(sample['linked_event_id'],item)
        handle=detail['group_handle'];self.assertEqual(self.get(PREFIX+'/groups/'+handle+'/events',token)[0],200);self.assertEqual(self.get(PREFIX+'/groups/'+handle+'/events',self.token())[0],404)
    def test_queries_and_unknown_targets_refused_logout_expiry_and_unavailable(self):
        token=self.token()
        for path,query in ((PREFIX+'/events',b'pid=41'),(PREFIX+'/events',b'cursor=%41'),(PREFIX+'/page',b''),(PREFIX+'/groups/x/events',b'cursor=x'),(PREFIX,b'path=/proc/41/exe')):
            self.assertIn(self.get(path,token,query)[0],(403,404))
        self.assertEqual(self.get(PREFIX+'/events/aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa',token)[0],404)
        self.assertEqual(self.call('/v0/auth/logout','POST',b'{}',[(b'authorization',('Bearer '+token).encode())])[0],200)
        self.assertEqual(self.get(PREFIX,token)[0],403)
        token=self.token();self.clock[0]=300;self.assertEqual(self.get(PREFIX,token)[0],403)
        self.app,_=make_app('127.0.0.1:18765',self.assets,None,None,self.state)
        token=self.token();self.assertEqual(self.get(PREFIX,token)[0],404);self.assertIn('investigation',json.loads(self.get('/v0/dashboard',token)[2]))
    def test_foreign_family_cannot_be_injected_into_exclusive_app(self):
        p,c=fixture()
        with self.assertRaises(ValueError):make_app('127.0.0.1:18765',self.assets,p,None,self.state,investigation=self.view)
        with self.assertRaises(ValueError):make_app('127.0.0.1:18765',self.assets,None,None,Sessions(scope='dashboard:read'),investigation=self.view)

if __name__=='__main__':unittest.main()
