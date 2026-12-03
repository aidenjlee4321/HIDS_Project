"""Casebooks fail on drift and never execute lab actions."""
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import tarfile
import unittest
from unittest.mock import patch
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'scripts'))
import dev
spec = importlib.util.spec_from_file_location('observation_lab', ROOT / 'packaging/observation_lab.py')
lab = importlib.util.module_from_spec(spec); spec.loader.exec_module(lab)


class CasebookTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='hids-lab-plan.')
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name).resolve()
        repo = self.base / 'repo'; repo.mkdir()
        pack = json.loads((ROOT / 'packaging/observation-scenarios.json').read_text())
        files = {c['driver']: '# inert unit-test driver\n' for c in pack['cases']}
        files[pack['installation']['driver']] = '# inert installation driver\n'
        files.update({'api/requirements-pilot.txt': 'example_lib==1.0\n', 'frontend/package-lock.json': '{}\n',
            'tests/integration/observation_installed_browser.py': '# inert browser worker\n'})
        for name, data in files.items():
            p = repo / name; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(data)
        self.source, self.manifest, _ = dev.create_snapshot(repo, self.base / 'state')
        self.repo = repo
        self.package = self.base / 'candidate.deb'; self.package.write_bytes(b'unit package placeholder')
        self.previous = self.base / 'previous.deb'; self.previous.write_bytes(b'unit old placeholder')
        self.fixture = self.base / ('hids-reliability-owned-' + 'a'*32); self.fixture.write_bytes(b'fixture placeholder')
        self.provenance = self.base / 'provenance.json'
        self.provenance.write_text(json.dumps(dict(package_version='0.1.0~dev20261203.85', source_manifest=self.manifest,
            frontend_lock_sha256=dev.sha(self.source / 'frontend/package-lock.json'), runtime={'example-lib': {'version': '1.0'}})))
        self.embedded = json.loads(self.provenance.read_text())
        reader = patch.object(lab, 'package_provenance', side_effect=lambda path: self.embedded)
        reader.start(); self.addCleanup(reader.stop)
        self.assets = self.base / 'assets'; self.assets.mkdir(); (self.assets / 'index.html').write_text('inert assets')
        self.args = dict(source=self.source, manifest=self.manifest, artifact_source=self.source, artifact_manifest=self.manifest,
            package=self.package, package_sha=dev.sha(self.package), version='0.1.0~dev20261203.85',
            previous=self.previous, previous_sha=dev.sha(self.previous), provenance=self.provenance,
            fixture=self.fixture, fixture_sha=dev.sha(self.fixture), assets=self.assets, setup_assets=self.assets)
        self.parent_patch = patch.object(lab, 'FIXTURE_PARENT', self.base); self.parent_patch.start(); self.addCleanup(self.parent_patch.stop)

    def save_plan(self):
        plan = lab.make_plan(**self.args); p = self.base / 'plan.json'; p.write_bytes(dev.json_bytes(plan))
        return p, dev.sha(p), plan

    def test_round_trip_and_explicit_quiet_only_command(self):
        p, digest, plan = self.save_plan()
        self.assertEqual(lab.verify_plan(p, digest), plan)
        quiet = next(c for c in plan['cases'] if c['id'] == 'quiet')
        self.assertEqual(quiet['argv'][-2:], ['--scenario', 'quiet'])
        self.assertEqual(plan['runtime_versions'], {'example-lib': '1.0'})
        self.assertIn('not a passing receipt', plan['limitation'])

    def test_artifact_drift_is_refused(self):
        p, digest, _ = self.save_plan(); self.package.write_bytes(b'changed')
        with self.assertRaises(ValueError): lab.verify_plan(p, digest)

    def test_asset_drift_is_refused(self):
        p, digest, _ = self.save_plan(); (self.assets / 'added.js').write_text('changed')
        with self.assertRaises(ValueError): lab.verify_plan(p, digest)

    def test_changed_commands_even_with_new_plan_digest_are_refused(self):
        p, _, plan = self.save_plan(); plan['cases'][1]['argv'][-1] = 'burst'; p.write_bytes(dev.json_bytes(plan))
        with self.assertRaises(ValueError): lab.verify_plan(p, dev.sha(p))

    def test_scenario_name_cannot_be_remapped_to_another_driver(self):
        read = dev.read_json
        def changed_pack(path):
            value = read(path)
            if Path(path).name == 'observation-scenarios.json':
                value['cases'][1]['driver'] = value['cases'][0]['driver']
            return value
        with patch.object(dev, 'read_json', side_effect=changed_pack):
            with self.assertRaisesRegex(ValueError, 'driver mapping changed'):
                lab.make_plan(**self.args)

    def test_source_tamper_is_refused(self):
        (self.source / 'frontend/package-lock.json').write_text('changed')
        with self.assertRaises(dev.WorkflowError): lab.make_plan(**self.args)

    def test_new_product_file_between_verified_sources_is_refused(self):
        (self.repo / 'api/new.py').write_text('# new product input\n')
        source, digest, _ = dev.create_snapshot(self.repo, self.base / 'state')
        with self.assertRaisesRegex(ValueError, 'product inputs differ'):
            lab.make_plan(**dict(self.args, source=source, manifest=digest))

    def test_missing_product_file_between_verified_sources_is_refused(self):
        (self.repo / 'api/requirements-pilot.txt').unlink()
        source, digest, _ = dev.create_snapshot(self.repo, self.base / 'state')
        with self.assertRaisesRegex(ValueError, 'product inputs differ'):
            lab.make_plan(**dict(self.args, source=source, manifest=digest))

    def test_provenance_source_or_runtime_drift_is_refused(self):
        for key, value in (('source_manifest', '0'*64), ('runtime', {'example-lib': {'version': '2.0'}})):
            original = self.provenance.read_bytes(); data = json.loads(original); data[key] = value
            self.provenance.write_text(json.dumps(data))
            with self.assertRaises(ValueError): lab.make_plan(**self.args)
            self.provenance.write_bytes(original)

    def test_external_provenance_must_match_pinned_package_metadata(self):
        self.embedded = dict(self.embedded, binary_sha256='0'*64)
        with self.assertRaisesRegex(ValueError, 'differs from pinned package metadata'):
            lab.make_plan(**self.args)

    def test_symlink_input_is_refused(self):
        alias = self.base / 'alias.deb'; alias.symlink_to(self.package)
        with self.assertRaises(ValueError): lab.make_plan(**dict(self.args, package=alias))

    def test_duplicate_json_keys_and_wrong_external_pin_are_refused(self):
        p, digest, _ = self.save_plan()
        with self.assertRaises(ValueError): lab.verify_plan(p, '0'*64)
        p.write_text('{"format":1,"format":2}')
        with self.assertRaises(dev.WorkflowError): lab.verify_plan(p, dev.sha(p))

    def test_prepare_does_not_replace_existing_output(self):
        with patch.object(sys, 'argv', ['observation_lab.py', 'prepare', *[x for k, v in self.args.items() for x in ('--'+k.replace('_', '-'), str(v))], '--output', str(self.base)]):
            with self.assertRaisesRegex(ValueError, 'already exists'): lab.main()

    def test_prepare_writes_only_private_casebook_files(self):
        output = self.base / 'new-casebook'
        with patch.object(sys, 'argv', ['observation_lab.py', 'prepare', *[x for k, v in self.args.items() for x in ('--'+k.replace('_', '-'), str(v))], '--output', str(output)]):
            self.assertEqual(lab.main(), 0)
        self.assertEqual({p.name for p in output.iterdir()}, {'plan.json', 'plan.sha256'})
        self.assertEqual(output.stat().st_mode & 0o777, 0o700)
        for p in output.iterdir(): self.assertEqual(p.stat().st_mode & 0o777, 0o600)
        lab.verify_plan(output / 'plan.json', (output / 'plan.sha256').read_text().strip())

    def test_prepare_refuses_output_inside_source(self):
        with patch.object(sys, 'argv', ['observation_lab.py', 'prepare', *[x for k, v in self.args.items() for x in ('--'+k.replace('_', '-'), str(v))], '--output', str(self.source / 'outputs')]):
            with self.assertRaisesRegex(ValueError, 'outside source'): lab.main()


