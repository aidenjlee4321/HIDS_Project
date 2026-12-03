"""R-04 independent bounded observations; no lifecycle writes or OS sampling."""
import fcntl
import hashlib
import os
from pathlib import Path
import sqlite3
import stat
from engine.database.m1_store import connect, check_sidecars
from engine.ingestion.m1_security import private_directory, private_file
from engine.ingestion import context_contract as k

PATH = Path('/var/lib/hids/process-context/store.sqlite')
APP_ID = 0x48435431
MAX_ROWS = 10000
MAX_BYTES = 64*1024*1024
MIN_FREE = 256*1024*1024
MAX_PAGES = 4096
WRITE_RESERVE = (MAX_PAGES+2)*(4096+24)+65536
DDL = (
    'CREATE TABLE context_samples (ordinal INTEGER PRIMARY KEY AUTOINCREMENT, sample_id TEXT NOT NULL UNIQUE, source_id TEXT NOT NULL, activation_id TEXT NOT NULL, boot_id TEXT NOT NULL, generation TEXT NOT NULL, request_event_id TEXT NOT NULL, received_at TEXT NOT NULL, envelope TEXT NOT NULL, digest TEXT NOT NULL)',
    'CREATE INDEX context_activation ON context_samples(source_id,activation_id,ordinal)',
)


def expected_schema():
    db=sqlite3.connect(':memory:')
    try:
        for sql in DDL: db.execute(sql)
        return sorted(db.execute("SELECT type,name,sql FROM sqlite_master WHERE name NOT GLOB 'sqlite_*'").fetchall())
    finally: db.close()


EXPECTED = expected_schema()


