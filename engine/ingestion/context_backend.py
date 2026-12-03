"""Fixed optional context backend entry; root provisions all endpoints/grants."""
import os
import pwd
import signal
import socket
import sys
from engine.ingestion import context_contract as c
from engine.ingestion.context_authority import Authority,trusted
from engine.ingestion.context_receiver import serve
from engine.ingestion.process_backend import credentials
from engine.database.context_store import PATH
from engine.ingestion import context_metadata as metadata


def main():
    listeners=[]
    try:
        credentials('hids-ingest');c.c.require(len(sys.argv)==1)
        c.c.require(os.environ.get('LISTEN_PID')==str(os.getpid()) and os.environ.get('LISTEN_FDS')=='2')
        cfg=trusted('/run/hids/context/backend.json',mode=0o440)
        c.c.keys(cfg,'source reader_uid backend_uid')
        c.c.require(cfg['reader_uid']==pwd.getpwnam('hids-process').pw_uid>0
                    and cfg['backend_uid']==os.getuid())
        authority=Authority(cfg['source'],cfg['reader_uid'],cfg['backend_uid']);authority()
        metadata.claim(metadata.BACKEND,pwd.getpwnam('hids-ingest').pw_gid,cfg['source'],authority)
        # FileDescriptorName is pinned by the socket unit, not discovery order.
        names=os.environ.get('LISTEN_FDNAMES','').split(':')
        c.c.require(len(names)==2 and set(names)=={'requests','reader'})
        mapping={name:socket.socket(fileno=3+i) for i,name in enumerate(names)};listeners=list(mapping.values())
        stopped=[False]
        for sig in (signal.SIGTERM,signal.SIGINT):signal.signal(sig,lambda *_:stopped.__setitem__(0,True))
        def ready():
            fd=os.open('/run/hids/context-backend/ready.pipe',os.O_WRONLY|os.O_NONBLOCK|os.O_NOFOLLOW|os.O_CLOEXEC)
            try:c.c.require(os.write(fd,b'READY\n')==6)
            finally:os.close(fd)
        def diagnostics(value):
            metadata.diagnostics(value,pwd.getpwnam('hids-ingest').pw_gid)
        serve(mapping['requests'],mapping['reader'],PATH,cfg['source'],cfg['reader_uid'],authority,
              stopped=lambda:stopped[0],ready=ready,diagnostics=diagnostics)
        return 0
    except Exception:return 1
    finally:
        for listener in listeners:listener.close()

if __name__=='__main__':raise SystemExit(main())
