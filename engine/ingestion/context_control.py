"""Root R-04 consent and optional-worker supervision; never samples or writes SQL."""
import os
from pathlib import Path
import pwd
import re
import select
import signal
import stat
import time
import uuid
from engine.ingestion import context_contract as c
from engine.ingestion import process_control as p
from engine.ingestion.context_authority import RUNTIME,NAMES,Authority,trusted
from engine.ingestion import context_metadata as metadata

CONTROL=Path('/run/hids/context-control')
BACKEND=Path('/run/hids/context-backend')
GRANT=CONTROL/'next-start.json'
STATUS=CONTROL/'status.json'
SERVICES=('hids-context-reader.service','hids-context-backend.service')
SOCKETS=('hids-context-requests.socket','hids-context-reader.socket')
PARTS=(*SERVICES,*SOCKETS)


def directory(path,mode,gid=0):
    s=Path(path).lstat()
    c.c.require(Path(path).resolve()==Path(path) and stat.S_ISDIR(s.st_mode)
                and s.st_uid==0 and s.st_gid==gid and stat.S_IMODE(s.st_mode)==mode)


def authorize(entry):
    c.c.require(os.getuid()==os.geteuid()==0);directory(CONTROL,0o700)
    c.c.require(all(p.unit_state(unit)=='inactive' for unit in PARTS))
    c.c.require(not any(os.path.lexists(RUNTIME/name) for name in (*NAMES,'producer.json','reader.json','backend.json','requests.sock','reader.sock')))
    for key in ('source','activation','generation'):c.c.require(c.c.uuid_valid(entry[key]))
    p.write_new(GRANT,dict(version=1,source=entry['source'],activation=entry['activation'],generation=entry['generation'],expires_ns=str(time.monotonic_ns()+30_000_000_000)))


