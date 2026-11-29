"""R-01b ephemeral SSH observations and non-activated, root-only diagnostics."""
import json,math,os,re,socket,stat,struct,time
from pathlib import Path
from engine.ingestion.m1_contract import uuid_valid

PATH=Path('/run/hids/ssh-ingest/evidence.sock')
LIMIT=4096
CHALLENGE=re.compile(r'[0-9a-f]{32}\Z')

def require(value):
    if not value:raise ValueError('capture_evidence_unavailable')

class Evidence:
    def __init__(self,source,boot,invocation,*,pid=None,clock=time.monotonic):
        require(uuid_valid(source) and uuid_valid(boot) and type(invocation) is str and CHALLENGE.fullmatch(invocation))
        self.source=source;self.boot=boot;self.invocation=invocation;self.pid=os.getpid() if pid is None else pid;self.clock=clock;self.activation=None;self.flags=dict(delivery=False,gap=False,capacity=False)
    def observe(self,kind,source,activation,result=None):
        if source!=self.source or not uuid_valid(activation):return
        if kind=='activate':self.activation=activation;self.flags=dict.fromkeys(self.flags,False)
        elif activation==self.activation:
            if kind=='revoke':self.activation=None;self.flags=dict.fromkeys(self.flags,False)
            elif kind=='put' and type(result) is dict and result.get('result')=='stored':self.flags['delivery']=True
            elif kind in ('gap','note_interruption'):self.flags['gap']=True
            elif kind=='capacity':self.flags['capacity']=True
    def invalidate(self):self.activation=None;self.flags=dict.fromkeys(self.flags,False)
    def response(self,challenge):
        require(type(challenge) is str and CHALLENGE.fullmatch(challenge))
        now=self.clock();require(type(now) in (int,float) and math.isfinite(now) and now>=0)
        return dict(version=1,challenge=challenge,source=self.source,activation=self.activation,boot=self.boot,invocation=self.invocation,pid=self.pid,monotonic=now,**self.flags)

class Endpoint:
    """One separate diagnostic client; polled only after the core service loop."""
    def __init__(self,evidence,path=PATH,*,clock=time.monotonic):
        self.path=Path(path);self.clock=clock;self.evidence=evidence;self.sock=None;self.owned=None;self.client=None;self.input=b'';self.output=b'';self.deadline=0
        require(self.path.is_absolute() and self.path.resolve()==self.path and not os.path.lexists(self.path))
        try:
            self.sock=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM|socket.SOCK_CLOEXEC);self.sock.setblocking(False);self.sock.bind(str(self.path));s=self.path.lstat();self.owned=(s.st_dev,s.st_ino)
            os.chmod(self.path,0o600);self.sock.listen(1)
        except BaseException:self.close();raise
    def drop(self):
        if self.client:self.client.close()
        self.client=None;self.input=b'';self.output=b''
    def poll(self):
        try:
            if self.client and self.clock()>=self.deadline:self.drop()
            try:peer,_=self.sock.accept()
            except (BlockingIOError,InterruptedError):peer=None
            if peer is not None:
                peer.setblocking(False);peer.set_inheritable(False)
                try:allowed=struct.unpack('3i',peer.getsockopt(socket.SOL_SOCKET,socket.SO_PEERCRED,12))[1]==0
                except OSError:allowed=False
                if self.client is not None or not allowed:peer.close()
                else:self.client=peer;self.deadline=self.clock()+.4
            if self.client is None:return
            if not self.output:
                try:chunk=self.client.recv(129-len(self.input))
                except (BlockingIOError,InterruptedError):return
                if not chunk:self.drop();return
                self.input+=chunk;require(len(self.input)<=128)
                if b'\n' not in self.input:return
                require(self.input.endswith(b'\n') and self.input.count(b'\n')==1)
                from api.pilot_sessions import closed_json
                value=closed_json(self.input[:-1],{'version','command','challenge'});require(type(value['version']) is int and value['version']==1 and value['command']=='snapshot')
                self.output=json.dumps(self.evidence.response(value['challenge']),separators=(',',':'),allow_nan=False).encode()+b'\n';require(len(self.output)<=LIMIT)
            try:n=self.client.send(self.output,socket.MSG_NOSIGNAL)
            except (BlockingIOError,InterruptedError):return
            if n<=0:self.drop();return
            self.output=self.output[n:]
            if not self.output:self.drop()
        except Exception:self.drop()
    def close(self):
        self.drop()
        if self.sock:self.sock.close();self.sock=None
        if self.owned:
            try:
                s=self.path.lstat()
                if stat.S_ISSOCK(s.st_mode) and (s.st_dev,s.st_ino)==self.owned:self.path.unlink()
            except OSError:pass
            self.owned=None
