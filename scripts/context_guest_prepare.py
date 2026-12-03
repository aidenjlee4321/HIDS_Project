#!/usr/bin/env python3
"""Prepare a new disposable R-04 guest from the verified existing lab cache.

Linux 2 only. No package installation, source activation or host policy changes.
Guest credentials and logs stay in a new root-private lab work directory.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import pwd
import shutil
import socket
import subprocess
import sys
import tempfile
import uuid
sys.path.insert(0,str(Path(__file__).resolve().parent))
import dev

CACHE=Path('/opt/hids-fresh-vm.sbwjzi5w')
VM='46330e53-4a53-4a94-b9d4-0adefd192ab7'
IMAGE='cf3b8472b84e7de37cdc2d2e9a9bf82b3edf0ab97113a1422eff048f26688e2f'


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--expected-manifest',required=True)
    parser.add_argument('--artifact',type=Path,required=True);parser.add_argument('--sha256',required=True)
    parser.add_argument('--version',required=True);args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]
    assert sys.platform=='linux' and os.getuid()==os.geteuid()==0 and Path('/sys/class/dmi/id/product_uuid').read_text().strip().lower()==VM
    dev.verify(root,args.expected_manifest)
    assert args.artifact.is_file() and not args.artifact.is_symlink() and dev.sha(args.artifact)==args.sha256
    version=subprocess.check_output(['dpkg-deb','-f',str(args.artifact),'Version'],text=True).strip();assert version==args.version
    sys.path[:0]=[str(root/'tests/integration'),str(root)]
    import dashboard_pilot_ubuntu as lab,status_snapshot_ubuntu as preservation
    from api.browser_prerequisite import inventory,file_digest
    assert preservation.inactive(preservation.SOURCES+preservation.VIEW+('hids-ssh-evaluate.service',))
    cache=json.loads((CACHE/'prepare.json').read_text());assert cache['result']=='passed' and cache['image']['sha256']==IMAGE
    base=CACHE/'vm/base.img';assert file_digest(base)==IMAGE
    user=pwd.getpwnam('ivy');tools=CACHE/'tools'
    work=Path(tempfile.mkdtemp(prefix='hids-fresh-vm.',dir='/opt'));work.chmod(0o711)
    report=dict(result='preparing',package=dict(version=version,sha256=args.sha256),source_manifest=args.expected_manifest,
                outer_baseline=lab.preserved(),outer_files=preservation.hashes('/etc/hids','/var/lib/hids/process','/var/lib/hids/ssh','/var/lib/hids/ssh-findings','/run/hids/ssh-rule'),outer_dpkg_sha256=file_digest(Path('/var/lib/dpkg/status')))
    def save():(work/'boot.json').write_text(json.dumps(report,indent=2));(work/'boot.json').chmod(0o600)
    def run(name,command,**kwargs):
        result=subprocess.run(list(map(str,command)),capture_output=True,text=True,timeout=kwargs.pop('timeout',180),**kwargs)
        (work/(name+'.stdout')).write_text(result.stdout);(work/(name+'.stderr')).write_text(result.stderr)
        assert result.returncode==0,name
    env=dict(os.environ,LD_LIBRARY_PATH=str(tools/'usr/lib/aarch64-linux-gnu'),PATH=str(tools/'usr/bin')+':/usr/bin:/bin')
    vm=work/'vm';vm.mkdir(mode=0o755);vm.chmod(0o755);disk=vm/'disk';disk.mkdir(mode=0o700);os.chown(disk,user.pw_uid,user.pw_gid)
    run('overlay',[tools/'usr/bin/qemu-img','create','-f','qcow2','-F','qcow2','-b',base,disk/'guest.qcow2','8G'],env=env,user=user.pw_uid,group=user.pw_gid,extra_groups=[])
    for name in ('client','guest-host'):run('key-'+name,['ssh-keygen','-q','-t','ed25519','-N','','-f',work/name])
    nonce=str(uuid.uuid4());report['guest_nonce']=nonce
    seed=work/'seed';seed.mkdir(mode=0o700)
    text='#cloud-config\nusers:\n  - name: hidslab\n    groups: [sudo]\n    shell: /bin/bash\n    sudo: ALL=(ALL) NOPASSWD:ALL\n    lock_passwd: true\n    ssh_authorized_keys:\n      - '+json.dumps((work/'client.pub').read_text().strip())+'\nssh_pwauth: false\nssh_deletekeys: true\nssh_keys:\n  ed25519_private: |\n'+''.join('    '+line+'\n' for line in (work/'guest-host').read_text().splitlines())+'  ed25519_public: '+json.dumps((work/'guest-host.pub').read_text().strip())+'\nwrite_files:\n  - path: /etc/hids-lab-fixture-id\n    owner: root:root\n    permissions: "0600"\n    content: '+nonce+'\n'
    (seed/'user-data').write_text(text);(seed/'meta-data').write_text('instance-id: '+nonce+'\nlocal-hostname: hids-context-test\n')
    run('seed',[tools/'usr/bin/cloud-localds',vm/'seed.iso',seed/'user-data',seed/'meta-data'],env=env);os.chown(vm/'seed.iso',0,user.pw_gid);(vm/'seed.iso').chmod(0o440)
    browser=Path('/opt/hids-browser');manifest=json.loads(Path('/opt/hids-dashboard/BROWSER_INPUTS.json').read_text())
    inventory(browser,manifest['files'],True);assert all(file_digest(browser/name)==meta['sha256'] for name,meta in manifest['files'].items())
    run('inputs',[tools/'usr/bin/genisoimage','-quiet','-r','-J','-V','HIDSINPUTS','-m','.hids-browser-inputs','-graft-points','-o',vm/'inputs.iso','hids.deb='+str(args.artifact),'browser='+str(browser)],env=env)
    (vm/'inputs.iso').chmod(0o444)
    with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
    (work/'known-hosts').write_text('[127.0.0.1]:'+str(port)+' '+(work/'guest-host.pub').read_text())
    firmware=tools/'usr/share/qemu-efi-aarch64/QEMU_EFI.fd';unit='hids-fresh-vm-'+uuid.uuid4().hex+'.service'
    report.update(unit=unit,ssh_port=port,tools=str(tools),disk=str(disk/'guest.qcow2'),firmware_sha256=file_digest(firmware));save()
    props=['Type=exec','RemainAfterExit=yes','User=ivy','Group=ivy','SupplementaryGroups=','NoNewPrivileges=yes','CapabilityBoundingSet=','AmbientCapabilities=','UMask=0077','LimitCORE=0','LimitFSIZE=10G','ProtectSystem=strict','ProtectHome=yes','PrivateTmp=yes','PrivateDevices=yes','ProtectKernelTunables=yes','ProtectKernelModules=yes','ProtectControlGroups=yes','RestrictSUIDSGID=yes','RestrictAddressFamilies=AF_UNIX AF_INET AF_INET6','InaccessiblePaths=/etc/hids /var/lib/hids /run/hids /root /var/lib/hids-copilot','ReadWritePaths='+str(disk),'MemoryMax=3072M','TasksMax=96','CPUQuota=250%','RuntimeMaxSec=3600','TimeoutStopSec=15','StandardOutput=null','StandardError=append:'+str(disk/'qemu-private.stderr'),'Environment=LD_LIBRARY_PATH='+str(tools/'usr/lib/aarch64-linux-gnu')]
    command=[tools/'usr/bin/qemu-system-aarch64','-machine','virt,gic-version=3','-accel','tcg,thread=multi,tb-size=128','-cpu','cortex-a72','-smp','2','-m','1536','-uuid',nonce,'-bios',firmware,'-L',tools/'usr/share/qemu','-display','none','-serial','file:'+str(disk/'serial.log'),'-monitor','none','-qmp','unix:'+str(disk/'qmp.sock')+',server=on,wait=off','-drive','if=none,file='+str(disk/'guest.qcow2')+',format=qcow2,id=os','-device','virtio-blk-pci,drive=os','-drive','if=none,file='+str(vm/'seed.iso')+',format=raw,readonly=on,id=seed','-device','virtio-blk-pci,drive=seed','-drive','if=none,file='+str(vm/'inputs.iso')+',format=raw,readonly=on,id=inputs','-device','virtio-blk-pci,drive=inputs','-netdev','user,id=network,hostfwd=tcp:127.0.0.1:'+str(port)+'-:22','-device','virtio-net-pci,netdev=network,romfile=','-sandbox','on,obsolete=deny,elevateprivileges=deny,spawn=deny,resourcecontrol=deny']
    run('start',['systemd-run','--unit',unit,*[arg for prop in props for arg in ('--property',prop)],*command],env=env)
    report['result']='started';save();dev.verify(root,args.expected_manifest)
    print(json.dumps(dict(work=str(work),unit=unit,result='started')))

if __name__=='__main__':os.umask(0o077);main()
