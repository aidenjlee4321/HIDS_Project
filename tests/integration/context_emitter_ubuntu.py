"""Actual native producer with synthetic events, fixed grants and private /run.

No lifecycle collector, proc sampling or real security store is used.
"""
import argparse
import copy
import json
import os
from pathlib import Path
import pwd
import shutil
import socket
import subprocess
import sys
import tempfile
import time

ROOT=Path(__file__).resolve().parents[2]


def inside(work,binary):
    subprocess.run(['mount','--make-rprivate','/'],check=True,capture_output=True)
    subprocess.run(['mount','-t','tmpfs','-o','mode=755,nodev,nosuid','tmpfs','/run'],check=True,capture_output=True)
    sys.path.insert(0,str(ROOT))
    from engine.ingestion import context_contract as c
    from engine.ingestion.process_control import role_command
    reader=pwd.getpwnam('hids-process');backend=pwd.getpwnam('hids-ingest')
    runtime=Path('/run/hids/context');runtime.mkdir(parents=True,mode=0o755)
    runtime.parent.chmod(0o755);runtime.chmod(0o755)
    source=dict(adapter='linux.procfs',profile=c.PROFILE,mode='live',
                source_id='11111111-1111-4111-8111-111111111111',
                activation_id='22222222-2222-4222-8222-222222222222',
                lifecycle_activation_id='33333333-3333-4333-8333-333333333333',
                boot_id=Path('/proc/sys/kernel/random/boot_id').read_text().strip(),
                generation='55555555-5555-4555-8555-555555555555')
    def write(name,value,mode,gid=0):
        p=runtime/name;p.write_text(c.c.dump(value));os.chown(p,0,gid);p.chmod(mode)
    expires=str(time.monotonic_ns()+120_000_000_000)
    for name,uid in (('reader.authority.json',reader.pw_uid),('backend.authority.json',backend.pw_uid)):
        write(name,dict(version=1,source=source,authorized_uid=uid,expires_ns=expires),0o444)
    write('producer.json',dict(source=source,reader_uid=reader.pw_uid,backend_uid=backend.pw_uid),0o440,reader.pw_gid)
    listener=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM);listener.bind(str(runtime/'requests.sock'))
    os.chown(runtime/'requests.sock',0,reader.pw_gid);(runtime/'requests.sock').chmod(0o660)
    listener.listen(1);listener.settimeout(5)
    executable=Path('/run/emitter-driver');shutil.copyfile(binary,executable);executable.chmod(0o755)
    child=subprocess.Popen(role_command(reader,str(executable)),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=(work/'native.stderr').open('wb'))
    connection=None;checks={}
    try:
        connection,_=listener.accept();connection.settimeout(5);raw=bytearray();frames=[]
        while len(frames)<2:
            data=connection.recv(4096)
            if not data:raise EOFError('native_closed_before_frames')
            raw.extend(data);assert len(raw)<=4096
            while b'\n' in raw:
                frame,_,rest=raw.partition(b'\n');raw=bytearray(rest);frames.append(c.decode(bytes(frame),request_frame=True))
        status,request=frames
        checks['native_status_has_exact_scope']=status==dict(protocol_version=1,message_type='producer_status',source=source,rate_rejected=0,queue_rejected=0)
        c.request(request,source)
        checks['native_request_uses_tgid_and_requesting_tid']=request['cause']==dict(event_id='77777777-7777-4777-8777-777777777777',pid=17,tid=19,action='exec')
        checks['native_request_has_fresh_monotonic_queue_time']=0<int(request['queued_ns'])<=time.monotonic_ns()
        child.stdin.write(b'x');child.stdin.close();checks['native_producer_exits_cleanly']=child.wait(timeout=5)==0
        assert all(checks.values())
        timing=subprocess.run(role_command(reader,str(executable),'--benchmark'),capture_output=True,text=True,timeout=20)
        (work/'timing.stderr').write_text(timing.stderr);assert timing.returncode==0
        source_root=Path('/run/synthetic-source');modules=source_root/'engine/ingestion';modules.mkdir(parents=True)
        for directory in (source_root,source_root/'engine',modules):directory.chmod(0o755)
        for name in ('context_authority.py','context_contract.py','process_contract.py','m1_contract.py'):
            target=modules/name;shutil.copyfile(ROOT/'engine/ingestion'/name,target);target.chmod(0o644)
        code='''import sys,json,time,statistics
sys.path.insert(0,"/run/synthetic-source")
from engine.ingestion.context_authority import Authority
value=json.load(sys.stdin);check=Authority(value["source"],value["reader_uid"],value["backend_uid"])
times=[]
for _ in range(20):
 t=time.monotonic_ns();check();times.append(time.monotonic_ns()-t)
print(json.dumps(dict(synthetic_only=True,authority_ns=dict(median=statistics.median(times),max=max(times)))))
'''
        python=subprocess.run(role_command(backend,'/usr/bin/python3','-I','-B','-c',code),input=c.c.dump(dict(source=source,reader_uid=reader.pw_uid,backend_uid=backend.pw_uid)),capture_output=True,text=True,timeout=20)
        (work/'python-timing.stderr').write_text(python.stderr);assert python.returncode==0
        # Metadata only; these synthetic timings are not a resource/SLO pass.
        original={name:(runtime/name).read_bytes() for name in ('reader.authority.json','backend.authority.json','producer.json')}
        def restore():
            for name,raw in original.items():
                path=runtime/name
                if path.is_symlink() or path.exists():path.unlink()
                path.write_bytes(raw);os.chown(path,0,reader.pw_gid if name=='producer.json' else 0);path.chmod(0o440 if name=='producer.json' else 0o444)
        def allowed():
            result=subprocess.run(role_command(reader,str(executable),'--authority-only'),capture_output=True,text=True,timeout=5)
            assert result.returncode in (0,2);return result.returncode==0 and result.stdout.strip()=='authorized'
        assert allowed();negative=0
        for field,value in (('authorized_uid',reader.pw_uid),('expires_ns','0'),('expires_ns',str(2**64)),
                            ('expires_ns',str(int(expires)+1)),('version',True),('version',1.0),('extra',None)):
            grant=json.loads(original['backend.authority.json']);grant[field]=value
            write('backend.authority.json',grant,0o444);assert not allowed();negative+=1;restore()
        grant=json.loads(original['backend.authority.json']);grant['source']=dict(source,generation='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa')
        write('backend.authority.json',grant,0o444);assert not allowed();negative+=1;restore()
        path=runtime/'reader.authority.json'
        path.unlink();assert not allowed();negative+=1;restore()
        path.chmod(0o664);assert not allowed();negative+=1;restore()
        os.chown(path,reader.pw_uid,reader.pw_gid);assert not allowed();negative+=1;restore()
        alias=runtime/'synthetic-hardlink';os.link(path,alias);assert not allowed();negative+=1;alias.unlink();restore()
        alias=runtime/'synthetic-saved-grant';path.rename(alias);path.symlink_to(alias.name)
        assert not allowed();negative+=1;path.unlink();alias.rename(path);restore()
        path.unlink();os.mkfifo(path,0o444);assert not allowed();negative+=1;restore()
        path.write_bytes(b'{"version":1,'+original[path.name][1:]);assert not allowed();negative+=1;restore()
        path.write_text(json.dumps(json.loads(original[path.name]),sort_keys=True));assert not allowed();negative+=1;restore()
        # A stale boot must fail even when BOTH files and config agree on it.
        stale=dict(source,boot_id='00000000-0000-0000-0000-000000000000')
        for name in ('reader.authority.json','backend.authority.json','producer.json'):
            value=json.loads(original[name]);value['source']=copy.deepcopy(stale)
            write(name,value,0o440 if name=='producer.json' else 0o444,reader.pw_gid if name=='producer.json' else 0)
        assert not allowed();negative+=1;restore()
        for change in ('unlink_grant','writable_parent'):
            watcher=subprocess.Popen(role_command(reader,str(executable),'--authority-watch'),stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True)
            try:
                assert watcher.stdout.readline().strip()=='authorized'
                if change=='unlink_grant':(runtime/'backend.authority.json').unlink()
                else:runtime.chmod(0o777)
                watcher.stdin.write('x');watcher.stdin.close();assert watcher.wait(timeout=5)==2;negative+=1
            finally:
                if watcher.poll() is None:watcher.kill();watcher.wait(timeout=5)
                watcher.stdout.close();runtime.chmod(0o755);restore()
        assert allowed();checks['fresh_native_grant_negative_cases']=negative==19;assert all(checks.values())
        return dict(result='passed',checks=checks,native_authority_negative_cases=negative,synthetic_timing=json.loads(timing.stdout),python_synthetic_timing=json.loads(python.stdout))
    finally:
        if child.poll() is None:child.kill();child.wait(timeout=5)
        if connection is not None:connection.close()
        listener.close()


