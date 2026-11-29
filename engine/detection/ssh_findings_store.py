"""Independent bounded derived state. Never changes source or Audit/M4 stores."""
import json
import fcntl
import os
from pathlib import Path
import shutil
import sqlite3
import stat
from engine.database.m1_store import connect,profile,check_sidecars
from engine.ingestion.m1_security import private_directory,private_file
from engine.ingestion.m1_contract import uuid_valid,utc_now,timestamp
from engine.ingestion import m2_contract as c
from engine.detection import ssh_rule as r

PATH=Path('/var/lib/hids/ssh-findings/store.sqlite')
DDL=(
 'CREATE TABLE bindings (binding TEXT PRIMARY KEY, source TEXT NOT NULL, activation TEXT NOT NULL, generation TEXT NOT NULL, rule_hash TEXT NOT NULL, snapshot TEXT NOT NULL, state TEXT NOT NULL, UNIQUE(source,activation))',
 'CREATE TABLE evaluations (binding TEXT NOT NULL, event_key TEXT NOT NULL, source_digest TEXT NOT NULL, state TEXT NOT NULL, reason TEXT NOT NULL, matched TEXT NOT NULL, evaluated_at TEXT NOT NULL, PRIMARY KEY(binding,event_key))',
 'CREATE TABLE findings (finding_key TEXT PRIMARY KEY, binding TEXT NOT NULL, event_key TEXT NOT NULL, source_digest TEXT NOT NULL, value TEXT NOT NULL, UNIQUE(binding,event_key))')

def plan(value):
    r.require(type(value) is dict and set(value)=={'source','activation','generation','rule'} and all(uuid_valid(value[k]) for k in ('source','activation','generation')));r.reference(value['rule']);return json.loads(r.canonical(value))
def binding(value):return r.digest(dict(domain='hids.ssh.rule-binding/1',plan=plan(value)))
def source_digest(value):return __import__('hashlib').sha256(c.canonical(value).encode('ascii')).hexdigest()
def event_key(value):return __import__('hashlib').sha256(value['event_id'].encode('ascii')).hexdigest()

