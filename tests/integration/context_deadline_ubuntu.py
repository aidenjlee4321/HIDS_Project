"""Installed IPC/deadline regressions in the authenticated disposable guest only."""
import argparse,hashlib,json,os,pwd,subprocess,sys,tempfile
from pathlib import Path


def main():
    p=argparse.ArgumentParser();p.add_argument('--nonce',required=True);p.add_argument('--source',type=Path,required=True);p.add_argument('--manifest',required=True);p.add_argument('--version',required=True);a=p.parse_args()
    assert os.getuid()==os.geteuid()==0
    assert Path('/sys/class/dmi/id/product_uuid').read_text().strip().lower()==a.nonce!='46330e53-4a53-4a94-b9d4-0adefd192ab7'
    assert Path('/etc/hids-lab-fixture-id').read_text().strip()==a.nonce
    assert a.source.resolve()==a.source and a.source.is_relative_to('/opt/hids-ce3a-lab')
    for path in (a.source,*a.source.parents):assert path.stat().st_uid==0 and not path.stat().st_mode&0o022
    sys.path[:0]=[str(a.source/'scripts')];import dev;dev.verify(a.source,a.manifest)
    assert subprocess.check_output(['dpkg-query','-W','-f=${Version}','hids-development'],text=True)==a.version
    assert not subprocess.check_output(['dpkg','--verify','hids-development'],text=True).strip()
    installed=Path('/opt/hids-dashboard/code/engine/ingestion/context_receiver.py')
    assert installed.read_bytes()==(a.source/'engine/ingestion/context_receiver.py').read_bytes()
    sys.path.insert(0,'/opt/hids-dashboard/code')
    from engine.ingestion.process_control import role_command
    from engine.ingestion.context_control import PARTS
    units=(*PARTS,'hids-process-runtime.service','hids-process-collector.service','hids-process-backend.service','hids-process-backend.socket','hids-dashboard.service','hids-dashboard-http.socket','hids-dashboard-control.socket')
    def inactive():return all(subprocess.check_output(['systemctl','show',u,'-p','ActiveState','--value'],text=True).strip()=='inactive' for u in units)
    def data():return {str(p):hashlib.sha256(p.read_bytes()).hexdigest() for d in ('/etc/hids','/var/lib/hids') for p in Path(d).rglob('*') if p.is_file() and not p.is_symlink() and not p.name.endswith('-shm')}
    assert inactive();before=data();work=Path(tempfile.mkdtemp(prefix='hids-installed-deadline.',dir='/opt'));work.chmod(0o700)
    code='''import io,json,os,sys,unittest
from pathlib import Path
assert os.getuid()!=0 and os.getuid()==os.geteuid()
fields=dict(line.split(":",1) for line in Path("/proc/self/status").read_text().splitlines() if ":" in line)
assert fields["NoNewPrivs"].strip()=="1" and all(int(fields[k],16)==0 for k in ("CapInh","CapPrm","CapEff","CapBnd","CapAmb"))
root=Path(sys.argv[1]);sys.path[:0]=["/opt/hids-dashboard/code",str(root),str(root/"tests/unit")]
from engine.ingestion import context_receiver
assert Path(context_receiver.__file__)==Path("/opt/hids-dashboard/code/engine/ingestion/context_receiver.py")
stream=io.StringIO();suite=unittest.defaultTestLoader.loadTestsFromName("test_context_ipc");result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
print(json.dumps(dict(result="passed" if result.wasSuccessful() and result.testsRun==12 else "failed",tests=result.testsRun,failures=len(result.failures),errors=len(result.errors),skipped=len(result.skipped),installed_receiver=True,zero_capabilities=True)))
if not result.wasSuccessful():sys.stderr.write(stream.getvalue())
raise SystemExit(0 if result.wasSuccessful() and result.testsRun==12 else 1)
'''
    run=subprocess.run(role_command(pwd.getpwnam('hidslab'),'/usr/bin/python3','-I','-B','-c',code,str(a.source)),capture_output=True,text=True,timeout=30,env=dict(PATH='/usr/bin:/bin',LANG='C.UTF-8'))
    (work/'stdout.log').write_text(run.stdout);(work/'stderr.log').write_text(run.stderr)
    report=json.loads(run.stdout) if run.stdout else dict(result='failed',exit_code=run.returncode)
    report['checks']=dict(data_keys_choices_exact=data()==before,sources_and_viewer_stopped=inactive(),package_exact=not subprocess.check_output(['dpkg','--verify','hids-development'],text=True).strip())
    if run.returncode or not all(report['checks'].values()):report['result']='failed'
    (work/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(dict(report=str(work/'report.json'),**report)));return int(report['result']!='passed')


if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
