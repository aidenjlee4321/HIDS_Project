"""D-SEARCH real retained-data acceptance in the identity-pinned guest only."""
import argparse,hashlib,json,os,pwd,subprocess,sys,tempfile,traceback,urllib.error,uuid
from pathlib import Path
from urllib.parse import urlencode


def main():
    p=argparse.ArgumentParser();p.add_argument('--nonce',required=True);p.add_argument('--version',required=True);p.add_argument('--browser-worker',type=Path,required=True);p.add_argument('--worker-sha256',required=True);a=p.parse_args()
    assert os.getuid()==os.geteuid()==0 and a.nonce=='d09c0455-4680-43b2-8ce3-89606ad4673c'
    assert Path('/sys/class/dmi/id/product_uuid').read_text().strip().lower()==a.nonce and Path('/etc/hids-lab-fixture-id').read_text().strip()==a.nonce
    assert subprocess.check_output(['dpkg-query','-W','-f=${Version}','hids-development'],text=True)==a.version
    assert not subprocess.check_output(['dpkg','--verify','hids-development'],text=True).strip()
    assert a.browser_worker.resolve()==a.browser_worker and a.browser_worker.is_relative_to('/opt/hids-ce3a-lab')
    for path in (a.browser_worker,*a.browser_worker.parents):assert path.stat().st_uid==0 and not path.stat().st_mode&0o022
    assert hashlib.sha256(a.browser_worker.read_bytes()).hexdigest()==a.worker_sha256
    sys.path[:0]=['/opt/hids-dashboard/code',str(Path(__file__).parent)]
    from observation_readability_ubuntu import hashes,inactive
    from api import dashboard_launch as launch
    from api.dashboard_cli import request
    from engine.ingestion.process_control import role_command
    import ssl,urllib.request
    assert inactive()
    protected=('/etc/hids/process.json','/etc/hids/process-context.json','/etc/hids/ssh.json','/etc/hids/setup','/etc/hids/dashboard-tls','/var/lib/hids')
    policy=('/etc/systemd/journald.conf','/etc/systemd/journald.conf.d','/etc/audit','/etc/pam.d')
    before=hashes(protected);policy_before=hashes(policy);archive_before=hashes(('/etc/hids/dashboard-config-history',))
    work=Path(tempfile.mkdtemp(prefix='hids-context-search-installed.',dir='/opt'));work.chmod(0o700)
    report=dict(result='running',checks={},package_version=a.version);attempted=False;loaded=False
    name='hids-context-search-browser-'+uuid.uuid4().hex;policy_file=work/'browser.profile'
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
        token=http('/v0/auth/redeem',body=dict(grant=request('mint').split('#grant=')[1]))['token']
        try:http('/v0/process-investigation/search/samples',token)
        except urllib.error.HTTPError as exc:check('old_read_token_denied_search',exc.code==403)
        else:check('old_read_token_denied_search',False)
        http('/v0/auth/logout',token,{})
        cert=launch.prepare([],[],with_process_investigation_search=True);http=client(cert)
        auth=http('/v0/auth/redeem',body=dict(grant=request('mint').split('#grant=')[1]));check('fresh_exclusive_search_scope',auth['scope']=='process-investigation:search');token=auth['token']
        base='/v0/process-investigation/search/samples'
        first=http(base,token);items=[];cursor=None
        for _ in range(7):
            value=http(base+('?cursor='+cursor if cursor else ''),token);items.extend(value['items']);cursor=value['next_cursor']
            if cursor is None:break
        check('complete_loaded_sample_traversal',cursor is None and len(items)==first['matched']==first['snapshot_count'] and len({x['sample_id'] for x in items})==len(items))
        values=[http('/v0/process-investigation/samples/'+x['sample_id'],token)['envelope']['fields'] for x in items]
        fields=next(v for v in values if all(v[k]['state']=='observed' for k in ('real_uid','effective_uid','executable')))
        filters=dict(real_uid=str(fields['real_uid']['value']),effective_uid=str(fields['effective_uid']['value']),executable_state='observed')
        expected=sum(all(v[k]['state']=='observed' and v[k]['value']==fields[k]['value'] for k in ('real_uid','effective_uid')) and v['executable']['state']=='observed' for v in values)
        filtered=http(base+'?'+urlencode(filters),token);check('filtered_count_matches_retained_sample_fields',filtered['matched']==expected>0)
        http('/v0/auth/logout',token,{})
        policy_file.write_text('abi <abi/4.0>,\ninclude <tunables/global>\nprofile '+name+' /opt/hids-browser/chrome flags=(unconfined) {\n userns,\n}\n')
        assert not launch.profile_present(name);loaded=True
        subprocess.run(['/usr/sbin/apparmor_parser','--skip-cache','--replace',str(policy_file)],check=True,capture_output=True,timeout=5)
        result=subprocess.run(role_command(pwd.getpwnam('hidslab'),'/usr/bin/python3','-I','-B',str(a.browser_worker)),input=json.dumps(dict(url=request('mint'),certificate=cert.read_text(),real_uid=fields['real_uid']['value'],effective_uid=fields['effective_uid']['value'],matched=expected,snapshot_count=first['snapshot_count'])),capture_output=True,text=True,timeout=150,env=dict(PATH='/usr/bin:/bin',HOME='/home/hidslab',LANG='C.UTF-8'))
        (work/'browser.stdout').write_text(result.stdout);(work/'browser.stderr').write_text(result.stderr);report['browser']=json.loads(result.stdout)
        check('actual_search_browser_passed',result.returncode==0 and report['browser']['result']=='passed' and all(report['browser']['checks'].values()))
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
