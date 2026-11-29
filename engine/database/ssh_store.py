"""Managed SSH trial budgets around the unchanged M2 closed store contract."""
import os
import shutil
import sqlite3
import stat
from engine.database.m2_store import Store

MAX_BYTES=64*1024*1024
MIN_FREE=256*1024*1024
WRITE_RESERVE=8*1024*1024
MAX_ACTIVATIONS=32
MAX_GAPS=256

class ManagedStore(Store):
    failure_reason=None
    def capacity(self,reason):
        self.failure_reason=reason
        raise sqlite3.OperationalError('ssh_storage_capacity')
    def put(self,event,received_at):
        from engine.ingestion.m2_contract import validate_event
        validate_event(event)
        # Replay is allowed at the cap; only a new disposition consumes space.
        if not self.conn.execute('SELECT 1 FROM dispositions WHERE event_id=?',(event.get('event_id'),)).fetchone() and self.conn.execute('SELECT count(*) FROM dispositions').fetchone()[0]>=self.max_records:
            self.capacity('record_capacity')
        return super().put(event,received_at)

    def admission(self):
        size=0
        for suffix in ('','-wal','-shm'):
            path=self.path.with_name(self.path.name+suffix)
            try: info=path.lstat()
            except FileNotFoundError: continue
            if not stat.S_ISREG(info.st_mode) or info.st_nlink!=1 or info.st_uid!=os.getuid():
                raise PermissionError('ssh_storage_policy')
            size+=info.st_size
        if size+WRITE_RESERVE>MAX_BYTES or shutil.disk_usage(self.path.parent).free<MIN_FREE+WRITE_RESERVE:
            self.capacity('storage_capacity')

    def transaction(self,operation):
        self.admission()
        return super().transaction(operation)

    def activate(self,*args,**kwargs):
        if self.conn.execute("SELECT count(*) FROM activations").fetchone()[0]>=MAX_ACTIVATIONS:
            self.capacity("lifecycle_capacity")
        return super().activate(*args,**kwargs)

    def gap(self,*args):
        self.gap_budget();return super().gap(*args)

    def note_interruption(self,*args):
        self.gap_budget();return super().note_interruption(*args)

    def gap_budget(self):
        if self.conn.execute("SELECT count(*) FROM gaps").fetchone()[0]>=MAX_GAPS:
            self.capacity("lifecycle_capacity")

    def expire_authority(self):
        # A new backend never inherits live authority. No deletion/backfill occurs.
        def operation():
            self.conn.execute("UPDATE activations SET state='revoked' WHERE state='authorized'")
            self.conn.execute("UPDATE progress SET authorized=0,state='revoked' WHERE authorized=1")
        # Permit revocation even when the lifecycle budget is exhausted.
        self.admission()
        return Store.transaction(self,operation)
