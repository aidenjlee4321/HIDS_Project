"""Root-selected frozen SSH projection. No journal collection or request-time SQL."""
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
import time
from api.history_bounds import BoundedRows
from api.history_view import FrozenView,ViewError,_require,_private,_bytes,_copy
from api.process_view import selection
from engine.database.m2_store import DDL
from engine.ingestion import m2_contract as c
from engine.ingestion.m1_contract import timestamp,utc_now

STORE=Path('/var/lib/hids/ssh/store.sqlite')
FORMAT='hids.ssh.history-view/1'
LIMITS=dict(events=128,activations=2,page_items=20,response_bytes=65536,detail_bytes=32768,serialized_view_bytes=4194304)
COLUMNS=[('event_id','text',1064,False),('source','text',36,False),('cursor','text',512,False),('kind','text',32,False),('canonical','text',65536,False),('envelope','text',65536,False),('revision','integer',20,False),('received_at','text',64,False),('stored_at','text',64,False)]

class SshView(FrozenView):
    def __init__(self,rows,selected,*,truncated=False):
        try:
            pairs=selection(selected);_require(type(rows) is list and len(rows)<=128 and type(truncated) is bool)
            events={};revisions=set()
            for row in rows:
                _require(type(row) is dict and set(row)=={x[0] for x in COLUMNS})
                raw=row['envelope'];event=c.validate_event(c.decode(raw.encode('ascii')))
                _require(c.frame(event)[:-1].decode('ascii')==raw and c.canonical(event)==row['canonical'])
                _require((event['source_id'],event['activation_id']) in pairs and row['source']==event['source_id'] and row['cursor']==event['cursor'] and row['kind']==event['message_type'] and row['event_id']==event['event_id'])
                _require(type(row['revision']) is int and 0<row['revision']<2**63 and (row['source'],row['revision']) not in revisions)
                revisions.add((row['source'],row['revision']));timestamp(row['received_at']);timestamp(row['stored_at'])
                key=hashlib.sha256(row['event_id'].encode('ascii')).hexdigest();_require(key not in events)
                value=dict(event_key=key,storage_revision=str(row['revision']),received_at=row['received_at'],stored_at=row['stored_at'],envelope=event)
                _require(_bytes(value)<=LIMITS['detail_bytes']);events[key]=value
            self._events=events;self._order=sorted(events,key=lambda k:(events[k]['stored_at'],k),reverse=True)
            self._selected=_copy(selected);self.truncated=truncated
            self.serialized_bytes=_bytes(dict(events=events,selected=selected));_require(self.serialized_bytes<=LIMITS['serialized_view_bytes'])
            self.id=secrets.token_hex(16);self.loaded_at=utc_now();self._cursor_key=secrets.token_bytes(32)
        except Exception:raise ViewError() from None

    def summary(self):
        return dict(format=FORMAT,view_id=self.id,view_loaded_at=self.loaded_at,history_only=True,monitoring_status='not_assessed',ordering='storage_time_descending_then_key',truncated=self.truncated,counts=dict(events=len(self._events)),selected_activations=_copy(self._selected),limits=dict(LIMITS),activity_wall_time_reason='not_established',journal_time_role='journal timestamp; not asserted authentication activity time')

    def detail(self,kind,key):
        _require(kind=='ssh' and type(key) is str and re.fullmatch('[0-9a-f]{64}',key) and key in self._events)
        return _copy(self._events[key])

    def page(self,kind,session,cursor=None):
        _require(kind=='ssh' and type(session) is str)
        # FrozenView validates the same canonical domain-bound cursor used here.
        index=self._decode_cursor(cursor,kind,session) if cursor is not None else 0
        items=[]
        for key in self._order[index:index+20]:
            value=self._events[key];e=value['envelope'];message=e.get('fields',{}).get('MESSAGE','')
            items.append(dict(event_key=key,kind=e['message_type'],reason=e.get('reason'),message_preview=dict(text=message[:200],truncated=len(message)>200),observed_at=e['observation']['observed_at'],received_at=value['received_at'],journal=e.get('journal')))
        index+=len(items)
        result=dict(format=FORMAT,view_id=self.id,items=items,next_cursor=self._cursor(kind,index,session) if index<len(self._order) else None)
        _require(_bytes(result)<=LIMITS['response_bytes']);return result

    def _decode_cursor(self,cursor,kind,session):
        import base64,hmac
        try:
            _require(type(cursor) is str and re.fullmatch('[A-Za-z0-9_-]{1,512}',cursor))
            raw=base64.urlsafe_b64decode(cursor+'='*((-len(cursor))%4));_require(len(raw)>32 and base64.urlsafe_b64encode(raw).decode().rstrip('=')==cursor)
            payload,mac=raw[:-32],raw[-32:];expected=hmac.digest(self._cursor_key,hashlib.sha256(session.encode()).digest()+b'\0'+payload,'sha256');_require(hmac.compare_digest(mac,expected))
            value=c.decode(payload);_require(c.frame(value)[:-1]==payload and set(value)=={'v','view','kind','next'} and type(value['v']) is int and value['v']==1 and value['view']==self.id and value['kind']==kind and type(value['next']) is int and 0<value['next']<len(self._order));return value['next']
        except Exception:raise ViewError() from None

