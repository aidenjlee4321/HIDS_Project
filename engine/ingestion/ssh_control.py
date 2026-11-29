"""Root-owned one-use SSH authorization and exact service supervision; no journal IO."""
import fcntl
import json
import math
import os
from pathlib import Path
import select
import signal
import socket
import stat
import struct
import subprocess
import sys
import time
from engine.ingestion import process_control as p
from engine.ingestion.m2_service import load_config
from engine.ingestion.m2_contract import decode,frame
from api.setup_contract import require

CONFIG=Path('/etc/hids/ssh.json')
RUNTIME=Path('/run/hids/ssh')
GRANT=RUNTIME/'next-start.json'
STATUS=RUNTIME/'status.json'
UNIT='hids-ssh-runtime.service'
PARTS=('hids-journal.service','hids-ssh-backend.service','hids-ssh-backend.socket')
c=p.c
trusted=p.trusted
write_new=p.write_new
system=p.system
unit_state=p.unit_state

def configuration():
    cfg=load_config(CONFIG)
    require(cfg['max_records']==100 and cfg['max_pages']==4096)
    return cfg

def runtime_directory():
    require(RUNTIME.resolve()==RUNTIME)
    for path in (RUNTIME,*RUNTIME.parents):
        s=path.lstat();require(s.st_uid==0 and stat.S_ISDIR(s.st_mode) and not s.st_mode&0o022)
    s=RUNTIME.lstat();require(s.st_gid==0 and stat.S_IMODE(s.st_mode)==0o755)

def authorize(entry):
    require(os.getuid()==os.geteuid()==0);runtime_directory()
    require(entry['source']==configuration()['source_id'])
    for name in ('source','activation','generation'):require(p.c.uuid_valid(entry[name]))
    write_new(GRANT,dict(version=1,source_id=entry['source'],activation_id=entry['activation'],generation=entry['generation'],expires=time.monotonic()+30))

def runtime_scope():
    value=dict(line.split('=',1) for line in system('show',UNIT,'--property=ActiveState,MainPID,InvocationID').splitlines() if '=' in line)
    require(set(value)=={'ActiveState','MainPID','InvocationID'} and value['MainPID'].isdigit());value['MainPID']=int(value['MainPID']);return value

def publish(value):
    value=dict(value,version=2,runtime_pid=os.getpid(),runtime_invocation=os.environ.get('INVOCATION_ID'))
    tmp=RUNTIME/'status.pending';raw=p.c.dump(value).encode('ascii');require(len(raw)<=4096)
    fd=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_NOFOLLOW|os.O_CLOEXEC|os.O_NONBLOCK,0o600)
    try:
        info=os.fstat(fd);require(info.st_uid==info.st_gid==0 and stat.S_ISREG(info.st_mode) and info.st_nlink==1 and stat.S_IMODE(info.st_mode)==0o600 and info.st_size<=4096)
        os.ftruncate(fd,0);offset=0
        while offset<len(raw):
            n=os.write(fd,raw[offset:]);require(n>0);offset+=n
        os.fsync(fd);os.replace(tmp,STATUS)
    finally:os.close(fd)
    fd=os.open(RUNTIME,os.O_DIRECTORY|os.O_RDONLY|os.O_NOFOLLOW)
    try:os.fsync(fd)
    finally:os.close(fd)

def request(command,entry=None):
    require(os.getuid()==os.geteuid()==0)
    from engine.ingestion.ssh_service import CONTROL
    endpoint=Path(CONTROL);s=endpoint.lstat()
    require(endpoint.resolve()==endpoint and stat.S_ISSOCK(s.st_mode) and s.st_uid==s.st_gid==0 and stat.S_IMODE(s.st_mode)==0o600)
    runtime_directory()
    value=dict(protocol_version=2,command=command)
    if entry is not None:value.update(source_id=entry['source'],activation_id=entry['activation'])
    with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as sock:
        sock.settimeout(3);sock.connect(CONTROL)
        peer=struct.unpack('3i',sock.getsockopt(socket.SOL_SOCKET,socket.SO_PEERCRED,12))
        # Socket activation endpoints are created by PID 1, not the backend.
        require(peer[0]>0 and peer[1]==0)
        sock.sendall(frame(value,2048));raw=bytearray()
        while b'\n' not in raw:
            chunk=sock.recv(2049-len(raw));require(chunk and len(raw)+len(chunk)<=2049);raw.extend(chunk)
        require(raw.endswith(b'\n') and raw.count(b'\n')==1)
        return decode(bytes(raw[:-1]),2048)

def revoke(entry):
    current=request('status')
    require(current.get('source_id')==entry['source'] and current.get('activation_id')==entry['activation'])
    if current.get('state')=='revoked' and current.get('reader_connected') is False:return
    require(request('deactivate',entry)==dict(protocol_version=2,result='deactivated',activation_id=entry['activation']))
    current=request('status');require(current.get('activation_id')==entry['activation'] and current.get('state')=='revoked' and current.get('reader_connected') is False)

