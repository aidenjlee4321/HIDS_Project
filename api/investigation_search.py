"""D-SEARCH: typed matching of the already frozen sample family only."""
import hashlib
import re
from api.history_view import ViewError, _bytes, _copy
from api.snapshot_search import InvalidSearch, canonical
from engine.ingestion.context_contract import STATES

PATH = '/v0/process-investigation/search/samples'
SCOPE = 'process-investigation:search'
FORMAT = 'hids.process.investigation-search/1'


def query(raw):
    if type(raw) is not bytes or len(raw) > 1024:
        raise InvalidSearch()
    values = {}
    if raw:
        pairs = raw.split(b'&')
        if len(pairs) > 6:
            raise InvalidSearch()
        for pair in pairs:
            # Every accepted value has a literal ASCII representation. Escapes,
            # signs, whitespace and alternate numeric spellings are not aliases.
            match = re.fullmatch(rb'(real_uid|effective_uid|executable_state|cursor)=([A-Za-z0-9_-]+)', pair)
            if match is None:
                raise InvalidSearch()
            key, value = (s.decode('ascii') for s in match.groups())
            if key in values:
                raise InvalidSearch()
            values[key] = value
    cursor = values.pop('cursor', None)
    if cursor is not None and len(cursor) > 512:
        raise InvalidSearch()
    for key, value in values.items():
        if key == 'executable_state':
            if value not in STATES:
                raise InvalidSearch()
        elif not re.fullmatch(r'0|[1-9][0-9]{0,9}', value) or int(value) > 4294967295:
            raise InvalidSearch()
    return dict(sorted(values.items())), cursor


def page(view, session, raw=b''):
    filters, cursor = query(raw)
    # An unavailable family cannot produce a complete-looking zero-match result.
    if not view.families['context']['available']:
        raise ViewError()
    matches = []
    for key in view.sample_order:
        fields = view.samples[key]['envelope']['fields']
        if any(fields[name]['state'] != 'observed' or fields[name]['value'] != int(value)
               for name, value in filters.items() if name in ('real_uid', 'effective_uid')):
            continue
        if 'executable_state' in filters and fields['executable']['state'] != filters['executable_state']:
            continue
        matches.append(key)
    fingerprint = hashlib.sha256(canonical(filters).encode('ascii')).hexdigest()
    def payload(index):
        return dict(kind='sample-search', family='samples', filter=fingerprint, next=index)
    index = 0
    if cursor is not None:
        value = view.open(cursor, session)
        index = value.get('next')
        if type(index) is not int or not 0 < index < len(matches) or value != dict(v=1, view=view.id, **payload(index)):
            raise InvalidSearch()
    def envelope(items, end):
        return dict(format=FORMAT, family='samples', view_id=view.id, filters=filters,
                    matched=len(matches), snapshot_count=len(view.sample_order),
                    ordering='context_storage_arrival_descending', loaded_at=view.loaded_at,
                    coverage=_copy(view.families['context']['snapshot']), items=items,
                    next_cursor=view.seal(payload(end), session) if end < len(matches) else None)
    items = []
    while index < len(matches) and len(items) < 20:
        candidate = items + [view.sample_item(matches[index])]
        if _bytes(envelope(candidate, index + 1)) > 65536:
            if not items:
                raise ViewError()
            break
        items = candidate
        index += 1
    result = envelope(items, index)
    if _bytes(result) > 65536:
        raise ViewError()
    return result
