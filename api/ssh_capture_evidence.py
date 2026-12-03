"""R-01b explicit-root SSH evidence capture and frozen, privately bound sample."""
import datetime,json,math,os,pwd,re,secrets,socket,stat,struct,subprocess,time
from pathlib import Path
from api.pilot_sessions import Denied,closed_json
from api.source_status import identifier

FILE=Path('/etc/hids/dashboard-ssh-evidence.json')
FORMAT='hids.ssh.capture-evidence/1'
LIMIT=4096
SCOPE='dashboard:ssh-evidence'
FIELDS=('delivery','gap','capacity')

def require(value):
    if not value:raise Denied()
def finite(value):return type(value) in (int,float) and math.isfinite(value) and value>=0

def validate(value):
    require(type(value) is dict and set(value)=={'format','checked_at','valid_for_seconds','snapshot_only',*FIELDS})
    require(value['format']==FORMAT and type(value['valid_for_seconds']) is int and value['valid_for_seconds']==30 and value['snapshot_only'] is True)
    require(type(value['checked_at']) is str)
    try:stamp=datetime.datetime.strptime(value['checked_at'],'%Y-%m-%dT%H:%M:%S.%fZ')
    except ValueError:raise Denied() from None
    require(stamp.strftime('%Y-%m-%dT%H:%M:%S.%fZ')==value['checked_at'])
    require(all(type(value[k]) is str and value[k] in ('reported','unconfirmed') for k in FIELDS));return value

def envelope(value):
    require(type(value) is dict and set(value)=={'version','sample_id','boot_id','monotonic','snapshot'})
    require(type(value['version']) is int and value['version']==1 and identifier(value['sample_id']) and identifier(value['boot_id']) and finite(value['monotonic']));validate(value['snapshot']);return value

def read_file():
    require(FILE.is_absolute() and FILE.resolve()==FILE)
    for parent in FILE.parents:
        s=parent.lstat();require(s.st_uid==0 and stat.S_ISDIR(s.st_mode) and not s.st_mode&0o022)
    fd=os.open(FILE,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC|os.O_NONBLOCK)
    try:
        s=os.fstat(fd);require(stat.S_ISREG(s.st_mode) and (s.st_uid,s.st_gid,stat.S_IMODE(s.st_mode),s.st_nlink)==(0,pwd.getpwnam('hids-ingest').pw_gid,0o440,1) and 0<s.st_size<=LIMIT)
        raw=os.read(fd,LIMIT+1);end=FILE.lstat();require(len(raw)==s.st_size and (end.st_dev,end.st_ino,end.st_size,end.st_mtime_ns)==(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns))
        return envelope(closed_json(raw,{'version','sample_id','boot_id','monotonic','snapshot'}))
    finally:os.close(fd)

class Sample:
    def __init__(self,value,boot,*,clock=time.monotonic):
        envelope(value);require(value['boot_id']==boot and identifier(boot));self.value=json.loads(json.dumps(value));self.clock=clock;self.last=clock();self.invalid=False
        require(finite(self.last) and self.last>=value['monotonic'])
    def response(self):
        now=self.clock()
        if self.invalid or not finite(now) or now<self.last:self.invalid=True;raise Denied()
        self.last=now;age=min(30.0,now-self.value['monotonic']);v=json.loads(json.dumps(self.value['snapshot']));v.update(sample_age_seconds=age,stale=age>=30)
        if v['stale']:v.update(dict.fromkeys(FIELDS,'unconfirmed'))
        return v

def load_sample(sample_id):
    try:
        require(identifier(sample_id));v=read_file();require(v['sample_id']==sample_id);require(os.statvfs(FILE).f_flag&os.ST_RDONLY)
        return Sample(v,Path('/proc/sys/kernel/random/boot_id').read_text().strip())
    except Exception:return None

