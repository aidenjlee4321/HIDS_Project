import json
import os
from pathlib import Path
import tempfile
import threading
import unittest
from api.dashboard_browser import Pipe,trusted_binary

class LaunchTests(unittest.TestCase):
    def exchange(self,error=False):
        incoming,send=os.pipe();receive,outgoing=os.pipe();seen=[]
        def server():
            raw=b''
            while b'\0' not in raw:raw+=os.read(incoming,4096)
            value=json.loads(raw[:-1]);seen.append(value)
            os.write(outgoing,json.dumps(dict(method='Target.targetCreated',params={})).encode()+b'\0')
            reply=dict(id=value['id'],error={'message':'private diagnostic'}) if error else dict(id=value['id'],result={'targetId':'closed-test-target'})
            os.write(outgoing,json.dumps(reply).encode()+b'\0')
        t=threading.Thread(target=server);t.start()
        try:
            pipe=Pipe(receive,send)
            if error:
                with self.assertRaisesRegex(ValueError,'^browser pipe refused$'):pipe.call('Target.createTarget',dict(url='https://127.0.0.1:18765/#grant=synthetic'))
            else:self.assertEqual(pipe.call('Target.createTarget',dict(url='https://127.0.0.1:18765/#grant=synthetic')),{'targetId':'closed-test-target'})
            t.join(timeout=1);self.assertFalse(t.is_alive());self.assertEqual(seen[0]['params']['url'],'https://127.0.0.1:18765/#grant=synthetic')
        finally:
            for fd in (incoming,send,receive,outgoing):os.close(fd)
    def test_bootstrap_pipe_and_interleaved_event(self):self.exchange()
    def test_protocol_error_does_not_expose_remote_diagnostic(self):self.exchange(True)
    def test_untrusted_browser_path_and_symlink_refused(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'browser';p.write_text('x');p.chmod(0o777)
            for path in (p,Path('relative-browser')):
                with self.assertRaises(ValueError):trusted_binary(path)
            link=Path(d)/'link';link.symlink_to('/usr/bin/true')
            with self.assertRaises(ValueError):trusted_binary(link)
    def test_root_browser_refused_before_start(self):
        from api.dashboard_browser import run
        from unittest.mock import patch
        with patch('api.dashboard_browser.os.getuid',return_value=0),patch('api.dashboard_browser.subprocess.Popen') as child:
            with self.assertRaises(ValueError):run('/usr/bin/true','/usr/bin/true',{})
            child.assert_not_called()
class ReadinessTests(unittest.TestCase):
    def exercise(self,mode):
        from unittest.mock import patch,MagicMock
        import ssl
        from api import dashboard_probe as probe
        clock=[0.0];connection=MagicMock();response=MagicMock();response.status=302 if mode=='redirect' else 200
        def getresponse():
            if mode=='tls':raise ssl.SSLCertVerificationError('certificate verify failed')
            if mode=='never' or clock[0]<7:raise OSError('not listening yet')
            return response
        connection.getresponse.side_effect=getresponse
        def state(*args,**kwargs):
            return MagicMock(returncode=0,stdout='failed' if mode=='dead' else 'activating' if mode=='late' and clock[0]<2 else 'active')
        with patch.object(probe.time,'monotonic',side_effect=lambda:clock[0]),patch.object(probe.time,'sleep',side_effect=lambda n:clock.__setitem__(0,clock[0]+n)),patch.object(probe.ssl,'create_default_context') as tls,patch.object(probe.http.client,'HTTPSConnection',return_value=connection) as https,patch.object(probe.subprocess,'run',side_effect=state):
            cert=Path('/root-only-test/leaf.pem');answer=probe.ready(cert)
            self.assertEqual(answer,mode=='late');self.assertLessEqual(clock[0],20.2)
            if mode=='late':self.assertGreater(clock[0],5);self.assertLess(clock[0],20)
            if mode=='never':self.assertGreaterEqual(clock[0],20)
            tls.assert_called_once_with(cafile=str(cert))
            if mode!='dead':
                self.assertTrue(https.called);self.assertEqual(https.call_args.args,('127.0.0.1',18765));self.assertTrue(connection.close.called)
    def test_cold_start_and_activating_service_can_become_ready(self):self.exercise('late')
    def test_never_ready_stays_bounded_and_refused(self):self.exercise('never')
    def test_failed_service_is_refused_immediately(self):self.exercise('dead')
    def test_tls_validation_failure_never_becomes_ready(self):self.exercise('tls')
    def test_redirect_cannot_change_probe_origin(self):self.exercise('redirect')
    def test_parent_timeout_kills_and_reaps_owned_probe_group(self):
        from unittest.mock import patch,MagicMock
        import subprocess,signal
        from api import dashboard_launch as launch
        child=MagicMock(pid=123,returncode=None);child.poll.return_value=None;child.communicate.side_effect=subprocess.TimeoutExpired('probe',20)
        with patch.object(launch.subprocess,'Popen',return_value=child),patch.object(launch.os,'killpg') as kill:
            with self.assertRaises(launch.Denied):launch.wait_ready(Path('/leaf.pem'))
            kill.assert_called_once_with(123,signal.SIGKILL);child.wait.assert_called_once_with(timeout=5)
    def test_interruption_reaps_probe_and_propagates(self):
        from unittest.mock import patch,MagicMock
        from api import dashboard_launch as launch
        child=MagicMock(pid=123,returncode=None);child.poll.return_value=None;child.communicate.side_effect=KeyboardInterrupt()
        with patch.object(launch.subprocess,'Popen',return_value=child),patch.object(launch.os,'killpg') as kill:
            with self.assertRaises(KeyboardInterrupt):launch.wait_ready(Path('/leaf.pem'))
            kill.assert_called_once();child.wait.assert_called_once_with(timeout=5)

if __name__=='__main__':unittest.main()