def main():
    if len(sys.argv)>1 and sys.argv[1]=='_inside':
        print(json.dumps(inside(Path(sys.argv[2]),Path(sys.argv[3]))));return 0
    parser=argparse.ArgumentParser();parser.add_argument('--expected-manifest',required=True);parser.add_argument('--binary',type=Path,required=True);parser.add_argument('--sha256',required=True);args=parser.parse_args()
    assert os.getuid()==os.geteuid()==0 and Path('/sys/class/dmi/id/product_uuid').read_text().strip().lower()=='46330e53-4a53-4a94-b9d4-0adefd192ab7'
    sys.path.insert(0,str(ROOT/'scripts'));import dev
    dev.verify(ROOT,args.expected_manifest);assert dev.sha(args.binary)==args.sha256
    work=Path(tempfile.mkdtemp(prefix='hids-context-emitter.',dir='/opt'));work.chmod(0o700)
    result=subprocess.run(['unshare','--mount','--fork','/usr/bin/python3','-I','-B',str(Path(__file__)),'_inside',str(work),str(args.binary)],capture_output=True,text=True,timeout=30)
    (work/'stdout').write_text(result.stdout);(work/'stderr').write_text(result.stderr)
    report=json.loads(result.stdout) if result.returncode==0 else dict(result='failed',exit=result.returncode)
    (work/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(dict(report=str(work/'report.json'),**report)))
    return int(report['result']!='passed')

if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
