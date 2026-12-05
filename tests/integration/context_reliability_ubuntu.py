"""Bounded reliability matrix on the identity-pinned disposable R-04 VM ONLY.

Reports are aggregate counts/timings, not records, PIDs or executable values.
Optional sampling may degrade; lifecycle delivery, revocation and preservation
are gates. No product overrides, changed deadlines or original-workload access.
"""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import pwd
import re
import select
import signal
import sqlite3
import stat
import subprocess
import sys
import tempfile
import time
import traceback

OUTER = '46330e53-4a53-4a94-b9d4-0adefd192ab7'
CORE = ('hids-process-runtime.service', 'hids-process-collector.service',
        'hids-process-backend.service', 'hids-process-backend.socket')
OPTIONAL = ('hids-context-reader.service', 'hids-context-backend.service',
            'hids-context-requests.socket', 'hids-context-reader.socket')
POLICY = ('/etc/systemd/journald.conf', '/etc/systemd/journald.conf.d', '/etc/audit', '/etc/pam.d')
MATRIX = ('quiet', 'rapid_exit', 'burst', 'repeated_exec', 'cpu_pressure',
          'io_pressure', 'reader_crash', 'expiry', 'fresh_recovery', 'fresh_context_recovery')


def hashes(names):
    values = {}
    for name in names:
        root = Path(name)
        files = [root] if root.is_file() else root.rglob('*') if root.is_dir() else []
        for path in files:
            if path.is_file() and not path.is_symlink():
                values[str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
    return values


def distribution(values):
    values = sorted(values)
    if not values:
        return dict(count=0, min_ns=None, median_ns=None, max_ns=None)
    return dict(count=len(values), min_ns=values[0], median_ns=values[len(values)//2], max_ns=values[-1])


def rows(kind, activation=None):
    path, table = (('/var/lib/hids/process-context/store.sqlite', 'context_samples') if kind == 'context'
                   else ('/var/lib/hids/process/store.sqlite', 'process_events'))
    db = sqlite3.connect(Path(path).as_uri()+'?mode=ro', uri=True, timeout=.05)
    try:
        db.execute('PRAGMA query_only=ON'); db.execute('PRAGMA trusted_schema=OFF')
        count = db.execute('SELECT count(*) FROM '+table).fetchone()[0]
        assert count <= 10000
        query = 'SELECT envelope FROM '+table
        records = db.execute(query if activation is None else query+' WHERE activation_id=?',
                             () if activation is None else (activation,)).fetchall()
        return [json.loads(record[0]) for record in records]
    finally:
        db.close()


def store_capacity(kind, *, path=None):
    """Read page budgets without changing persistent settings or creating a store."""
    from engine.database import context_store, process_store
    settings = {
        'context': ('/var/lib/hids/process-context/store.sqlite', context_store.MAX_PAGES, context_store.MAX_ROWS),
        'process': ('/var/lib/hids/process/store.sqlite', process_store.MAX_PAGES, process_store.MAX_EVENTS),
    }
    fixed, page_limit, row_limit = settings[kind]
    target = Path(fixed if path is None else path)
    db = sqlite3.connect(target.as_uri()+'?mode=ro', uri=True, timeout=.05)
    try:
        db.execute('PRAGMA query_only=ON'); db.execute('PRAGMA trusted_schema=OFF')
        size = db.execute('PRAGMA page_size').fetchone()[0]
        pages = db.execute('PRAGMA page_count').fetchone()[0]
        free = db.execute('PRAGMA freelist_count').fetchone()[0]
        assert size == 4096 and 0 <= free <= pages <= page_limit
        return dict(page_size=size, page_count=pages, freelist_count=free,
                    page_limit=page_limit, available_pages=page_limit-pages+free,
                    row_limit=row_limit)
    finally:
        db.close()


def capacity_headroom(initial_rows, capacity, scenario_count):
    # The row reserve is a planning estimate. Positive page headroom only rules
    # out an already exhausted page budget; neither check guarantees a run fits.
    return all(initial_rows[kind]+512*(scenario_count+1) <= capacity[kind]['row_limit']
               and capacity[kind]['available_pages'] > 0 for kind in ('context', 'process'))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--nonce', required=True)
    parser.add_argument('--package-version', required=True)
    parser.add_argument('--fixture', type=Path, required=True)
    parser.add_argument('--fixture-sha256', required=True)
    parser.add_argument('--scenario', action='append', choices=MATRIX,
                        help='Explicit bounded subset; omitted means the complete matrix')
    args = parser.parse_args()
    matrix = tuple(args.scenario) if args.scenario else MATRIX
    assert len(matrix) <= len(MATRIX) and len(set(matrix)) == len(matrix)
    assert os.getuid() == os.geteuid() == 0
    assert Path('/etc/hids-lab-fixture-id').read_text().strip() == args.nonce
    assert Path('/sys/class/dmi/id/product_uuid').read_text().strip().lower() == args.nonce != OUTER
    assert subprocess.check_output(['dpkg-query', '-W', '-f=${Version}', 'hids-development'], text=True) == args.package_version
    assert not subprocess.check_output(['dpkg', '--verify', 'hids-development'], text=True).strip()
    info = args.fixture.lstat()
    assert args.fixture.parent == Path('/opt') and args.fixture.name.startswith('hids-reliability-owned-')
    assert args.fixture.resolve() == args.fixture and stat.S_ISREG(info.st_mode)
    assert info.st_uid == 0 and info.st_nlink == 1 and stat.S_IMODE(info.st_mode) == 0o755
    assert hashlib.sha256(args.fixture.read_bytes()).hexdigest() == args.fixture_sha256
    sys.path[:0] = ['/opt/hids-dashboard/code', str(Path(__file__).parent)]
    from context_ubuntu_guest import terminal, props, inactive
    from engine.ingestion import context_contract as contract, context_control as control
    from engine.ingestion import context_metadata as metadata, process_control as lifecycle
    from api.setup_store import root_store
    from api.setup_contract import selection_record
    work = Path(tempfile.mkdtemp(prefix='hids-context-reliability.', dir='/opt')); work.chmod(0o700)
    report = dict(result='running', package_version=args.package_version, checks={}, scenarios=[],
                  matrix=list(matrix), fixture_sha256=args.fixture_sha256,
                  scope='controlled best-effort sampling; not continuous or lossless capture')
    def save():
        (work/'report.json').write_text(json.dumps(report, indent=2))
    def check(name, value):
        report['checks'][name] = bool(value); save(); assert value, name
    policy = hashes(POLICY)
    identity = hashes(('/etc/hids', '/var/lib/hids/install.json'))
    selection_before = root_store().load()
    (work/'identity-before.json').write_text(json.dumps(identity, indent=2))
    previous = {kind: {contract.c.dump(v) for v in rows(kind)} for kind in ('context', 'process')}
    report['initial_rows'] = {kind: len(values) for kind, values in previous.items()}
    active = False; fixture = None; load = None
    def launch_fixture(label, *, append=False):
        role = pwd.getpwnam('hids-process')
        io = os.open(work/(label+'.io'), os.O_RDWR|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|(os.O_APPEND if append else 0), 0o600)
        try:
            os.fchown(io, role.pw_uid, role.pw_gid); os.ftruncate(io, 8*1024*1024)
            with (work/(label+'.stderr')).open('x') as err:
                child = subprocess.Popen(lifecycle.role_command(role, args.fixture, '--io-fd', str(io)),
                    stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=err, text=True,
                    pass_fds=(io,), start_new_session=True)
        finally:
            os.close(io)
        assert select.select([child.stdout], [], [], 5)[0] and child.stdout.readline(256).strip() == 'ready'
        status = dict(line.split(':', 1) for line in Path('/proc/'+str(child.pid)+'/status').read_text().splitlines() if ':' in line)
        assert all(int(v) == role.pw_uid for v in status['Uid'].split())
        assert status['NoNewPrivs'].strip() == '1'
        assert all(int(status[k], 16) == 0 for k in ('CapInh', 'CapPrm', 'CapEff', 'CapBnd', 'CapAmb'))
        return child
    def command(child, value):
        assert child is not None and child.poll() is None
        child.stdin.write(value+'\n'); child.stdin.flush()
        assert select.select([child.stdout], [], [], 10)[0], 'fixture_response_timeout'
        response = child.stdout.readline(1024)
        result = json.loads(response)
        assert type(result) is list and len(result) <= 12 and all(type(v) is int and v > 0 for v in result)
        return result
    def finish(child):
        if child is None: return
        if child.poll() is None:
            command(child, 'clear'); child.stdin.write('quit\n'); child.stdin.flush(); child.stdin.close()
            assert child.wait(timeout=5) == 0
        else:
            assert child.returncode == 0
    def start(optional=True):
        nonlocal active
        active = True
        terminal(work, 'start-process-context' if optional else 'start-process', ['SAMPLE CONTEXT', 'START'] if optional else ['START'])
        deadline = time.monotonic()+20
        while time.monotonic() < deadline:
            state = json.loads(lifecycle.trusted(lifecycle.STATUS, 4096, 0o600))
            if state['state'] == 'initialized_delivery_unproven': break
            assert state['state'] not in ('failed', 'stopped')
            time.sleep(.1)
        else: raise TimeoutError('lifecycle_initialization')
        if not optional: return state['activation'], None
        scope = control.status()['source']; assert scope['lifecycle_activation_id'] == state['activation']
        # No subprocess polling while the initial optional request backlog drains.
        deadline = time.monotonic()+10
        while time.monotonic() < deadline:
            try:
                value = metadata.read_diagnostics(pwd.getpwnam('hids-ingest').pw_gid)
                if value['source'] == scope and value['state'] == 'running' and value['pending'] == 0:
                    return state['activation'], scope
                if value['source'] == scope and value['state'] == 'failed':
                    return state['activation'], scope
            except (OSError, ValueError): pass
            time.sleep(.1)
        return state['activation'], scope
    def resources():
        text = subprocess.check_output(['systemctl', 'show', 'hids-context.slice',
            '--property=ControlGroup,MemoryPeak,MemoryMax,TasksMax,CPUQuotaPerSecUSec,CPUQuotaPeriodUSec'], text=True)
        value = dict(line.split('=', 1) for line in text.splitlines())
        assert value['MemoryMax'] == str(128*1024*1024) and value['TasksMax'] == '8'
        assert value['CPUQuotaPerSecUSec'] == '500ms' and value['CPUQuotaPeriodUSec'] == '2ms'
        group = Path('/sys/fs/cgroup')/value['ControlGroup'].lstrip('/')
        result = dict(memory_peak_bytes=int(value['MemoryPeak']), cpu_max=(group/'cpu.max').read_text().strip())
        assert result['cpu_max'].split() == ['1000', '2000']
        for name in ('memory.events', 'cpu.stat'):
            result[name] = {k: int(v) for k, v in (line.split() for line in (group/name).read_text().splitlines())}
        assert result['memory_peak_bytes'] <= 128*1024*1024
        assert result['memory.events']['oom'] == result['memory.events']['oom_kill'] == 0
        return result
    def preserved_identity():
        after = hashes(('/etc/hids', '/var/lib/hids/install.json'))
        assert all(after.get(name) == value for name, value in identity.items())
        added = set(after)-set(identity)
        # Every explicit START saves one new immutable choice revision. Preserve
        # old bytes and validate only these expected additions, never delete or
        # rewrite choice history to make an equality assertion pass.
        for name in added:
            assert re.fullmatch(r'/etc/hids/setup/selection-[0-9]{4}\.json', name)
            value = selection_record(json.loads(Path(name).read_text()))
            assert value['selected'] == ['proc_lifecycle'] and value['revision'] > selection_before['revision']
        current = root_store().load()
        assert current['revision']-selection_before['revision'] == len(added)
        assert len(added) <= len(matrix)
        return True
    try:
        check('initial_sources_viewer_stopped', inactive((*CORE, *OPTIONAL, 'hids-dashboard.service')))
        # Check both independent budgets before creating fixtures or authorizing
        # a source. The page limit can be reached before the row limit.
        report['store_capacity'] = {kind: store_capacity(kind) for kind in previous}
        check('store_capacity_headroom', capacity_headroom(report['initial_rows'], report['store_capacity'], len(matrix)))
        for name, value, append in (('oversized_command', 'x'*512, False),
                                    ('too_many_children', 'hold 13', False),
                                    ('append_io_descriptor', 'io 1', True)):
            fixture = launch_fixture('refuse-'+name, append=append)
            fixture.stdin.write(value+'\n'); fixture.stdin.flush(); fixture.stdin.close()
            check(name+'_refused', fixture.wait(timeout=5) == 2)
            check(name+'_file_stays_bounded', (work/('refuse-'+name+'.io')).stat().st_size == 8*1024*1024)
            fixture = None
        fixture = launch_fixture('refuse-io-release')
        pressure_pid, = command(fixture, 'io 1')
        pressure_fd = os.pidfd_open(pressure_pid)
        try:
            fixture.stdin.write('release\n'); fixture.stdin.flush(); fixture.stdin.close()
            check('unsupported_io_release_refused', fixture.wait(timeout=5) == 2)
            check('unsupported_io_release_reaps_pressure_child', bool(select.select([pressure_fd], [], [], 1)[0]))
            check('unsupported_io_release_file_stays_bounded', (work/'refuse-io-release.io').stat().st_size == 8*1024*1024)
        finally:
            os.close(pressure_fd)
        fixture = None
        for name in matrix:
            case = dict(name=name, checks={}, observations={}); report['scenarios'].append(case); save()
            fixture = launch_fixture(name)
            if name in ('cpu_pressure', 'io_pressure'):
                load = launch_fixture(name+'-load'); command(load, ('cpu' if name == 'cpu_pressure' else 'io')+' 1')
            activation, scope = start(optional=name != 'fresh_recovery')
            if scope is not None:
                case['resources_before_workload'] = resources()
            started_ns = time.monotonic_ns()
            if name == 'reader_crash':
                value = props(OPTIONAL[0]); fd = os.pidfd_open(int(value['MainPID']))
                try:
                    assert props(OPTIONAL[0]) == value
                    signal.pidfd_send_signal(fd, signal.SIGKILL)
                finally: os.close(fd)
            elif name == 'expiry':
                # Shorten ONLY this freshly owned pair of grants; never extend consent.
                for slot in control.NAMES:
                    path = control.RUNTIME/slot; value = control.trusted(path)
                    assert value['source'] == scope
                    value['expires_ns'] = str(time.monotonic_ns()+500_000_000)
                    tmp = path.with_name(path.name+'.lab-expiry')
                    lifecycle.write_new(tmp, value, 0o444); os.replace(tmp, path)
                time.sleep(.6)
            if name in ('reader_crash', 'expiry'):
                deadline = time.monotonic()+10
                while time.monotonic() < deadline:
                    current = control.status()
                    if current.get('stop_confirmed') is True and current.get('state') == 'stopped': break
                    time.sleep(.1)
                assert current.get('stop_confirmed') is True and inactive(OPTIONAL)
                case['checks']['optional_failure_revoked_without_core_failure'] = all(props(unit)['ActiveState'] == 'active' for unit in CORE)
            if name == 'fresh_recovery':
                case['checks']['ordinary_start_does_not_reuse_consent'] = inactive(OPTIONAL) and not any(os.path.lexists(control.RUNTIME/v) for v in (*control.NAMES, 'producer.json'))
            target = command(fixture, ('rapid 12' if name == 'rapid_exit' else 'hold 12' if name == 'burst' else 'repeat 1' if name == 'repeated_exec' else 'hold 1'))
            if name not in ('rapid_exit', 'repeated_exec'):
                time.sleep(.8); command(fixture, 'release')
            else: time.sleep(1.5)
            time.sleep(.8); command(fixture, 'clear')
            deadline = time.monotonic()+10
            while time.monotonic() < deadline:
                events = [v for v in rows('process', activation) if v['native']['tgid'] in target]
                if all({'fork', 'exec', 'exit'} <= {v['normalized']['event']['action'] for v in events if v['native']['tgid'] == pid} for pid in target): break
                time.sleep(.1)
            case['checks']['all_owned_lifecycle_actions_stored'] = all({'fork', 'exec', 'exit'} <= {v['normalized']['event']['action'] for v in events if v['native']['tgid'] == pid} for pid in target)
            if name == 'repeated_exec':
                case['checks']['five_exec_transitions_retained'] = sum(v['normalized']['event']['action'] == 'exec' for v in events) == 5
            samples = [] if scope is None else [v for v in rows('context', scope['activation_id']) if v['cause']['pid'] in target]
            for value in samples: contract.validate(value, scope)
            event_ids = {v['event_id'] for v in events}
            case['checks']['samples_reference_this_intervals_owned_events'] = all(v['cause']['event_id'] in event_ids for v in samples)
            if name in ('reader_crash', 'expiry', 'fresh_recovery'):
                case['checks']['no_context_resampling_after_revocation_or_without_consent'] = not samples
            elif name in ('quiet', 'fresh_context_recovery'):
                case['checks']['quiet_owned_executable_sample_observed'] = any(v['fields']['executable']['state'] == 'observed' for v in samples)
            case['observations'] = dict(owned_targets=len(target), lifecycle_events=len(events),
                requested_lifecycle_actions=sum(v['normalized']['event']['action'] in ('fork', 'exec') for v in events),
                persisted_samples=len(samples), outcomes=dict(Counter(v['outcome'] for v in samples)),
                fields={field: dict(Counter(v['fields'][field]['state'] for v in samples)) for field in ('executable', 'real_uid', 'effective_uid')},
                queue_to_sample=distribution([int(v['timing']['begin_ns'])-int(v['timing']['queued_ns']) for v in samples]),
                native_sample=distribution([int(v['timing']['end_ns'])-int(v['timing']['begin_ns']) for v in samples]),
                elapsed_ns=time.monotonic_ns()-started_ns)
            if scope is not None:
                try: case['resources'] = resources()
                except FileNotFoundError:
                    # systemd removes an empty failed/stopped slice. Do not
                    # fabricate workload peaks from the earlier startup sample.
                    assert control.status().get('stop_confirmed') is True
                    case['resources'] = dict(available=False, reason='slice_removed_after_optional_stop')
            assert terminal(work, 'stop', ['STOP']).get('proc_lifecycle') == 'stopped'; active = False
            if scope is not None:
                state = control.status()
                assert state['source'] == scope and state['stop_confirmed'] is True
                case['optional_result'] = dict(state=state['state'], reason=state['reason'], backend_reason=state.get('backend_reason'), counts=state.get('counts'))
            case['checks']['confirmed_stop_removes_authority'] = inactive((*CORE, *OPTIONAL)) and not any(os.path.lexists(control.RUNTIME/v) for v in (*control.NAMES, 'producer.json', 'reader.sock', 'requests.sock'))
            finish(load); load = None; finish(fixture); fixture = None
            case['result'] = 'passed' if all(case['checks'].values()) else 'failed'; save()
            assert case['result'] == 'passed', name
        check('all_selected_scenarios_passed', len(report['scenarios']) == len(matrix) and all(v['result'] == 'passed' for v in report['scenarios']))
        report['result'] = 'passed'
    except BaseException as exc:
        report.update(result='failed', error_type=type(exc).__name__)
        (work/'failure.txt').write_text(traceback.format_exc())
    finally:
        for child in (load, fixture):
            try: finish(child)
            except Exception:
                report['checks']['fixture_cleanup'] = False; report['result'] = 'failed'
                if child is not None and child.poll() is None:
                    os.killpg(child.pid, signal.SIGTERM); child.wait(timeout=5)
        if active:
            try: terminal(work, 'stop', ['STOP'])
            except Exception: report['checks']['source_cleanup'] = False; report['result'] = 'failed'
        report['checks']['final_sources_stopped'] = inactive((*CORE, *OPTIONAL))
        for name, verify in (
            ('prior_rows_preserved', lambda: all(previous[k] <= {contract.c.dump(v) for v in rows(k)} for k in previous)),
            ('prior_guest_identity_keys_choice_bytes_preserved_only_expected_revisions_added', preserved_identity),
            ('os_logging_and_pam_unchanged', lambda: hashes(POLICY) == policy),
            ('installed_package_unchanged', lambda: not subprocess.check_output(['dpkg', '--verify', 'hids-development'], text=True).strip()),
        ):
            try: report['checks'][name] = bool(verify())
            except Exception: report['checks'][name] = False
        if not all(report['checks'].values()): report['result'] = 'failed'
        save()
    print(json.dumps(dict(report=str(work/'report.json'), **report)))
    return int(report['result'] != 'passed')


if __name__ == '__main__':
    os.umask(0o077)
    raise SystemExit(main())
