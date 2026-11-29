"""Optional managed SSH backend. Native reader owns all journal collection."""
import signal
import sys
import os
import socket
from engine.database.ssh_evidence_store import EvidenceStore as ManagedStore
from engine.ingestion.m2_service import Service,load_config,systemd_control_listener
from engine.ingestion.m2_receiver import Listener,service_policy

CONFIG='/etc/hids/ssh.json'
CONTROL='/run/hids/ssh/control.sock'
DATA='/run/hids/ssh-ingest/events.sock'
STORE='/var/lib/hids/ssh/store.sqlite'

class ManagedService(Service):
    evidence_endpoint=None
    def run_once(self):
        super().run_once()
        if self.evidence_endpoint and not self.stopped():
            try:self.evidence_endpoint.poll()
            except Exception:
                self.evidence_endpoint.close();self.evidence_endpoint=None
    def close(self):
        if self.evidence_endpoint:self.evidence_endpoint.close();self.evidence_endpoint=None
        super().close()

    def fatal(self,client,code,event=None,storage=False):
        super().fatal(client,code,event,storage)
        if storage and self.store.failure_reason in ('record_capacity','storage_capacity','lifecycle_capacity'):
            self.failure=self.store.failure_reason

def notify_ready():
    # PID 1 supplies this address; only this unit's main process may notify it.
    address=os.environ.get('NOTIFY_SOCKET')
    if not address:return
    if address.startswith('@'):address='\0'+address[1:]
    with socket.socket(socket.AF_UNIX,socket.SOCK_DGRAM|socket.SOCK_CLOEXEC) as notify:
        notify.connect(address);notify.sendall(b'READY=1')

def main():
    store=endpoint=control=service=None
    stopped=[False]
    try:
        if len(sys.argv)!=1:raise ValueError('arguments')
        peer,ipc_gid=service_policy('ingest');cfg=load_config(CONFIG)
        if cfg['max_records']!=100 or cfg['max_pages']!=4096:raise ValueError('trial_budget')
        control=systemd_control_listener(CONTROL)
        for sig in (signal.SIGINT,signal.SIGTERM):signal.signal(sig,lambda *_:stopped.__setitem__(0,True))
        evidence=None
        try:
            from pathlib import Path
            from engine.ingestion.ssh_evidence import Evidence,Endpoint
            evidence=Evidence(cfg['source_id'],Path('/proc/sys/kernel/random/boot_id').read_text().strip(),os.environ.get('INVOCATION_ID'))
        except Exception:pass
        store=ManagedStore(STORE,max_records=100,max_pages=4096,evidence=evidence);store.expire_authority()
        endpoint=Listener(DATA,os.getuid(),ipc_gid)
        service=ManagedService(store,cfg['source_id'],endpoint.sock,control,peer,stopped=lambda:stopped[0])
        if evidence:
            try:service.evidence_endpoint=Endpoint(evidence)
            except Exception:pass
        notify_ready()
        return service.run()
    except Exception:return 1
    finally:
        if service:service.close()
        if endpoint:endpoint.close()
        if control:control.close()
        if store:store.close()

if __name__=='__main__':raise SystemExit(main())
