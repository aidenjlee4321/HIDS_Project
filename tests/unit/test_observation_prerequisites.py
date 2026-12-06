import base64
import importlib.util
from pathlib import Path
import unittest

spec=importlib.util.spec_from_file_location('observation_prerequisites',Path(__file__).resolve().parents[1]/'integration/observation_readability_ubuntu.py')
runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner)
OWNED='/opt/hids-reliability-owned-'+'a'*32

class Prerequisites(unittest.TestCase):
    def event(self,**kw):return dict(event_id='event',action='fork',pid=7,tid=7,sample_count=1,**kw)
    def probe(self,events,field):
        calls=[]
        def http(path):
            calls.append(path)
            if path.endswith('/event'):return dict(sample_list_path='/included-samples')
            if path=='/included-samples':return dict(items=[dict(sample_id='sample')])
            if path.endswith('/sample'):return dict(envelope=dict(fields=dict(executable=field)))
            self.fail('unexpected request')
        value=runner.controlled_sample(events,http,OWNED)
        return value,calls
    def test_empty_slice_makes_no_requests(self):
        (event,metrics),calls=self.probe([],None)
        self.assertIsNone(event);self.assertEqual(calls,[]);self.assertEqual(metrics,dict(events=0,eligible_forks_examined=0,samples_examined=0))
    def test_exact_observed_fixture_can_run_walkthrough(self):
        row=self.event();(event,metrics),calls=self.probe([row],dict(state='observed',value=[base64.b64encode(OWNED.encode()).decode()]))
        self.assertEqual(event,row);self.assertEqual(metrics['samples_examined'],1);self.assertEqual(len(calls),3)
    def test_other_executable_stays_unavailable_without_extra_queries(self):
        (event,metrics),calls=self.probe([self.event()],dict(state='observed',value=[base64.b64encode((OWNED+'x').encode()).decode()]))
        self.assertIsNone(event);self.assertEqual(metrics['eligible_forks_examined'],1);self.assertEqual(len(calls),3)
    def test_denied_value_is_not_decoded_or_matched(self):
        (event,metrics),calls=self.probe([self.event()],dict(state='denied',value=None))
        self.assertIsNone(event);self.assertEqual(metrics['samples_examined'],1)
    def test_duplicate_fork_numbers_are_not_used_as_identity(self):
        row=self.event();(event,metrics),calls=self.probe([row,row],None)
        self.assertIsNone(event);self.assertEqual(calls,[])
    def test_nonfork_thread_or_no_samples_are_not_probed(self):
        for changes in (dict(action='exec'),dict(tid=8),dict(sample_count=0)):
            row=self.event();row.update(changes);(event,metrics),calls=self.probe([row],None)
            self.assertIsNone(event);self.assertEqual(calls,[])