def validate_reply(value,expected,challenge,began,ended):
    require(type(value) is dict and set(value)=={'version','challenge','source','activation','boot','invocation','pid','monotonic',*FIELDS})
    require(type(value['version']) is int and value['version']==1 and value['challenge']==challenge)
    for key in ('source','activation','boot','invocation'):require(type(value[key]) is str and value[key]==expected[key])
    require(type(value['pid']) is int and value['pid']==expected['pid'] and value['pid']>0)
    require(finite(began) and finite(ended) and began<=ended<=began+.5 and finite(value['monotonic']) and began<=value['monotonic']<=ended)
    require(all(type(value[k]) is bool for k in FIELDS));return {k:'reported' if value[k] else 'unconfirmed' for k in FIELDS}

def exchange(expected,*,clock=time.monotonic):
    from engine.ingestion.ssh_evidence import PATH
    uid=pwd.getpwnam('hids-ingest').pw_uid;gid=pwd.getpwnam('hids-ingest').pw_gid
    require(PATH.resolve()==PATH)
    for parent in PATH.parents:
        s=parent.lstat()
        if parent==PATH.parent:require(s.st_uid==uid and stat.S_ISDIR(s.st_mode) and stat.S_IMODE(s.st_mode)==0o750)
        else:require(s.st_uid==0 and stat.S_ISDIR(s.st_mode) and not s.st_mode&0o022)
    info=PATH.lstat();require(stat.S_ISSOCK(info.st_mode) and info.st_uid==uid and stat.S_IMODE(info.st_mode)==0o600)
    began=clock();require(finite(began));deadline=began+.5;challenge=secrets.token_hex(16)
    with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM|socket.SOCK_CLOEXEC) as sock:
        def remaining():
            now=clock();require(finite(now) and began<=now<deadline);sock.settimeout(deadline-now)
        remaining();sock.connect(str(PATH));peer=struct.unpack('3i',sock.getsockopt(socket.SOL_SOCKET,socket.SO_PEERCRED,12));require(peer==(expected['pid'],uid,gid))
        current=PATH.lstat();require((current.st_dev,current.st_ino)==(info.st_dev,info.st_ino))
        remaining();sock.sendall(json.dumps(dict(version=1,command='snapshot',challenge=challenge),separators=(',',':')).encode()+b'\n');raw=bytearray()
        while b'\n' not in raw:
            remaining();chunk=sock.recv(LIMIT+1-len(raw));require(chunk);raw.extend(chunk);require(len(raw)<=LIMIT)
        require(raw.endswith(b'\n') and raw.count(b'\n')==1)
        value=closed_json(bytes(raw[:-1]),{'version','challenge','source','activation','boot','invocation','pid','monotonic',*FIELDS})
        return validate_reply(value,expected,challenge,began,clock())

def scopes(deadline):
    from engine.ingestion import ssh_control as ssh
    names=(ssh.UNIT,*ssh.PARTS);remaining=deadline-time.monotonic();require(remaining>0)
    result=subprocess.run(['/usr/bin/systemctl','show',*names,'--property=Id,ActiveState,MainPID,InvocationID','--no-pager'],capture_output=True,text=True,check=True,timeout=min(1,remaining))
    values={}
    for block in result.stdout.strip().split('\n\n'):
        v=dict(line.split('=',1) for line in block.splitlines())
        require(v.get('Id') in names and v['Id'] not in values)
        # Socket units have an invocation identity but no main process/PID.
        keys={'Id','ActiveState','InvocationID'}
        if v['Id'].endswith('.service'):keys.add('MainPID')
        require(set(v)==keys and re.fullmatch('[0-9a-f]{32}',v['InvocationID']))
        if 'MainPID' in keys:
            require(v['MainPID'].isdigit() and int(v['MainPID'])>0);v['MainPID']=int(v['MainPID'])
        values[v['Id']]=v
    require(set(values)==set(names) and all(v['ActiveState']=='active' for v in values.values()));return values