class ArchiveTests(unittest.TestCase):
    def archive(self, entries):
        data = io.BytesIO()
        with tarfile.open(fileobj=data, mode='w') as archive:
            for name, body, kind in entries:
                member = tarfile.TarInfo(name); member.size = len(body); member.type = kind
                archive.addfile(member, io.BytesIO(body))
        return data.getvalue()

    def test_metadata_is_read_without_extracting_paths(self):
        data = self.archive([('usr/share/doc/hids-development/BUILD_INPUTS.json', b'{"version":1}', tarfile.REGTYPE)])
        self.assertEqual(lab.embedded_provenance(data), {'version': 1})

    def test_duplicate_or_nonregular_metadata_is_refused(self):
        item = ('usr/share/doc/hids-development/BUILD_INPUTS.json', b'{}', tarfile.REGTYPE)
        with self.assertRaises(ValueError): lab.embedded_provenance(self.archive([item, item]))
        with self.assertRaises(ValueError): lab.embedded_provenance(self.archive([(item[0], b'', tarfile.SYMTYPE)]))

    def test_many_small_members_cannot_bypass_byte_bound(self):
        data = self.archive([(str(n), b'', tarfile.REGTYPE) for n in range(4097)])
        self.assertLess(len(data), 3*1024*1024)
        with self.assertRaisesRegex(ValueError, 'member limit'):
            lab.embedded_provenance(data)


if __name__ == '__main__': unittest.main()