class Store:
    def __init__(self,path=PATH,*,clock=utc_now,fault=lambda _:None,authorize=lambda:None):
        self.path=Path(path);self.clock=clock;self.fault=fault;self.authorize=authorize;self.db=None
        self.authorize()
        private_directory(self.path.parent);fresh=not os.path.lexists(self.path)
        self.admission()
        if fresh:self.initialize()
        r.require(not any(os.path.lexists(p) for p in self.initial_files()))
        private_file(self.path,writable=True);check_sidecars(self.path);self.admission()
        try:
            self.db=connect(self.path);profile(self.db);self.db.execute('PRAGMA max_page_count=512');r.require(self.db.execute('PRAGMA max_page_count').fetchone()==(512,))
            self.schema(self.db)
        except BaseException:self.close();raise
    def initial_files(self):
        name=str(self.path)+'.initializing'
        return tuple(Path(name+suffix) for suffix in ('','-wal','-shm'))
    def initialize(self):
        # Serialize cooperative initializers on the directory itself, with no
        # persistent lock file. Only the unpublished, empty schema is recoverable.
        lock=os.open(self.path.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        db=None
        try:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            if os.path.lexists(self.path):return
            r.require(not any(os.path.lexists(Path(str(self.path)+suffix)) for suffix in ('-wal','-shm')))
            stage=self.initial_files()[0];self.admission()
            if not os.path.lexists(stage):
                r.require(not any(os.path.lexists(p) for p in self.initial_files()[1:]))
                fd=os.open(stage,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600);os.close(fd)
            private_file(stage,writable=True);check_sidecars(stage)
            db=connect(stage);db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,65536);db.execute('PRAGMA trusted_schema=OFF')
            rows=db.execute("SELECT typeof(sql),length(CAST(sql AS BLOB)),substr(sql,1,4097) FROM sqlite_master WHERE name NOT GLOB 'sqlite_*' LIMIT 4").fetchall()
            empty=not rows and db.execute('PRAGMA application_id').fetchone()==(0,) and db.execute('PRAGMA user_version').fetchone()==(0,)
            if not empty:
                self.schema(db)
                r.require(all(db.execute('SELECT count(*) FROM '+table).fetchone()==(0,) for table in ('bindings','evaluations','findings')))
            profile(db,fresh=True);db.execute('PRAGMA max_page_count=512');r.require(db.execute('PRAGMA max_page_count').fetchone()==(512,))
            if empty:
                db.execute('BEGIN IMMEDIATE')
                for sql in DDL:db.execute(sql)
                self.fault('init_after_schema')
                db.execute('PRAGMA application_id=1213420337');db.execute('PRAGMA user_version=1');self.fault('init_before_commit');self.authorize();db.execute('COMMIT');self.fault('init_after_commit')
            self.schema(db);r.require(all(db.execute('SELECT count(*) FROM '+table).fetchone()==(0,) for table in ('bindings','evaluations','findings')))
            r.require(db.execute('PRAGMA wal_checkpoint(TRUNCATE)').fetchone()==(0,0,0));db.close();db=None
            r.require(not any(os.path.lexists(p) for p in self.initial_files()[1:]));private_file(stage,writable=True)
            fd=os.open(stage,os.O_RDONLY|os.O_NOFOLLOW)
            try:os.fsync(fd)
            finally:os.close(fd)
            os.fsync(lock);self.fault('init_before_publish');self.authorize();r.require(not any(os.path.lexists(Path(str(self.path)+suffix)) for suffix in ('','-wal','-shm')));os.rename(stage,self.path);os.fsync(lock);self.fault('init_after_publish')
        finally:
            if db is not None:db.close()
            os.close(lock)
    @staticmethod
    def schema(db):
        r.require(db.execute('PRAGMA journal_mode').fetchone()==('wal',))
        r.require(db.execute('PRAGMA application_id').fetchone()==(1213420337,) and db.execute('PRAGMA user_version').fetchone()==(1,))
        rows=db.execute("SELECT typeof(sql),length(CAST(sql AS BLOB)),substr(sql,1,4097) FROM sqlite_master WHERE name NOT GLOB 'sqlite_*' LIMIT 4").fetchall()
        r.require(len(rows)==3 and all(t=='text' and type(n) is int and 0<n<=4096 for t,n,s in rows) and sorted(x[2] for x in rows)==sorted(DDL))
    def admission(self):
        files=[self.path,Path(str(self.path)+'-wal'),Path(str(self.path)+'-shm'),*self.initial_files()]
        r.require({p.name for p in self.path.parent.iterdir()}<={p.name for p in files})
        size=65536
        for p in files:
            try:s=p.lstat()
            except FileNotFoundError:continue
            r.require(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and s.st_uid==os.getuid());size+=s.st_size
        if size+4*1024*1024>16*1024*1024 or shutil.disk_usage(self.path.parent).free<260*1024*1024:raise sqlite3.OperationalError('derived_capacity')
    def transaction(self,operation):
        self.admission();self.authorize()
        try:
            self.db.execute('BEGIN IMMEDIATE');value=operation();self.fault('before_commit');self.authorize();self.db.execute('COMMIT');self.fault('after_commit');check_sidecars(self.path);return value
        except BaseException:
            if self.db.in_transaction:self.db.execute('ROLLBACK')
            raise
    def freeze(self,selected,events):
        selected=plan(selected);key=binding(selected);r.require(type(events) is list and len(events)<=100)
        snapshot={}
        for e in events:
            c.validate_event(e);r.require(e['source_id']==selected['source'] and e['activation_id']==selected['activation']);k=event_key(e);r.require(k not in snapshot);snapshot[k]=source_digest(e)
        raw=r.canonical(snapshot)
        def write():
            old=self.db.execute('SELECT source,activation,generation,rule_hash,snapshot FROM bindings WHERE binding=?',(key,)).fetchone()
            expected=(selected['source'],selected['activation'],selected['generation'],r.RULE_HASH,raw)
            if old:r.require(old==expected);return key
            r.require(self.db.execute('SELECT count(*) FROM bindings').fetchone()[0]<32)
            self.db.execute('INSERT INTO bindings VALUES (?,?,?,?,?,?,?)',(key,*expected,'pending'));return key
        return self.transaction(write)
    def put(self,selected,event,rule):
        selected=plan(selected);key=binding(selected);c.validate_event(event);k=event_key(event);d=source_digest(event)
        state,reason,matched=r.evaluate(event,rule);r.require(state in ('matched','no_match','unable','error'));when=self.clock();timestamp(when)
        def write():
            row=self.db.execute('SELECT snapshot FROM bindings WHERE binding=?',(key,)).fetchone();r.require(row and json.loads(row[0]).get(k)==d)
            old=self.db.execute('SELECT source_digest,state,reason,matched FROM evaluations WHERE binding=? AND event_key=?',(key,k)).fetchone();expected=(d,state,reason,r.canonical(matched))
            if old:
                r.require(old==expected)
                count=self.db.execute('SELECT count(*) FROM findings WHERE binding=? AND event_key=?',(key,k)).fetchone()[0];r.require(count==(1 if state=='matched' else 0));return state
            if self.db.execute('SELECT count(*) FROM evaluations').fetchone()[0]>=100:raise sqlite3.OperationalError('derived_capacity')
            self.db.execute('INSERT INTO evaluations VALUES (?,?,?,?,?,?,?)',(key,k,*expected,when))
            if state=='matched':
                fid=r.digest(dict(domain='hids.ssh.finding/1',event=k,rule=r.REFERENCE))
                value=dict(finding_id=fid,event_key=k,source_id=selected['source'],activation_id=selected['activation'],source_digest=d,rule=dict(r.REFERENCE),severity='informational',explanation=r.EXPLANATION,matched_values=matched,evaluated_at=when,created_at=when,manual_evaluation=True)
                self.db.execute('INSERT INTO findings VALUES (?,?,?,?,?)',(fid,key,k,d,r.canonical(value)))
            self.fault('after_insert');return state
        return self.transaction(write)
    def complete(self,selected):
        key=binding(selected)
        def write():
            row=self.db.execute('SELECT snapshot FROM bindings WHERE binding=?',(key,)).fetchone();r.require(row)
            expected=json.loads(row[0]);actual=dict(self.db.execute('SELECT event_key,source_digest FROM evaluations WHERE binding=?',(key,)).fetchall());r.require(actual==expected)
            self.db.execute("UPDATE bindings SET state='completed' WHERE binding=?",(key,))
        self.transaction(write)
    def close(self):
        if self.db is not None:self.db.close();self.db=None
