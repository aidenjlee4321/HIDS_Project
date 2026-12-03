"""R-04 closed sampled-context contract; never historical actor enrichment."""
import base64
import re
from engine.ingestion import process_contract as c

VERSION = 'process.context/0.1.0'
PROFILE = 'linux.proc.sample/1'
REQUEST_LIMIT = 1024
RESULT_LIMIT = 16384
RESPONSE_LIMIT = 1024
AGE_NS = 250_000_000
BUDGET_NS = 20_000_000
STATES = frozenset(('observed', 'denied', 'exited', 'changed', 'invalid', 'budget',
                    'skipped_age', 'unavailable_identity', 'not_observed'))


def decimal(value):
    c.require(type(value) is str and re.fullmatch(r'0|[1-9][0-9]{0,19}', value) is not None)
    c.require(int(value) <= 2**64-1)
    return int(value)


def scope(value, mode='live'):
    c.keys(value, 'adapter profile mode source_id activation_id lifecycle_activation_id boot_id generation')
    c.require(mode in ('live', 'synthetic') and value['mode'] == mode)
    c.require(value['adapter'] == 'linux.procfs' and value['profile'] == PROFILE)
    for key in ('source_id', 'activation_id', 'lifecycle_activation_id', 'generation'):
        c.require(c.uuid_valid(value[key]))
    c.canonical_uuid(value['boot_id'])
    return value


def cause(value):
    c.keys(value, 'event_id pid tid action')
    c.require(c.uuid_valid(value['event_id']) and value['action'] in ('fork', 'exec'))
    for key in ('pid', 'tid'):
        c.integer(value[key], 1, 2147483647)


def envelope(value, expected, kind, mode):
    c.require(type(value['protocol_version']) is int and value['protocol_version'] == 1,
              'unsupported_version')
    c.require(value['contract_version'] == VERSION and value['message_type'] == kind,
              'unsupported_version')
    scope(expected, mode)
    scope(value['source'], mode)
    c.require(value['source'] == expected and c.uuid_valid(value['sample_id']))
    cause(value['cause'])


def request(value, expected, mode='live'):
    c.keys(value, 'protocol_version contract_version message_type sample_id source cause queued_ns clock')
    envelope(value, expected, 'request', mode)
    c.require(value['clock'] == 'CLOCK_MONOTONIC')
    decimal(value['queued_ns'])
    c.require(len(c.dump(value).encode('ascii')) <= REQUEST_LIMIT, 'frame_too_large')
    return value


def executable_bytes(value):
    # Fixed base64 chunks retain the legacy parser's 256-character string bound.
    c.require(type(value) is list and 1 <= len(value) <= 22)
    c.require(all(type(v) is str and 1 <= len(v) <= 256 for v in value))
    c.require(all(len(v) == 256 for v in value[:-1]))
    text=''.join(value)
    c.require(len(text) <= 5460)
    try:
        raw=base64.b64decode(text, validate=True)
    except (ValueError, TypeError):
        raise c.Invalid() from None
    c.require(1 <= len(raw) < 4096 and b'\0' not in raw
              and base64.b64encode(raw).decode('ascii') == text)
    return raw


def executable_value(raw):
    text=base64.b64encode(raw).decode('ascii')
    value=[text[i:i+256] for i in range(0,len(text),256)]
    executable_bytes(value)
    return value


def field(value, executable=False):
    c.keys(value, 'state value')
    c.require(type(value['state']) is str and value['state'] in STATES)
    if value['state'] != 'observed':
        c.require(value['value'] is None)
    elif executable:
        executable_bytes(value['value'])
    else:
        c.integer(value['value'], 0, 4294967295)


def validate(value, expected, mode='live'):
    c.keys(value, 'protocol_version contract_version message_type sample_id source cause timing witness fields outcome historical_event_association')
    envelope(value, expected, 'sample', mode)
    c.require(value['historical_event_association'] == 'unverified')
    t = value['timing']
    c.keys(t, 'queued_ns begin_ns end_ns clock begin_at end_at')
    c.require(t['clock'] == 'CLOCK_MONOTONIC')
    queued, begin, end = (decimal(t[k]) for k in ('queued_ns', 'begin_ns', 'end_ns'))
    c.require(queued <= begin <= end)
    # Wall-clock adjustments do not rewrite or invalidate monotonic provenance.
    c.timestamp(t['begin_at']); c.timestamp(t['end_at'])
    w = value['witness']
    c.keys(w, 'before_ticks after_ticks ticks_per_second consistency')
    c.require(w['consistency'] in ('consistent', 'changed', 'unknown'))
    for key in ('before_ticks', 'after_ticks'):
        if w[key] is not None:
            decimal(w[key])
    if w['ticks_per_second'] is not None:
        c.integer(w['ticks_per_second'], 1, 1000000)
    if w['before_ticks'] is not None or w['after_ticks'] is not None:
        c.require(w['ticks_per_second'] is not None)
    f = value['fields']
    c.keys(f, 'executable real_uid effective_uid')
    for key in f:
        field(f[key], key == 'executable')
    outcome = value['outcome']
    c.require(outcome in ('sampled', 'unavailable', 'changed', 'budget', 'skipped_age'))
    if outcome != 'skipped_age':c.require(begin-queued <= AGE_NS)
    if outcome not in ('budget','skipped_age'):c.require(end-begin <= BUDGET_NS)
    if outcome == 'unavailable':
        c.require(all(v['state'] not in ('changed','budget','skipped_age') for v in f.values()))
    if outcome == 'sampled':
        c.require(begin-queued <= AGE_NS and end-begin <= BUDGET_NS)
        c.require(w['consistency'] == 'consistent' and w['before_ticks'] is not None
                  and w['before_ticks'] == w['after_ticks'] and w['ticks_per_second'] is not None)
        c.require(all(v['state'] not in ('changed', 'budget', 'skipped_age', 'unavailable_identity') for v in f.values()))
    else:
        c.require(all(v['value'] is None and v['state'] != 'observed' for v in f.values()))
        if outcome == 'changed':
            c.require(w['consistency'] == 'changed' and all(v['state'] == 'changed' for v in f.values()))
        else:
            c.require(w['consistency'] == 'unknown')
        if outcome == 'skipped_age':
            c.require(begin-queued > AGE_NS and all(v['state'] == 'skipped_age' for v in f.values()))
        if outcome == 'budget':
            c.require(all(v['state'] == 'budget' for v in f.values()))
    c.require(len(c.dump(value).encode('ascii')) <= RESULT_LIMIT, 'frame_too_large')
    return value


def decode(raw, request_frame=False):
    return c.bounded_decode(raw, REQUEST_LIMIT if request_frame else RESULT_LIMIT)


def acknowledgement(sample_id, result):
    c.require(c.uuid_valid(sample_id) and result in ('stored', 'duplicate'))
    return dict(protocol_version=1, message_type='context_ack', sample_id=sample_id, result=result)