def consume(grant,lifecycle):
    if not os.path.lexists(GRANT):return None
    value=trusted(GRANT,4096,mode=0o600)
    c.c.keys(value,'version source activation generation expires_ns')
    c.c.require(type(value['version']) is int and value['version']==1)
    c.c.require(all(value[key]==grant[remote] for key,remote in (('source','source_id'),('activation','activation_id'),('generation','generation'))))
    c.c.require(0<c.decimal(value['expires_ns'])-time.monotonic_ns()<=30_000_000_000)
    GRANT.unlink();pfd=os.open(CONTROL,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:os.fsync(pfd)
    finally:os.close(pfd)
    source=dict(adapter='linux.procfs',profile=c.PROFILE,mode='live',source_id=lifecycle['source_id'],
                activation_id=str(uuid.uuid4()),lifecycle_activation_id=lifecycle['activation_id'],
                boot_id=lifecycle['boot_id'],generation=str(uuid.uuid4()))
    c.scope(source);return Workers(source)


def cancel_pending(entry):
    try:value=trusted(GRANT,4096,mode=0o600)
    except FileNotFoundError:return
    c.c.require(all(value[key]==entry[key] for key in ('source','activation','generation')))
    GRANT.unlink()


class Workers:
    def __init__(self,source):
        self.source=source;self.started={};self.pidfds={};self.ready_fd=None;self.authority=None;self.claims={}
        self.state=dict(version=1,source=source,state='starting',volatile=True,history_may_be_incomplete=True,
                        stop_confirmed=False,reason='not_assessed',counts=None)

    def publish(self,state,reason):
        self.state.update(state=state,reason=reason,part_invocations=dict(self.started))
        try:
            value=metadata.read_diagnostics(pwd.getpwnam('hids-ingest').pw_gid)
            c.c.keys(value,'version source state volatile history_may_be_incomplete counts pending reason')
            c.c.require(type(value['version']) is int and value['version']==1 and value['source']==self.source and value['volatile'] is True and value['history_may_be_incomplete'] is True)
            from engine.ingestion.context_receiver import COUNTERS
            c.c.keys(value['counts'],' '.join(COUNTERS))
            for count in value['counts'].values():c.c.integer(count,0,2**32-1)
            c.c.integer(value['pending'],0,32)
            c.c.require(value['state'] in ('ready','running','failed','stopped') and value['reason'] in ('not_assessed','capacity_exceeded','storage_failed','supervision_target_exceeded','authority_refused','input_or_authority_refused'))
            self.state.update(counts=value['counts'],backend_reason=value['reason'])
        except Exception:self.state.update(counts=None,backend_reason='unknown')
        tmp=CONTROL/('status-'+str(os.getpid())+'.pending')
        p.write_new(tmp,self.state);os.replace(tmp,STATUS)
        fd=os.open(CONTROL,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:os.fsync(fd)
        finally:os.close(fd)

    @staticmethod
    def scope(unit):
        value=dict(line.split('=',1) for line in p.system('show',unit,'--property=ActiveState,MainPID,InvocationID').splitlines() if '=' in line)
        if unit in SOCKETS and set(value)=={'ActiveState','InvocationID'}:value['MainPID']='0'
        c.c.require(set(value)=={'ActiveState','MainPID','InvocationID'} and value['MainPID'].isdigit())
        value['MainPID']=int(value['MainPID']);return value

    def start_unit(self,unit):
        c.c.require(p.unit_state(unit)=='inactive')
        try:p.system('start',unit)
        finally:
            witness=self.scope(unit);inv=witness['InvocationID']
            if re.fullmatch('[0-9a-f]{32}',inv):
                self.started[unit]=inv
                if unit in SERVICES and witness['MainPID']>0:self.pidfds[unit]=self.pin_worker(unit,witness)

    def pin_worker(self,unit,witness):
        """Bind supervision to the actual fixed-unit process before retaining it."""
        c.c.require(unit in SERVICES and witness['MainPID']>0)
        fd=os.pidfd_open(witness['MainPID'])
        try:
            c.c.require(not select.select([fd],[],[],0)[0])
            value=p.system('show',unit,'--property=ControlGroup')
            c.c.require(value.startswith('ControlGroup='))
            group=value[len('ControlGroup='):];path=Path(group)
            c.c.require(path.is_absolute() and str(path)==group and len(group)<=512
                        and '..' not in path.parts and path.name==unit and path.parent.name=='hids-context.slice')
            proc=os.open('/proc/'+str(witness['MainPID'])+'/cgroup',os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
            try:c.c.require(os.read(proc,4097)==('0::'+group+'\n').encode('ascii'))
            finally:os.close(proc)
            c.c.require(self.scope(unit)==witness and not select.select([fd],[],[],0)[0])
            return fd
        except BaseException:os.close(fd);raise

    def start(self):
        reader=pwd.getpwnam('hids-process');backend=pwd.getpwnam('hids-ingest')
        directory(RUNTIME,0o755);directory(CONTROL,0o700);directory(BACKEND,0o750,backend.pw_gid)
        directory(metadata.READER.parent,0o750,reader.pw_gid)
        c.c.require(all(p.unit_state(unit)=='inactive' for unit in PARTS))
        c.c.require(not os.path.lexists(metadata.READER) and not os.path.lexists(metadata.BACKEND))
        c.c.require(not any(os.path.lexists(RUNTIME/name) for name in (*NAMES,'producer.json','reader.json','backend.json','requests.sock','reader.sock')))
        self.publish('starting','not_assessed')
        cfg=dict(source=self.source,reader_uid=reader.pw_uid,backend_uid=backend.pw_uid)
        expires=str(time.monotonic_ns()+1800_000_000_000)
        for name,uid in zip(NAMES,(reader.pw_uid,backend.pw_uid)):
            p.write_new(RUNTIME/name,dict(version=1,source=self.source,authorized_uid=uid,expires_ns=expires),0o444)
        for name,gid in (('reader.json',reader.pw_gid),('backend.json',backend.pw_gid)):
            p.write_new(RUNTIME/name,cfg,0o440,gid)
        self.authority=Authority(self.source,reader.pw_uid,backend.pw_uid);self.authority()
        for path,gid in ((metadata.READER,reader.pw_gid),(metadata.BACKEND,backend.pw_gid),(metadata.DIAGNOSTICS,backend.pw_gid)):
            if path==metadata.DIAGNOSTICS and os.path.lexists(path):
                fd=metadata.opened(path,gid);os.close(fd);continue
            fd=os.open(path,os.O_RDWR|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC,0o660)
            try:
                os.fchown(fd,0,gid);os.fchmod(fd,0o660);os.fsync(fd);info=os.fstat(fd)
                if path!=metadata.DIAGNOSTICS:self.claims[path]=(info.st_dev,info.st_ino,gid)
            finally:os.close(fd)
        fifo=BACKEND/'ready.pipe';c.c.require(not os.path.lexists(fifo))
        os.mkfifo(fifo,0o660);os.chown(fifo,0,backend.pw_gid);fifo.chmod(0o660)
        self.ready_fd=os.open(fifo,os.O_RDWR|os.O_NONBLOCK|os.O_NOFOLLOW|os.O_CLOEXEC)
        for unit in SOCKETS:self.start_unit(unit)
        self.start_unit('hids-context-backend.service')
        data=bytearray();deadline=time.monotonic()+5
        while time.monotonic()<deadline:
            self.authority()
            if select.select([self.ready_fd],[],[],.02)[0]:
                data.extend(os.read(self.ready_fd,32));c.c.require(len(data)<=32)
                if b'\n' in data:break
        c.c.require(data==b'READY\n')
        self.start_unit('hids-context-reader.service')
        # Publish producer access last: no lifecycle request precedes backend readiness.
        p.write_new(RUNTIME/'producer.json',cfg,0o440,reader.pw_gid)
        self.publish('running','delivery_unproven')

    def poll(self):
        try:
            self.authority()
            if any(select.select([fd],[],[],0)[0] for fd in self.pidfds.values()):return False
            if len(self.pidfds)!=2:return False
            return True
        except Exception:return False

    def stop(self,reason='stop_requested'):
        confirmed=True
        # Revoke both current paths BEFORE closing sockets or requesting exit.
        for name in (*NAMES,'producer.json'):
            path=RUNTIME/name
            try:
                value=trusted(path)
                c.c.require(value.get('source')==self.source);path.unlink()
            except FileNotFoundError:pass
            except Exception:confirmed=False
        for unit in SOCKETS:
            if unit in self.started:
                try:
                    c.c.require(self.scope(unit)['InvocationID']==self.started[unit]);p.system('stop',unit)
                except Exception:confirmed=False
        # Connected endpoints close on grant rejection/EOF; TERM follows. Wait
        # five seconds in total, then KILL and observe for another five seconds.
        for unit,fd in self.pidfds.items():
            try:
                c.c.require(self.scope(unit)['InvocationID']==self.started[unit])
                try:signal.pidfd_send_signal(fd,signal.SIGTERM)
                except (ProcessLookupError,PermissionError):pass
                # CAP_CHOWN-only coordination cannot signal another UID's
                # live worker. Revocation/EOF can still make it exit within
                # the existing wait; only observed closure confirms Stop.
            except Exception:confirmed=False
        def alive():return [fd for fd in self.pidfds.values() if not select.select([fd],[],[],0)[0]]
        deadline=time.monotonic()+5
        while alive() and time.monotonic()<deadline:select.select(alive(),[],[],min(.05,max(0,deadline-time.monotonic())))
        for unit,fd in self.pidfds.items():
            if fd not in alive():continue
            try:
                c.c.require(self.scope(unit)['InvocationID']==self.started[unit])
                try:signal.pidfd_send_signal(fd,signal.SIGKILL)
                except (ProcessLookupError,PermissionError):pass
            except Exception:confirmed=False
        deadline=time.monotonic()+5
        while alive() and time.monotonic()<deadline:select.select(alive(),[],[],min(.05,max(0,deadline-time.monotonic())))
        if alive():confirmed=False
        # Socket activation must also be closed, including a socket whose
        # startup failed before its invocation could be recorded.
        for unit in PARTS:
            try:
                s=self.scope(unit)
                while (s['MainPID']!=0 or s['ActiveState'] not in ('inactive','failed')) and time.monotonic()<deadline:
                    c.c.require(unit in self.started and s['InvocationID']==self.started[unit])
                    time.sleep(.02);s=self.scope(unit)
                c.c.require(s['MainPID']==0 and s['ActiveState'] in ('inactive','failed'))
                if unit in self.started:c.c.require(s['InvocationID']==self.started[unit])
            except Exception:confirmed=False
        for fd in self.pidfds.values():os.close(fd)
        self.pidfds={}
        if self.ready_fd is not None:os.close(self.ready_fd);self.ready_fd=None
        if any(os.path.lexists(RUNTIME/name) for name in (*NAMES,'producer.json','requests.sock','reader.sock')):confirmed=False
        if confirmed:
            for unit in self.started:
                witness=self.scope(unit)
                if witness['ActiveState']=='failed':
                    c.c.require(witness['InvocationID']==self.started[unit] and witness['MainPID']==0)
                    p.system('reset-failed',unit)
            for name in ('reader.json','backend.json'):
                path=RUNTIME/name
                try:c.c.require(trusted(path).get('source')==self.source);path.unlink()
                except FileNotFoundError:pass
            for path,(device,inode,gid) in self.claims.items():
                fd=metadata.opened(path,gid)
                try:
                    info=os.fstat(fd);c.c.require((info.st_dev,info.st_ino)==(device,inode))
                finally:os.close(fd)
                # Only the exact empty-or-used slot provisioned by this runtime,
                # after both workers exited; never evidence or an unknown file.
                path.unlink()
            path=BACKEND/'ready.pipe'
            if os.path.lexists(path):
                s=path.lstat();c.c.require(stat.S_ISFIFO(s.st_mode) and s.st_uid==0);path.unlink()
        self.state['stop_confirmed']=confirmed
        self.publish('stopped' if confirmed else 'UNCONFIRMED',reason)
        return confirmed


def stopped_for(lifecycle_activation,required=False):
    """Stop confirmation also checks the optional path, including after crashes."""
    try:
        if not Path('/opt/hids-process-pipeline/R04_COMPONENT').is_file():return not required
        if any(p.unit_state(unit) not in ('inactive','failed') or Workers.scope(unit)['MainPID']!=0 for unit in PARTS):return False
        if any(os.path.lexists(RUNTIME/name) for name in (*NAMES,'producer.json','requests.sock','reader.sock')):return False
        if not os.path.lexists(STATUS):return not required
        value=trusted(STATUS,4096,mode=0o600)
        if value.get('source',{}).get('lifecycle_activation_id')!=lifecycle_activation:return not required
        return value.get('state')=='stopped' and value.get('stop_confirmed') is True
    except Exception:return False


def status():
    """Root-only metadata report. Never reads the context store or a process."""
    c.c.require(os.getuid()==os.geteuid()==0)
    try:
        value=trusted(STATUS,4096,mode=0o600)
        c.c.require(value.get('version')==1 and value.get('state') in ('starting','running','stopped','UNCONFIRMED'))
        c.scope(value['source']);return value
    except Exception:return dict(state='unknown',history_may_be_incomplete=True)
