import copy
import hashlib
import unittest
from api.context_view import ContextView,escaped
from api.history_view import ViewError
from engine.ingestion import context_contract as c
from tests.unit.test_context_contract import sample,source


def rows(count=25):
    out=[]
    for i in range(count):
        value=sample();value['sample_id']=f'{i:08x}-aaaa-4aaa-8aaa-aaaaaaaaaaaa'
        value['fields']['executable']['value']=c.executable_value(b'/synthetic/\xff\n\x1b</pre><img src=x onerror=alert(1)>')
        raw=c.c.dump(value)
        out.append(dict(ordinal=i+1,sample_id=value['sample_id'],**{k:value['source'][k] for k in ('source_id','activation_id','boot_id','generation')},
                        request_event_id=value['cause']['event_id'],received_at=value['timing']['end_at'],envelope=raw,digest=hashlib.sha256(raw.encode()).hexdigest()))
    return out,[{key:source()[key] for key in ('source_id','activation_id')}]


class ContextViewTests(unittest.TestCase):
    def test_immutable_bounded_pages_and_session_cursor(self):
        r,s=rows();view=ContextView(r,s,mode='synthetic');r.clear();s.clear()
        p=view.page('process-context','session');self.assertEqual(len(p['items']),20)
        self.assertEqual(len(view.page('process-context','session',p['next_cursor'])['items']),5)
        with self.assertRaises(ViewError):view.page('process-context','other',p['next_cursor'])
        with self.assertRaises(ViewError):view.page('ssh','session',p['next_cursor'])
        value=view.detail('process-context',p['items'][0]['sample_id']);self.assertIn('\\xff\\x0a\\x1b',value['executable_display']['text'])
        value['envelope']['fields']['real_uid']['value']=99
        self.assertEqual(view.detail('process-context',p['items'][0]['sample_id'])['envelope']['fields']['real_uid']['value'],0)
        summary=view.summary();self.assertEqual(summary['historical_event_association'],'unverified')
        self.assertEqual(summary['control_status'],'unknown');self.assertTrue(summary['history_may_be_incomplete'])

    def test_no_raw_control_directional_or_non_utf8_display(self):
        self.assertEqual(escaped(b'abc\\\n\xff'),r'abc\\\x0a\xff')
        r,s=rows(1);v=ContextView(r,s,mode='synthetic');item=v.page('process-context','s')['items'][0]
        self.assertTrue(item['executable_preview']['text'].isascii());self.assertNotIn('\x1b',item['executable_preview']['text'])

    def test_hash_projection_identity_count_and_scope_reject(self):
        for key,replacement in [('digest','a'*64),('sample_id','a'*36),('generation','aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa'),('ordinal',True),('request_event_id','bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb')]:
            r,s=rows(1);r[0][key]=replacement
            with self.assertRaises(ViewError):ContextView(r,s,mode='synthetic')
        r,s=rows(129)
        with self.assertRaises(ViewError):ContextView(r,s,mode='synthetic')
        r,s=rows(1);s.append(copy.deepcopy(s[0]))
        with self.assertRaises(ViewError):ContextView(r,s,mode='synthetic')

    def test_lossless_maximum_path_and_tick_detail_fit(self):
        r,s=rows(1);value=c.decode(r[0]['envelope'].encode());value['fields']['executable']['value']=c.executable_value(b'\xff'*4095)
        r[0]['envelope']=c.c.dump(value);r[0]['digest']=hashlib.sha256(r[0]['envelope'].encode()).hexdigest()
        view=ContextView(r,s,mode='synthetic');detail=view.detail('process-context',value['sample_id'])
        self.assertEqual(len(detail['executable_display']['text']),16380)
        self.assertEqual(detail['envelope']['witness']['before_ticks'],str(2**64-1))

if __name__=='__main__':unittest.main()
