import json
from pathlib import Path
import tempfile
import unittest
from api.dashboard_app import make_app
from api.context_view import ContextView
from api.pilot_sessions import Sessions,Denied
from test_context_view import rows
import test_history_http as existing


class ContextHTTP(unittest.TestCase):
    call=existing.HistoryHTTPTest.call
    token=existing.HistoryHTTPTest.token
    get=existing.HistoryHTTPTest.get
    def setUp(self):
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup);self.assets=Path(temp.name)
        (self.assets/'assets').mkdir();(self.assets/'dashboard.html').write_text('<html>locked</html>')
        self.clock=[0.0];self.scheme='https';self.state=Sessions(scope='process-context:read',clock=lambda:self.clock[0])
        r,s=rows();self.view=ContextView(r,s,mode='synthetic')
        self.app,_=make_app('127.0.0.1:18765',self.assets,None,None,self.state,context=self.view)

    def test_each_route_denies_missing_legacy_and_other_session_tokens(self):
        for path in ('/v0/process-context','/v0/process-context/samples','/v0/process-context/samples/00000000-aaaa-4aaa-8aaa-aaaaaaaaaaaa'):
            self.assertEqual(self.call(path)[0],403)
            for scope in ('dashboard:read','dashboard:inspect','dashboard:ssh','dashboard:search','dashboard:ssh-evidence','history:read'):
                state=Sessions(scope=scope);self.assertEqual(self.get(path,state.redeem(state.mint()))[0],403)
        for scope in ('dashboard:read','dashboard:inspect','dashboard:search','dashboard:ssh','dashboard:ssh-findings','dashboard:ssh-evidence'):
            state=Sessions(scope=scope);self.app,_=make_app('127.0.0.1:18765',self.assets,None,None,state)
            t=state.redeem(state.mint());self.assertEqual(self.get('/v0/process-context/samples',t)[0],403)
            self.assertNotIn('context',json.loads(self.get('/v0/dashboard',t)[2]))

    def test_context_only_list_details_cursors_and_no_query_targets(self):
        t=self.token();summary=json.loads(self.get('/v0/dashboard',t)[2]);self.assertEqual(set(summary),{'format','history_only','monitoring_status','context'})
        page=json.loads(self.get('/v0/process-context/samples',t)[2]);self.assertEqual(len(page['items']),20)
        q=b'cursor='+page['next_cursor'].encode();self.assertEqual(self.get('/v0/process-context/samples',t,q)[0],200)
        self.assertEqual(self.get('/v0/process-context/samples',self.token(),q)[0],404)
        detail=json.loads(self.get('/v0/process-context/samples/'+page['items'][0]['sample_id'],t)[2]);self.assertEqual(detail['envelope']['historical_event_association'],'unverified')
        for query in (b'pid=17',b'path=/proc/17/exe',b'cursor=x&cursor=y',b'cursor=%41',b'limit=1'):
            self.assertIn(self.get('/v0/process-context/samples',t,query)[0],(403,404))
        for path in ('/v0/process/events','/v0/history','/v0/source-status','/v0/ssh/events','/v0/search/process'):
            self.assertEqual(self.get(path,t)[0],403)

    def test_logout_expiry_restart_host_origin_and_unavailable(self):
        t=self.token();self.assertEqual(self.get('/v0/process-context',t)[0],200)
        self.assertEqual(self.call('/v0/auth/logout','POST',b'{}',[(b'authorization',('Bearer '+t).encode())])[0],200)
        self.assertEqual(self.get('/v0/process-context',t)[0],403)
        t=self.token();self.clock[0]=300;self.assertEqual(self.get('/v0/process-context',t)[0],403)
        self.assertEqual(self.call('/v0/process-context',extra=[(b'host',b'evil')])[0],403)
        self.scheme='http';self.assertEqual(self.call('/')[0],403);self.scheme='https'
        self.app,_=make_app('127.0.0.1:18765',self.assets,None,None,self.state)
        self.assertEqual(self.get('/v0/process-context')[0],404)
        with self.assertRaises(Denied):self.state.authorize(self.token(),'dashboard:read')

if __name__=='__main__':unittest.main()
