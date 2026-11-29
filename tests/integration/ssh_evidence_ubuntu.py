"""R-01b actual private Linux IPC/core-loop acceptance; synthetic store only.

No installed source activation, journal reads, product grants or package changes.
"""
import argparse,json,os,pathlib,pwd,shutil,socket,stat,struct,subprocess,sys,tempfile,time,uuid
P=pathlib.Path;ROOT=P(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT),str(ROOT/'scripts'),str(ROOT/'tests/integration')]

def call(path,value):
    with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as s:
        s.settimeout(2);s.connect(str(path));s.sendall(json.dumps(value,separators=(',',':')).encode()+b'\n');raw=bytearray()
        while b'\n' not in raw:
            b=s.recv(4097-len(raw));assert b;raw.extend(b);assert len(raw)<=4096
        return json.loads(raw)

def worker(work,delay=0):
    if delay:time.sleep(delay)
    from engine.ingestion.ssh_evidence import Evidence,Endpoint
    from engine.database.ssh_evidence_store import EvidenceStore
    from engine.ingestion.ssh_service import ManagedService
    from engine.ingestion.m2_receiver import PeerPolicy
    cfg=json.loads((work/'config.json').read_text());evidence=Evidence(cfg['source'],P('/proc/sys/kernel/random/boot_id').read_text().strip(),os.environ['INVOCATION_ID'])
    store=EvidenceStore(work/'store/store.sqlite',max_records=3,max_pages=4096,evidence=evidence)
    listeners=[];service=None
    try:
        for name in ('data.sock','control.sock'):
            s=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM);s.bind(str(work/'run'/name));s.listen(2);s.setblocking(False);os.chmod(work/'run'/name,0o600);listeners.append(s)
        service=ManagedService(store,cfg['source'],*listeners,PeerPolicy(os.getuid(),os.getgid()))
        try:service.evidence_endpoint=Endpoint(evidence,work/'run/evidence.sock')
        except Exception:pass
        from engine.ingestion.ssh_service import notify_ready
        notify_ready()
        service.run()
    finally:
        if service:service.close()
        for s in listeners:s.close()
        store.close()

def send_events(work):
    from engine.ingestion.m2_contract import frame,event_id
    cfg=json.loads((work/'config.json').read_text());fixture=json.loads((ROOT/'tests/fixtures/journal/ssh-event.json').read_text());responses=[]
    with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as s:
        s.settimeout(2);s.connect(str(work/'run/data.sock'))
        def request(v):
            s.sendall(frame(v));raw=bytearray()
            while b'\n' not in raw:
                b=s.recv(4096);assert b;raw.extend(b)
            value=json.loads(raw);responses.append(value);return value
        request(dict(protocol_version=2,message_type='reconcile'))
        request(dict(protocol_version=2,message_type='boundary',cursor='fixture-boundary',started_at='2026-11-17T00:00:00.000000Z',ended_at='2026-11-17T00:00:00.000000Z'))
        fixture.update(source_id=cfg['source'],activation_id=cfg['activation']);fixture['event_id']=event_id(cfg['source'],fixture['cursor']);fixture['expected_revision']=0
        request(fixture);request(fixture)
    assert [v.get('result') for v in responses[-2:]]==['stored','duplicate'];print('synthetic committed event and replay passed')

