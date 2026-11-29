"""Bounded frozen derived view, requiring exact already-authorized SSH links."""
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
import time
from api.history_view import FrozenView,ViewError,_private,_require,_bytes,_copy
from api.history_bounds import BoundedRows
from api.process_view import selection
from api.ssh_view import SshView
from engine.detection import ssh_rule as r
from engine.detection.ssh_findings_store import Store,PATH,source_digest,binding
from engine.ingestion.m1_contract import timestamp,utc_now,uuid_valid
FORMAT='hids.ssh.findings-view/1'
class FindingRows(BoundedRows):
    SPECS={'bindings':(2,[(k,'text',n,False) for k,n in [('binding',64),('source',36),('activation',36),('generation',36),('rule_hash',64),('snapshot',16384),('state',16)]]),'evaluations':(100,[(k,'text',n,False) for k,n in [('binding',64),('event_key',64),('source_digest',64),('state',16),('reason',64),('matched',512),('evaluated_at',64)]]),'findings':(100,[(k,'text',64,False) for k in ('finding_key','binding','event_key','source_digest')]+[('value','text',8192,False)])}
class FindingView(FrozenView):
    def __init__(self,rows,ssh,*,bindings=None,evaluation_counts=None):
        try:
            _require(isinstance(ssh,SshView) and type(rows) is list and len(rows)<=100)
            pairs=selection(ssh._selected);findings={};omitted=0;seen=set()
            self.incomplete_bindings=0 if bindings is None else sum(v['state']!='completed' for v in bindings.values());self.evaluation_counts=dict(evaluation_counts or {})
            for row in rows:
                raw=row['value'];v=json.loads(raw);_require(r.canonical(v)==raw and set(v)=={'finding_id','event_key','source_id','activation_id','source_digest','rule','severity','explanation','matched_values','evaluated_at','created_at','manual_evaluation'})
                _require(all(type(v[k]) is str and re.fullmatch('[0-9a-f]{64}',v[k]) for k in ('finding_id','event_key','source_digest')))
                _require((v['source_id'],v['activation_id']) in pairs and uuid_valid(v['source_id']) and uuid_valid(v['activation_id']))
                r.reference(v['rule']);_require(v['severity']=='informational' and v['explanation']==r.EXPLANATION and v['matched_values']==dict(predicate=r.PREDICATE,producer=r.PRODUCER) and v['manual_evaluation'] is True)
                _require(v['finding_id']==r.digest(dict(domain='hids.ssh.finding/1',event=v['event_key'],rule=r.REFERENCE)) and (row['finding_key'],row['event_key'],row['source_digest'])==(v['finding_id'],v['event_key'],v['source_digest']))
                timestamp(v['evaluated_at']);timestamp(v['created_at']);_require(v['finding_id'] not in seen);seen.add(v['finding_id'])
                if bindings is not None:
                    owner=bindings.get(row['binding']);_require(owner and (owner['source'],owner['activation'])==(v['source_id'],v['activation_id']) and owner['snapshot'].get(v['event_key'])==v['source_digest'])
                source=ssh._events.get(v['event_key'])
                if source is None:omitted+=1;continue
                e=source['envelope'];_require(e['source_id']==v['source_id'] and e['activation_id']==v['activation_id'] and source_digest(e)==v['source_digest'])
                _require(_bytes(v)<=32768);findings[v['finding_id']]=v
            order=sorted(findings,key=lambda k:(findings[k]['created_at'],k),reverse=True)
            self.truncated=len(order)>32;self._order=order[:32];self._events={k:findings[k] for k in self._order};self.omitted=omitted
            self.serialized_bytes=_bytes(self._events);_require(self.serialized_bytes<=1024*1024)
            self.id=secrets.token_hex(16);self.loaded_at=utc_now();self._cursor_key=secrets.token_bytes(32)
        except Exception:raise ViewError() from None
    def summary(self):return dict(format=FORMAT,view_id=self.id,view_loaded_at=self.loaded_at,manual_evaluation=True,history_only=True,monitoring_status='not_assessed',counts=dict(findings=len(self._events)),truncated=self.truncated,omitted_missing_source=self.omitted,incomplete_bindings=self.incomplete_bindings,evaluation_counts=dict(self.evaluation_counts))
    def detail(self,kind,key):
        _require(kind=='ssh-findings' and type(key) is str and key in self._events);return _copy(self._events[key])
    def page(self,kind,session,cursor=None):
        _require(kind=='ssh-findings' and type(session) is str)
        index=SshView._decode_cursor(self,cursor,kind,session) if cursor is not None else 0
        keys=self._order[index:index+20];index+=len(keys)
        result=dict(format=FORMAT,view_id=self.id,items=[_copy(self._events[k]) for k in keys],next_cursor=self._cursor(kind,index,session) if index<len(self._order) else None,truncated=self.truncated,omitted_missing_source=self.omitted,incomplete_bindings=self.incomplete_bindings,evaluation_counts=dict(self.evaluation_counts))
        _require(_bytes(result)<=65536);return result

