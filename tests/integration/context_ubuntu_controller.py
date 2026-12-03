"""Run R-04 only in the authenticated disposable guest; preserve Linux 2."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import stat
import subprocess
import sys
import tempfile
import time
import uuid
ROOT=Path(__file__).resolve().parents[2]
OUTER='46330e53-4a53-4a94-b9d4-0adefd192ab7'


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--expected-manifest',required=True);parser.add_argument('--prepared',type=Path,required=True)
    parser.add_argument('--package-version',required=True);parser.add_argument('--upgrade-artifact',type=Path);parser.add_argument('--upgrade-sha256')
    parser.add_argument('--reboot-after-context',action='store_true',help='Reboot only this authenticated disposable guest after a passed context trial')
    parser.add_argument('--native-fixture',type=Path,required=True);parser.add_argument('--native-fixture-sha256',required=True)
    args=parser.parse_args()
    assert os.getuid()==os.geteuid()==0 and Path('/sys/class/dmi/id/product_uuid').read_text().strip().lower()==OUTER
    assert re.fullmatch(r'0[.]1[.]0~dev[0-9]{8}[.][0-9]+',args.package_version)
    for path in (ROOT,ROOT/'scripts',ROOT/'scripts/dev.py'):
        s=path.lstat();assert s.st_uid==0 and not s.st_mode&0o022 and path.resolve()==path
    sys.path[:0]=[str(ROOT),str(ROOT/'scripts'),str(ROOT/'tests/integration')]
    import dev,dashboard_pilot_ubuntu as lab,status_snapshot_ubuntu as preservation
    from lab_source_baseline import capture_live
    from source_preservation import verify_prefixes
    dev.verify(ROOT,args.expected_manifest)
    w=args.prepared;s=w.lstat();assert w.parent==Path('/opt') and re.fullmatch(r'hids-fresh-vm\.[a-z0-9_]+',w.name) and w.resolve()==w and s.st_uid==0 and not s.st_mode&0o022
    boot=json.loads((w/'boot.json').read_text());nonce=boot['guest_nonce'];assert str(uuid.UUID(nonce))==nonce and nonce!=OUTER
    for name in ('client','known-hosts'):
        s=(w/name).lstat();assert stat.S_ISREG(s.st_mode) and s.st_uid==0 and s.st_nlink==1 and stat.S_IMODE(s.st_mode)==0o600
    assert type(boot['ssh_port']) is int and 1024<=boot['ssh_port']<=65535
    work=Path(tempfile.mkdtemp(prefix='hids-context-controller.',dir='/opt'));work.chmod(0o700)
    report=dict(result='running',checks={},source_manifest=args.expected_manifest,package_version=args.package_version)
    def save():(work/'report.json').write_text(json.dumps(report,indent=2))
    def yes(key,value):assert value,key;report['checks'][key]=True;save()
    opts=['ssh','-i',str(w/'client'),'-o','BatchMode=yes','-o','IdentitiesOnly=yes','-o','UserKnownHostsFile='+str(w/'known-hosts'),'-o','StrictHostKeyChecking=yes','-o','ConnectTimeout=8','-p',str(boot['ssh_port']),'hidslab@127.0.0.1']
    def remote(command,*,data=None,timeout=30):
        return subprocess.run([*opts,shlex.join(list(map(str,command)))],input=data,capture_output=True,timeout=timeout)
    def code(text,*values,data=None,timeout=30):return remote(['sudo','-n','/usr/bin/python3','-I','-B','-c',text,*values],data=data,timeout=timeout)
    baseline=lab.preserved();files=preservation.hashes('/etc/hids','/var/lib/hids/process','/var/lib/hids/ssh','/var/lib/hids/ssh-findings','/run/hids-setup');live=capture_live('/var/log/audit');dpkg=dev.sha(Path('/var/lib/dpkg/status'))
    try:
        yes('outer_original_sources_and_viewer_stopped',preservation.inactive(preservation.SOURCES+preservation.VIEW+('hids-ssh-evaluate.service',)))
        reached=code('from pathlib import Path;import sys;assert Path("/sys/class/dmi/id/product_uuid").read_text().strip().lower()==sys.argv[1];print("verified")',nonce)
        yes('authenticated_disposable_guest_identity',reached.returncode==0 and reached.stdout.strip()==b'verified')
        fixture=args.native_fixture;info=fixture.lstat()
        assert stat.S_ISREG(info.st_mode) and info.st_uid==0 and info.st_nlink==1 and not info.st_mode&0o022 and fixture.resolve()==fixture
        fixture_bytes=fixture.read_bytes();assert 0<len(fixture_bytes)<=1024*1024 and dev.sha(fixture)==args.native_fixture_sha256
        fixture_target='/opt/hids-context-owned-'+uuid.uuid4().hex
        deploy_fixture='''from pathlib import Path
import os,sys,hashlib
assert Path("/sys/class/dmi/id/product_uuid").read_text().strip().lower()==sys.argv[1]
raw=sys.stdin.buffer.read(1048577);assert 0<len(raw)<=1048576 and hashlib.sha256(raw).hexdigest()==sys.argv[2]
fd=os.open(sys.argv[3],os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
with os.fdopen(fd,"wb") as file:file.write(raw);file.flush();os.fsync(file.fileno());os.fchmod(file.fileno(),0o755)
'''
        deployed=code(deploy_fixture,nonce,args.native_fixture_sha256,fixture_target,data=fixture_bytes)
        yes('pinned_unprivileged_native_fixture_staged',deployed.returncode==0)
        if args.upgrade_artifact:
            assert args.upgrade_sha256 and dev.sha(args.upgrade_artifact)==args.upgrade_sha256
            package=args.upgrade_artifact.read_bytes();assert len(package)<=32*1024*1024
            upload='''from pathlib import Path
import sys,os,hashlib
assert Path("/sys/class/dmi/id/product_uuid").read_text().strip().lower()==sys.argv[1]
raw=sys.stdin.buffer.read(33554433);assert len(raw)<=33554432 and hashlib.sha256(raw).hexdigest()==sys.argv[2]
fd=os.open(sys.argv[3],os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
with os.fdopen(fd,"wb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
'''
            target='/opt/hids-context-upgrade-'+uuid.uuid4().hex+'.deb'
            uploaded=code(upload,nonce,args.upgrade_sha256,target,data=package,timeout=60);yes('pinned_candidate_staged_in_guest',uploaded.returncode==0)
            upgrade='''from pathlib import Path
import sys,subprocess,json,hashlib,os
assert Path("/sys/class/dmi/id/product_uuid").read_text().strip().lower()==sys.argv[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
units=("hids-process-runtime.service","hids-process-collector.service","hids-process-backend.service","hids-process-backend.socket","hids-context-reader.service","hids-context-backend.service","hids-context-requests.socket","hids-context-reader.socket","hids-dashboard.service","hids-dashboard-http.socket","hids-dashboard-control.socket")
assert all(subprocess.check_output(["systemctl","show",u,"-p","ActiveState","--value"],text=True).strip()=="inactive" for u in units)
roots=("/etc/hids","/var/lib/hids")
before={str(p):sha(p) for r in roots for p in Path(r).rglob("*") if p.is_file() and not p.is_symlink() and not p.name.endswith("-shm")}
baseline=Path(sys.argv[2]+".before.json");fd=os.open(baseline,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
with os.fdopen(fd,"w") as f:json.dump(before,f);f.flush();os.fsync(f.fileno())
cfg=Path("/etc/hids/process.json");old=json.loads(cfg.read_text())
# The pinned Ubuntu apt-pinvoke explicitly supports this per-command variable.
# Skip its unrelated emulated kernel scan, without editing OS configuration or
# restarting services; the normal package/dependency/conffile checks still run.
result=subprocess.run(["apt-get","-o","DPkg::Lock::Timeout=600","-y","--no-install-recommends","install",sys.argv[2]],capture_output=True,text=True,timeout=600,env=dict(os.environ,DEBIAN_FRONTEND="noninteractive",NEEDRESTART_MODE="l",NEEDRESTART_SUSPEND="1"))
Path(sys.argv[2]+".stdout").write_text(result.stdout);Path(sys.argv[2]+".stderr").write_text(result.stderr);assert result.returncode==0
expected=dict(old,binary_sha256=sha(Path("/opt/hids-process-pipeline/process-collector")));assert json.loads(cfg.read_text())==expected
assert all(sha(Path(p))==h for p,h in before.items() if p!=str(cfg))
assert subprocess.check_output(["dpkg-query","-W","-f=${Version}","hids-development"],text=True)==sys.argv[3]
assert subprocess.check_output(["dpkg","--verify","hids-development"],text=True).strip()==""
assert all(subprocess.check_output(["systemctl","show",u,"-p","ActiveState","--value"],text=True).strip()=="inactive" for u in units)
print(json.dumps(dict(upgraded=True,existing_data_ids_keys_choices_preserved=True,collection_remains_off=True)))
'''
            upgraded=code(upgrade,nonce,target,args.package_version,timeout=650)
            (work/'upgrade.stdout').write_bytes(upgraded.stdout);(work/'upgrade.stderr').write_bytes(upgraded.stderr)
            yes('guest_upgrade_preserves_data_ids_choices_keys_and_stopped_state',upgraded.returncode==0 and all(json.loads(upgraded.stdout).values()))
        script=ROOT/'tests/integration/context_ubuntu_guest.py';content=script.read_bytes();digest=hashlib.sha256(content).hexdigest()
        target='/opt/hids-context-trial-'+uuid.uuid4().hex+'.py'
        deploy='''from pathlib import Path
import os,sys,hashlib
assert Path("/sys/class/dmi/id/product_uuid").read_text().strip().lower()==sys.argv[1]
raw=sys.stdin.buffer.read(65537);assert len(raw)<=65536 and hashlib.sha256(raw).hexdigest()==sys.argv[2]
fd=os.open(sys.argv[3],os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
with os.fdopen(fd,"wb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
'''
        staged=code(deploy,nonce,digest,target,data=content);yes('pinned_context_trial_staged',staged.returncode==0)
        trial=remote(['sudo','-n','/usr/bin/python3','-I','-B',target,'--nonce',nonce,'--package-version',args.package_version,'--native-fixture',fixture_target,'--native-fixture-sha256',args.native_fixture_sha256],timeout=360)
        (work/'trial.stdout').write_bytes(trial.stdout);(work/'trial.stderr').write_bytes(trial.stderr)
        guest=json.loads(trial.stdout);report['guest']=guest
        yes('actual_context_scope_capture_stop_https_passed',trial.returncode==0 and guest['result']=='passed' and all(guest['checks'].values()))
        if args.reboot_after_context:
            capture='''from pathlib import Path
import sys,hashlib,json,subprocess
assert Path("/sys/class/dmi/id/product_uuid").read_text().strip().lower()==sys.argv[1]
units=("hids-process-runtime.service","hids-process-collector.service","hids-process-backend.service","hids-process-backend.socket","hids-context-reader.service","hids-context-backend.service","hids-context-requests.socket","hids-context-reader.socket","hids-dashboard.service","hids-dashboard-http.socket","hids-dashboard-control.socket")
assert all(subprocess.check_output(["systemctl","show",u,"-p","ActiveState","--value"],text=True).strip()=="inactive" for u in units)
files={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for root in ("/etc/hids","/var/lib/hids") for p in Path(root).rglob("*") if p.is_file() and not p.is_symlink() and not p.name.endswith("-shm")}
assert "/var/lib/hids/process-context/store.sqlite" in files
print(json.dumps(dict(files=files,boot=Path("/proc/sys/kernel/random/boot_id").read_text().strip())))
'''
            pinned=code(capture,nonce);yes('stopped_guest_data_pinned_before_context_reboot',pinned.returncode==0)
            before=json.loads(pinned.stdout);(work/'guest-before-reboot.json').write_bytes(pinned.stdout)
            reboot=remote(['sudo','-n','systemctl','reboot'],timeout=20)
            yes('disposable_context_guest_reboot_requested',reboot.returncode in (0,255))
            verify='''from pathlib import Path
import sys,json,hashlib,subprocess
assert Path("/sys/class/dmi/id/product_uuid").read_text().strip().lower()==sys.argv[1]
before=json.load(sys.stdin);assert Path("/proc/sys/kernel/random/boot_id").read_text().strip()!=before["boot"]
assert Path("/run/hids/context").is_dir() and Path("/run/hids/context-control").is_dir()
units=("hids-process-runtime.service","hids-process-collector.service","hids-process-backend.service","hids-process-backend.socket","hids-context-reader.service","hids-context-backend.service","hids-context-requests.socket","hids-context-reader.socket","hids-dashboard.service","hids-dashboard-http.socket","hids-dashboard-control.socket")
assert all(subprocess.check_output(["systemctl","show",u,"-p","ActiveState","--value"],text=True).strip()=="inactive" for u in units)
files={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for root in ("/etc/hids","/var/lib/hids") for p in Path(root).rglob("*") if p.is_file() and not p.is_symlink() and not p.name.endswith("-shm")}
assert files==before["files"]
assert not any(Path("/run/hids/context",name).exists() or Path("/run/hids/context",name).is_symlink() for name in ("reader.authority.json","backend.authority.json","producer.json","reader.json","backend.json","reader.sock","requests.sock"))
assert not Path("/run/hids/context-control/next-start.json").exists()
assert subprocess.check_output(["dpkg-query","-W","-f=${Version}","hids-development"],text=True)==sys.argv[2]
assert not subprocess.check_output(["dpkg","--verify","hids-development"],text=True).strip()
print(json.dumps(dict(verified=True,new_boot=True,retained_data_ids_keys_choices_exact=True,no_resumed_collection_or_context_authority=True)))
'''
            deadline=time.monotonic()+360;verified=None
            while time.monotonic()<deadline:
                try:
                    candidate=code(verify,nonce,args.package_version,data=pinned.stdout,timeout=25)
                    if candidate.returncode==0:verified=json.loads(candidate.stdout);break
                except (subprocess.TimeoutExpired,ValueError):pass
                time.sleep(3)
            yes('context_history_survives_reboot_without_remembered_authority',verified is not None and all(verified.values()))
        report['result']='passed'
    except BaseException as exc:
        import traceback
        report.update(result='failed',error_type=type(exc).__name__);(work/'failure.txt').write_text(traceback.format_exc())
    finally:
        report['checks']['outer_original_data_package_choices_preserved']=files==preservation.hashes('/etc/hids','/var/lib/hids/process','/var/lib/hids/ssh','/var/lib/hids/ssh-findings','/run/hids-setup') and dpkg==dev.sha(Path('/var/lib/dpkg/status')) and lab.preserved()==baseline
        try:verify_prefixes(live);report['checks']['outer_live_audit_prefixes_preserved']=True
        except Exception:report['checks']['outer_live_audit_prefixes_preserved']=False
        report['checks']['outer_original_sources_viewer_stopped']=preservation.inactive(preservation.SOURCES+preservation.VIEW+('hids-ssh-evaluate.service',))
        if not all(report['checks'].values()):report['result']='failed'
        save();dev.verify(ROOT,args.expected_manifest)
    print(json.dumps(dict(report=str(work/'report.json'),**report)))
    return int(report['result']!='passed')

if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
