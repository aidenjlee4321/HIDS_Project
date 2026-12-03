#!/usr/bin/env python3
"""CE-1 fixture-only research; no HIDS source start, install or policy change."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import pwd
import select
import subprocess
import sys
import tempfile
import traceback

ROOT = Path(__file__).resolve().parents[2]
VM = '46330e53-4a53-4a94-b9d4-0adefd192ab7'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--expected-manifest', required=True)
    faults = parser.add_mutually_exclusive_group()
    faults.add_argument('--inject-fixture-failure', action='store_true',
                        help='Retain an intentionally failed receipt to exercise cleanup of an owned fixture')
    faults.add_argument('--inject-credential-failure', action='store_true',
                        help='Exercise cleanup while the root-owned dropping-credentials fixture is alive')
    args = parser.parse_args()
    assert os.getuid() == os.geteuid() == 0
    assert Path('/sys/class/dmi/id/product_uuid').read_text().strip().lower() == VM
    sys.path[:0] = [str(ROOT/'scripts'), str(ROOT/'tests/integration')]
    import dev
    import status_snapshot_ubuntu as status
    import dashboard_pilot_ubuntu as lab
    dev.verify(ROOT, args.expected_manifest)
    os.umask(0o077)
    lock = os.open('/run/lock/hids-m3-workflow.lock', os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    units = status.SOURCES + status.VIEW + ('hids-ssh-watchpoint.service',)
    assert status.inactive(units)
    original = lab.preserved()  # Fixed approved archive plus strict live interval.
    retained = status.hashes('/etc/hids', '/var/lib/hids')
    role = pwd.getpwnam('hids-process')
    work = Path(tempfile.mkdtemp(prefix='hids-context-expansion.', dir='/opt'))
    work.chmod(0o750)
    os.chown(work, 0, role.pw_gid)
    report = dict(format='hids.context-expansion-acceptance/1', result='running',
                  source_manifest=args.expected_manifest, checks={}, runs=[],
                  kernel=os.uname().release, fixture_only=True,
                  injected_failure=args.inject_fixture_failure,
                  credential_failure=args.inject_credential_failure)
    created = []
    fixture = None
    credential_fixture = None

    def save():
        (work/'report.json').write_text(json.dumps(report, indent=2)+'\n')
        (work/'report.json').chmod(0o600)

    def check(name, value):
        report['checks'][name] = bool(value)
        save()
        assert value, name

    def compile_probe(relative, name):
        src = ROOT/relative
        binary = work/name
        result = subprocess.run(['/usr/bin/g++', '-std=c++20', '-pthread', '-O2', '-Wall', '-Wextra',
                                 '-Werror', str(src), '-o', str(binary)],
                                capture_output=True, text=True, timeout=45)
        (work/(name+'.compile.txt')).write_text(result.stdout+result.stderr)
        assert result.returncode == 0, 'strict build failed'
        binary.chmod(0o550)
        os.chown(binary, 0, role.pw_gid)
        report[name+'_source_sha256'] = hashlib.sha256(src.read_bytes()).hexdigest()
        report[name+'_binary_sha256'] = hashlib.sha256(binary.read_bytes()).hexdigest()
        return binary

    properties = ['User=hids-process', 'Group=hids-process', 'SupplementaryGroups=',
                  'NoNewPrivileges=yes', 'CapabilityBoundingSet=', 'AmbientCapabilities=',
                  'ProtectSystem=strict', 'ProtectHome=yes', 'PrivateTmp=yes',
                  'PrivateDevices=yes', 'ProtectKernelTunables=yes', 'ProtectKernelModules=yes',
                  'ProtectControlGroups=yes', 'RestrictSUIDSGID=yes',
                  'RestrictAddressFamilies=AF_UNIX AF_NETLINK',
                  'InaccessiblePaths=-/var/lib/hids -/etc/hids',
                  'MemoryMax=128M', 'TasksMax=8', 'RuntimeMaxSec=20s',
                  'TimeoutStopSec=5s', 'Restart=no', 'UMask=0077']

    def run(binary, name, arguments):
        unit = 'hids-context-expansion-'+work.name.split('.')[-1]+'-'+name
        created.append(unit)
        result = subprocess.run(['/usr/bin/systemd-run', '--quiet', '--wait', '--pipe',
                                 '--collect', '--unit', unit,
                                 *[a for p in properties for a in ('--property', p)],
                                 str(binary), *arguments], capture_output=True, text=True, timeout=30)
        (work/(name+'.stderr')).write_text(result.stderr)
        assert result.returncode == 0 and len(result.stdout) <= 8192, 'fixture failed'
        value = json.loads(result.stdout)
        assert isinstance(value, dict)
        report['runs'].append(dict(name=name, outcome=value))
        save()
        return value

    save()
    try:
        report['compiler'] = subprocess.check_output(['/usr/bin/g++', '--version'], text=True).splitlines()[0]
        binary = compile_probe('collector/research/context_expansion_probe.cpp', 'expanded')
        previous = compile_probe('collector/research/process_context_probe.cpp', 'previous')
        offline = run(binary, 'offline', ['--offline'])
        check('offline_21_boundary_and_identity_counterexamples', offline.get('checks') == 21
              and offline.get('mode') == 'offline' and offline.get('event_binding_claimed') is False)
        model = run(binary, 'binding-model', ['--binding-model'])
        check('synthetic_binding_model_12_examples', model.get('checks') == 12
              and model.get('synthetic_only') is True and model.get('event_binding_claimed') is False)
        faults = run(binary, 'io-faults', ['--io-faults'])
        check('bounded_io_and_resource_faults', all(faults.get(k) is True for k in (
            'isolated', 'oversize_refused', 'exact_cap_accepted', 'allocation_fault_descriptor_closed',
            'invalid_fd_refused', 'fd_exhaustion_recovered', 'cancel_flag_did_not_interrupt_blocking_read',
            'controlled_pipe_closed_and_joined')))
        for i in range(3):
            value = run(binary, 'owned-'+str(i), ['--owned'])
            check('owned_fixture_'+str(i), value.get('isolated') is True
                  and value.get('sample_iterations') == 1000
                  and all(value.get(k) is True for k in (
                      'dumpability_denied_exe', 'uid_readable_when_exe_denied',
                      'repeated_exec_same_start', 'changed_exe_same_start',
                      'reaped_child_gone', 'pidfd_reports_exit'))
                  and value.get('event_binding_claimed') is False)
        for mode in ('quick-exit', 'leader-exit'):
            value = run(binary, mode, ['--'+mode])
            check(mode+'_controlled', value.get('isolated') is True
                  and value.get('anchored_proc_refuses_after_reap') is True
                  and value.get('pidfd_reports_exit') is True
                  and value.get('event_binding_claimed') is False
                  and value.get('leader_exe_unavailable_with_worker_alive') is (mode == 'leader-exit'))
        value = run(binary, 'nonleader-exec', ['--nonleader-exec'])
        check('nonleader_exec_controlled', all(value.get(k) is True for k in (
            'isolated', 'worker_tid_differed', 'post_exec_tgid_retained', 'reaped'))
              and value.get('event_binding_claimed') is False)
        value = run(binary, 'reparenting', ['--reparenting'])
        check('reparenting_controlled', all(value.get(k) is True for k in (
            'isolated', 'parent_changed_same_start', 'adopted_fixture_reaped'))
              and value.get('event_binding_claimed') is False)
        for enabled in (False, True):
            value = run(binary, 'pressure-'+str(int(enabled)),
                        ['--pressure-on' if enabled else '--pressure-off'])
            check('synthetic_pressure_'+str(int(enabled)),
                  value.get('all_requests_accounted') is True and value.get('synthetic_only') is True
                  and value.get('generated') == 1000 and value.get('context_enabled') is enabled
                  and value.get('lifecycle_processed', -1)+value.get('lifecycle_rejected', -1) == 1000
                  and value.get('context_requested', -1) == value.get('context_completed', -1)+value.get('context_rejected', -1))
        nobody = pwd.getpwnam('nobody')
        fixture = subprocess.Popen(['/usr/bin/sleep', '20'], user=nobody.pw_uid,
                                   group=nobody.pw_gid, extra_groups=[], stdin=subprocess.DEVNULL,
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if args.inject_fixture_failure:
            raise RuntimeError('intentional owned-fixture cleanup exercise')
        value = run(previous, 'other-uid', ['--fixture-pid', str(fixture.pid), str(nobody.pw_uid)])
        check('controlled_other_uid', fixture.poll() is None and value.get('isolated') is True
              and value.get('target_alive') is True and value.get('uid_readable') is True
              and value.get('start_ticks_readable') is True)
        # Executable readability is an observation, not assumed portable behavior.
        report['other_uid_exe_readable'] = value.get('exe_readable')
        report['other_uid_exe_denied'] = value.get('exe_denied')
        # This root-owned fixture only drops its own credentials. The observer
        # remains hids-process with zero capabilities for both observations.
        code = '''import os,sys,select,ctypes
assert os.getuid()==os.geteuid()==0
libc=ctypes.CDLL(None,use_errno=True)
assert libc.prctl(38,1,0,0,0)==0
os.setgroups([])
sys.stdout.write('R');sys.stdout.flush()
assert select.select([sys.stdin],[],[],10)[0] and sys.stdin.read(1)=='D'
uid=int(sys.argv[1]);gid=int(sys.argv[2])
os.setresgid(gid,gid,gid);os.setresuid(uid,uid,uid)
assert os.getresuid()==(uid,uid,uid) and os.getresgid()==(gid,gid,gid)
assert libc.prctl(4,1,0,0,0)==0
sys.stdout.write('D');sys.stdout.flush()
assert select.select([sys.stdin],[],[],10)[0] and sys.stdin.read(1)=='X'
'''
        credential_fixture = subprocess.Popen(['/usr/bin/python3', '-I', '-B', '-c', code,
                                                str(nobody.pw_uid), str(nobody.pw_gid)],
                                               stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                               stderr=subprocess.DEVNULL)

        def fixture_signal(expected):
            assert select.select([credential_fixture.stdout], [], [], 5)[0]
            assert credential_fixture.stdout.read(1) == expected

        fixture_signal(b'R')
        if args.inject_credential_failure:
            raise RuntimeError('intentional credential-fixture cleanup exercise')
        before_uid = run(previous, 'credentials-before', ['--fixture-pid', str(credential_fixture.pid), '0'])
        credential_fixture.stdin.write(b'D'); credential_fixture.stdin.flush(); fixture_signal(b'D')
        after_uid = run(previous, 'credentials-after', ['--fixture-pid', str(credential_fixture.pid), str(nobody.pw_uid)])
        check('controlled_credential_transition', credential_fixture.poll() is None
              and all(v.get('isolated') is True and v.get('target_alive') is True
                      and v.get('uid_readable') is True for v in (before_uid, after_uid)))
        credential_fixture.stdin.write(b'X'); credential_fixture.stdin.flush()
        check('credential_fixture_exited_cleanly', credential_fixture.wait(timeout=5) == 0)
        report['result'] = 'passed'
    except BaseException as exc:
        report['result'] = 'failed'
        report['error_type'] = type(exc).__name__
        (work/'failure.txt').write_text(traceback.format_exc())
    finally:
        cleanup_errors = []

        def cleanup_action(name, action):
            try:
                action()
            except BaseException as exc:
                report['result'] = 'failed'
                cleanup_errors.append(dict(step=name, error_type=type(exc).__name__))

        def stop_fixture(target):
            if target is None:
                return
            if target.poll() is None:
                target.terminate()
            try:
                target.wait(timeout=3)
            except subprocess.TimeoutExpired:
                target.kill()
                target.wait(timeout=3)

        # A failed cleanup action must not skip the remaining stops or guards.
        cleanup_action('stop_fixture', lambda: stop_fixture(fixture))
        cleanup_action('stop_credential_fixture', lambda: stop_fixture(credential_fixture))
        if credential_fixture is not None:
            for pipe in (credential_fixture.stdin, credential_fixture.stdout):
                cleanup_action('close_fixture_pipe', pipe.close)
        cleanup_action('fixture_reaped', lambda: check('controller_fixture_reaped', all(
            p is None or p.poll() is not None for p in (fixture, credential_fixture))))
        for unit in created:
            cleanup_action('stop_'+unit, lambda unit=unit: subprocess.run(
                ['/usr/bin/systemctl', 'stop', unit], capture_output=True, timeout=10))
        cleanup_action('research_units', lambda: check('research_units_stopped', all(
                subprocess.run(['/usr/bin/systemctl', 'is-active', unit], capture_output=True,
                               text=True, timeout=5).stdout.strip() not in ('active', 'activating', 'deactivating')
                for unit in created)))
        cleanup_action('product_units', lambda: check('product_sources_and_viewer_stopped', status.inactive(units)))
        cleanup_action('retained', lambda: check('retained_configuration_keys_choices_records_unchanged',
                  retained == status.hashes('/etc/hids', '/var/lib/hids')))
        cleanup_action('fixed_baseline', lambda: check('fixed_original_and_audit_policy_preserved', original == lab.preserved()))

        def verify_snapshot():
            dev.verify(ROOT, args.expected_manifest)
            check('source_snapshot_unchanged', True)

        cleanup_action('snapshot', verify_snapshot)
        report['cleanup_errors'] = cleanup_errors
        save()
        print(json.dumps(dict(report=str(work/'report.json'), result=report['result'],
                              checks=report['checks'], runs=report['runs'])), flush=True)
        os.close(lock)
    assert report['result'] == 'passed', 'controlled research failed; private receipt retained'


if __name__ == '__main__':
    main()