def _load(path,identity,ssh):
    db=None;start=time.monotonic()
    try:
        _require(isinstance(ssh,SshView) and type(identity) is list and len(identity)==2 and all(type(n) is int and n>=0 for n in identity));_private(path.parent,True);_require(_private(path)==identity)
        _require({p.name for p in path.parent.iterdir()}<={'store.sqlite','store.sqlite-wal','store.sqlite-shm'})
        files={p:_private(p) for p in (path,Path(str(path)+'-wal'),Path(str(path)+'-shm'))}
        db=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True,isolation_level=None,timeout=.05);db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,65536);reader=FindingRows(db);reader.deadline=start+2
        db.set_progress_handler(lambda:int(time.monotonic()>=reader.deadline),1000)
        for pragma in ('query_only=ON','trusted_schema=OFF','busy_timeout=50','temp_store=MEMORY','cache_size=-1024'):db.execute('PRAGMA '+pragma)
        db.execute('BEGIN');Store.schema(db)
        pairs=selection(ssh._selected);where=' OR '.join('(source=? AND activation=?)' for _ in pairs);args=tuple(v for pair in sorted(pairs) for v in pair)
        selected_bindings={}
        for row in reader._read('bindings',where,args):
            p=dict(source=row['source'],activation=row['activation'],generation=row['generation'],rule=dict(r.REFERENCE))
            _require(row['binding']==binding(p) and row['rule_hash']==r.RULE_HASH and row['state'] in ('pending','completed'))
            snapshot=json.loads(row['snapshot']);_require(type(snapshot) is dict and len(snapshot)<=100 and r.canonical(snapshot)==row['snapshot'] and all(re.fullmatch('[0-9a-f]{64}',k) and type(v) is str and re.fullmatch('[0-9a-f]{64}',v) for k,v in snapshot.items()))
            row['snapshot']=snapshot;selected_bindings[row['binding']]=row
        predicate='binding IN (SELECT binding FROM bindings WHERE '+where+')'
        counts={};evaluation_keys={}
        for value in reader._read('evaluations',predicate,args):
            owner=selected_bindings[value['binding']];_require(owner['snapshot'].get(value['event_key'])==value['source_digest'] and value['state'] in ('matched','no_match','unable','error'));timestamp(value['evaluated_at'])
            counts[value['state']]=counts.get(value['state'],0)+1;evaluation_keys[(value['binding'],value['event_key'])]=value
        rows=reader._read('findings',predicate,args)
        for value in rows:
            evaluation=evaluation_keys.get((value['binding'],value['event_key']));_require(evaluation and evaluation['state']=='matched' and evaluation['source_digest']==value['source_digest'])
        _require(sum(v['state']=='matched' for v in evaluation_keys.values())==len(rows))
        for key,owner in selected_bindings.items():
            if owner['state']=='completed':_require({e:v['source_digest'] for (b,e),v in evaluation_keys.items() if b==key}==owner['snapshot'])
        result=FindingView(rows,ssh,bindings=selected_bindings,evaluation_counts=counts);reader.check();_require(all(_private(p)==v for p,v in files.items()));return result
    except Exception:raise ViewError() from None
    finally:
        if db is not None:db.close()
def load_view(selected,identity,ssh):
    _require(ssh._selected==selected);return _load(PATH,identity,ssh)
