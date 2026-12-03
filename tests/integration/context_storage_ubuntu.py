"""Actual read-only/low-space context-store rejection in a private mount namespace.

Synthetic values only. Never mount/remount an existing HIDS directory or change
host logging. Temporary test data lives only on a new bounded tmpfs.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import pwd
import select
import subprocess
import sys
import tempfile
ROOT=Path(__file__).resolve().parents[2]


def digest(directory):
    return {file.name:hashlib.sha256(file.read_bytes()).hexdigest() for file in directory.iterdir() if file.is_file() and not file.name.endswith('-shm')}


def inside(work,manifest):
    subprocess.run(['mount','--make-rprivate','/'],check=True,capture_output=True)
    mount=work/'mount';mount.mkdir(mode=0o755);mount.chmod(0o755)
    subprocess.run(['mount','-t','tmpfs','-o','size=384M,mode=755,nodev,nosuid','tmpfs',str(mount)],check=True,capture_output=True)
    data=mount/'data';data.mkdir(mode=0o700);role=pwd.getpwnam('hids-ingest');os.chown(data,role.pw_uid,role.pw_gid)
    sys.path[:0]=[str(ROOT),str(ROOT/'scripts')]
    import dev
    from engine.ingestion.process_control import role_command
    dev.verify(ROOT,manifest)
    code='''import sys,json
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from engine.database.context_store import Store
from tests.unit.test_context_contract import source,sample
db=Store(Path(sys.argv[2])/"store.sqlite",source(),mode="synthetic",authorize=lambda:None)
db.put(sample());print("READY",flush=True)
for line in sys.stdin:
 v=sample();v["sample_id"]="88888888-8888-4888-8888-888888888888"
 try:db.put(v);print("UNEXPECTED_SUCCESS",flush=True)
 except Exception as exc:print(json.dumps(dict(rejected=True,type=type(exc).__name__)),flush=True)
db.close()
'''
    child=subprocess.Popen(role_command(role,'/usr/bin/python3','-I','-B','-c',code,str(ROOT),str(data)),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=(work/'worker.stderr').open('w'),text=True)
    checks={};report=dict(result='running',checks=checks)
    def line():
        assert select.select([child.stdout],[],[],5)[0];return child.stdout.readline().strip()
    try:
        assert line()=='READY';before=digest(data)
        subprocess.run(['mount','--bind',str(data),str(data)],check=True,capture_output=True)
        subprocess.run(['mount','-o','remount,bind,ro',str(data)],check=True,capture_output=True)
        child.stdin.write('readonly\n');child.stdin.flush();answer=json.loads(line())
        checks['actual_readonly_rejects_without_committing']=answer==dict(rejected=True,type='OSError') and digest(data)==before
        subprocess.run(['umount',str(data)],check=True,capture_output=True)
        filler=mount/'external-space-use';fd=os.open(filler,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        try:
            fs=os.statvfs(mount);os.posix_fallocate(fd,0,fs.f_bavail*fs.f_frsize-1024*1024)
        finally:os.close(fd)
        child.stdin.write('lowspace\n');child.stdin.flush();answer=json.loads(line())
        checks['actual_low_free_space_rejects_without_committing']=answer==dict(rejected=True,type='Invalid') and digest(data)==before
        child.stdin.close();assert child.wait(timeout=5)==0
        report['result']='passed' if all(checks.values()) else 'failed'
    finally:
        if child.poll() is None:child.terminate();child.wait(timeout=5)
        # Namespace exit releases only our newly mounted synthetic tmpfs.
        dev.verify(ROOT,manifest);(work/'worker-report.json').write_text(json.dumps(report,indent=2))
    return report


def main():
    if len(sys.argv)>1 and sys.argv[1]=='_inside':
        report=inside(Path(sys.argv[2]),sys.argv[3]);print(json.dumps(report));return int(report['result']!='passed')
    parser=argparse.ArgumentParser();parser.add_argument('--expected-manifest',required=True);args=parser.parse_args()
    assert os.getuid()==os.geteuid()==0 and Path('/sys/class/dmi/id/product_uuid').read_text().strip().lower()=='46330e53-4a53-4a94-b9d4-0adefd192ab7'
    mem=dict(line.split(':',1) for line in Path('/proc/meminfo').read_text().splitlines());assert int(mem['MemAvailable'].split()[0])>=1024*1024
    sys.path.insert(0,str(ROOT/'scripts'));import dev;dev.verify(ROOT,args.expected_manifest)
    work=Path(tempfile.mkdtemp(prefix='hids-context-storage.',dir='/opt'));work.chmod(0o711)
    # Caller must stage the immutable source readable to the existing service role.
    result=subprocess.run(['unshare','--mount','--fork','/usr/bin/python3','-I','-B',str(Path(__file__)),'_inside',str(work),args.expected_manifest],capture_output=True,text=True,timeout=90)
    (work/'stdout.log').write_text(result.stdout);(work/'stderr.log').write_text(result.stderr)
    report=json.loads(result.stdout.splitlines()[-1]) if result.returncode==0 else dict(result='failed',exit=result.returncode)
    (work/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(dict(report=str(work/'report.json'),**report)))
    return int(report['result']!='passed')

if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
