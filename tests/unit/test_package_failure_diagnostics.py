import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

SCRIPT=Path(__file__).resolve().parents[1]/'integration/development_package_ubuntu.py'
spec=importlib.util.spec_from_file_location('package_acceptance_diagnostics',SCRIPT)
lab=importlib.util.module_from_spec(spec);spec.loader.exec_module(lab)


class PackageFailureDiagnostics(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name).resolve()

    def tearDown(self):self.temp.cleanup()

    def write(self,name,value):
        p=self.root/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(value);return p

    def test_failed_lookup_retains_initial_output_and_selected_metadata_only(self):
        self.write('etc/passwd','private-person:x:1234:1234:PRIVATE_PROFILE:/home/private:/bin/sh\nhids-process:x:900:900::/nonexistent:/usr/sbin/nologin\n')
        self.write('etc/nsswitch.conf','passwd: files systemd sss # PRIVATE_COMMENT\ngroup: files\nhosts: PRIVATE_HOST\n')
        self.write('var/lib/dpkg/status','Package: unrelated\nStatus: PRIVATE_PACKAGE\n\nPackage: hids-development\nStatus: install ok installed\nVersion: fixture\nDescription: PRIVATE_DESCRIPTION\n')
        self.write('var/lib/dpkg/info/hids-development.postinst','PRIVATE_SCRIPT_CONTENT')
        first=subprocess.CompletedProcess(['/usr/bin/dpkg','-i','/input.deb'],0,'initial install output','initial install warning')
        before={str(p):p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        value=lab.package_failure_diagnostics(KeyError('hids-ingest'),first,root=self.root)
        self.assertEqual(value['initial_install']['stdout_tail'],'initial install output')
        self.assertEqual(value['local_roles_present'],{'hids-ingest':False,'hids-process':True,'hids-journal':False})
        self.assertEqual(value['package_status'],{'Status':'install ok installed','Version':'fixture'})
        self.assertEqual(value['postinst_kind'],'regular')
        self.assertEqual(value['nss_lookup_config'],['passwd: files systemd sss','group: files'])
        self.assertNotIn('PRIVATE_',json.dumps(value));self.assertNotIn('private-person',json.dumps(value))
        self.assertEqual(before,{str(p):p.read_bytes() for p in self.root.rglob('*') if p.is_file()})

    def test_initial_dpkg_error_preserves_both_streams_when_assignment_failed(self):
        error=subprocess.CalledProcessError(2,['/usr/bin/dpkg','-i','/input.deb'],output=b'initial failed stdout',stderr=b'initial failed stderr')
        value=lab.package_failure_diagnostics(error,root=self.root)
        self.assertEqual(value['initial_install']['stdout_tail'],'initial failed stdout')
        self.assertEqual(value['initial_install']['stderr_tail'],'initial failed stderr')
        self.assertEqual(value['initial_install']['returncode'],2)

    def test_unrelated_command_output_is_not_collected(self):
        error=subprocess.CalledProcessError(1,['unrelated-helper'],output='PRIVATE_OUTPUT',stderr='PRIVATE_ERROR')
        value=lab.package_failure_diagnostics(error,root=self.root)
        self.assertNotIn('initial_install',value);self.assertNotIn('PRIVATE_',json.dumps(value))

    def test_streams_are_bounded_and_none_is_safe(self):
        first=subprocess.CompletedProcess([],0,'x'*9000,None)
        value=lab.package_failure_diagnostics(KeyError(),first,root=self.root)['initial_install']
        self.assertEqual(value['stdout_tail'],'x'*4096);self.assertTrue(value['stdout_truncated'])
        self.assertEqual(value['stderr_tail'],'');self.assertFalse(value['stderr_truncated'])

    def test_symlinked_metadata_is_not_read_and_missing_files_are_reported(self):
        secret=self.write('secret','PRIVATE_CONTENT')
        p=self.root/'etc/passwd';p.parent.mkdir();p.symlink_to(secret)
        q=self.root/'var/lib/dpkg/info/hids-development.postinst';q.parent.mkdir(parents=True);q.symlink_to(secret)
        value=lab.package_failure_diagnostics(KeyError(),root=self.root)
        self.assertEqual(value['etc/passwd_error_type'],'ValueError')
        self.assertEqual(value['postinst_kind'],'symlink');self.assertNotIn('PRIVATE_',json.dumps(value))
        self.assertEqual(value['etc/nsswitch.conf_error_type'],'FileNotFoundError')

    def test_oversized_metadata_refused(self):
        self.write('etc/passwd','x'*65537)
        value=lab.package_failure_diagnostics(KeyError(),root=self.root)
        self.assertEqual(value['etc/passwd_error_type'],'ValueError')

    def test_diagnostic_error_keeps_original_failed_result(self):
        report={'result':'running','checks':{'first_stage':True}}
        with patch.object(lab,'package_failure_diagnostics',side_effect=OSError('fixture')):
            lab.record_package_failure(report,KeyError('fixture'),None)
        self.assertEqual(report,{'result':'failed','checks':{'first_stage':True},'error_type':'KeyError','diagnostic_error_type':'OSError'})


if __name__=='__main__':unittest.main()
