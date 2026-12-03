"""R-04 actual future-interval fixture trial, disposable authenticated guest ONLY.

No original VM state or credentials enter this worker. Reports contain checks and
bounded metrics, never native/context rows, session tokens or executable bytes.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import pty
import pwd
import re
import select
import signal
import sqlite3
import ssl
import stat
import subprocess
import sys
import tempfile
import time
import traceback
import urllib.error
import urllib.request
import uuid

OUTER='46330e53-4a53-4a94-b9d4-0adefd192ab7'
CORE=('hids-process-runtime.service','hids-process-collector.service','hids-process-backend.service','hids-process-backend.socket')
OPTIONAL=('hids-context-reader.service','hids-context-backend.service','hids-context-requests.socket','hids-context-reader.socket')
POLICY=('/etc/systemd/journald.conf','/etc/systemd/journald.conf.d','/etc/audit','/etc/pam.d')


def hashes(names):
    result={}
    for name in names:
        root=Path(name)
        for file in ([root] if root.is_file() else root.rglob('*') if root.is_dir() else []):
            if file.is_file() and not file.is_symlink():result[str(file)]=hashlib.sha256(file.read_bytes()).hexdigest()
    return result


def props(unit):
    raw=subprocess.check_output(['systemctl','show',unit,'--property=ActiveState,MainPID,InvocationID'],text=True)
    return dict(line.split('=',1) for line in raw.splitlines())


def inactive(units):return all(props(unit)['ActiveState']=='inactive' for unit in units)


def terminal(work,action,replies):
    master,slave=pty.openpty();child=subprocess.Popen(['/usr/bin/hids-sources',action],stdin=slave,stdout=slave,stderr=slave,close_fds=True);os.close(slave)
    raw=bytearray();sent=0;deadline=time.monotonic()+90
    try:
        while time.monotonic()<deadline:
            if select.select([master],[],[],.1)[0]:
                try:data=os.read(master,4096)
                except OSError:break
                if not data:break
                raw.extend(data);assert len(raw)<=65536
                if sent<len(replies) and ('Type '+replies[sent]+':').encode() in raw:
                    os.write(master,(replies[sent]+'\n').encode());sent+=1
            elif child.poll() is not None:break
        assert child.wait(timeout=5)==0 and sent==len(replies)
        values=[json.loads(line) for line in raw.decode().splitlines() if line.strip().startswith('{') and line.strip().endswith('}')]
        assert values;return values[-1]
    finally:
        if child.poll() is None:child.terminate();child.wait(timeout=10)
        os.close(master);(work/(action+'-'+str(time.monotonic_ns())+'.terminal')).write_bytes(raw)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--nonce',required=True);parser.add_argument('--package-version',required=True)
    parser.add_argument('--native-fixture',type=Path,required=True);parser.add_argument('--native-fixture-sha256',required=True)
    parser.add_argument('--quota-period-us',type=int,choices=(2000,10000),default=2000);args=parser.parse_args()
    assert os.getuid()==os.geteuid()==0
    assert Path('/etc/hids-lab-fixture-id').read_text().strip()==args.nonce
    assert Path('/sys/class/dmi/id/product_uuid').read_text().strip().lower()==args.nonce!=OUTER
    assert subprocess.check_output(['dpkg-query','-W','-f=${Version}','hids-development'],text=True)==args.package_version
    assert subprocess.check_output(['dpkg','--verify','hids-development'],text=True).strip()==''
    assert re.fullmatch(r'/opt/hids-context-owned-[0-9a-f]{32}',str(args.native_fixture))
    info=args.native_fixture.lstat();assert stat.S_ISREG(info.st_mode) and info.st_uid==0 and info.st_nlink==1 and stat.S_IMODE(info.st_mode)==0o755
    assert hashlib.sha256(args.native_fixture.read_bytes()).hexdigest()==args.native_fixture_sha256
    sys.path.insert(0,'/opt/hids-dashboard/code')
    from engine.ingestion import context_contract as contract,context_control as control
    from engine.ingestion import process_control as lifecycle
    from engine.ingestion.process_control import role_command
    from api import dashboard_launch as launch
    from api.dashboard_cli import request
    work=Path(tempfile.mkdtemp(prefix='hids-context-guest.',dir='/opt'));work.chmod(0o700)
    report=dict(result='running',checks={},package_version=args.package_version,metrics={});policy=hashes(POLICY)
    fixture=None;attempted=False
    def save():(work/'report.json').write_text(json.dumps(report,indent=2))
    def yes(key,value):assert value,key;report['checks'][key]=True;save()
    def fixture_command(command):
        assert fixture is not None and fixture.poll() is None
        fixture.stdin.write(command+'\n');fixture.stdin.flush()
        assert select.select([fixture.stdout],[],[],10)[0]
        value=fixture.stdout.readline(128).strip();assert value;return value
    def lifecycle_ready(activation=None):
        deadline=time.monotonic()+20
        while time.monotonic()<deadline:
            try:
                current=lifecycle.runtime_scope();value=json.loads(lifecycle.trusted(lifecycle.STATUS,4096,0o600))
                matched=value.get('runtime_pid')==current['MainPID'] and value.get('runtime_invocation')==current['InvocationID'] and current['MainPID']>0
                if matched and (activation is None or value.get('activation')==activation):
                    if value['state']=='initialized_delivery_unproven':
                        # Metadata is not a kernel delivery witness. As in the
                        # existing fresh-guest test, let native startup run
                        # before creating the single future owned child.
                        time.sleep(1);return True
                    if value['state'] in ('failed','stopped'):return False
            except FileNotFoundError:pass
            time.sleep(.1)
        return False
    def owned_query(context,pid,activation):
        # Fixed read-only test queries against this guest's stores, under owner UID.
        script='''import json,sqlite3,sys
from pathlib import Path
kind,pid,activation=sys.argv[1:];table="context_samples" if kind=="context" else "process_events";path="/var/lib/hids/process-context/store.sqlite" if kind=="context" else "/var/lib/hids/process/store.sqlite"
db=sqlite3.connect(Path(path).as_uri()+"?mode=ro",uri=True,timeout=.05);db.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,65536);db.execute("PRAGMA query_only=ON");db.execute("PRAGMA trusted_schema=OFF")
try:
 rows=db.execute("SELECT envelope FROM "+table+" WHERE activation_id=? ORDER BY ordinal DESC LIMIT 128",(activation,)).fetchall();out=[json.loads(row[0]) for row in rows];out=[v for v in out if (v["cause"]["pid"] if kind=="context" else v["native"]["tgid"])==int(pid)];print(json.dumps(out))
finally:db.close()
'''
        backend=pwd.getpwnam('hids-ingest');result=subprocess.run(role_command(backend,'/usr/bin/python3','-I','-B','-c',script,'context' if context else 'process',str(pid),activation),capture_output=True,text=True,timeout=10)
        if result.returncode:raise sqlite3.OperationalError('controlled_store_query_unavailable')
        assert len(result.stdout)<=256*1024;return json.loads(result.stdout)
    try:
        yes('initial_sources_and_optional_workers_inactive',inactive((*CORE,*OPTIONAL)))
        yes('default_off_without_context_authority',not any(os.path.lexists(control.RUNTIME/name) for name in (*control.NAMES,'producer.json','requests.sock','reader.sock')))
        role=pwd.getpwnam('hids-process')
        fixture=subprocess.Popen(role_command(role,str(args.native_fixture)),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=(work/'fixture.stderr').open('w'),text=True,start_new_session=True)
        assert select.select([fixture.stdout],[],[],10)[0] and fixture.stdout.readline(128).strip()=='ready'
        fields=dict(line.split(':',1) for line in Path('/proc/'+str(fixture.pid)+'/status').read_text().splitlines() if ':' in line)
        yes('zero_capability_native_parent_prepared_before_collection',all(int(uid)==role.pw_uid for uid in fields['Uid'].split()) and fields['NoNewPrivs'].strip()=='1' and all(int(fields[key],16)==0 for key in ('CapInh','CapPrm','CapEff','CapBnd','CapAmb')))
        attempted=True;started=terminal(work,'start-process-context',['SAMPLE CONTEXT','START'])
        yes('explicit_dual_consent_process_start',started.get('states',{}).get('proc_lifecycle') in ('initialized_delivery_unproven','initialization_unconfirmed'))
        deadline=time.monotonic()+20;status=None
        while time.monotonic()<deadline:
            try:status=control.status()
            except Exception:status=None
            if status and status.get('state')=='running' and all(props(unit).get('MainPID','0')!='0' for unit in OPTIONAL[:2]):break
            time.sleep(.1)
        yes('optional_workers_running_under_fresh_scope',status is not None and status.get('state')=='running')
        scope=status['source'];contract.scope(scope);activation=scope['lifecycle_activation_id']
        for unit,name in ((OPTIONAL[0],'hids-process'),(OPTIONAL[1],'hids-ingest')):
            deadline=time.monotonic()+5;verified=False
            while time.monotonic()<deadline:
                pid=int(props(unit)['MainPID'])
                if pid<=0:break
                try:fields=dict(line.split(':',1) for line in Path('/proc/'+str(pid)+'/status').read_text().splitlines() if ':' in line)
                except FileNotFoundError:break
                verified=all(int(uid)==pwd.getpwnam(name).pw_uid for uid in fields['Uid'].split()) and fields['NoNewPrivs'].strip()=='1' and all(int(fields[k],16)==0 for k in ('CapInh','CapPrm','CapEff','CapBnd','CapAmb'))
                if verified:break
                time.sleep(.02) # Type=simple may return before PID 1's exec/credential transition.
            yes(name+'_context_zero_capabilities',verified)
        properties=dict(line.split('=',1) for line in subprocess.check_output(['systemctl','show','hids-context.slice','--property=MemoryMax,TasksMax,CPUQuotaPerSecUSec,CPUQuotaPeriodUSec,MemoryCurrent,CPUUsageNSec,ControlGroup'],text=True).splitlines())
        yes('dedicated_optional_slice_limits',int(properties['MemoryMax'])==128*1024*1024 and properties['TasksMax']=='8' and properties['CPUQuotaPerSecUSec']=='500ms' and properties['CPUQuotaPeriodUSec']==str(args.quota_period_us//1000)+'ms')
        cpu_max=(Path('/sys/fs/cgroup')/properties['ControlGroup'].lstrip('/')/'cpu.max').read_text().strip()
        report['metrics']['cpu_max']=cpu_max;yes('actual_cgroup_cpu_ceiling',cpu_max.split()==[str(args.quota_period_us//2),str(args.quota_period_us)])
        report['metrics']['slice_at_start']=properties;save()
        yes('lifecycle_initialized_before_future_fixture',lifecycle_ready(activation))
        # Let startup's already-queued bounded requests drain without spawning
        # status-query processes. This creates one later fixture, not a retry
        # of a failed lookup; all product age/time limits remain enforced.
        time.sleep(2)
        target=int(fixture_command('fork'));assert target>0
        deadline=time.monotonic()+20;observations=[];events=[]
        while time.monotonic()<deadline:
            observations=owned_query(True,target,scope['activation_id']);events=owned_query(False,target,activation)
            if any(value['outcome']=='sampled' and value['fields']['executable']['state']=='observed' for value in observations):break
            time.sleep(.2)
        yes('actual_controlled_sample_observed',any(value['outcome']=='sampled' and value['fields']['executable']['state']=='observed' for value in observations))
        for value in observations:
            contract.validate(value,scope)
            if value['fields']['real_uid']['state']=='observed':assert value['fields']['real_uid']['value']==role.pw_uid
            if value['fields']['effective_uid']['state']=='observed':assert value['fields']['effective_uid']['value']==role.pw_uid
        yes('sampled_uid_bytes_and_provenance_validate',bool(observations) and all(value['historical_event_association']=='unverified' for value in observations))
        yes('requests_reference_new_lifecycle_event_ids',all(value['cause']['event_id'] in {event['event_id'] for event in events} for value in observations))
        report['metrics']['controlled_sample_outcomes']=[value['outcome'] for value in observations];save()
        measured=dict(line.split('=',1) for line in subprocess.check_output(['systemctl','show','hids-context.slice','--property=MemoryPeak,CPUUsageNSec,ControlGroup'],text=True).splitlines())
        group=Path('/sys/fs/cgroup')/measured['ControlGroup'].lstrip('/')
        memory_events={key:int(value) for key,value in (line.split() for line in (group/'memory.events').read_text().splitlines())}
        report['metrics']['slice_sampled']=measured;report['metrics']['slice_memory_events']=memory_events
        yes('bounded_actual_ipc_store_sampling_resources',0<int(measured['MemoryPeak'])<=128*1024*1024 and memory_events['oom']==0 and memory_events['oom_kill']==0)
        assert fixture_command('sleep')=='exec_requested'
        deadline=time.monotonic()+10
        while time.monotonic()<deadline:
            events=owned_query(False,target,activation)
            if {'fork','exec'}<={event['normalized']['event']['action'] for event in events}:break
            time.sleep(.2)
        yes('controlled_exec_follows_committed_fork_sample',{'fork','exec'}<={event['normalized']['event']['action'] for event in events})
        assert fixture_command('stop')=='stopped'
        deadline=time.monotonic()+10
        while time.monotonic()<deadline:
            events=owned_query(False,target,activation)
            if {event['normalized']['event']['action'] for event in events}=={'fork','exec','exit'}:break
            time.sleep(.2)
        yes('lifecycle_fork_exec_exit_unchanged', {event['normalized']['event']['action'] for event in events}=={'fork','exec','exit'} and all('executable' not in event['normalized']['process'] and 'user' not in event['normalized'] for event in events))
        # Let this already-ended fixture's bounded requests drain before pinning
        # the retention comparison; unrelated query processes remain distinct.
        time.sleep(.5);observations=owned_query(True,target,scope['activation_id'])
        stopped=terminal(work,'stop',['STOP']);attempted=False;status=control.status()
        yes('confirmed_stop_closes_both_workers_and_endpoints',stopped.get('proc_lifecycle')=='stopped' and inactive((*CORE,*OPTIONAL)) and status.get('state')=='stopped' and status.get('stop_confirmed') is True and not any(os.path.lexists(control.RUNTIME/name) for name in (*control.NAMES,'producer.json','requests.sock','reader.sock')))
        yes('one_use_startup_markers_revoked',not Path('/run/hids/context-reader/started.json').exists() and not Path('/run/hids/context-backend/started.json').exists())
        yes('committed_observations_survive_stop',owned_query(True,target,scope['activation_id'])==observations)
        report['metrics']['terminal_control_counts']=status.get('counts');save()
        # New context rights are root-issued independently, never inherited by an old view.
        cert=launch.prepare([],[]);ctx=ssl.create_default_context(cafile=str(cert))
        opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPSHandler(context=ctx))
        def http(path,token=None,body=None):
            headers={'Sec-Fetch-Site':'same-origin'}
            if token:headers['Authorization']='Bearer '+token
            if body is not None:headers.update(Origin='https://127.0.0.1:18765',**{'Content-Type':'application/json'})
            req=urllib.request.Request('https://127.0.0.1:18765'+path,data=json.dumps(body).encode() if body is not None else None,headers=headers)
            with opener.open(req,timeout=10) as response:return json.loads(response.read(65537))
        old=http('/v0/auth/redeem',body=dict(grant=request('mint').split('#grant=')[1]))['token']
        try:http('/v0/process-context',old)
        except urllib.error.HTTPError as exc:yes('legacy_fresh_token_has_no_context_rights',exc.code==403)
        else:raise AssertionError('legacy_context_access')
        cert=launch.prepare([],[],with_process_context=True)
        ctx=ssl.create_default_context(cafile=str(cert));opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPSHandler(context=ctx))
        try:http('/v0/process-context',old)
        except urllib.error.HTTPError as exc:yes('old_token_not_reused_by_new_scope',exc.code==403)
        else:raise AssertionError('reused_context_authority')
        auth=http('/v0/auth/redeem',body=dict(grant=request('mint').split('#grant=')[1]));token=auth['token']
        yes('fresh_context_only_root_scope',auth['scope']=='process-context:read')
        summary=http('/v0/dashboard',token);page=http('/v0/process-context/samples',token)
        yes('actual_frozen_https_context_list',summary['context']['available'] and 'process' not in summary and 'history' not in summary and 0<len(page['items'])<=20)
        detail=http('/v0/process-context/samples/'+page['items'][0]['sample_id'],token)
        yes('actual_https_detail_preserves_unverified_observation',detail['envelope']['historical_event_association']=='unverified' and detail['executable_display']['encoding']=='escaped_bytes')
        http('/v0/auth/logout',token,{})
        try:http('/v0/process-context/samples',token)
        except urllib.error.HTTPError as exc:yes('logout_revokes_context_access',exc.code==403)
        else:raise AssertionError('context_logout_failed')
        launch.stop();yes('viewer_mount_and_authority_removed',not Path('/run/systemd/system/hids-dashboard.service.d/50-hids-process-context.conf').exists())
        # The shared ingest UID must not give either prior backend access to
        # new context data, or give the new backend access to lifecycle data.
        # Probe the exact packaged mount restriction without starting a source.
        for unit,target in (('hids-process-backend.service','/var/lib/hids/process-context'),
                            ('hids-ssh-backend.service','/var/lib/hids/process-context'),
                            ('hids-context-backend.service','/var/lib/hids/process')):
            lines=(Path('/usr/lib/systemd/system')/unit).read_text().splitlines()
            restrictions=[line.split('=',1)[1] for line in lines if line.startswith('InaccessiblePaths=')]
            assert len(restrictions)==1 and '-'+target in restrictions[0].split()
            probe='''import os,sys
assert os.getuid()!=0
fields=dict(line.split(":",1) for line in open("/proc/self/status") if ":" in line)
assert fields["NoNewPrivs"].strip()=="1" and all(int(fields[k],16)==0 for k in ("CapInh","CapPrm","CapEff","CapBnd","CapAmb"))
try:fd=os.open(sys.argv[1],os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
except PermissionError:print("denied_without_capabilities")
else:os.close(fd);raise AssertionError("unrelated_store_exposed")
'''
            command=['systemd-run','--quiet','--pipe','--wait','--collect','--unit=hids-context-mount-'+uuid.uuid4().hex,
                     '--property=User=hids-ingest','--property=Group=hids-ingest','--property=SupplementaryGroups=',
                     '--property=NoNewPrivileges=yes','--property=CapabilityBoundingSet=','--property=AmbientCapabilities=',
                     '--property=ProtectSystem=strict','--property=InaccessiblePaths='+restrictions[0],
                     '--property=RuntimeMaxSec=10','--property=TimeoutStopSec=2','--property=MemoryMax=32M','--property=TasksMax=4',
                     '/usr/bin/python3','-I','-B','-c',probe,target]
            checked=subprocess.run(command,capture_output=True,text=True,timeout=15)
            (work/(unit+'.mount-probe')).write_text(checked.stdout+checked.stderr)
            yes(unit+'_cannot_open_unrelated_store',checked.returncode==0 and checked.stdout.strip()=='denied_without_capabilities')
        # A second explicitly authorized interval tests optional-worker failure;
        # no original workload or retained row is used as a lookup target.
        attempted=True;terminal(work,'start-process-context',['SAMPLE CONTEXT','START'])
        deadline=time.monotonic()+20;second=None
        while time.monotonic()<deadline:
            second=control.status()
            if second.get('state')=='running':break
            time.sleep(.1)
        yes('fresh_interval_has_new_context_generation',second.get('state')=='running' and second['source']['activation_id']!=scope['activation_id'] and second['source']['generation']!=scope['generation'])
        yes('lifecycle_initialized_before_reader_fault',lifecycle_ready(second['source']['lifecycle_activation_id']))
        owned=props(OPTIONAL[0]);pid=int(owned['MainPID']);assert pid>0;fd=os.pidfd_open(pid)
        try:
            assert props(OPTIONAL[0])==owned;signal.pidfd_send_signal(fd,signal.SIGKILL)
        finally:os.close(fd)
        deadline=time.monotonic()+20
        while time.monotonic()<deadline:
            failure=control.status()
            if failure.get('state')=='stopped' and failure.get('stop_confirmed') is True and inactive(OPTIONAL):break
            time.sleep(.1)
        yes('reader_crash_disables_optional_path_without_restarting_it',failure.get('state')=='stopped' and failure.get('stop_confirmed') is True and inactive(OPTIONAL) and all(props(unit)['ActiveState']=='active' for unit in CORE))
        later=int(fixture_command('fork'));assert fixture_command('true')=='exec_requested'
        deadline=time.monotonic()+20
        while time.monotonic()<deadline:
            later_events=owned_query(False,later,second['source']['lifecycle_activation_id'])
            if {event['normalized']['event']['action'] for event in later_events}=={'fork','exec','exit'}:break
            time.sleep(.2)
        yes('lifecycle_still_stores_owned_child_after_context_crash',{event['normalized']['event']['action'] for event in later_events}=={'fork','exec','exit'})
        assert fixture_command('stop')=='stopped'
        yes('no_context_lookup_revived_after_crash',owned_query(True,later,second['source']['activation_id'])==[])
        yes('core_stop_confirmed_after_optional_failure',terminal(work,'stop',['STOP']).get('proc_lifecycle')=='stopped');attempted=False
        # Ordinary Start must not remember either prior interval's context consent.
        attempted=True;terminal(work,'start-process',['START'])
        yes('ordinary_lifecycle_initialized_without_context',lifecycle_ready())
        yes('ordinary_start_does_not_reuse_context_consent',inactive(OPTIONAL) and not any(os.path.lexists(control.RUNTIME/name) for name in (*control.NAMES,'producer.json','requests.sock','reader.sock')))
        yes('ordinary_interval_still_stops_cleanly',terminal(work,'stop',['STOP']).get('proc_lifecycle')=='stopped');attempted=False
        yes('guest_os_logging_and_pam_unchanged',hashes(POLICY)==policy)
        yes('package_still_exact',subprocess.check_output(['dpkg','--verify','hids-development'],text=True).strip()=='')
        report['result']='passed';save()
    except BaseException as exc:
        report.update(result='failed',error_type=type(exc).__name__)
        try:report['failure_control_status']=control.status()
        except Exception:report['failure_control_status']='unknown'
        try:
            group=subprocess.check_output(['systemctl','show','hids-context.slice','--property=ControlGroup','--value'],text=True).strip()
            report['failure_cpu_stat']={key:int(value) for key,value in (line.split() for line in (Path('/sys/fs/cgroup')/group.lstrip('/')/'cpu.stat').read_text().splitlines())}
        except Exception:report['failure_cpu_stat']='unknown'
        (work/'failure.txt').write_text(traceback.format_exc());save()
    finally:
        if fixture is not None:
            try:
                if fixture.poll() is None:
                    assert fixture_command('stop')=='stopped'
                    fixture.stdin.write('quit\n');fixture.stdin.flush();fixture.stdin.close();fixture.wait(timeout=5)
                yes('owned_native_fixture_exited',fixture.returncode==0)
            except Exception:
                report['checks']['owned_native_fixture_exited']=False;report['result']='failed'
                if fixture.poll() is None:
                    assert os.getpgid(fixture.pid)==fixture.pid
                    os.killpg(fixture.pid,signal.SIGTERM);fixture.wait(timeout=5)
        try:launch.stop()
        except Exception:report['checks']['viewer_cleanup']=False;report['result']='failed'
        if attempted:
            try:terminal(work,'stop',['STOP'])
            except Exception:report['checks']['source_cleanup']=False;report['result']='failed'
        report['checks']['final_core_and_optional_inactive']=inactive((*CORE,*OPTIONAL))
        if not all(report['checks'].values()):report['result']='failed'
        save()
    print(json.dumps(dict(report=str(work/'report.json'),**report)))
    return int(report['result']!='passed')

if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
