"""Actual fixed-slot access under empty worker/root capability sets; synthetic only."""
import argparse
import json
import os
from pathlib import Path
import pwd
import subprocess
import sys
import tempfile
ROOT=Path(__file__).resolve().parents[2]


def inside(work):
    subprocess.run(['mount','--make-rprivate','/'],check=True,capture_output=True)
    subprocess.run(['mount','-t','tmpfs','-o','mode=755,nodev,nosuid','tmpfs','/run'],check=True,capture_output=True)
    Path('/run/hids').mkdir(mode=0o755);Path('/run/hids').chmod(0o755)
    sys.path.insert(0,str(ROOT))
    from engine.ingestion.process_control import role_command
    from engine.ingestion import context_metadata as meta
    roles=[pwd.getpwnam(name) for name in ('hids-process','hids-ingest')]
    for directory,role in ((meta.READER.parent,roles[0]),(meta.BACKEND.parent,roles[1])):
        directory.mkdir(mode=0o750);os.chown(directory,0,role.pw_gid);directory.chmod(0o750)
    for path,role in ((meta.READER,roles[0]),(meta.BACKEND,roles[1]),(meta.DIAGNOSTICS,roles[1])):
        path.touch(mode=0o660);os.chown(path,0,role.pw_gid);path.chmod(0o660)
    checks={}
    for name,role,path in (('reader',roles[0],meta.READER),('backend',roles[1],meta.BACKEND)):
        code='''import os,sys,json
sys.path.insert(0,sys.argv[1])
from engine.ingestion import context_metadata as m
from tests.unit.test_context_contract import source
path=m.READER if sys.argv[2]=="reader" else m.BACKEND
m.claim(path,os.getgid(),source(),lambda:None)
try:m.claim(path,os.getgid(),source(),lambda:None)
except Exception:duplicate_refused=True
else:duplicate_refused=False
if sys.argv[2]=="backend":m.diagnostics({"synthetic":True},os.getgid())
try:os.open(path.parent/"not-provisioned",os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
except PermissionError:directory_protected=True
else:directory_protected=False
print(json.dumps(dict(claimed=True,duplicate_refused=duplicate_refused,directory_protected=directory_protected)))
'''
        result=subprocess.run(role_command(role,'/usr/bin/python3','-I','-B','-c',code,str(ROOT),name),capture_output=True,text=True,timeout=10)
        (work/(name+'.stderr')).write_text(result.stderr)
        assert result.returncode==0
        value=json.loads(result.stdout);checks[name+'_can_use_only_root_provisioned_slot']=all(value.values())
    code='''import os,sys,json
sys.path.insert(0,sys.argv[1])
from engine.ingestion import context_metadata as m
v=m.read_diagnostics(int(sys.argv[2]));assert v=={"synthetic":True}
for path in (m.READER,m.BACKEND):path.unlink()
print(json.dumps(dict(read_metadata=True,cleared_owned_startup_slots=True)))
'''
    root_role=pwd.getpwuid(0)
    result=subprocess.run(role_command(root_role,'/usr/bin/python3','-I','-B','-c',code,str(ROOT),str(roles[1].pw_gid)),capture_output=True,text=True,timeout=10)
    (work/'restricted-root.stderr').write_text(result.stderr);assert result.returncode==0
    checks['coordinator_needs_no_dac_capability_to_read_or_clear']=all(json.loads(result.stdout).values())
    return dict(result='passed' if all(checks.values()) else 'failed',checks=checks)


def main():
    if len(sys.argv)>1 and sys.argv[1]=='_inside':
        report=inside(Path(sys.argv[2]));print(json.dumps(report));return int(report['result']!='passed')
    parser=argparse.ArgumentParser();parser.add_argument('--expected-manifest',required=True);args=parser.parse_args()
    assert os.getuid()==os.geteuid()==0 and Path('/sys/class/dmi/id/product_uuid').read_text().strip().lower()=='46330e53-4a53-4a94-b9d4-0adefd192ab7'
    sys.path.insert(0,str(ROOT/'scripts'));import dev;dev.verify(ROOT,args.expected_manifest)
    work=Path(tempfile.mkdtemp(prefix='hids-context-metadata.',dir='/opt'));work.chmod(0o711)
    result=subprocess.run(['unshare','--mount','--fork','/usr/bin/python3','-I','-B',str(Path(__file__)),'_inside',str(work)],capture_output=True,text=True,timeout=40)
    (work/'stdout.log').write_text(result.stdout);(work/'stderr.log').write_text(result.stderr)
    report=json.loads(result.stdout.splitlines()[-1]) if result.returncode==0 else dict(result='failed',exit=result.returncode)
    (work/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(dict(report=str(work/'report.json'),**report)))
    return int(report['result']!='passed')

if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
