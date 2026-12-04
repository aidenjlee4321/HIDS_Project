import json
import tempfile
import unittest
from pathlib import Path
from api.dashboard_app import make_app
from api.history_view import ViewError
from api.investigation_view import InvestigationView, PREFIX
from api.investigation_search import PATH, SCOPE, page, query
from api.pilot_sessions import Sessions
from api.snapshot_search import InvalidSearch
from test_investigation_view import fixture
import test_history_http as existing


class SearchTests(unittest.TestCase):
    def test_full_slice_and_and_filters_with_complete_cursor_traversal(self):
        p, c = fixture(samples=128)
        view = InvestigationView(p, c)
        raw = b'effective_uid=4294967295&real_uid=0&executable_state=observed'
        result = page(view, 'session', raw)
        self.assertEqual((result['matched'], result['snapshot_count']), (128, 128))
        seen = []
        while True:
            seen.extend(i['sample_id'] for i in result['items'])
            if result['next_cursor'] is None:
                break
            result = page(view, 'session', raw + b'&cursor=' + result['next_cursor'].encode())
        self.assertEqual(seen, view.sample_order)
        self.assertEqual(len(set(seen)), 128)
        self.assertEqual(page(view, 'session', b'effective_uid=0')['matched'], 0)

    def test_unavailable_is_not_zero_and_filters_never_join_samples(self):
        def change(v, row):
            if row['ordinal'] == 1:
                v['fields']['real_uid'] = dict(state='denied', value=None)
                v['fields']['executable'] = dict(state='denied', value=None)
            else:
                v['fields']['real_uid']['value'] = 7
                v['fields']['effective_uid']['value'] = 0
        p, c = fixture(samples=2, change=change)
        view = InvestigationView(p, c)
        self.assertEqual(page(view, 's', b'real_uid=0')['matched'], 0)
        self.assertEqual(page(view, 's', b'executable_state=denied')['matched'], 1)
        self.assertEqual(page(view, 's', b'real_uid=7&effective_uid=4294967295')['matched'], 0)
        with self.assertRaises(ViewError):page(InvestigationView(p, None), 's')
        p, c = fixture(samples=0)
        self.assertEqual(page(InvestigationView(p, c), 's')['matched'], 0)

    def test_cursor_bound_to_session_view_family_filter_and_typed_offset(self):
        p, c = fixture()
        view = InvestigationView(p, c)
        token = page(view, 's', b'real_uid=0')['next_cursor']
        for target, session, raw in [
            (view, 'other', b'real_uid=0'), (InvestigationView(p, c), 's', b'real_uid=0'),
            (view, 's', b'real_uid=7'), (view, 's', b'effective_uid=4294967295'),
        ]:
            with self.assertRaises((ViewError, InvalidSearch)):
                page(target, session, raw + b'&cursor=' + token.encode())
        ordinary = view.page('samples', 's')['next_cursor']
        with self.assertRaises((ViewError, InvalidSearch)):page(view, 's', b'cursor=' + ordinary.encode())
        with self.assertRaises(ViewError):view.continuation('s', token)
        forged = view.seal(dict(kind='sample-search', family='samples', filter='x', next=True), 's')
        with self.assertRaises(InvalidSearch):page(view, 's', b'cursor=' + forged.encode())

    def test_noncanonical_duplicate_unknown_oversize_filters_rejected(self):
        invalid = [b'real_uid=-1', b'real_uid=00', b'real_uid=4294967296', b'real_uid=True',
                   b'real_uid=%30', b'real_uid=+0', b'real_uid=0&real_uid=0', b'cursor=',
                   b'executable_state=unknown', b'pid=17', b'path=/proc/17', b'real_uid=0&',
                   b'cursor=' + b'A'*513, b'x'*1025, b'cursor=a&cursor=b', b'from=2026']
        for raw in invalid:
            with self.subTest(raw=raw[:50]), self.assertRaises(InvalidSearch):query(raw)
        self.assertEqual(query(b'effective_uid=4294967295&real_uid=0')[0], dict(effective_uid='4294967295', real_uid='0'))

    def test_freeze_does_not_read_mutated_sources_or_mutate_retained_values(self):
        p, c = fixture()
        view = InvestigationView(p, c)
        original = json.dumps(view.samples, sort_keys=True)
        p._events.clear();c._events.clear()
        self.assertEqual(page(view, 's', b'real_uid=0')['matched'], 25)
        result = page(view, 's');result['coverage']['truncated'] = True
        self.assertFalse(view.families['context']['snapshot']['truncated'])
        self.assertEqual(json.dumps(view.samples, sort_keys=True), original)


class SearchHTTP(unittest.TestCase):
    call = existing.HistoryHTTPTest.call
    token = existing.HistoryHTTPTest.token
    get = existing.HistoryHTTPTest.get
    def setUp(self):
        tmp = tempfile.TemporaryDirectory();self.addCleanup(tmp.cleanup)
        self.assets = Path(tmp.name);(self.assets/'assets').mkdir();(self.assets/'dashboard.html').write_text('locked')
        self.clock = [0.];self.scheme = 'https'
        p, c = fixture();self.view = InvestigationView(p, c)
        self.use(SCOPE)
    def use(self, scope):
        self.state = Sessions(scope=scope, clock=lambda:self.clock[0])
        self.app, _ = make_app('127.0.0.1:18765', self.assets, None, None, self.state,
                              investigation=self.view if scope.startswith('process-investigation:') else None)
    def test_old_tokens_gain_no_new_search_or_family_rights(self):
        for scope in ('dashboard:read','dashboard:search','dashboard:inspect-search','dashboard:ssh',
                      'dashboard:ssh-findings','dashboard:ssh-evidence','process-context:read','process-investigation:read'):
            self.use(scope)
            self.assertEqual(self.get(PATH, self.token())[0], 403, scope)
        self.use(SCOPE);token = self.token()
        self.assertEqual(self.get(PATH, token, b'real_uid=0')[0], 200)
        for path in ('/v0/process/events','/v0/process-context','/v0/history','/v0/ssh/events','/v0/search/process','/v0/source-status'):
            self.assertEqual(self.get(path, token)[0], 403)
        self.assertEqual(self.get(PREFIX+'/samples', token)[0], 200)
    def test_errors_host_origin_logout_and_expiry_are_independent(self):
        token = self.token()
        self.assertEqual(self.get(PATH, token, b'real_uid=00')[0], 400)
        self.assertEqual(self.get(PATH, token, b'x'*1025)[0], 403)
        self.assertEqual(self.call(PATH, 'GET', b'', [(b'authorization', ('Bearer '+token).encode()),(b'origin',b'https://evil.invalid')])[0], 403)
        self.assertEqual(self.call('/v0/auth/logout','POST',b'{}',[(b'authorization',('Bearer '+token).encode())])[0], 200)
        self.assertEqual(self.get(PATH, token)[0], 403)
        token = self.token();self.clock[0] = 300
        self.assertEqual(self.get(PATH, token)[0], 403)


if __name__ == '__main__':unittest.main()
