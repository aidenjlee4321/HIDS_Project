"""Root-only R-07 preparation/confirmation. No event parsing or source startup."""
import json
import os
from pathlib import Path
import pwd
import selectors
import stat
import subprocess
import sys
import time
import uuid
from engine.database.m2_store import DDL as SOURCE_DDL
from api.setup_contract import require,canonical
from api.setup_manager import root_lock,Ownership
from api import setup_preflight
from engine.ingestion import ssh_control as ssh
from engine.ingestion.process_control import trusted,role_command
from engine.detection import ssh_rule as r
from engine.detection.ssh_findings_store import plan,binding

RUNTIME=Path('/run/hids/ssh-rule')
PREPARATION=RUNTIME/'preparation.json'
INTENT=RUNTIME/'intent.json'
WORKER=RUNTIME/'worker.json'
UNIT='hids-ssh-evaluate.service'

def inactive():
    require(all(setup_preflight.unit(u).get('ActiveState')=='inactive' for u in setup_preflight.UNITS if u!='auditd.service'))
    require(ssh.system('show',UNIT,'-p','ActiveState','--value') in ('inactive','failed'))
def directory():
    require(os.getuid()==os.geteuid()==0)
    info=RUNTIME.lstat();require(RUNTIME.resolve()==RUNTIME and info.st_uid==0 and info.st_gid==pwd.getpwnam('hids-ingest').pw_gid and stat.S_ISDIR(info.st_mode) and stat.S_IMODE(info.st_mode)==0o750)
    for p in RUNTIME.parents:
        s=p.lstat();require(s.st_uid==0 and stat.S_ISDIR(s.st_mode) and not s.st_mode&0o022)
def write(path,value,mode=0o600):
    raw=canonical(value).encode();require(len(raw)<=16384);directory();pending=path.with_name(path.name+'.pending')
    fd=os.open(pending,os.O_CREAT|os.O_WRONLY|os.O_NOFOLLOW|os.O_CLOEXEC|os.O_NONBLOCK,0o600)
    try:
        s=os.fstat(fd);require(stat.S_ISREG(s.st_mode) and s.st_uid==0 and s.st_nlink==1 and s.st_size<=16384 and stat.S_IMODE(s.st_mode) in (0o600,0o440))
        os.fchmod(fd,0o600);os.ftruncate(fd,0);offset=0
        while offset<len(raw):n=os.write(fd,raw[offset:]);require(n>0);offset+=n
        os.fchown(fd,0,pwd.getpwnam('hids-ingest').pw_gid if mode==0o440 else 0);os.fchmod(fd,mode);os.fsync(fd);os.replace(pending,path)
        d=os.open(RUNTIME,os.O_DIRECTORY|os.O_RDONLY|os.O_NOFOLLOW)
        try:os.fsync(d)
        finally:os.close(d)
    finally:os.close(fd)
def read(path):return json.loads(trusted(path,16384,0o600))
def boot():return Path('/proc/sys/kernel/random/boot_id').read_text().strip()
def validate_preparation(value,*,fresh=True):
    require(type(value) is dict and set(value)=={'version','source','rule','excluded','boot','created','expires','nonce'})
    require(type(value['version']) is int and value['version']==1);r.reference(value['rule'])
    require(all(ssh.c.uuid_valid(value[k]) for k in ('source','boot','nonce')) and value['boot']==boot())
    require(type(value['excluded']) is list and len(value['excluded'])<=32 and all(ssh.c.uuid_valid(x) for x in value['excluded']) and len(set(value['excluded']))==len(value['excluded']))
    require(type(value['created']) is int and type(value['expires']) is int and value['expires']==value['created']+1800 and 0<=time.monotonic()-value['created'])
    if fresh:require(time.monotonic()<value['expires'])
    return value

def metadata():
    # Ordinary owner's fixed metadata read; no source messages or journal API.
    backend=pwd.getpwnam('hids-ingest')
    script='''import json,sqlite3,os
from pathlib import Path
p=Path('/var/lib/hids/ssh/store.sqlite')
if not os.path.lexists(p):print(json.dumps(dict(identity=None,activations=[])));raise SystemExit(0)
s=p.lstat();d=p.parent.lstat();assert p.resolve()==p and s.st_uid==d.st_uid==os.getuid() and s.st_mode&0o777==0o600 and d.st_mode&0o777==0o700 and s.st_nlink==1
db=sqlite3.connect(p.as_uri()+'?mode=ro',uri=True,timeout=.05);db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,65536);db.execute('PRAGMA query_only=ON');db.execute('PRAGMA trusted_schema=OFF')
try:
 assert db.execute('PRAGMA user_version').fetchone()==(2,) and db.execute('PRAGMA journal_mode').fetchone()==('wal',)
 schema=db.execute("SELECT typeof(sql),length(CAST(sql AS BLOB)),substr(sql,1,8193) FROM sqlite_master WHERE name NOT GLOB 'sqlite_*' LIMIT 5").fetchall()
 assert len(schema)==len(EXPECTED_SCHEMA) and all(t=='text' and type(n) is int and 0<n<=8192 for t,n,s in schema) and sorted(s for t,n,s in schema)==sorted(EXPECTED_SCHEMA)
 rows=db.execute('SELECT substr(source,1,37),substr(activation,1,37),substr(state,1,33) FROM activations LIMIT 33').fetchall();assert len(rows)<=32
 print(json.dumps(dict(identity=[s.st_dev,s.st_ino],activations=rows)))
finally:db.close()
'''
    script='EXPECTED_SCHEMA='+repr(SOURCE_DDL)+'\n'+script
    result=subprocess.run(role_command(backend,'/usr/bin/python3','-I','-B','-c',script),capture_output=True,text=True,timeout=3,check=True);require(len(result.stdout)<=8192);value=json.loads(result.stdout)
    require(set(value)=={'identity','activations'})
    require(value['identity'] is None and value['activations']==[] or type(value['identity']) is list and len(value['identity'])==2 and all(type(v) is int and v>=0 for v in value['identity']))
    for row in value['activations']:require(type(row) is list and len(row)==3 and all(ssh.c.uuid_valid(v) for v in row[:2]) and row[2] in ('authorized','revoked'))
    return value