class SshRows(BoundedRows):
    # Raw rows temporarily include both immutable canonical and envelope text.
    # The validated projection remains capped at 4 MiB; all families at 8 MiB.
    MAX_BYTES=8*1024*1024
    SPECS={'dispositions':(128,COLUMNS)}

def _load(path,selected,identity):
    db=None;start=time.monotonic()
    try:
        pairs=selection(selected);_private(path.parent,True)
        for parent in path.parent.parents:
            info=parent.lstat();_require(info.st_uid in (0,os.geteuid()) and (not info.st_mode&0o022 or info.st_uid==0 and info.st_mode&0o1000))
        _require(type(identity) is list and len(identity)==2 and all(type(n) is int and n>=0 for n in identity) and _private(path)==identity)
        _require({p.name for p in path.parent.iterdir()}<={'store.sqlite','store.sqlite-wal','store.sqlite-shm'})
        files={p:_private(p) for p in (path,Path(str(path)+'-wal'),Path(str(path)+'-shm'))}
        db=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True,isolation_level=None,timeout=.05)
        db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,1024*1024);reader=SshRows(db);reader.deadline=start+2
        db.set_progress_handler(lambda:int(time.monotonic()>=reader.deadline),1000)
        for pragma in ('query_only=ON','trusted_schema=OFF','busy_timeout=50','temp_store=MEMORY','cache_size=-1024'):db.execute('PRAGMA '+pragma)
        db.execute('BEGIN')
        _require(db.execute('PRAGMA user_version').fetchone()==(2,) and db.execute('PRAGMA journal_mode').fetchone()==('wal',))
        schema=db.execute("SELECT typeof(sql),length(CAST(sql AS BLOB)),substr(sql,1,8193) FROM sqlite_master WHERE name NOT GLOB 'sqlite_*' LIMIT 5").fetchall()
        _require(len(schema)==len(DDL) and all(t=='text' and type(n) is int and 0<n<=8192 for t,n,s in schema) and sorted(s for t,n,s in schema)==sorted(DDL))
        where=' OR '.join('(source=? AND json_extract(envelope,\'$.activation_id\')=?)' for _ in pairs)
        # JSON SQL extraction is bounded by the SQLite length cap; full independent
        # closed validation follows before any row is exposed.
        args=tuple(v for pair in sorted(pairs) for v in pair);reader.truncated=False
        rows=reader._read('dispositions',where,args,order_by=' ORDER BY stored_at DESC,event_id DESC',truncate=True)
        view=SshView(rows,selected,truncated=reader.truncated);reader.check();_require(all(_private(p)==v for p,v in files.items()));return view
    except Exception:raise ViewError() from None
    finally:
        if db is not None:db.close()

def load_view(selected,identity):return _load(STORE,selected,identity)
