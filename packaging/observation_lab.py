#!/usr/bin/env python3
"""Prepare/verify a private, pinned lab casebook. Never execute its commands.

No VM connection, package installation, collection, credentials or Git operations.
The casebook is reproducibility metadata, not execution authorization/attestation.
"""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import selectors
import subprocess
import sys
import tarfile
import tempfile
import time
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import dev

GUEST = 'd09c0455-4680-43b2-8ce3-89606ad4673c'
FORMAT = 'hids.observation.lab-plan/1'
PROTECTED = ('api/', 'engine/', 'shared/', 'rules/', 'collector/', 'frontend/', 'packaging/')
FIXTURE_PARENT = Path('/opt')
DRIVERS = {
    'synthetic': 'tests/integration/investigation_browser_ubuntu.py',
    'quiet': 'tests/integration/context_reliability_ubuntu.py',
    'retained': 'tests/integration/observation_readability_ubuntu.py',
}


def require(value, message):
    if not value:
        raise ValueError(message)


def pinned(path, digest):
    path = Path(path)
    require(path.is_absolute() and path.resolve() == path, 'absolute non-symlink input required')
    require(re.fullmatch('[0-9a-f]{64}', digest) and dev.sha(path) == digest, 'input digest mismatch')
    return path


def file_input(path):
    path = Path(path)
    require(path.is_absolute() and path.resolve() == path, 'absolute non-symlink input required')
    return dict(path=str(path), sha256=dev.sha(path))


def package_provenance(package):
    """Read embedded metadata only; dpkg-deb runs no maintainer scripts.

    Drain under a time/byte ceiling before parsing. No archive member is written
    to disk and no package is installed. Unsupported/malformed inputs refuse.
    """
    data = bytearray(); deadline = time.monotonic() + 20
    with tempfile.TemporaryFile() as errors:
        child = subprocess.Popen(['/usr/bin/dpkg-deb', '--fsys-tarfile', str(package)],
            stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=errors)
        try:
            with selectors.DefaultSelector() as selector:
                selector.register(child.stdout, selectors.EVENT_READ)
                while True:
                    remaining = deadline - time.monotonic()
                    require(remaining > 0, 'package metadata reader timed out')
                    if not selector.select(min(1, remaining)):
                        continue
                    block = os.read(child.stdout.fileno(), 65536)
                    if not block:
                        break
                    data.extend(block)
                    require(len(data) <= 64*1024*1024, 'package archive exceeds metadata inspection bound')
            require(child.wait(timeout=2) == 0, 'package metadata reader failed')
        finally:
            if child.poll() is None:
                child.kill(); child.wait(timeout=2)
            child.stdout.close()
    return embedded_provenance(data)


def embedded_provenance(data):
    """Cap member bookkeeping as well as archive bytes; extract no disk paths."""
    require(len(data) <= 64*1024*1024, 'package archive exceeds metadata inspection bound')
    found = None
    with tarfile.open(fileobj=io.BytesIO(data), mode='r|') as archive:
        names = ('./usr/share/doc/hids-development/BUILD_INPUTS.json', 'usr/share/doc/hids-development/BUILD_INPUTS.json')
        for count, member in enumerate(archive, 1):
            require(count <= 4096, 'package archive member limit exceeded')
            if member.name not in names:
                continue
            require(found is None and member.isfile() and 0 < member.size <= 8*1024*1024,
                    'embedded provenance missing or ambiguous')
            found = json.loads(archive.extractfile(member).read(), object_pairs_hook=dev._pairs)
            require(type(found) is dict, 'embedded provenance is not an object')
    require(found is not None, 'embedded provenance missing')
    return found