def prepare():
    directory();inactive();r.load_rule();cfg=ssh.configuration()
    try:old=read(INTENT)
    except FileNotFoundError:old=None
    if old:require(old.get('state')=='completed')
    data=metadata();require(all(x[0]==cfg['source_id'] for x in data['activations']))
    now=int(time.monotonic());value=dict(version=1,source=cfg['source_id'],rule=dict(r.REFERENCE),excluded=[x[1] for x in data['activations']],boot=boot(),created=now,expires=now+1800,nonce=str(uuid.uuid4()))
    write(PREPARATION,value);return value

def new_intent():
    prep=validate_preparation(read(PREPARATION));entry=Ownership().load()['instances'].get('journal_auth');require(entry and entry['state']=='stopped')
    require(entry['source']==prep['source']==ssh.configuration()['source_id'] and entry['activation'] not in prep['excluded'])
    status=json.loads(trusted(ssh.STATUS,4096,0o600));require(all(status[k]==entry[k] for k in ('source','activation','generation')) and status['state'] in ('stopped','failed') and status.get('forced') is False)
    data=metadata();require([entry['source'],entry['activation'],'revoked'] in data['activations'])
    selected=dict(source=entry['source'],activation=entry['activation'],generation=entry['generation'],rule=dict(r.REFERENCE));plan(selected)
    return dict(version=1,preparation=prep,plan=selected,source_identity=data['identity'],state='pending')
def validate_intent(value):
    require(type(value) is dict and set(value)=={'version','preparation','plan','source_identity','state'} and type(value['version']) is int and value['version']==1 and value['state'] in ('pending','completed'))
    prep=validate_preparation(value['preparation'],fresh=False);p=plan(value['plan']);require(p['source']==prep['source'] and p['activation'] not in prep['excluded'])
    require(type(value['source_identity']) is list and len(value['source_identity'])==2 and all(type(n) is int and n>=0 for n in value['source_identity']))
    require(value['source_identity']==metadata()['identity']);return value

def evaluate():
    directory();inactive();r.load_rule()
    try:intent=validate_intent(read(INTENT))
    except FileNotFoundError:intent=None
    if intent is None or intent['state']=='completed':intent=new_intent();write(INTENT,intent)
    # Durable selection consumes preparation before launch; retries stay frozen.
    if PREPARATION.exists():
        prep=validate_preparation(read(PREPARATION),fresh=False);require(prep['nonce']==intent['preparation']['nonce']);PREPARATION.unlink()
    data=metadata();p=intent['plan'];require([p['source'],p['activation'],'revoked'] in data['activations'])
    require(p['source']==ssh.configuration()['source_id'])
    config=dict(version=1,plan=p,source_identity=intent['source_identity'],boot=boot(),expires=int(time.monotonic())+120,invocation=str(uuid.uuid4()));write(WORKER,config,0o440)
    from api.dashboard_launch import PREP
    backend=pwd.getpwnam('hids-ingest');holder=subprocess.Popen(role_command(backend,'/usr/bin/python3','-I','-B','-c',PREP,'/var/lib/hids/ssh/store.sqlite'),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
    try:
        with selectors.DefaultSelector() as poll:
            poll.register(holder.stdout,selectors.EVENT_READ);require(poll.select(3) and holder.stdout.readline()=='prepared\n')
        result=subprocess.run(['/usr/bin/systemctl','start',UNIT],capture_output=True,timeout=125)
        require(result.returncode==0)
    finally:
        holder.stdin.close()
        try:holder.wait(timeout=3)
        except subprocess.TimeoutExpired:holder.terminate();holder.wait(timeout=3)
    intent['state']='completed';write(INTENT,intent);return dict(binding=binding(p),state='completed')

def main():
    try:
        require(os.getuid()==os.geteuid()==0 and len(sys.argv)==1 and sys.stdin.isatty() and sys.stdout.isatty())
        print('Informational SSH message watchpoint. No attack, password outcome or human identity is inferred.')
        choice=input('1 Prepare for future SSH activity; 2 Evaluate the prepared stopped interval; 0 Cancel: ').strip()
        if choice=='0':return 0
        require(choice in ('1','2'))
        phrase='PREPARE' if choice=='1' else 'EVALUATE'
        if input('Type '+phrase+' to confirm (anything else cancels): ').strip()!=phrase:return 0
        with root_lock():value=prepare() if choice=='1' else evaluate()
        print('Preparation expires in 30 minutes; now collect and confirm Stop using the source menu.' if choice=='1' else 'Manual evaluation completed. Open the separately authorized SSH findings snapshot to view results.');return 0
    except Exception:print('Watchpoint action did not complete. Existing records/results are retained; no source was started.',file=sys.stderr);return 1
if __name__=='__main__':raise SystemExit(main())