def checked_scopes(values):
    from engine.ingestion import ssh_control as ssh
    names=(ssh.UNIT,*ssh.PARTS);require(type(values) is dict and set(values)==set(names))
    for name,v in values.items():
        keys={'Id','ActiveState','InvocationID'}|({'MainPID'} if name.endswith('.service') else set())
        require(type(v) is dict and set(v)==keys and v['Id']==name and v['ActiveState']=='active' and type(v['InvocationID']) is str and re.fullmatch('[0-9a-f]{32}',v['InvocationID']))
        if 'MainPID' in keys:require(type(v['MainPID']) is int and v['MainPID']>0)
    return {name:dict(v) for name,v in values.items()}

def collect(entry,selected,boot,deadline):
    from engine.ingestion import ssh_control as ssh
    require('journal_auth' in selected and entry is not None and finite(deadline) and time.monotonic()<deadline)
    before=checked_scopes(scopes(deadline));control=ssh.c.decode(ssh.trusted(ssh.STATUS,4096,0o600));runtime=before[ssh.UNIT];backend=before['hids-ssh-backend.service']
    require(control.get('version')==2 and all(control[k]==entry[k] for k in ('source','activation','generation')) and control['state']=='initialized_delivery_unproven' and control['runtime_pid']==runtime['MainPID']>0 and control['runtime_invocation']==runtime['InvocationID'])
    require(entry['source']==ssh.configuration()['source_id'] and backend['MainPID']>0 and re.fullmatch('[0-9a-f]{32}',backend['InvocationID']))
    expected=dict(source=entry['source'],activation=entry['activation'],boot=boot,pid=backend['MainPID'],invocation=backend['InvocationID'])
    value=exchange(expected);require(scopes(deadline)==before and ssh.c.decode(ssh.trusted(ssh.STATUS,4096,0o600))==control and time.monotonic()<=deadline);return value