def stop_parts(started):
    failed=False
    for unit in reversed(started):
        try:system('stop',unit)
        except Exception:failed=True
    return failed

def clear_failed_parts(started):
    # Preserve exit outcomes in status before clearing only stopped owned units'
    # systemd failure markers. This never signals or restarts a process.
    failed=False
    for unit in started:
        try:
            if unit_state(unit)=='failed':
                require(system('show',unit,'-p','MainPID','--value')=='0')
                system('reset-failed',unit)
        except Exception:failed=True
    return failed

def persist_completion(state,started):
    # A crash must not erase the last exit evidence while clearing systemd's
    # stopped-unit markers. Publish and fsync first; failure leaves markers intact.
    publish(state)
    if clear_failed_parts(started):
        state.update(forced=True,state='failed');publish(state)

def run(cfg,grant):
    stopped=[False]
    for sig in (signal.SIGINT,signal.SIGTERM):signal.signal(sig,lambda *_:stopped.__setitem__(0,True))
    entry=dict(source=cfg['source_id'],activation=grant['activation_id'],generation=grant['generation'])
    state=dict(**entry,state='starting',backend_exit=None,collector_exit=None,forced=False,reason=None)
    publish(state);started=[];fds=[];authorized=False
    try:
        require(all(unit_state(u)=='inactive' for u in PARTS))
        source_path=RUNTIME/'source.json'
        if source_path.exists():
            prior=load_config(source_path);require(prior==cfg)
        else:write_new(source_path,cfg,0o444)
        started.append('hids-ssh-backend.socket');system('start','hids-ssh-backend.socket')
        # Starting the socket is not collection; only this activation command grants it.
        started.append('hids-ssh-backend.service')
        # Wait for initialized storage/listeners before spending the existing
        # three-second activation exchange deadline on an actual request.
        system('start','hids-ssh-backend.service')
        response=request('activate',entry);require(response==dict(protocol_version=2,result='activated',activation_id=entry['activation']));authorized=True
        started.append('hids-journal.service');system('start','hids-journal.service')
        deadline=time.monotonic()+5
        while not stopped[0] and time.monotonic()<deadline:
            response=request('status')
            require(response.get('source_id')==entry['source'] and response.get('activation_id')==entry['activation'])
            if response.get('failure') or response.get('state') in ('gap','revoked'):raise RuntimeError('source_failed')
            if response.get('state') in ('anchored','empty_unanchored') and response.get('reader_connected'):break
            time.sleep(.05)
        else:raise RuntimeError('boundary_unconfirmed')
        state['state']='initialized_delivery_unproven';publish(state)
        for unit in ('hids-journal.service','hids-ssh-backend.service'):
            pid=int(system('show',unit,'-p','MainPID','--value'));require(pid>0);fds.append(os.pidfd_open(pid))
        while not stopped[0] and not select.select(fds,[],[],.1)[0]:
            status=request('status')
            if status.get('failure') or status.get('state') in ('gap','revoked'):
                state['reason']=status.get('failure') if status.get('failure') in ('record_capacity','storage_capacity','lifecycle_capacity') else 'source_failure';break
    finally:
        if authorized and state['reason'] is None:
            try:
                failure=request('status').get('failure')
                if failure in ('record_capacity','storage_capacity','lifecycle_capacity'):state['reason']=failure
            except Exception:pass
        # Revoke before stopping the reader; backend failure never grants a retry.
        if authorized:
            try:revoke(entry)
            except Exception:state['forced']=True
        state['forced']=stop_parts(started) or state['forced']
        for fd in fds:os.close(fd)
        for field,unit in [('collector_exit','hids-journal.service'),('backend_exit','hids-ssh-backend.service')]:
            try:state[field]=p.outcome(unit) if unit in started else None
            except Exception:state['forced']=True
        state['state']='stopped' if stopped[0] and not state['forced'] and state['collector_exit']==0 and state['backend_exit']==0 else 'failed';persist_completion(state,started)
    return 0 if state['state']=='stopped' else 1

def main():
    try:
        require(os.getuid()==os.geteuid()==0 and len(sys.argv)==1);runtime_directory();cfg=configuration()
        fd=os.open(RUNTIME/'owner.lock',os.O_CREAT|os.O_RDWR|os.O_NOFOLLOW|os.O_CLOEXEC,0o600)
        try:
            s=os.fstat(fd);require(s.st_uid==0 and stat.S_ISREG(s.st_mode) and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o600);fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
            grant=json.loads(trusted(GRANT,4096,0o600));require(set(grant)=={'version','source_id','activation_id','generation','expires'})
            require(type(grant['version']) is int and grant['version']==1 and grant['source_id']==cfg['source_id'] and all(p.c.uuid_valid(grant[k]) for k in ('activation_id','generation')))
            require(type(grant['expires']) in (int,float) and math.isfinite(grant['expires']) and 0<grant['expires']-time.monotonic()<=30)
            GRANT.unlink();return run(cfg,grant)
        finally:os.close(fd)
    except Exception:return 1

if __name__=='__main__':raise SystemExit(main())