def main():
    p=argparse.ArgumentParser();p.add_argument('--expected-manifest');p.add_argument('--worker',type=P);p.add_argument('--send',type=P);p.add_argument('--delay',type=float,choices=(0,3.2),default=0);a=p.parse_args()
    if a.worker:
        try:worker(a.worker,a.delay)
        except BaseException:
            import traceback
            (a.worker/'store/worker-failure.txt').write_text(traceback.format_exc());raise
        return
    if a.send:send_events(a.send);return
    assert os.getuid()==os.geteuid()==0
    import dev,dashboard_pilot_ubuntu as lab,status_snapshot_ubuntu as state
    from engine.ingestion.process_control import role_command
    from api import ssh_capture_evidence as capture
    from engine.ingestion import ssh_evidence
    dev.verify(ROOT,a.expected_manifest);assert P('/sys/class/dmi/id/product_uuid').read_text().strip().lower()==state.VM
    w=P(tempfile.mkdtemp(prefix='hids-evidence-ipc.',dir='/opt'));w.chmod(0o711);code=w/ROOT.name;shutil.copytree(ROOT,code)
    for parent,dirs,names in os.walk(code):P(parent).chmod(0o755)
    dev.verify(code,a.expected_manifest);script=code/'tests/integration/ssh_evidence_ubuntu.py'
    role=pwd.getpwnam('hids-ingest');r=dict(result='running',checks={},source_manifest=a.expected_manifest);units=[];baseline=lab.preserved();before=state.hashes('/etc/hids','/var/lib/hids','/run/hids-setup');original=ssh_evidence.PATH
    def yes(k,v):assert v,k;r['checks'][k]=True;(w/'report.json').write_text(json.dumps(r,indent=2))
    def run(*args,**kwargs):return subprocess.run(list(map(str,args)),capture_output=True,text=True,timeout=15,**kwargs)
    try:
        yes('original_sources_and_viewer_stopped',state.inactive(state.SOURCES+state.VIEW+('hids-ssh-evaluate.service',)))
        case=w/'case';case.mkdir(mode=0o711);case.chmod(0o711);cfg=dict(source=str(uuid.uuid4()),activation=str(uuid.uuid4()));(case/'config.json').write_text(json.dumps(cfg));(case/'config.json').chmod(0o644)
        for n in ('run','store'):
            d=case/n;d.mkdir(mode=0o750 if n=='run' else 0o700);d.chmod(0o750 if n=='run' else 0o700);os.chown(d,role.pw_uid,role.pw_gid)
        unit='hids-evidence-fixture-'+uuid.uuid4().hex+'.service';units.append(unit)
        props=['Type=notify','NotifyAccess=main','TimeoutStartSec=5','User=hids-ingest','Group=hids-ingest','SupplementaryGroups=','NoNewPrivileges=yes','CapabilityBoundingSet=','AmbientCapabilities=','ProtectSystem=strict','ProtectHome=yes','PrivateTmp=yes','PrivateDevices=yes','PrivateNetwork=yes','RestrictSUIDSGID=yes','RestrictAddressFamilies=AF_UNIX','ProtectKernelTunables=yes','ProtectKernelModules=yes','ProtectControlGroups=yes','TemporaryFileSystem=/etc/hids:ro /var/lib/hids:ro /run/hids:ro','ReadWritePaths='+str(case/'run')+' '+str(case/'store'),'MemoryMax=128M','TasksMax=8','RuntimeMaxSec=120','TimeoutStopSec=5','StandardOutput=null','StandardError=null']
        cold_started=time.monotonic();started=run('systemd-run','--unit',unit,*[v for prop in props for v in ('--property',prop)],'/usr/bin/python3','-I','-B',script,'--worker',case,'--delay','3.2');assert started.returncode==0;yes('notify_waits_for_cold_backend_before_activation',time.monotonic()-cold_started>=3.2)
        deadline=time.monotonic()+5
        while not (case/'run/evidence.sock').exists() and time.monotonic()<deadline:time.sleep(.05)
        scope=dict(line.split('=',1) for line in run('systemctl','show',unit,'-p','MainPID','-p','InvocationID').stdout.splitlines());pid=int(scope['MainPID']);expected=dict(source=cfg['source'],activation=cfg['activation'],boot=P('/proc/sys/kernel/random/boot_id').read_text().strip(),invocation=scope['InvocationID'],pid=pid)
        info=dict(line.split(':',1) for line in P('/proc',str(pid),'status').read_text().splitlines() if ':' in line);yes('actual_unprivileged_zero_capability_backend',int(info['Uid'].split()[0])==role.pw_uid and info['NoNewPrivs'].strip()=='1' and all(int(info[k],16)==0 for k in ('CapInh','CapPrm','CapEff','CapBnd','CapAmb')))
        reply=call(case/'run/control.sock',dict(protocol_version=2,command='activate',source_id=cfg['source'],activation_id=cfg['activation']));yes('private_fixture_activation_only',reply['result']=='activated')
        ssh_evidence.PATH=case/'run/evidence.sock';yes('empty_active_source_is_unconfirmed',capture.exchange(expected)==dict.fromkeys(capture.FIELDS,'unconfirmed'))
        wrong=dict(expected,pid=pid+1)
        try:capture.exchange(wrong)
        except Exception:rejected=True
        else:rejected=False
        yes('same_uid_wrong_process_cannot_supply_evidence',rejected)
        # An ordinary same-UID client is rejected before consuming a diagnostic slot.
        codecall='import socket,sys; s=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM);s.settimeout(1);s.connect(sys.argv[1]);s.sendall(b"{}\\n");\ntry: data=s.recv(1)\nexcept ConnectionResetError:data=b""\nassert not data'
        denied=run(*role_command(role,'/usr/bin/python3','-I','-B','-c',codecall,case/'run/evidence.sock'));yes('ordinary_same_uid_diagnostic_client_denied',denied.returncode==0)
        slow=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM);slow.connect(str(case/'run/evidence.sock'));slow.sendall(b'{');time.sleep(.55);slow.settimeout(1)
        try:data=slow.recv(1)
        except ConnectionResetError:data=b''
        slow.close();yes('partial_root_frame_expires',not data)
        injected=run(*role_command(role,'/usr/bin/python3','-I','-B',script,'--send',case));(w/'send.stderr').write_text(injected.stderr);yes('native_control_and_data_work_after_bad_diagnostics',injected.returncode==0)
        yes('new_committed_event_is_reported',capture.exchange(expected)['delivery']=='reported')
        # Occupy the diagnostic slot while normal root deactivate remains first.
        slow=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM);slow.connect(str(case/'run/evidence.sock'));slow.sendall(b'{')
        t=time.monotonic();reply=call(case/'run/control.sock',dict(protocol_version=2,command='deactivate',source_id=cfg['source'],activation_id=cfg['activation']));slow.close();yes('diagnostic_client_cannot_block_deactivate',reply['result']=='deactivated' and time.monotonic()-t<1)
        try:capture.exchange(expected)
        except Exception:rejected=True
        else:rejected=False
        yes('revoked_activation_cannot_reuse_latches',rejected)
        # Real root-published file policy, using private synthetic metadata only.
        metadata=w/'metadata';metadata.mkdir(mode=0o755);metadata.chmod(0o755);saved_file=capture.FILE;saved_mount=capture.MOUNT_DIR;capture.FILE=metadata/'sample.json'
        try:
            value=dict(version=1,sample_id=str(uuid.uuid4()),boot_id=expected['boot'],monotonic=time.monotonic(),snapshot=dict(format=capture.FORMAT,checked_at='2026-11-17T00:00:00.000000Z',valid_for_seconds=30,snapshot_only=True,delivery='reported',gap='unconfirmed',capacity='unconfirmed'))
            capture.publish(value);yes('actual_private_root_sample_roundtrip',capture.read_file()==value and capture.FILE.stat().st_uid==0 and stat.S_IMODE(capture.FILE.stat().st_mode)==0o440)
            readcode='import pathlib,sys; pathlib.Path(sys.argv[1]).read_bytes()'
            readable=run(*role_command(role,'/usr/bin/python3','-I','-B','-c',readcode,capture.FILE));yes('backend_can_read_published_sample',readable.returncode==0)
            writecode='import pathlib,sys; pathlib.Path(sys.argv[1]).write_bytes(b"forbidden")'
            denied=run(*role_command(role,'/usr/bin/python3','-I','-B','-c',writecode,capture.FILE));yes('backend_cannot_write_published_sample',denied.returncode!=0 and capture.read_file()==value)
            other=pwd.getpwnam('hids-journal');denied=run(*role_command(other,'/usr/bin/python3','-I','-B','-c',readcode,capture.FILE));yes('ordinary_other_role_cannot_read_sample',denied.returncode!=0)
            capture.FILE.chmod(0o644)
            try:capture.read_file()
            except Exception:rejected=True
            else:rejected=False
            capture.FILE.chmod(0o440);yes('world_readable_mode_refused',rejected)
            alias=metadata/'alias';alias.symlink_to(capture.FILE);capture.FILE=alias
            try:capture.read_file()
            except Exception:rejected=True
            else:rejected=False
            capture.FILE=metadata/'sample.json';yes('sample_symlink_refused',rejected)
            hard=metadata/'hard';os.link(capture.FILE,hard)
            try:capture.read_file()
            except Exception:rejected=True
            else:rejected=False
            hard.unlink();yes('sample_hardlink_refused',rejected)
            fifo=metadata/'fifo';os.mkfifo(fifo,0o600);capture.FILE=fifo;begin=time.monotonic()
            try:capture.read_file()
            except Exception:rejected=True
            else:rejected=False
            capture.FILE=metadata/'sample.json';yes('sample_fifo_refused_without_blocking',rejected and time.monotonic()-begin<.5)
            pending=capture.FILE.with_name('dashboard-ssh-evidence-stage-v1.pending');pending.write_bytes(b'{');pending.chmod(0o440);os.chown(pending,0,role.pw_gid);value['sample_id']=str(uuid.uuid4());capture.publish(value);yes('interrupted_readonly_stage_recovered',capture.read_file()==value and not pending.exists())
            original_bytes=capture.FILE.read_bytes();pending.write_bytes(b'unknown');pending.chmod(0o666)
            try:capture.publish(value)
            except Exception:rejected=True
            else:rejected=False
            yes('unsafe_stage_refused_without_replacing_current_sample',rejected and capture.FILE.read_bytes()==original_bytes)
            capture.MOUNT_DIR=metadata/'mount'
            from unittest.mock import patch
            original_write=os.write
            with patch.object(capture.os,'write',side_effect=lambda fd,data:original_write(fd,data[:3])):capture.configure_mount(True)
            yes('owned_volatile_mount_short_write_completed',list(capture.MOUNT_DIR.iterdir())[0].read_text()==capture.MOUNT_TEXT)
            capture.configure_mount(False);yes('owned_volatile_mount_removed',not capture.MOUNT_DIR.exists())
            capture.configure_mount(True)
            with patch.object(capture.subprocess,'run',side_effect=subprocess.TimeoutExpired(['systemctl','daemon-reload'],15)):
                try:capture.configure_mount(False)
                except subprocess.TimeoutExpired:pass
                else:raise AssertionError('reload fault not exercised')
            marker=capture.MOUNT_DIR/'50-hids-ssh-evidence-reload.pending';dropin=capture.MOUNT_DIR/'50-hids-ssh-evidence.conf'
            yes('failed_reload_keeps_private_cleanup_marker',marker.is_file() and stat.S_IMODE(marker.stat().st_mode)==0o600 and not dropin.exists())
            capture.configure_mount(False);yes('absent_dropin_retry_completes_reload_and_cleanup',not capture.MOUNT_DIR.exists())
        finally:capture.FILE=saved_file;capture.MOUNT_DIR=saved_mount
        r['result']='passed'
    except BaseException as e:
        import traceback
        r.update(result='failed',error_type=type(e).__name__);(w/'failure.txt').write_text(traceback.format_exc())
    finally:
        ssh_evidence.PATH=original
        for unit in units:run('systemctl','stop',unit);run('systemctl','reset-failed',unit)
        r['checks']['test_units_stopped']=all(run('systemctl','show',u,'-p','MainPID','--value').stdout.strip() in ('0','') for u in units)
        r['checks']['real_state_and_policy_preserved']=before==state.hashes('/etc/hids','/var/lib/hids','/run/hids-setup') and baseline==lab.preserved()
        if not all(r['checks'].values()):r['result']='failed'
        (w/'report.json').write_text(json.dumps(r,indent=2));print(json.dumps(dict(report=str(w/'report.json'),**r)))
    return int(r['result']!='passed')
if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
