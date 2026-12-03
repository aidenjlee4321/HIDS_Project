"""Fixed root-provisioned volatile slots; contain control metadata, never samples."""
import fcntl
import os
from pathlib import Path
import stat
from engine.ingestion import context_contract as c

READER=Path('/run/hids/context-reader/started.json')
BACKEND=Path('/run/hids/context-backend/started.json')
DIAGNOSTICS=Path('/run/hids/context-backend/diagnostics.json')
PATHS=(READER,BACKEND,DIAGNOSTICS)


def opened(path,gid,*,write=False):
    path=Path(path);c.c.require(path in PATHS and path.resolve()==path)
    for parent in path.parents:
        s=parent.lstat();c.c.require(stat.S_ISDIR(s.st_mode) and s.st_uid==0 and not s.st_mode&0o022)
    fd=os.open(path,(os.O_RDWR if write else os.O_RDONLY)|os.O_NOFOLLOW|os.O_CLOEXEC|os.O_NONBLOCK)
    try:
        s=os.fstat(fd);c.c.require(stat.S_ISREG(s.st_mode) and s.st_uid==0 and s.st_gid==gid
                                  and stat.S_IMODE(s.st_mode)==0o660 and s.st_nlink==1 and 0<=s.st_size<=4096)
        return fd
    except BaseException:os.close(fd);raise


def claim(path,gid,source,authorize):
    fd=opened(path,gid,write=True)
    try:
        fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB);c.c.require(os.fstat(fd).st_size==0)
        authorize();raw=c.c.dump(dict(version=1,source=source)).encode('ascii');c.c.require(len(raw)<=2048)
        c.c.require(os.write(fd,raw)==len(raw));os.fsync(fd)
    finally:os.close(fd)


def diagnostics(value,gid):
    raw=c.c.dump(value).encode('ascii');c.c.require(len(raw)<=4096)
    fd=opened(DIAGNOSTICS,gid,write=True)
    try:
        fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB);os.ftruncate(fd,0)
        c.c.require(os.write(fd,raw)==len(raw));os.fsync(fd)
    finally:os.close(fd)


def read_diagnostics(gid):
    fd=opened(DIAGNOSTICS,gid)
    try:
        fcntl.flock(fd,fcntl.LOCK_SH|fcntl.LOCK_NB);raw=os.read(fd,4097)
        c.c.require(0<len(raw)<=4096);return c.decode(raw)
    finally:os.close(fd)
