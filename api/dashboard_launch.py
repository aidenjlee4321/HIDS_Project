"""Root manual dashboard lifecycle. Never selects/starts a collection source."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import pwd
import re
import shutil
import signal
import ssl
import stat
import subprocess
import sys
import tempfile
import time
import urllib.request
import uuid
from api.dashboard_service import CONFIG,INSTALL,TLS,config
from api.dashboard_tls import ensure_leaf
from api.dashboard_cli import request
from api.dashboard_browser import trusted_binary,reap
from api.pilot_service import trusted
from api.pilot_sessions import Denied,closed_json
from api.process_view import selection

UNITS=('hids-dashboard.service','hids-dashboard-http.socket','hids-dashboard-control.socket')
PREP=r'''import os,sqlite3,sys
from pathlib import Path
os.umask(0o077);dbs=[]
for value in sys.argv[1:]:
 try:
  path=Path(value);s=path.lstat();d=path.parent.lstat()
  assert path.resolve()==path and s.st_uid==os.getuid() and s.st_mode&0o777==0o600 and s.st_nlink==1 and d.st_uid==os.getuid() and d.st_mode&0o777==0o700
  assert path.is_file() and path.parent.is_dir()
  db=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True,isolation_level=None,timeout=.05);db.execute('PRAGMA query_only=ON');db.execute('PRAGMA trusted_schema=OFF');db.execute('PRAGMA busy_timeout=50');db.execute('PRAGMA schema_version').fetchone();dbs.append(db)
 except Exception:pass
print('prepared',flush=True);sys.stdin.readline()
for db in dbs:db.close()
'''


def system(*args):return subprocess.run(['/usr/bin/systemctl',*args],check=True,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,timeout=15).stdout.strip()


def stop():
    system('stop',*UNITS)
    from api.ssh_capture_evidence import configure_mount
    configure_mount(False)
    configure_mount(False,context=True)
    configure_mount(False,investigation=True)
    # Only the fixed viewer units; never a source or the caller's browser.
    subprocess.run(['/usr/bin/systemctl','reset-failed',*UNITS],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=10)


def sync_directory(path):
    fd=os.open(path,os.O_DIRECTORY|os.O_RDONLY|os.O_NOFOLLOW)
    try:os.fsync(fd)
    finally:os.close(fd)


def publish(value,gid,*,fault=lambda point:None):
    if os.getuid()!=0 or os.geteuid()!=0 or CONFIG.is_symlink() or CONFIG.resolve()!=CONFIG:raise Denied()
    trusted(CONFIG.parent,True)
    history=CONFIG.with_name('dashboard-config-history')
    if not history.exists():
        history.mkdir(mode=0o700);history.chmod(0o700);sync_directory(CONFIG.parent)
    trusted(history,True)
    s=history.lstat()
    if history.resolve()!=history or stat.S_IMODE(s.st_mode)!=0o700:raise Denied()
    pending=CONFIG.with_name('dashboard-'+str(uuid.uuid4())+'.pending')
    fd=os.open(pending,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o440)
    try:
        os.fchown(fd,0,gid);os.fchmod(fd,0o440)
        with os.fdopen(fd,'w',closefd=False) as f:json.dump(value,f,separators=(',',':'));f.flush();os.fsync(fd)
    finally:os.close(fd)
    fault('after_pending_sync')
    if CONFIG.exists():
        trusted(CONFIG)
        if CONFIG.stat().st_nlink!=1 or CONFIG.stat().st_size>2048:raise Denied()
        raw=CONFIG.read_bytes();backup=history/(str(uuid.uuid4())+'.json')
        fd=os.open(backup,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
        try:
            os.fchown(fd,0,0);os.fchmod(fd,0o600);offset=0
            while offset<len(raw):offset+=os.write(fd,raw[offset:])
            os.fsync(fd)
        finally:os.close(fd)
        sync_directory(history)
    fault('after_archive_sync')
    # Never remove the active config before its replacement is fully prepared.
    fault('before_publish');os.replace(pending,CONFIG);fault('after_publish')
    fault('before_directory_sync');sync_directory(CONFIG.parent);fault('after_directory_sync')


def finish_preparation(prep):
    try:prep.stdin.close();prep.wait(timeout=3)
    except BaseException:
        try:reap(prep,timeout=1)
        finally:stop()
        raise


def wait_ready(cert):
    # A killable probe bounds slow TLS/header peers and its metadata children.
    # No token or security record is passed to it, and it follows no redirects.
    script='import sys;sys.path.insert(0,"/opt/hids-dashboard/code");from api.dashboard_probe import main;raise SystemExit(main())'
    probe=subprocess.Popen(['/usr/bin/python3','-I','-B','-c',script,str(cert)],stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
    def reap_probe():
        # poll(None) leaves the owned leader unreaped, so its process-group ID
        # cannot be reused before this signal. Never signal a reaped leader.
        if probe.poll() is None:
            try:os.killpg(probe.pid,signal.SIGKILL)
            except ProcessLookupError:pass
        probe.wait(timeout=5)
    try:
        probe.communicate(timeout=20)
        if probe.returncode!=0:raise Denied()
        return cert
    except subprocess.TimeoutExpired:
        reap_probe();raise Denied() from None
    except BaseException:
        reap_probe();raise


def prepare(selected,bindings,*,with_status=False,with_search=False,with_ssh=False,with_ssh_findings=False,with_ssh_evidence=False,with_process_context=False,with_process_investigation=False,with_process_investigation_search=False):
    if os.getuid()!=os.geteuid() or os.getuid()!=0:raise Denied()
    if type(with_status) is not bool or type(with_search) is not bool:raise Denied()
    if type(with_process_investigation) is not bool:raise Denied()
    if type(with_process_investigation_search) is not bool or with_process_investigation_search and (selected or bindings or with_status or with_search or with_ssh or with_ssh_findings or with_ssh_evidence or with_process_context or with_process_investigation):raise Denied()
    investigation_search=with_process_investigation_search
    with_process_investigation=with_process_investigation or investigation_search
    if type(with_process_investigation) is not bool or with_process_investigation and (selected or bindings or with_status or with_search or with_ssh or with_ssh_findings or with_ssh_evidence or with_process_context):raise Denied()
    if type(with_process_context) is not bool or with_process_context and (selected or bindings or with_status or with_search or with_ssh or with_ssh_findings or with_ssh_evidence):raise Denied()
    if type(with_ssh_evidence) is not bool or with_ssh_evidence and (not with_status or with_search or with_ssh or with_ssh_findings):raise Denied()
    if type(with_ssh) is not bool or with_ssh and not(with_status and with_search):raise Denied()
    if type(with_ssh_findings) is not bool or with_ssh_findings and not with_ssh:raise Denied()
    if selected:selection(selected)
    if type(bindings) is not list or len(bindings)>2 or any(type(v) is not str or not re.fullmatch('[0-9a-f]{64}',v) for v in bindings) or len(set(bindings))!=len(bindings):raise Denied()
    backend=pwd.getpwnam('hids-ingest')
    if CONFIG.is_symlink():raise Denied()
    old=config() if CONFIG.exists() else None
    stop()
    leaf=ensure_leaf(backend.pw_gid,{k:old[k] for k in ('tls_generation','certificate_sha256')} if old else None)
    cfg=dict(version=1,mode='frozen-dashboard',port=18765,process=None,history=None,**leaf);paths=[]
    ssh_selected=recent('ssh') if with_ssh else []
    if with_ssh:cfg['ssh']=None
    if with_ssh_findings:cfg['ssh_findings']=None
    if with_process_context:cfg.update(version=8,context=None)
    if with_process_investigation:cfg.update(version=10 if investigation_search else 9,context=None);selected=recent('process')
    for family,path,field,values in [('context',Path('/var/lib/hids/process-context/store.sqlite'),'selected',recent('context') if with_process_context or with_process_investigation else []),('ssh_findings',Path('/var/lib/hids/ssh-findings/store.sqlite'),'selected',ssh_selected if with_ssh_findings else []),('ssh',Path('/var/lib/hids/ssh/store.sqlite'),'selected',ssh_selected),('process',Path('/var/lib/hids/process/store.sqlite'),'selected',selected),('history',Path('/var/lib/hids/m4/store/handoff.sqlite'),'bindings',bindings)]:
        if not values:continue
        # Missing/unsafe data does not prevent a working family or authorization.
        try:
            s=path.lstat();d=path.parent.lstat()
            if path.resolve()!=path or not stat.S_ISREG(s.st_mode) or s.st_uid!=backend.pw_uid or stat.S_IMODE(s.st_mode)!=0o600 or s.st_nlink!=1 or d.st_uid!=backend.pw_uid or stat.S_IMODE(d.st_mode)!=0o700:raise Denied()
            cfg[family]=dict(identity=[s.st_dev,s.st_ino],**{field:values});paths.append(str(path))
        except (OSError,Denied):continue
    prep=None
    try:
        if paths:
            from engine.ingestion.process_control import role_command
            prep=subprocess.Popen(role_command(backend,'/usr/bin/python3','-I','-B','-c',PREP,*paths),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
            # A short preparation timeout must not become an unbounded root wait.
            import selectors
            with selectors.DefaultSelector() as poll:
                poll.register(prep.stdout,selectors.EVENT_READ)
                if not poll.select(3) or prep.stdout.readline()!='prepared\n':raise Denied()
        if with_ssh_evidence:
            # Complete slow lifecycle setup before starting the sample clock.
            # The backend is stopped; its optional file is bound only at start.
            from api.ssh_capture_evidence import configure_mount
            configure_mount(True)
        if with_process_context or with_process_investigation:
            from api.ssh_capture_evidence import configure_mount
            if with_process_investigation:configure_mount(True,investigation=True)
            else:configure_mount(True,context=True)
        if with_status:
            # A fresh mode/nonce is chosen only by this explicit root invocation.
            # Failure leaves history usable and cannot reuse an earlier sample.
            cfg.update(version=2,status_sample=str(uuid.uuid4()))
            if with_ssh_evidence:cfg['evidence_sample']=str(uuid.uuid4())
            script='import sys;sys.path.insert(0,"/opt/hids-dashboard/code");from api.source_status import capture;capture(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None)'
            if with_ssh_evidence:
                child=None
                try:
                    child=subprocess.Popen(['/usr/bin/python3','-I','-B','-c',script,cfg['status_sample'],cfg['evidence_sample']],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,start_new_session=True)
                    child.wait(timeout=5)
                except BaseException as exc:
                    if child is not None:
                        if child.poll() is None:
                            try:os.killpg(child.pid,signal.SIGKILL)
                            except ProcessLookupError:pass
                        child.wait(timeout=3)
                    if not isinstance(exc,(OSError,subprocess.SubprocessError)):raise
            else:
                try:subprocess.run(['/usr/bin/python3','-I','-B','-c',script,cfg['status_sample']],check=True,capture_output=True,timeout=5)
                except (OSError,subprocess.SubprocessError):pass
        if with_search:cfg['version']+=2
        if with_ssh:cfg['version']=5
        if with_ssh_findings:
            cfg['version']=6
            if cfg['ssh'] is None:cfg['ssh_findings']=None
        if with_ssh_evidence:cfg['version']=7
        publish(cfg,backend.pw_gid)
        for prior in TLS.iterdir():
            if prior.name==leaf['tls_generation']:continue
            info=prior.lstat()
            if not re.fullmatch('[0-9a-f-]{36}',prior.name) or prior.resolve()!=prior or info.st_uid!=0 or not stat.S_ISDIR(info.st_mode) or info.st_mode&0o022:raise Denied()
            prior.chmod(0o700)
        system('start',*UNITS[1:],UNITS[0])
        return wait_ready(TLS/leaf['tls_generation']/'leaf.pem')
    except BaseException:stop();raise
    finally:
        if prep:finish_preparation(prep)


def profile_present(name):
    return any(line.split(' ',1)[0]==name for line in Path('/sys/kernel/security/apparmor/profiles').read_text().splitlines())


def remove_policy(policy,name):
    try:
        subprocess.run(['/usr/sbin/apparmor_parser','--skip-cache','--remove',str(policy)],check=False,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=5)
    except (OSError,subprocess.SubprocessError):pass
    # A timed-out load/remove may already have changed kernel state. Confirm
    # absence; retain the policy file for diagnosis if cleanup cannot be proved.
    if profile_present(name):raise Denied()


def browser(user,binary,certutil,cert,*,temporary_userns=False,headless_check=False):
    binary=trusted_binary(binary);certutil=trusted_binary(certutil)
    if user.pw_uid<=0:raise Denied()
    policy=None;work=None;attempted=False;profile=None
    try:
        if temporary_userns:
            # Root explicitly requests the same exact-binary userns allowance as
            # acceptance. No global kernel knob or browser sandbox bypass.
            if not re.fullmatch(r'/[A-Za-z0-9_./-]+',str(binary)):raise Denied()
            work=Path(tempfile.mkdtemp(prefix='hids-browser-policy.',dir='/run'));work.chmod(0o700);policy=work/'profile'
            profile='hids-dashboard-'+uuid.uuid4().hex
            policy.write_text('abi <abi/4.0>,\ninclude <tunables/global>\nprofile '+profile+' '+str(binary)+' flags=(unconfined) {\n userns,\n}\n')
            attempted=True
            subprocess.run(['/usr/sbin/apparmor_parser','--skip-cache','--replace',str(policy)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=5)
        command=dict(url=request('mint'),certificate=cert.read_text())
        script='import sys,json;sys.path.insert(0,"/opt/hids-dashboard/code");from api.dashboard_browser import run;run(sys.argv[1],sys.argv[2],json.loads(sys.stdin.readline()),headless_check='+str(headless_check)+')'
        env={k:v for k,v in os.environ.items() if k in ('DISPLAY','WAYLAND_DISPLAY','XAUTHORITY','LANG','LC_ALL')};env.update(XDG_RUNTIME_DIR='/run/user/'+str(user.pw_uid),DBUS_SESSION_BUS_ADDRESS='unix:path=/run/user/'+str(user.pw_uid)+'/bus')
        child=subprocess.Popen(['/usr/bin/python3','-I','-B','-c',script,str(binary),str(certutil)],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,user=user.pw_uid,group=user.pw_gid,extra_groups=[],text=True,env=env)
        try:
            child.stdin.write(json.dumps(command)+'\n');child.stdin.close();command.clear()
            if child.wait()!=0:raise Denied()
        except BaseException:
            reap(child,timeout=15)
            raise
    finally:
        if policy and attempted:remove_policy(policy,profile)
        if policy:
            policy.unlink();work.rmdir()


def recent(family):
    # Explicit root CLI metadata selection only. No HTTP-supplied path or SQL.
    if family not in ('process','history','ssh','context') or os.getuid()!=0:raise Denied()
    backend=pwd.getpwnam('hids-ingest')
    path='/var/lib/hids/process-context/store.sqlite' if family=='context' else '/var/lib/hids/process/store.sqlite' if family=='process' else '/var/lib/hids/ssh/store.sqlite' if family=='ssh' else '/var/lib/hids/m4/store/handoff.sqlite'
    try:
        location=Path(path);info=location.lstat();parent=location.parent.lstat()
        if location.resolve()!=location or not stat.S_ISREG(info.st_mode) or info.st_uid!=backend.pw_uid or info.st_nlink!=1 or stat.S_IMODE(info.st_mode)!=0o600 or parent.st_uid!=backend.pw_uid or stat.S_IMODE(parent.st_mode)!=0o700:return []
    except OSError:return []
    script=r'''import json,sqlite3,sys,time
from pathlib import Path
p=Path(sys.argv[1]);db=sqlite3.connect(p.as_uri()+"?mode=ro",uri=True,timeout=.05);db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,65536);db.execute("PRAGMA query_only=ON");db.execute("PRAGMA trusted_schema=OFF");deadline=time.monotonic()+2;db.set_progress_handler(lambda:int(time.monotonic()>=deadline),1000)
try:
 if sys.argv[2] in ("process","context"):
  table="context_samples" if sys.argv[2]=="context" else "process_events"
  values=db.execute("SELECT typeof(source_id),length(CAST(source_id AS BLOB)),substr(source_id,1,37),typeof(activation_id),length(CAST(activation_id AS BLOB)),substr(activation_id,1,37) FROM "+table+" GROUP BY source_id,activation_id ORDER BY max(ordinal) DESC LIMIT 2").fetchall()
  assert all(a==d=="text" and b==e==36 for a,b,c,d,e,f in values);out=[dict(source_id=c,activation_id=f) for a,b,c,d,e,f in values]
 elif sys.argv[2]=="ssh":
  values=db.execute("SELECT typeof(source),length(CAST(source AS BLOB)),substr(source,1,37),typeof(activation),length(CAST(activation AS BLOB)),substr(activation,1,37) FROM activations ORDER BY authorized_at DESC,activation DESC LIMIT 2").fetchall()
  assert all(a==d=="text" and b==e==36 for a,b,c,d,e,f in values);out=[dict(source_id=c,activation_id=f) for a,b,c,d,e,f in values]
 else:
  values=db.execute("SELECT typeof(binding_key),length(CAST(binding_key AS BLOB)),substr(binding_key,1,65) FROM m4h_bindings ORDER BY binding_key LIMIT 3").fetchall();assert len(values)<=2 and all(a=="text" and b==64 for a,b,c in values);out=[c for a,b,c in values]
 print(json.dumps(out),flush=True)
finally:db.close()
'''
    from engine.ingestion.process_control import role_command
    try:
        result=subprocess.run(role_command(backend,'/usr/bin/python3','-I','-B','-c',script,path,family),capture_output=True,text=True,timeout=3,check=True)
        if len(result.stdout)>1024:raise Denied()
        value=json.loads(result.stdout)
        if family in ('process','ssh','context'):
            if value:selection(value)
        elif type(value) is not list or len(value)>2 or any(type(v) is not str or not re.fullmatch('[0-9a-f]{64}',v) for v in value):raise Denied()
        return value
    except (OSError,ValueError,subprocess.SubprocessError):return []


def main():
    p=argparse.ArgumentParser(description='Root-authorized frozen history. Never starts collection.')
    p.add_argument('operation',choices=('prepare','open','stop'));p.add_argument('--process',action='append',default=[],metavar='SOURCE_UUID:ACTIVATION_UUID');p.add_argument('--binding',action='append',default=[]);p.add_argument('--recent-process',action='store_true',help='Explicitly include the two most recent stored process activations');p.add_argument('--retained-audit',action='store_true',help='Explicitly include up to two retained M4 bindings');p.add_argument('--browser',default='/opt/hids-browser/chrome');p.add_argument('--certutil',default='/usr/bin/certutil');p.add_argument('--temporary-browser-userns',action='store_true')
    p.add_argument('--with-status',action='store_true',help='Explicitly authorize a read-only source-status sample; no source control')
    p.add_argument('--with-search',action='store_true',help='Explicitly authorize bounded frozen-snapshot search')
    p.add_argument('--with-ssh',action='store_true',help='Explicitly include bounded retained SSH messages; requires status and search')
    p.add_argument('--with-ssh-findings',action='store_true',help='Explicitly include manually evaluated SSH findings; requires SSH, status and search')
    p.add_argument('--with-ssh-evidence',action='store_true',help='Explicitly authorize one SSH capture-evidence sample; requires status and excludes search/SSH history')
    p.add_argument('--with-process-context',action='store_true',help='Fresh authorization for a context-only frozen snapshot; excludes other history/status/search flags')
    p.add_argument('--with-process-investigation',action='store_true',help='Fresh exclusive authorization for the bounded process/context workspace')
    p.add_argument('--with-process-investigation-search',action='store_true',help='Fresh exclusive authorization for process observations with bounded context sample search')
    a=p.parse_args()
    if a.with_process_investigation_search and (a.process or a.binding or a.recent_process or a.retained_audit or a.with_status or a.with_search or a.with_ssh or a.with_ssh_findings or a.with_ssh_evidence or a.with_process_context or a.with_process_investigation):p.error('--with-process-investigation-search requires a separate search session')
    if a.with_process_investigation and (a.process or a.binding or a.recent_process or a.retained_audit or a.with_status or a.with_search or a.with_ssh or a.with_ssh_findings or a.with_ssh_evidence or a.with_process_context):p.error('--with-process-investigation requires a separate investigation session')
    if a.with_process_context and (a.process or a.binding or a.recent_process or a.retained_audit or a.with_status or a.with_search or a.with_ssh or a.with_ssh_findings or a.with_ssh_evidence):p.error('--with-process-context requires a separate context-only session')
    if a.with_ssh_evidence and (not a.with_status or a.with_search or a.with_ssh or a.with_ssh_findings):p.error('--with-ssh-evidence requires --with-status and excludes search/SSH-history flags')
    if a.with_ssh_findings and not a.with_ssh:p.error('--with-ssh-findings requires --with-ssh')
    if a.with_ssh and not(a.with_status and a.with_search):p.error('--with-ssh requires --with-status --with-search')
    try:
        if os.getuid()!=os.geteuid() or os.getuid()!=0 or not sys.stdin.isatty() or not sys.stdout.isatty():raise Denied()
        fd=os.open('/run/hids-dashboard-launch.lock',os.O_CREAT|os.O_NOFOLLOW|os.O_RDWR,0o600)
        s=os.fstat(fd)
        if s.st_uid!=0 or not stat.S_ISREG(s.st_mode) or s.st_nlink!=1 or stat.S_IMODE(s.st_mode)!=0o600:raise Denied()
        fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        if a.operation=='stop':stop();print('Dashboard stopped.');return 0
        selected=[]
        for value in a.process:
            parts=value.split(':')
            if len(parts)!=2:raise Denied()
            selected.append(dict(source_id=parts[0],activation_id=parts[1]))
        if a.operation=='open':
            user=pwd.getpwuid(int(os.environ['SUDO_UID']));trusted_binary(a.browser);trusted_binary(a.certutil)
        if a.recent_process:
            if selected:raise Denied()
            selected=recent('process')
        bindings=a.binding
        if a.retained_audit:
            if bindings:raise Denied()
            bindings=recent('history')
        if a.operation=='prepare':
            prepare(selected,bindings,with_status=a.with_status,with_search=a.with_search,with_ssh=a.with_ssh,with_ssh_findings=a.with_ssh_findings,with_ssh_evidence=a.with_ssh_evidence,with_process_context=a.with_process_context,with_process_investigation=a.with_process_investigation,with_process_investigation_search=a.with_process_investigation_search);print('Frozen dashboard prepared. Collection unchanged.');return 0
        try:
            cert=prepare(selected,bindings,with_status=a.with_status,with_search=a.with_search,with_ssh=a.with_ssh,with_ssh_findings=a.with_ssh_findings,with_ssh_evidence=a.with_ssh_evidence,with_process_context=a.with_process_context,with_process_investigation=a.with_process_investigation,with_process_investigation_search=a.with_process_investigation_search)
            browser(user,a.browser,a.certutil,cert,temporary_userns=a.temporary_browser_userns)
        finally:stop()
        print('Dashboard closed and authorization revoked.');return 0
    except Exception:
        print('HIDS dashboard launch refused or stopped; check prerequisites and current service state.',file=sys.stderr);return 1
if __name__=='__main__':raise SystemExit(main())
