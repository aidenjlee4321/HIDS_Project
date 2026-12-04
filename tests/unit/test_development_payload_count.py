"""Check data-archive counts without weakening the staging content audit."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'scripts'))
from build_development_deb import audit_stage


class PayloadCountTests(unittest.TestCase):
    def stage(self, root):
        for name in ('usr/bin/hids-menu', 'usr/share/doc/hids-development/LICENSE',
                     'DEBIAN/control', 'DEBIAN/preinst', 'DEBIAN/postinst', 'DEBIAN/prerm'):
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('fixture\n')
        link = root / 'opt/hids-dashboard/venv/bin/python3'
        link.parent.mkdir(parents=True)
        link.symlink_to('/usr/bin/python3')

    def test_control_files_and_python_link_are_not_regular_payload_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.stage(root)
            self.assertEqual(audit_stage(root), 2)

    def test_control_files_still_receive_private_key_audit(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.stage(root)
            (root / 'DEBIAN/preinst').write_text('-----BEGIN PRIVATE KEY-----')
            with self.assertRaises(ValueError):
                audit_stage(root)

    def test_unexpected_link_in_control_directory_is_refused(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.stage(root)
            (root / 'DEBIAN/unexpected').symlink_to('/usr/bin/python3')
            with self.assertRaises(ValueError):
                audit_stage(root)


if __name__ == '__main__':
    unittest.main()
