"""Identity-pinned installed view acceptance; never starts a source or fixture."""
import argparse,hashlib,json,os,pwd,re,ssl,stat,subprocess,sys,tempfile,traceback,urllib.request,uuid
from pathlib import Path
OUTER='46330e53-4a53-4a94-b9d4-0adefd192ab7'
UNITS=('hids-process-runtime.service','hids-process-collector.service','hids-process-backend.service','hids-process-backend.socket','hids-context-reader.service','hids-context-backend.service','hids-context-requests.socket','hids-context-reader.socket','hids-dashboard.service','hids-dashboard-http.socket','hids-dashboard-control.socket')


def hashes(names):
    result={}
    for name in names:
        root=Path(name)
        for p in ([root] if root.is_file() else root.rglob('*') if root.is_dir() else []):
            if p.is_file() and not p.is_symlink() and not p.name.endswith('-shm'):result[str(p)]=hashlib.sha256(p.read_bytes()).hexdigest()
    return result


def inactive():return all(subprocess.check_output(['systemctl','show',u,'-p','ActiveState','--value'],text=True).strip()=='inactive' for u in UNITS)


def controlled_sample(events,http,owned_executable):
    """Inspect only the supplied frozen slice; return aggregate prerequisite evidence."""
    from engine.ingestion.context_contract import executable_bytes
    metrics=dict(events=len(events),eligible_forks_examined=0,samples_examined=0)
    for event in events:
        if event['action']!='fork' or event['pid']!=event['tid'] or not event['sample_count']:continue
        if sum((e['pid'],e['tid'],e['action'])==(event['pid'],event['tid'],'fork') for e in events)!=1:continue
        metrics['eligible_forks_examined']+=1
        detail=http('/v0/process-investigation/events/'+event['event_id'])
        for item in http(detail['sample_list_path'])['items']:
            metrics['samples_examined']+=1
            value=http('/v0/process-investigation/samples/'+item['sample_id']);field=value['envelope']['fields']['executable']
            if field['state']=='observed' and executable_bytes(field['value'])==os.fsencode(owned_executable):return event,metrics
    return None,metrics


