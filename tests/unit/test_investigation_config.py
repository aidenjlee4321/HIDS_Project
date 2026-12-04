import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from api import dashboard_service as service,dashboard_launch as launch
from api.pilot_sessions import Denied
import test_setup_operator as operator


class InvestigationConfig(unittest.TestCase):
    def test_closed_version9_config_and_legacy_separation(self):
        value=dict(version=9,mode='frozen-dashboard',port=18765,process=None,history=None,context=None,tls_generation='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa',certificate_sha256='a'*64)
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'dashboard.json'
            def read(v):
                path.write_text(json.dumps(v))
                with patch.object(service,'CONFIG',path),patch.object(service,'trusted'):return service.config()
            self.assertEqual(read(value),value)
            selected=dict(identity=[1,2],selected=[dict(source_id='bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb',activation_id='cccccccc-cccc-4ccc-8ccc-cccccccccccc')])
            self.assertEqual(read(dict(value,process=selected,context=selected))['version'],9)
            for bad in (dict(value,history=dict(identity=[1,2],bindings=['a'*64])),dict(value,ssh=None),{k:v for k,v in value.items() if k!='context'},dict(value,version=8,process=selected),dict(value,version=True),dict(value,context={'identity':[1,True],'selected':[]})):
                with self.assertRaises(Denied):read(bad)
    def test_mutually_exclusive_launch_flags_refuse_before_viewer_changes(self):
        for other in ('with_status','with_search','with_ssh','with_ssh_findings','with_ssh_evidence','with_process_context'):
            with patch.object(launch.os,'getuid',return_value=0),patch.object(launch.os,'geteuid',return_value=0),patch.object(launch,'stop') as stop:
                with self.assertRaises(Denied):launch.prepare([],[],with_process_investigation=True,**{other:True})
                stop.assert_not_called()
    def test_version10_search_is_closed_and_old_flags_do_not_request_it(self):
        value=dict(version=10,mode='frozen-dashboard',port=18765,process=None,history=None,context=None,tls_generation='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa',certificate_sha256='a'*64)
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'dashboard.json';path.write_text(json.dumps(value))
            with patch.object(service,'CONFIG',path),patch.object(service,'trusted'):self.assertEqual(service.config(),value)
        for other in ('with_process_investigation','with_status','with_search','with_ssh','with_ssh_findings','with_ssh_evidence','with_process_context'):
            with patch.object(launch.os,'getuid',return_value=0),patch.object(launch.os,'geteuid',return_value=0),patch.object(launch,'stop') as stop:
                with self.assertRaises(Denied):launch.prepare([],[],with_process_investigation_search=True,**{other:True})
                stop.assert_not_called()
        test=operator.OperatorTests();rc,run=test.run_menu(['16','0']);self.assertEqual(rc,0)
        self.assertEqual(run.call_args.args[0][-4:],['/usr/bin/hids-dashboard','open','--with-process-investigation-search','--temporary-browser-userns'])
    def test_menu15_is_only_explicit_view_and_existing_bindings_remain(self):
        test=operator.OperatorTests();rc,run=test.run_menu(['15','0']);self.assertEqual(rc,0)
        self.assertEqual(run.call_args.args[0][-4:],['/usr/bin/hids-dashboard','open','--with-process-investigation','--temporary-browser-userns'])

if __name__=='__main__':unittest.main()