class Store:
    def __init__(self, path, source, *, authorize, mode='live', max_rows=MAX_ROWS,
                 fault=lambda _:None, space=None):
        k.scope(source, mode)
        k.c.require(callable(authorize))
        k.c.integer(max_rows, 1, MAX_ROWS)
        self.path=Path(path); self.source=dict(source); self.mode=mode
        self.authorize=authorize; self.fault=fault; self.max_rows=max_rows
        self.space=space or self.available; self.db=None; self.last_commit=None
        self.authorize(); private_directory(self.path.parent); self.admit()
        if not os.path.lexists(self.path): self.initialize()
        k.c.require(not any(os.path.lexists(p) for p in self.staging()))
        private_file(self.path,writable=True); check_sidecars(self.path)
        try:
            self.db=connect(self.path); self.configure(self.db); self.schema(self.db); self.admit()
        except BaseException: self.close(); raise

    def staging(self):
        return tuple(Path(str(self.path)+'.initializing'+s) for s in ('','-wal','-shm','-journal'))

    def available(self):
        info=os.statvfs(self.path.parent)
        if info.f_flag & os.ST_RDONLY: raise OSError('filesystem_read_only')
        return info.f_bavail*info.f_frsize

    def admit(self):
        allowed={self.path.name+s for s in ('','-wal','-shm','-journal')}
        allowed.update(p.name for p in self.staging())
        size=0
        for p in self.path.parent.iterdir():
            s=p.lstat()
            k.c.require(p.name in allowed and stat.S_ISREG(s.st_mode) and s.st_nlink==1
                        and s.st_uid==os.getuid() and stat.S_IMODE(s.st_mode)==0o600,'capacity_exceeded')
            size+=max(s.st_size,s.st_blocks*512)
        free=self.space()
        k.c.require(type(free) is int and size+WRITE_RESERVE<=MAX_BYTES
                    and free>=MIN_FREE+WRITE_RESERVE,'capacity_exceeded')

    @staticmethod
    def configure(db, fresh=False):
        db.execute('PRAGMA trusted_schema=OFF'); db.execute('PRAGMA busy_timeout=20')
        db.execute('PRAGMA temp_store=MEMORY'); db.execute('PRAGMA cache_size=-1024')
        if hasattr(db,'setlimit'): db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,65536)
        if fresh: k.c.require(db.execute('PRAGMA journal_mode=WAL').fetchone()==('wal',))
        k.c.require(db.execute('PRAGMA journal_mode').fetchone()==('wal',))
        k.c.require(db.execute('PRAGMA page_size').fetchone()==(4096,))
        k.c.require(db.execute('PRAGMA max_page_count=4096').fetchone()==(4096,))
        db.execute('PRAGMA synchronous=FULL'); db.execute('PRAGMA wal_autocheckpoint=64')
        db.execute('PRAGMA journal_size_limit=0')

    @staticmethod
    def schema(db):
        k.c.require(db.execute('PRAGMA application_id').fetchone()==(APP_ID,)
                    and db.execute('PRAGMA user_version').fetchone()==(1,))
        rows=db.execute("SELECT type,name,sql FROM sqlite_master WHERE name NOT GLOB 'sqlite_*' LIMIT 4").fetchall()
        k.c.require(sorted(rows)==EXPECTED)

    def initialize(self):
        lock=os.open(self.path.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        db=None
        try:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            if os.path.lexists(self.path): return
            k.c.require(not any(os.path.lexists(Path(str(self.path)+s)) for s in ('-wal','-shm','-journal')))
            stage=self.staging()[0]; self.admit(); self.authorize()
            if not os.path.lexists(stage):
                k.c.require(not any(os.path.lexists(p) for p in self.staging()[1:]))
                fd=os.open(stage,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600); os.close(fd)
            private_file(stage,writable=True); check_sidecars(stage)
            db=connect(stage)
            db.execute('PRAGMA trusted_schema=OFF')
            if hasattr(db,'setlimit'): db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,65536)
            rows=db.execute("SELECT type,name,sql FROM sqlite_master WHERE name NOT GLOB 'sqlite_*' LIMIT 4").fetchall()
            empty=not rows and db.execute('PRAGMA application_id').fetchone()==(0,) and db.execute('PRAGMA user_version').fetchone()==(0,)
            if not empty:
                self.schema(db); k.c.require(db.execute('SELECT count(*) FROM context_samples').fetchone()==(0,))
            self.configure(db,fresh=True)
            if empty:
                db.execute('BEGIN IMMEDIATE')
                for sql in DDL: db.execute(sql)
                self.fault('init_after_schema')
                db.execute('PRAGMA application_id='+str(APP_ID)); db.execute('PRAGMA user_version=1')
                self.fault('init_before_commit'); self.authorize(); self.admit(); db.execute('COMMIT')
                self.fault('init_after_commit')
            self.schema(db); k.c.require(db.execute('SELECT count(*) FROM context_samples').fetchone()==(0,))
            k.c.require(db.execute('PRAGMA wal_checkpoint(TRUNCATE)').fetchone()==(0,0,0))
            db.close(); db=None
            k.c.require(not any(os.path.lexists(p) for p in self.staging()[1:]))
            private_file(stage,writable=True)
            fd=os.open(stage,os.O_RDONLY|os.O_NOFOLLOW)
            try: os.fsync(fd)
            finally: os.close(fd)
            os.fsync(lock); self.fault('init_before_publish'); self.authorize(); self.admit()
            k.c.require(not any(os.path.lexists(Path(str(self.path)+s)) for s in ('','-wal','-shm','-journal')))
            os.rename(stage,self.path); os.fsync(lock); self.fault('init_after_publish')
        finally:
            if db is not None: db.close()
            os.close(lock)

    def put(self, value, received_at=None):
        self.last_commit=None; self.authorize()
        k.validate(value,self.source,self.mode)
        raw=k.c.dump(value); digest=hashlib.sha256(raw.encode('ascii')).hexdigest()
        received_at=k.c.utc_now() if received_at is None else received_at; k.c.timestamp(received_at)
        row=self.db.execute('SELECT envelope,digest,ordinal FROM context_samples WHERE sample_id=?',(value['sample_id'],)).fetchone()
        if row is not None:
            k.c.require(row[:2]==(raw,digest),'id_conflict'); return 'duplicate',row[2]
        self.admit(); self.authorize(); self.fault('before_transaction'); self.db.execute('BEGIN IMMEDIATE')
        try:
            row=self.db.execute('SELECT envelope,digest,ordinal FROM context_samples WHERE sample_id=?',(value['sample_id'],)).fetchone()
            if row is not None:
                k.c.require(row[:2]==(raw,digest),'id_conflict'); self.authorize()
                self.db.execute('ROLLBACK'); return 'duplicate',row[2]
            k.c.require(self.db.execute('SELECT count(*) FROM context_samples').fetchone()[0]<self.max_rows,'capacity_exceeded')
            self.fault('before_insert'); s=value['source']
            result=self.db.execute('INSERT INTO context_samples(sample_id,source_id,activation_id,boot_id,generation,request_event_id,received_at,envelope,digest) VALUES (?,?,?,?,?,?,?,?,?)',
                (value['sample_id'],s['source_id'],s['activation_id'],s['boot_id'],s['generation'],value['cause']['event_id'],received_at,raw,digest))
            ordinal=result.lastrowid; self.fault('before_commit'); self.authorize(); self.admit()
            self.db.execute('COMMIT'); self.last_commit=(value['sample_id'],digest); self.fault('after_commit')
            check_sidecars(self.path); return 'stored',ordinal
        except BaseException:
            if self.db.in_transaction: self.db.execute('ROLLBACK')
            raise

    def committed(self,value):
        self.authorize(); k.validate(value,self.source,self.mode)
        k.c.require(not self.db.in_transaction)
        raw=k.c.dump(value); digest=hashlib.sha256(raw.encode('ascii')).hexdigest()
        if self.last_commit!=(value['sample_id'],digest): return None
        private_directory(self.path.parent); private_file(self.path,writable=True); check_sidecars(self.path)
        row=self.db.execute('SELECT envelope,digest,ordinal FROM context_samples WHERE sample_id=?',(value['sample_id'],)).fetchone()
        k.c.require(row is not None and row[:2]==(raw,digest),'id_conflict')
        return row[2]

    def known(self,sample_id):
        self.authorize();k.c.require(k.c.uuid_valid(sample_id))
        return self.db.execute('SELECT 1 FROM context_samples WHERE sample_id=?',(sample_id,)).fetchone() is not None

    def close(self):
        if self.db is not None: self.db.close(); self.db=None
