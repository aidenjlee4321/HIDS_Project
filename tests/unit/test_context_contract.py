import unittest
from engine.ingestion import context_contract as c


def source():
    return dict(adapter='linux.procfs', profile=c.PROFILE, mode='synthetic',
                source_id='11111111-1111-4111-8111-111111111111',
                activation_id='22222222-2222-4222-8222-222222222222',
                lifecycle_activation_id='33333333-3333-4333-8333-333333333333',
                boot_id='44444444-4444-4444-8444-444444444444',
                generation='55555555-5555-4555-8555-555555555555')


def request():
    return dict(protocol_version=1, contract_version=c.VERSION, message_type='request',
                sample_id='66666666-6666-4666-8666-666666666666', source=source(),
                cause=dict(event_id='77777777-7777-4777-8777-777777777777', pid=17, tid=19, action='exec'),
                queued_ns='1000000000', clock='CLOCK_MONOTONIC')


def sample():
    value=request()
    value.pop('queued_ns'); value.pop('clock'); value['message_type']='sample'
    value.update(timing=dict(queued_ns='1000000000', begin_ns='1000000001', end_ns='1000000002',
                            clock='CLOCK_MONOTONIC', begin_at='2026-12-01T10:00:00.000001Z',
                            end_at='2026-12-01T10:00:00.000002Z'),
                 witness=dict(before_ticks='18446744073709551615', after_ticks='18446744073709551615',
                              ticks_per_second=100, consistency='consistent'),
                 fields=dict(executable=dict(state='observed', value=c.executable_value(b'/controlled/\xff executable')),
                             real_uid=dict(state='observed', value=0), effective_uid=dict(state='observed', value=4294967295)),
                 outcome='sampled', historical_event_association='unverified')
    return value


class ContextContract(unittest.TestCase):
    def invalid(self, value):
        with self.assertRaises(c.c.Invalid):
            c.validate(value, source(), 'synthetic')

    def test_roundtrip_and_non_utf8_path(self):
        value=sample()
        self.assertEqual(c.validate(c.decode(c.c.dump(value).encode()),source(),'synthetic'),value)
        self.assertEqual(c.executable_bytes(value['fields']['executable']['value']), b'/controlled/\xff executable')
        value['fields']['executable']['value']=c.executable_value(b'x'*4095)
        self.assertEqual(c.validate(c.decode(c.c.dump(value).encode()),source(),'synthetic'),value)
        self.assertEqual(c.request(request(),source(),'synthetic')['cause']['tid'],19)

    def test_legacy_scope_extra_fields_and_actor_claims_reject(self):
        for key in ('normalized','process','user','arguments','confidence','entity_id'):
            v=sample();v[key]={}
            self.invalid(v)
        for association in ('verified',True,None):
            v=sample();v['historical_event_association']=association;self.invalid(v)
        with self.assertRaises(c.c.Invalid):c.validate(sample(),source(),'live')
        v=sample();v['source']['generation']='88888888-8888-4888-8888-888888888888';self.invalid(v)

    def test_independent_fields_and_withholding_when_ambiguous(self):
        v=sample();v['fields']['executable']=dict(state='denied',value=None)
        c.validate(v,source(),'synthetic')
        v['witness']['consistency']='unknown';v['outcome']='unavailable'
        self.invalid(v)
        v['fields']={k:dict(state='unavailable_identity',value=None) for k in v['fields']}
        c.validate(v,source(),'synthetic')
        v['witness']['consistency']='changed';v['outcome']='changed'
        v['fields']={k:dict(state='changed',value=None) for k in v['fields']}
        c.validate(v,source(),'synthetic')

    def test_time_budgets_and_clock_roles(self):
        for key,number in [('begin_ns','999999999'),('end_ns','1020000002')]:
            v=sample();v['timing'][key]=number;self.invalid(v)
        v=sample();v['timing']['clock']='CLOCK_BOOTTIME';self.invalid(v)
        v=sample();v['timing']['begin_at']='2026-12-01T11:00:00.000001Z'
        c.validate(v,source(),'synthetic') # Wall time can step; never compare against kernel event time.
        v=sample();v['timing'].update(begin_ns='1250000001',end_ns='1250000002')
        self.invalid(v)
        v['outcome']='skipped_age';v['witness']=dict(before_ticks=None,after_ticks=None,ticks_per_second=None,consistency='unknown')
        v['fields']={k:dict(state='skipped_age',value=None) for k in v['fields']}
        c.validate(v,source(),'synthetic')

    def test_closed_parser_and_scalar_boundaries(self):
        for raw in (b'{"x":1,"x":2}',b'{"x":NaN}',b'['*100+b']'*100,b'x'*16385):
            with self.assertRaises(c.c.Invalid):c.decode(raw)
        for text in ('01','-1','+1','18446744073709551616'):
            v=sample();v['timing']['queued_ns']=text;self.invalid(v)
        for value in (True,-1,2**32,'1'):
            v=sample();v['fields']['real_uid']['value']=value;self.invalid(v)
        for raw in (b'\0',b'x'*4096):
            import base64
            text=base64.b64encode(raw).decode()
            v=sample();v['fields']['executable']['value']=[text[i:i+256] for i in range(0,len(text),256)];self.invalid(v)
        v=sample();v['fields']['executable']['value']=['////==='];self.invalid(v)
        v=sample();v['fields']['executable']['value']=['YQ','=='];self.invalid(v)

    def test_unavailable_cannot_conceal_changed_budget_or_stale_outcome(self):
        for state in ('changed','budget','skipped_age'):
            v=sample();v['outcome']='unavailable';v['witness']['consistency']='unknown'
            v['fields']={k:dict(state=state,value=None) for k in v['fields']};self.invalid(v)
        for begin,end in [('1250000001','1250000002'),('1000000001','1020000002')]:
            v=sample();v['outcome']='unavailable';v['witness']['consistency']='unknown'
            v['fields']={k:dict(state='invalid',value=None) for k in v['fields']}
            v['timing'].update(begin_ns=begin,end_ns=end);self.invalid(v)


if __name__=='__main__':unittest.main()
