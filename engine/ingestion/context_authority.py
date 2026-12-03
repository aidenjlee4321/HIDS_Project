"""Fresh R-04 generation checks, reopened at every admission boundary."""
import os
from pathlib import Path
import stat
import time
from engine.ingestion import context_contract as c

RUNTIME=Path('/run/hids/context')
NAMES=('reader.authority.json','backend.authority.json')


def trusted(path, limit=16384, *, mode=None):
    path=Path(path)
    # Lexical normalization plus fresh lstat of EVERY ancestor below and
    # NOFOLLOW on the leaf enforce the same no-symlink boundary without
    # resolving/statting the whole path twice at each grant check.
    c.c.require(path.is_absolute() and not str(path).startswith('//')
                and Path(os.path.normpath(path))==path)
    for parent in path.parents:
        s=parent.lstat()
        c.c.require(stat.S_ISDIR(s.st_mode) and s.st_uid==0 and not s.st_mode&0o022)
    fd=os.open(path,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW|os.O_NONBLOCK)
    try:
        s=os.fstat(fd)
        c.c.require(stat.S_ISREG(s.st_mode) and s.st_uid==0 and s.st_nlink==1
                    and not s.st_mode&0o022 and 0<s.st_size<=limit)
        if mode is not None:c.c.require(stat.S_IMODE(s.st_mode)==mode)
        raw=bytearray()
        while len(raw)<=limit:
            chunk=os.read(fd,min(4096,limit+1-len(raw)))
            if not chunk:break
            raw.extend(chunk)
        c.c.require(len(raw)==s.st_size)
        return c.decode(bytes(raw))
    finally:os.close(fd)


class Authority:
    def __init__(self, source, reader_uid, backend_uid, *, runtime=RUNTIME, now=time.monotonic_ns):
        c.scope(source)
        for uid in (reader_uid,backend_uid):c.c.integer(uid,1,2**31-1)
        c.c.require(reader_uid!=backend_uid)
        self.source=source;self.uids=(reader_uid,backend_uid);self.runtime=Path(runtime);self.now=now

    def __call__(self):
        # Grants contain scope/control metadata, never source records. Both fixed
        # files are root-owned 0444 so both service identities can reopen BOTH.
        witnesses=[]
        for name,uid in zip(NAMES,self.uids):
            grant=trusted(self.runtime/name,4096,mode=0o444)
            c.c.keys(grant,'version source authorized_uid expires_ns')
            c.c.require(type(grant['version']) is int and grant['version']==1
                        and type(grant['authorized_uid']) is int and grant['authorized_uid']==uid)
            c.scope(grant['source']);c.c.require(grant['source']==self.source)
            expires=c.decimal(grant['expires_ns']);now=self.now()
            c.c.require(0<expires-now<=1800_000_000_000)
            witnesses.append(expires)
        c.c.require(witnesses[0]==witnesses[1])
        # Boot is read fresh; never accept a fixed old-boot generation.
        c.c.require(Path('/proc/sys/kernel/random/boot_id').read_text().strip()==self.source['boot_id'])
        return True