def publish(value):
    envelope(value);require(os.getuid()==os.geteuid()==0 and FILE.resolve()==FILE);raw=json.dumps(value,separators=(',',':'),allow_nan=False).encode();require(len(raw)<=LIMIT)
    for parent in FILE.parents:
        s=parent.lstat();require(s.st_uid==0 and stat.S_ISDIR(s.st_mode) and not s.st_mode&0o022)
    if os.path.lexists(FILE):read_file()
    pending=FILE.with_name('dashboard-ssh-evidence-stage-v1.pending');created=False
    try:fd=os.open(pending,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC|os.O_NONBLOCK,0o600);created=True
    except FileExistsError:fd=os.open(pending,os.O_WRONLY|os.O_NOFOLLOW|os.O_CLOEXEC|os.O_NONBLOCK)
    try:
        if created:os.fchmod(fd,0o600)
        s=os.fstat(fd);require(stat.S_ISREG(s.st_mode) and s.st_uid==0 and s.st_nlink==1 and s.st_gid in (0,pwd.getpwnam('hids-ingest').pw_gid) and stat.S_IMODE(s.st_mode) in (0o600,0o440) and s.st_size<=LIMIT)
        os.fchown(fd,0,0);os.fchmod(fd,0o600);os.ftruncate(fd,0);offset=0
        while offset<len(raw):n=os.write(fd,raw[offset:]);require(n>0);offset+=n
        os.fchown(fd,0,pwd.getpwnam('hids-ingest').pw_gid);os.fchmod(fd,0o440);os.fsync(fd);os.replace(pending,FILE)
        directory=os.open(FILE.parent,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:os.fsync(directory)
        finally:os.close(directory)
    finally:os.close(fd)

def capture(sample_id,*,started,checked_at,boot,entry,selected):
    require(os.getuid()==os.geteuid()==0 and identifier(sample_id));values=dict.fromkeys(FIELDS,'unconfirmed')
    try:values=collect(entry,selected,boot,started+4)
    except Exception:pass
    require(time.monotonic()-started<=4)
    publish(dict(version=1,sample_id=sample_id,boot_id=boot,monotonic=started,snapshot=dict(format=FORMAT,checked_at=checked_at,valid_for_seconds=30,snapshot_only=True,**values)))

MOUNT_DIR=Path('/run/systemd/system/hids-dashboard.service.d')
MOUNT_TEXT='[Service]\nBindReadOnlyPaths=-/etc/hids/dashboard-ssh-evidence.json\n'
def configure_mount(enabled,*,context=False,investigation=False):
    """Own fixed volatile drop-in only; never modify unknown overrides."""
    require(type(context) is bool and type(investigation) is bool and not(context and investigation))
    prefix='50-hids-process-context' if context else '50-hids-ssh-evidence'
    text='[Service]\nBindReadOnlyPaths=-/var/lib/hids/process-context\n' if context else MOUNT_TEXT
    if investigation:
        prefix='50-hids-process-investigation'
        text='[Service]\nBindReadOnlyPaths=-/var/lib/hids/process -/var/lib/hids/process-context\nInaccessiblePaths=-/var/lib/hids/m4 -/var/lib/hids/ssh -/var/lib/hids/ssh-findings -/etc/hids/dashboard-status.json -/etc/hids/dashboard-ssh-evidence.json\n'
    path=MOUNT_DIR/(prefix+'.conf');pending=MOUNT_DIR/(prefix+'-reload.pending')
    if not enabled and not os.path.lexists(path) and not os.path.lexists(pending):return
    require(os.getuid()==os.geteuid()==0)
    parent=MOUNT_DIR.parent
    for p in (parent,*parent.parents):
        s=p.lstat();require(p.resolve()==p and s.st_uid==0 and stat.S_ISDIR(s.st_mode) and not s.st_mode&0o022)
    if not MOUNT_DIR.exists():MOUNT_DIR.mkdir(mode=0o755);MOUNT_DIR.chmod(0o755)
    s=MOUNT_DIR.lstat();require(MOUNT_DIR.resolve()==MOUNT_DIR and s.st_uid==0 and stat.S_ISDIR(s.st_mode) and not s.st_mode&0o022)
    def mark_pending():
        try:fd=os.open(pending,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_CLOEXEC|os.O_NONBLOCK,0o600);created=True
        except FileExistsError:fd=os.open(pending,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC|os.O_NONBLOCK);created=False
        try:
            if created:os.fchown(fd,0,0);os.fchmod(fd,0o600)
            info=os.fstat(fd);require(stat.S_ISREG(info.st_mode) and (info.st_uid,info.st_gid,stat.S_IMODE(info.st_mode),info.st_nlink,info.st_size)==(0,0,0o600,1,0));os.fsync(fd)
        finally:os.close(fd)
        directory=os.open(MOUNT_DIR,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:os.fsync(directory)
        finally:os.close(directory)
    if os.path.lexists(pending):mark_pending()
    if os.path.lexists(path):
        s=path.lstat();require(stat.S_ISREG(s.st_mode) and s.st_uid==0 and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o644 and path.read_text()==text)
        if not enabled:mark_pending();path.unlink()
    elif enabled:
        require(not [p for p in MOUNT_DIR.iterdir() if p!=pending])
        fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o644)
        try:
            os.fchmod(fd,0o644);raw=text.encode();offset=0
            while offset<len(raw):
                n=os.write(fd,raw[offset:]);require(n>0);offset+=n
            os.fsync(fd)
        finally:os.close(fd)
    mark_pending()
    # Lifecycle reload uses the launcher's existing bounded systemctl budget.
    # This is outside the 500-ms exchange / four-second capture window.
    subprocess.run(['/usr/bin/systemctl','daemon-reload'],capture_output=True,check=True,timeout=15)
    pending.unlink()
    directory=os.open(MOUNT_DIR,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:os.fsync(directory)
    finally:os.close(directory)
    if not enabled and not list(MOUNT_DIR.iterdir()):MOUNT_DIR.rmdir()
