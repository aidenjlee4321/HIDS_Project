"""Fresh root-selected frozen context observations, never historical actors."""
import hashlib
import os
from pathlib import Path
import re
import secrets
import sqlite3
import time
from api.history_bounds import BoundedRows
from api.history_view import FrozenView,ViewError,_require,_private,_bytes,_copy
from api.process_view import selection
from api.ssh_view import SshView
from engine.database.context_store import APP_ID,EXPECTED,PATH
from engine.ingestion import context_contract as c

FORMAT='hids.process.context-view/1'
LIMITS=dict(samples=128,activations=2,page_items=20,response_bytes=65536,detail_bytes=32768,serialized_view_bytes=4194304)
COLUMNS=[('ordinal','integer',20,False)]+[(key,'text',36,False) for key in ('sample_id','source_id','activation_id','boot_id','generation','request_event_id')]+[('received_at','text',64,False),('envelope','text',16384,False),('digest','text',64,False)]


def escaped(raw):
    return ''.join(chr(byte) if 32<=byte<127 and byte!=92 else '\\\\' if byte==92 else '\\x'+format(byte,'02x') for byte in raw)


class ContextView(FrozenView):
    # Reuse only the common frozen cursor MAC/decoder; no SSH data/rights.
    _decode_cursor=SshView._decode_cursor

    def __init__(self,rows,selected,*,truncated=False,mode='live'):
        try:
            pairs=selection(selected);_require(type(rows) is list and len(rows)<=128 and type(truncated) is bool)
            events={};positions=set()
            for row in rows:
                _require(type(row) is dict and set(row)=={spec[0] for spec in COLUMNS})
                event=c.decode(row['envelope'].encode('ascii'));c.validate(event,event['source'],mode)
                _require(c.c.dump(event)==row['envelope'] and hashlib.sha256(row['envelope'].encode('ascii')).hexdigest()==row['digest'])
                source=event['source'];_require((source['source_id'],source['activation_id']) in pairs)
                for key in ('source_id','activation_id','boot_id','generation'):_require(row[key]==source[key])
                _require(row['sample_id']==event['sample_id'] and row['request_event_id']==event['cause']['event_id'])
                _require(type(row['ordinal']) is int and 0<row['ordinal']<2**63 and row['ordinal'] not in positions)
                positions.add(row['ordinal']);_require(row['sample_id'] not in events);c.c.timestamp(row['received_at'])
                field=event['fields']['executable']
                display=escaped(c.executable_bytes(field['value'])) if field['state']=='observed' else None
                value=dict(sample_id=event['sample_id'],arrival_ordinal=str(row['ordinal']),received_at=row['received_at'],envelope=event,
                           executable_display=dict(encoding='escaped_bytes',text=display),
                           request_provenance_label='Event that requested this lookup')
                _require(_bytes(value)<=LIMITS['detail_bytes']);events[event['sample_id']]=value
            self._events=events;self._order=sorted(events,key=lambda key:int(events[key]['arrival_ordinal']),reverse=True)
            self._selected=_copy(selected);self.truncated=truncated
            self.serialized_bytes=_bytes(dict(samples=events,selected=selected));_require(self.serialized_bytes<=LIMITS['serialized_view_bytes'])
            self.id=secrets.token_hex(16);self.loaded_at=c.c.utc_now();self._cursor_key=secrets.token_bytes(32)
        except Exception:raise ViewError() from None

    def summary(self):
        return dict(format=FORMAT,view_id=self.id,view_loaded_at=self.loaded_at,history_only=True,monitoring_status='not_assessed',
                    historical_event_association='unverified',history_may_be_incomplete=True,control_status='unknown',
                    ordering='storage_arrival_descending',truncated=self.truncated,counts=dict(samples=len(self._events)),
                    selected_activations=_copy(self._selected),limits=dict(LIMITS))

    def detail(self,kind,key):
        _require(kind=='process-context' and c.c.uuid_valid(key) and key in self._events)
        return _copy(self._events[key])

    def page(self,kind,session,cursor=None):
        _require(kind=='process-context' and type(session) is str)
        index=self._decode_cursor(cursor,kind,session) if cursor is not None else 0
        items=[]
        for key in self._order[index:index+20]:
            value=self._events[key];event=value['envelope'];text=value['executable_display']['text']
            items.append(dict(sample_id=key,sampled_at=event['timing']['begin_at'],outcome=event['outcome'],
                              request_provenance=_copy(event['cause']),historical_event_association='unverified',
                              executable_preview=dict(text=text[:160] if text is not None else None,truncated=text is not None and len(text)>160),
                              field_states={key:field['state'] for key,field in event['fields'].items()}))
        index+=len(items)
        result=dict(format=FORMAT,view_id=self.id,items=items,next_cursor=self._cursor(kind,index,session) if index<len(self._order) else None)
        _require(_bytes(result)<=LIMITS['response_bytes']);return result


class ContextRows(BoundedRows):SPECS={'context_samples':(128,COLUMNS)}


def _load(path,selected,identity,*,budget=None):
    db=None;began=time.monotonic();path=Path(path)
    try:
        pairs=selection(selected);_private(path.parent,True)
        for parent in path.parent.parents:
            info=parent.lstat();_require(info.st_uid in (0,os.geteuid()) and (not info.st_mode&0o022 or info.st_uid==0 and info.st_mode&0o1000))
        _require(type(identity) is list and len(identity)==2 and all(type(n) is int and n>=0 for n in identity) and _private(path)==identity)
        _require({p.name for p in path.parent.iterdir()}<={'store.sqlite','store.sqlite-wal','store.sqlite-shm'})
        files={p:_private(p) for p in (path,Path(str(path)+'-wal'),Path(str(path)+'-shm'))}
        db=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True,isolation_level=None,timeout=.05)
        db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,65536);reader=ContextRows(db,budget=budget);reader.deadline=budget.deadline if budget is not None else began+2;reader.truncated=False
        db.set_progress_handler(lambda:int(reader.clock()>=reader.deadline),1000)
        for pragma in ('query_only=ON','trusted_schema=OFF','busy_timeout=50','temp_store=MEMORY','cache_size=-1024'):db.execute('PRAGMA '+pragma)
        db.execute('BEGIN')
        _require(db.execute('PRAGMA application_id').fetchone()==(APP_ID,) and db.execute('PRAGMA user_version').fetchone()==(1,) and db.execute('PRAGMA journal_mode').fetchone()==('wal',))
        schema=db.execute("SELECT typeof(sql),length(CAST(sql AS BLOB)),substr(sql,1,8193),substr(type,1,33),substr(name,1,65) FROM sqlite_master WHERE name NOT GLOB 'sqlite_*' LIMIT 4").fetchall()
        _require(len(schema)==len(EXPECTED) and all(t=='text' and type(n) is int and 0<n<=8192 for t,n,v,kind,name in schema))
        _require(sorted((kind,name,v) for t,n,v,kind,name in schema)==EXPECTED)
        where=' OR '.join('(source_id=? AND activation_id=?)' for _ in pairs);args=tuple(value for pair in sorted(pairs) for value in pair)
        rows=reader._read('context_samples',where,args,order_by=' ORDER BY ordinal DESC',truncate=True)
        view=ContextView(rows,selected,truncated=reader.truncated);reader.check();_require(all(_private(p)==before for p,before in files.items()));return view
    except Exception:raise ViewError() from None
    finally:
        if db is not None:db.close()


def load_view(selected,identity):return _load(PATH,selected,identity)