def main():
    p=argparse.ArgumentParser();p.add_argument('--nonce',required=True);p.add_argument('--version',required=True);p.add_argument('--browser-worker',type=Path,required=True);p.add_argument('--worker-sha256',required=True);p.add_argument('--owned-executable',type=Path,required=True);a=p.parse_args()
    assert os.getuid()==os.geteuid()==0 and Path('/sys/class/dmi/id/product_uuid').read_text().strip().lower()==a.nonce!=OUTER and Path('/etc/hids-lab-fixture-id').read_text().strip()==a.nonce
    assert subprocess.check_output(['dpkg-query','-W','-f=${Version}','hids-development'],text=True)==a.version
    assert not subprocess.check_output(['dpkg','--verify','hids-development'],text=True).strip()
    assert a.browser_worker.resolve()==a.browser_worker and a.browser_worker.is_relative_to('/opt/hids-ce3a-lab')
    for path in (a.browser_worker,*a.browser_worker.parents):assert path.stat().st_uid==0 and not path.stat().st_mode&0o022
    assert hashlib.sha256(a.browser_worker.read_bytes()).hexdigest()==a.worker_sha256
    assert a.owned_executable.parent==Path('/opt') and re.fullmatch(r'hids-reliability-owned-[0-9a-f]{32}',a.owned_executable.name)
    info=a.owned_executable.lstat();assert stat.S_ISREG(info.st_mode) and info.st_uid==0 and info.st_nlink==1 and stat.S_IMODE(info.st_mode)==0o755
    assert inactive()
    sys.path.insert(0,'/opt/hids-dashboard/code')
    from api import dashboard_launch as launch
    from api.dashboard_cli import request
    from engine.ingestion.process_control import role_command
    protected=('/etc/hids/process.json','/etc/hids/process-context.json','/etc/hids/ssh.json','/etc/hids/setup','/etc/hids/dashboard-tls','/var/lib/hids')
    policy=('/etc/systemd/journald.conf','/etc/systemd/journald.conf.d','/etc/audit','/etc/pam.d')
    before=hashes(protected);policy_before=hashes(policy);archive_before=hashes(('/etc/hids/dashboard-config-history',))
    work=Path(tempfile.mkdtemp(prefix='hids-observation-installed.',dir='/opt'));work.chmod(0o700)
    report=dict(result='running',checks={},browser={},package_version=a.version);attempted=False;loaded=False
    name='hids-observation-readability-'+uuid.uuid4().hex;policy_file=work/'browser.profile'
    def save():(work/'report.json').write_text(json.dumps(report,indent=2))
    def check(key,value):report['checks'][key]=bool(value);save();assert value,key
    def client(cert):
        opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPSHandler(context=ssl.create_default_context(cafile=str(cert))))
        def http(path,token=None,body=None):
            headers={'Sec-Fetch-Site':'same-origin'}
            if token:headers['Authorization']='Bearer '+token
            if body is not None:headers.update(Origin='https://127.0.0.1:18765',**{'Content-Type':'application/json'})
            req=urllib.request.Request('https://127.0.0.1:18765'+path,data=json.dumps(body).encode() if body is not None else None,headers=headers)
            with opener.open(req,timeout=10) as response:
                raw=response.read(65537);assert len(raw)<=65536;return json.loads(raw)
        return http
    try:
        attempted=True;cert=launch.prepare([],[],with_process_investigation=True);http=client(cert)
        auth=http('/v0/auth/redeem',body=dict(grant=request('mint').split('#grant=')[1]));assert auth['scope']=='process-investigation:read';token=auth['token']
        events=[];cursor=None
        for _ in range(7):
            page=http('/v0/process-investigation/events'+('?cursor='+cursor if cursor else ''),token);events.extend(page['items']);assert len(events)<=128
            cursor=page['next_cursor']
            if cursor is None:break
        candidate,metrics=controlled_sample(events,lambda path:http(path,token),a.owned_executable)
        report['prerequisites']=dict(controlled_sample=dict(status='available' if candidate else 'unavailable',reason=None if candidate else 'not_found_in_bounded_selection',**metrics))
        if candidate is None:report['failure_kind']='fixture_unavailable'
        check('retained_controlled_sample_found_without_live_pid_lookup',candidate is not None)
        http('/v0/auth/logout',token,{});token=None
        policy_file.write_text('abi <abi/4.0>,\ninclude <tunables/global>\nprofile '+name+' /opt/hids-browser/chrome flags=(unconfined) {\n userns,\n}\n')
        assert not launch.profile_present(name);loaded=True
        subprocess.run(['/usr/sbin/apparmor_parser','--skip-cache','--replace',str(policy_file)],check=True,capture_output=True,timeout=5)
        for view in ('investigation','context'):
            if view=='context':cert=launch.prepare([],[],with_process_context=True)
            result=subprocess.run(role_command(pwd.getpwnam('hidslab'),'/usr/bin/python3','-I','-B',str(a.browser_worker)),input=json.dumps(dict(url=request('mint'),certificate=cert.read_text(),view=view,pid=candidate['pid'],event_id=candidate['event_id'])),capture_output=True,text=True,timeout=150,env=dict(PATH='/usr/bin:/bin',HOME='/home/hidslab',LANG='C.UTF-8'))
            (work/(view+'.stdout')).write_text(result.stdout);(work/(view+'.stderr')).write_text(result.stderr)
            value=json.loads(result.stdout);report['browser'][view]=value;check(view+'_actual_https_browser_passed',result.returncode==0 and value['result']=='passed' and all(value['checks'].values()))
            launch.stop();attempted=False;check(view+'_sources_and_viewer_stay_stopped',inactive())
            if view=='investigation':attempted=True
        report['result']='passed'
    except BaseException as exc:
        report.update(result='failed',error_type=type(exc).__name__);(work/'failure.txt').write_text(traceback.format_exc())
    finally:
        if attempted:
            try:launch.stop()
            except Exception:report['checks']['viewer_cleanup']=False;report['result']='failed'
        if loaded:
            try:launch.remove_policy(policy_file,name)
            except Exception:report['checks']['policy_cleanup']=False;report['result']='failed'
        after_archive=hashes(('/etc/hids/dashboard-config-history',))
        report['checks'].update(no_source_or_viewer_active=inactive(),data_keys_source_choices_exact=hashes(protected)==before,logging_and_pam_unchanged=hashes(policy)==policy_before,prior_view_config_archives_preserved=all(after_archive.get(k)==v for k,v in archive_before.items()),temporary_policy_removed=not launch.profile_present(name))
        if not all(report['checks'].values()):report['result']='failed'
        save()
    print(json.dumps(dict(report=str(work/'report.json'),**report)));return int(report['result']!='passed')


if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
