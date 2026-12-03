from pathlib import Path
from contextlib import ExitStack
from types import SimpleNamespace
import signal
import stat
import sys
import tempfile
import unittest
from unittest.mock import patch
from engine.ingestion import context_control as control
from tests.unit.test_context_contract import source


class ContextStop(unittest.TestCase):
    def test_pidfd_is_retained_only_for_live_matching_unit_process(self):
        unit=control.SERVICES[0];witness=dict(MainPID=50,InvocationID='a'*32,ActiveState='active')
        group='/hids.slice/hids-context.slice/'+unit
        for mode in ('valid','wrong_group','changed_main_pid','exited'):
            with self.subTest(mode=mode):
                workers=control.Workers(source());closed=[]
                current=dict(witness,MainPID=0) if mode=='changed_main_pid' else witness
                raw=('0::'+('/other.service' if mode=='wrong_group' else group)+'\n').encode()
                with patch.object(control.os,'pidfd_open',return_value=101,create=True),patch.object(control.select,'select',return_value=([101] if mode=='exited' else [],[],[])),patch.object(control.p,'system',return_value='ControlGroup='+group),patch.object(control.os,'open',return_value=202),patch.object(control.os,'read',return_value=raw),patch.object(control.os,'close',side_effect=closed.append),patch.object(workers,'scope',return_value=current):
                    if mode=='valid':self.assertEqual(workers.pin_worker(unit,witness),101)
                    else:
                        with self.assertRaises(Exception):workers.pin_worker(unit,witness)
                self.assertEqual(101 in closed,mode!='valid')

    def test_unrecorded_active_socket_prevents_stop_confirmation(self):
        value=source();value['mode']='live';workers=control.Workers(value);clock=[0.]
        def now():clock[0]+=.25;return clock[0]
        def scope(unit):
            return dict(InvocationID='a'*32,MainPID=0,ActiveState='active' if unit==control.SOCKETS[0] else 'inactive')
        def publish(state,reason):workers.state['state']=state
        with patch.object(control,'trusted',side_effect=FileNotFoundError),patch.object(control.os.path,'lexists',return_value=False),patch.object(workers,'scope',side_effect=scope),patch.object(workers,'publish',side_effect=publish),patch.object(control.time,'monotonic',side_effect=now),patch.object(control.time,'sleep'):
            self.assertFalse(workers.stop())
        self.assertFalse(workers.state['stop_confirmed'])
        self.assertEqual(workers.state['state'],'UNCONFIRMED')

    def test_signal_permission_refusal_requires_observed_owned_exit(self):
        for exits in (True,False):
            with self.subTest(exits=exits):
                value=source();value['mode']='live';workers=control.Workers(value)
                workers.started={unit:'a'*32 for unit in control.PARTS}
                workers.pidfds={unit:100+i for i,unit in enumerate(control.SERVICES)}
                clock=[0.];polls=[0];signals=[]
                def now():clock[0]+=.25;return clock[0]
                def select(reads,*args):
                    polls[0]+=1
                    return (list(reads) if exits and polls[0]>=3 else [],[],[])
                def scope(unit):
                    closed=unit in control.SOCKETS or exits and polls[0]>=3
                    return dict(InvocationID='a'*32,ActiveState='inactive' if closed else 'active',MainPID=0 if closed else 50)
                def denied(fd,sig):signals.append(sig);raise PermissionError()
                def publish(state,reason):workers.state['state']=state
                with ExitStack() as stack:
                    for patcher in (patch.object(control,'trusted',return_value={'source':value}),
                                    patch.object(Path,'unlink'),patch.object(control.os.path,'lexists',return_value=False),
                                    patch.object(control.p,'system',return_value=''),patch.object(workers,'scope',side_effect=scope),
                                    patch.object(workers,'publish',side_effect=publish),patch.object(control.select,'select',side_effect=select),
                                    patch.object(control.signal,'pidfd_send_signal',side_effect=denied,create=True),
                                    patch.object(control.time,'monotonic',side_effect=now),patch.object(control.time,'sleep'),
                                    patch.object(control.os,'close')):stack.enter_context(patcher)
                    self.assertEqual(workers.stop(),exits)
                self.assertEqual(workers.state['stop_confirmed'],exits)
                self.assertEqual(workers.state['state'],'stopped' if exits else 'UNCONFIRMED')
                self.assertEqual(signals.count(signal.SIGTERM),2)
                self.assertEqual(signals.count(signal.SIGKILL),0 if exits else 2)

    @unittest.skipUnless(sys.platform=='linux','Linux coordinator IPC flags and owned temporary Unix endpoints')
    def test_optional_cold_setup_precedes_core_connect_budget_and_honors_stop(self):
        from engine.ingestion import process_control as p
        class ReachedBackend(Exception):pass
        for mode in ('ready','optional_failure','stop_during_setup'):
            with self.subTest(mode=mode),tempfile.TemporaryDirectory(dir='/tmp') as directory:
                root=Path(directory).resolve();runtime=root/'process';backend=root/'backend'
                runtime.mkdir();backend.mkdir();events=[];handlers={}
                class Workers:
                    source={'activation_id':'aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa'}
                    def start(self):
                        events.append('optional_setup')
                        if mode=='optional_failure':raise RuntimeError('fixture_setup_refusal')
                        if mode=='stop_during_setup':handlers[signal.SIGTERM](None,None)
                    def stop(self,*args):events.append('optional_stop');return True
                def system(*args):
                    if args==('start','hids-process-backend.socket'):
                        self.assertIn('optional_setup',events)
                        events.append('core_backend_started');raise ReachedBackend()
                    raise AssertionError('unexpected_unit_operation')
                original=Path.lstat
                def info(path,*args,**kwargs):
                    if path==backend:return SimpleNamespace(st_uid=0,st_gid=1002,st_mode=stat.S_IFDIR|0o750)
                    return original(path,*args,**kwargs)
                role=lambda name:SimpleNamespace(pw_uid=1001 if name=='hids-process' else 1002,pw_gid=1001 if name=='hids-process' else 1002)
                with ExitStack() as stack:
                    for patcher in (patch.object(p,'RUNTIME',runtime),patch.object(p,'BACKEND_RUNTIME',backend),
                                    patch.object(p,'publish'),patch.object(p,'latest'),patch.object(p,'unit_state',return_value='inactive'),
                                    patch.object(p,'system',side_effect=system),patch.object(p.pwd,'getpwnam',side_effect=role),
                                    patch.object(p.signal,'signal',side_effect=lambda sig,fn:handlers.__setitem__(sig,fn)),
                                    patch.object(p.os,'chown'),patch.object(Path,'lstat',info),
                                    patch.object(Path,'read_text',return_value=source()['boot_id']),
                                    patch.object(control,'consume',return_value=Workers())):stack.enter_context(patcher)
                    grant=dict(source_id=source()['source_id'],activation_id=source()['lifecycle_activation_id'],generation=source()['generation'])
                    expected=p.c.Invalid if mode=='stop_during_setup' else ReachedBackend
                    with self.assertRaises(expected):p.run(dict(max_events=100,max_bytes=1048576,minimum_free=0),grant)
                self.assertIn('optional_stop',events)
                self.assertEqual('core_backend_started' in events,mode!='stop_during_setup')
    def test_revoke_before_endpoint_teardown_term_kill_and_never_claim_survivor_stopped(self):
        value=source();value['mode']='live';workers=control.Workers(value)
        workers.started={unit:'a'*32 for unit in control.PARTS};workers.pidfds={unit:i+100 for i,unit in enumerate(control.SERVICES)}
        events=[];clock=[0]
        def now():clock[0]+=1;return clock[0]
        def system(*args):events.append(('system',args));return ''
        def publish(state,reason):events.append(('publish',state));workers.state['state']=state
        with patch.object(control,'trusted',return_value={'source':value}),patch.object(Path,'unlink',lambda path:events.append(('revoke',path.name))),patch.object(control.os.path,'lexists',return_value=True),patch.object(control.p,'system',side_effect=system),patch.object(workers,'scope',return_value={'InvocationID':'a'*32,'ActiveState':'active','MainPID':50}),patch.object(workers,'publish',side_effect=publish),patch.object(control.select,'select',return_value=([],[],[])),patch.object(control.signal,'pidfd_send_signal',side_effect=lambda fd,sig:events.append(('signal',int(sig))),create=True),patch.object(control.time,'monotonic',side_effect=now),patch.object(control.time,'sleep'),patch.object(control.os,'close'):
            self.assertFalse(workers.stop())
        self.assertEqual(events[:3],[('revoke','reader.authority.json'),('revoke','backend.authority.json'),('revoke','producer.json')])
        self.assertEqual([v for k,v in events if k=='signal'],[15,15,9,9])
        self.assertEqual(events[-1],('publish','UNCONFIRMED'));self.assertFalse(workers.state['stop_confirmed'])

    def test_known_context_requires_its_readable_terminal_control_metadata(self):
        activation=source()['lifecycle_activation_id']
        with patch.object(Path,'is_file',return_value=True),patch.object(control.p,'unit_state',return_value='inactive'),patch.object(control.Workers,'scope',return_value={'MainPID':0}),patch.object(control.os.path,'lexists',return_value=False):
            self.assertFalse(control.stopped_for(activation,required=True))
            self.assertTrue(control.stopped_for(activation,required=False))
        with patch.object(Path,'is_file',return_value=True),patch.object(control.p,'unit_state',return_value='inactive'),patch.object(control.Workers,'scope',return_value={'MainPID':0}),patch.object(control.os.path,'lexists',side_effect=lambda path:path==control.STATUS),patch.object(control,'trusted',return_value=dict(source={'lifecycle_activation_id':activation},state='UNCONFIRMED',stop_confirmed=False)):
            self.assertFalse(control.stopped_for(activation,required=True))
        with patch.object(Path,'is_file',return_value=True),patch.object(control.p,'unit_state',return_value='inactive'),patch.object(control.Workers,'scope',return_value={'MainPID':0}),patch.object(control.os.path,'lexists',side_effect=lambda path:path==control.STATUS),patch.object(control,'trusted',return_value=dict(source={'lifecycle_activation_id':'different'},state='stopped',stop_confirmed=True)):
            self.assertFalse(control.stopped_for(activation,required=True))

if __name__=='__main__':unittest.main()
