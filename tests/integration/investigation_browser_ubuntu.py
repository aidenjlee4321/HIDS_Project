"""Run the named nine-phase synthetic browser scope in the approved guest only."""
import argparse,hashlib,json,os,pwd,subprocess,sys,tempfile,traceback,uuid
from pathlib import Path
OUTER='46330e53-4a53-4a94-b9d4-0adefd192ab7'


def hashes():
    return {str(p):hashlib.sha256(p.read_bytes()).hexdigest() for root in ('/etc/hids','/var/lib/hids') for p in Path(root).rglob('*') if p.is_file() and not p.is_symlink() and not p.name.endswith('-shm')}


def main():
    p=argparse.ArgumentParser();p.add_argument('--nonce',required=True);p.add_argument('--source',type=Path,required=True);p.add_argument('--manifest',required=True);p.add_argument('--assets',type=Path,required=True);p.add_argument('--setup-assets',type=Path,required=True);a=p.parse_args()
    assert os.getuid()==os.geteuid()==0 and Path('/sys/class/dmi/id/product_uuid').read_text().strip().lower()==a.nonce!=OUTER and Path('/etc/hids-lab-fixture-id').read_text().strip()==a.nonce
    assert a.source.resolve()==a.source and a.source.is_relative_to('/opt/hids-ce3a-lab')
    for path in (a.source,*a.source.parents):assert path.stat().st_uid==0 and not path.stat().st_mode&0o022
    for assets in (a.assets,a.setup_assets):
        assert assets.resolve()==assets and assets.is_relative_to('/opt/hids-ce3a-lab/tools')
        for path in (assets,*assets.parents):assert path.stat().st_uid==0 and not path.stat().st_mode&0o022
    sys.path[:0]=[str(a.source),str(a.source/'scripts')];import dev
    dev.verify(a.source,a.manifest)
    from api.dashboard_launch import profile_present,remove_policy
    from engine.ingestion.process_control import role_command
    from tests.integration.context_ubuntu_guest import inactive,CORE,OPTIONAL,hashes as policy_hashes,POLICY
    assert inactive((*CORE,*OPTIONAL,'hids-dashboard.service','hids-dashboard-http.socket','hids-dashboard-control.socket'))
    before=hashes();policy_before=policy_hashes(POLICY);role=pwd.getpwnam('hidslab')
    receipts=Path(tempfile.mkdtemp(prefix='browser-synthetic.',dir='/opt/hids-ce3a-receipts'));receipts.chmod(0o700)
    output=Path(tempfile.mkdtemp(prefix='hids-ce3a-browser.',dir='/home/hidslab'));os.chown(output,role.pw_uid,role.pw_gid);output.chmod(0o700)
    directory=Path(tempfile.mkdtemp(prefix='hids-ce3a-browser-policy.',dir='/run'));directory.chmod(0o700);file=directory/'profile';name='hids-ce3a-browser-'+uuid.uuid4().hex
    file.write_text('abi <abi/4.0>,\ninclude <tunables/global>\nprofile '+name+' /opt/hids-browser/chrome flags=(unconfined) {\n userns,\n}\n');file.chmod(0o600)
    report=dict(result='running',phases={},checks={},source_manifest=a.manifest);attempted=False
    def save():(receipts/'report.json').write_text(json.dumps(report,indent=2))
    try:
        assert not profile_present(name);attempted=True
        subprocess.run(['/usr/sbin/apparmor_parser','--skip-cache','--replace',str(file)],check=True,capture_output=True,timeout=5)
        for phase,script in [('readability','dashboard_usability_browser.py'),('navigation','dashboard_navigation_browser.py'),('setup','setup_usability_browser.py'),('search','snapshot_search_browser.py'),('ssh','ssh_snapshot_browser.py'),('ssh_findings','ssh_findings_browser.py'),('ssh_evidence','ssh_evidence_browser.py'),('process_context','context_browser.py'),('process_investigation','investigation_browser.py'),('context_search','context_search_browser.py')]:
            target=a.source/'tests/integration'/script;assets=a.setup_assets if phase=='setup' else a.assets
            wrapper='import sys,runpy;sys.path.insert(0,"/opt/hids-ce3a-lab/tools/python-site");sys.argv=sys.argv[1:];runpy.run_path(sys.argv[0],run_name="__main__")'
            cmd=role_command(role,'/usr/bin/python3','-I','-B','-c',wrapper,str(target),'--expected-manifest',a.manifest,'--assets',str(assets),'--output',str(output))
            result=subprocess.run(cmd,cwd=a.source,capture_output=True,text=True,timeout=150,env=dict(PATH='/usr/bin:/bin',HOME='/home/hidslab',LANG='C.UTF-8'))
            (receipts/(phase+'.stdout')).write_text(result.stdout);(receipts/(phase+'.stderr')).write_text(result.stderr)
            report['phases'][phase]=dict(exit_code=result.returncode);save()
        assert all(value['exit_code']==0 for value in report['phases'].values()),'browser_phases'
        report['result']='passed'
    except BaseException as exc:report.update(result='failed',error_type=type(exc).__name__);(receipts/'failure.txt').write_text(traceback.format_exc())
    finally:
        if attempted:
            try:remove_policy(file,name)
            except BaseException:report['checks']['temporary_policy_removed']=False;report['result']='failed'
        report['checks'].update(temporary_policy_removed=not profile_present(name),hids_data_keys_choices_unchanged=hashes()==before,logging_and_pam_unchanged=policy_hashes(POLICY)==policy_before,core_optional_and_viewer_stopped=inactive((*CORE,*OPTIONAL,'hids-dashboard.service','hids-dashboard-http.socket','hids-dashboard-control.socket')))
        if not all(report['checks'].values()):report['result']='failed'
        save();dev.verify(a.source,a.manifest)
    print(json.dumps(dict(report=str(receipts/'report.json'),output=str(output),**report)));return int(report['result']!='passed')
if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