def make_plan(source, manifest, artifact_source, artifact_manifest, package, package_sha,
              version, previous, previous_sha, provenance, fixture, fixture_sha,
              assets, setup_assets):
    source, artifact_source = Path(source), Path(artifact_source)
    for tree, digest in ((source, manifest), (artifact_source, artifact_manifest)):
        require(tree.is_absolute() and tree.resolve() == tree, 'absolute source required')
        dev.verify(tree, digest)
    current = dev.read_json(source / dev.MANIFEST)['files']
    old = dev.read_json(artifact_source / dev.MANIFEST)['files']
    # Tooling/docs may differ from the accepted artifact source. Product inputs
    # must match in BOTH directions, including added/deleted files.
    product = lambda names: {p: h for p, h in names.items()
        if p.startswith(PROTECTED) and not p.endswith('.md')
        and p not in ('packaging/observation_lab.py', 'packaging/observation-scenarios.json')}
    require(product(current) == product(old), 'product inputs differ from artifact source')
    package = pinned(package, package_sha)
    previous = pinned(previous, previous_sha)
    require(re.fullmatch(r'0\.1\.0~dev[0-9.]+', version), 'unsupported version label')
    provenance = Path(provenance)
    built = dev.read_json(provenance)
    require(package_provenance(package) == built, 'provenance differs from pinned package metadata')
    require(built['package_version'] == version and built['source_manifest'] == artifact_manifest,
            'build provenance does not name artifact inputs')
    require(built['frontend_lock_sha256'] == current['frontend/package-lock.json'], 'frontend lock mismatch')
    wanted = {k.lower().replace('_', '-'): v for k, v in
        (line.strip().split('==') for line in (source / 'api/requirements-pilot.txt').read_text().splitlines() if line.strip())}
    actual = {k: v['version'] for k, v in built['runtime'].items()}
    require(wanted == actual, 'runtime dependency versions differ')
    fixture = pinned(fixture, fixture_sha)
    require(fixture.parent == FIXTURE_PARENT and re.fullmatch(r'hids-reliability-owned-[0-9a-f]{32}', fixture.name),
            'only the approved reliability fixture path is supported')
    worker = source / 'tests/integration/observation_installed_browser.py'
    inputs = {name: file_input(path) for name, path in (
        ('package', package), ('previous_package', previous), ('build_provenance', provenance),
        ('fixture', fixture), ('installed_browser_worker', worker))}
    asset_inputs = {}
    for name, tree in (('assets', Path(assets)), ('setup_assets', Path(setup_assets))):
        require(tree.is_absolute() and tree.resolve() == tree, 'absolute asset directory required')
        leaves, _ = dev.tree(tree)
        require(leaves and len(leaves) <= 1024, 'invalid asset inventory')
        asset_inputs[name] = dict(path=str(tree), files={p: dev.sha(tree / p) for p in sorted(leaves)})
    pack = dev.read_json(Path(__file__).with_name('observation-scenarios.json'))
    require(pack['format'] == 'hids.observation.lab-scenarios/1' and pack['guest_uuid'] == GUEST
            and pack['platform'] == 'Ubuntu 26.04 arm64',
            'unsupported scenario pack')
    require([(v['id'], v['driver']) for v in pack['cases']] == list(DRIVERS.items()),
            'scenario driver mapping changed')
    installation = pack['installation']
    require(installation['host_uuid'] == '46330e53-4a53-4a94-b9d4-0adefd192ab7'
            and installation['driver'] == 'tests/integration/development_package_ubuntu.py'
            and installation['driver'] in current, 'installation host/driver mapping changed')
    cases = []
    for case in pack['cases']:
        name = case['id']; driver = source / case['driver']
        require(case['driver'] in current, 'driver missing from verified source')
        argv = ['/usr/bin/python3', '-I', '-B', str(driver)]
        if name in ('synthetic', 'quiet', 'retained'):
            argv += ['--nonce', GUEST]
        if name == 'synthetic':
            argv += ['--source', str(source), '--manifest', manifest, '--assets', str(assets), '--setup-assets', str(setup_assets)]
        elif name == 'quiet':
            argv += ['--package-version', version, '--fixture', str(fixture), '--fixture-sha256', fixture_sha, '--scenario', 'quiet']
        elif name == 'retained':
            argv += ['--version', version, '--browser-worker', str(worker), '--worker-sha256', inputs['installed_browser_worker']['sha256'], '--owned-executable', str(fixture)]
        else:
            raise ValueError('unknown scenario')
        cases.append(dict(case, driver_sha256=current[case['driver']], argv=argv))
    return dict(format=FORMAT, guest_uuid=GUEST, platform=pack['platform'], package_version=version,
        workflow=file_input(Path(__file__).absolute()), scenario_pack=file_input(Path(__file__).with_name('observation-scenarios.json').absolute()),
        source=dict(path=str(source), sha256=manifest), artifact_source=dict(path=str(artifact_source), sha256=artifact_manifest),
        inputs=inputs, assets=asset_inputs, runtime_versions=actual, cases=cases,
        separate_installation_gates=dict(installation, driver_sha256=current[installation['driver']]),
        limitation='A verified casebook is not a passing receipt or permission to run. No lab cases are executed by this tool.')


def verify_plan(path, digest):
    plan = dev.read_json(pinned(path, digest))
    require(plan['format'] == FORMAT and plan['guest_uuid'] == GUEST, 'unsupported lab plan')
    inputs = plan['inputs']
    for item in inputs.values():
        pinned(item['path'], item['sha256'])
    fresh = make_plan(plan['source']['path'], plan['source']['sha256'],
        plan['artifact_source']['path'], plan['artifact_source']['sha256'],
        inputs['package']['path'], inputs['package']['sha256'], plan['package_version'],
        inputs['previous_package']['path'], inputs['previous_package']['sha256'],
        inputs['build_provenance']['path'], inputs['fixture']['path'], inputs['fixture']['sha256'],
        plan['assets']['assets']['path'], plan['assets']['setup_assets']['path'])
    require(fresh == plan, 'plan, tooling or assets changed')
    return plan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='operation', required=True)
    create = commands.add_parser('prepare')
    for name in ('source', 'manifest', 'artifact-source', 'artifact-manifest', 'package', 'package-sha',
                 'version', 'previous', 'previous-sha', 'provenance', 'fixture', 'fixture-sha', 'assets', 'setup-assets', 'output'):
        create.add_argument('--' + name, required=True)
    verify = commands.add_parser('verify'); verify.add_argument('--plan', required=True); verify.add_argument('--sha256', required=True)
    args = vars(parser.parse_args()); operation = args.pop('operation')
    if operation == 'verify':
        value = verify_plan(args['plan'], args['sha256'])
        print(json.dumps(dict(result='verified_inputs_only', cases=[v['id'] for v in value['cases']], executed=False)))
    else:
        output = Path(args.pop('output')).absolute()
        require(not output.exists() and not output.is_symlink(), 'output already exists')
        require(all(output != Path(args[k]) and Path(args[k]) not in output.parents
                    for k in ('source', 'artifact_source')), 'output must be outside source trees')
        value = make_plan(**args)
        raw = dev.json_bytes(value)
        # Reuse the established private-output policy; no permission repair.
        dev.private_dir(output.parent)
        output.mkdir(mode=0o700)
        dev.write_new(output / 'plan.json', raw, private=True)
        digest = hashlib.sha256(raw).hexdigest()
        dev.write_new(output / 'plan.sha256', (digest + '\n').encode(), private=True)
        print(json.dumps(dict(plan=str(output / 'plan.json'), sha256=digest, executed=False)))
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (ValueError, OSError, KeyError, TypeError, dev.WorkflowError, tarfile.TarError, subprocess.TimeoutExpired) as exc:
        print('Lab plan refused: ' + str(exc), file=sys.stderr)
        raise SystemExit(1)
