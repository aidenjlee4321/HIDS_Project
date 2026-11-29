"""Enforced test-emulator limits are distinct from transient memory.peak."""
import copy,sys,unittest,tempfile,subprocess,time
from unittest.mock import patch
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'integration'))
from fresh_ubuntu_controller import verify_emulator_observation
import fresh_ubuntu_guest
class EmulatorBounds(unittest.TestCase):
 def setUp(self):
  self.value=dict(properties=dict(MainPID='12',MemoryMax=str(3072*1024*1024),MemoryPeak=str(3072*1024*1024+4096),CPUQuotaPerSecUSec='2.500000s',TasksMax='32',NoNewPrivileges='yes'),process=dict(Uid='1234 1234 1234 1234',NoNewPrivs='1',**{k:'0000000000000000' for k in ('CapInh','CapPrm','CapEff','CapBnd','CapAmb')}),memory_events=dict(max=100,oom=0,oom_kill=0,oom_group_kill=0))
 def check(self):return verify_emulator_observation(self.value,1234)
 def test_transient_overshoot_recorded_without_reset_or_cap_change(self):
  before=copy.deepcopy(self.value);self.assertEqual(self.check(),4096);self.assertEqual(self.value,before)
 def test_oom_or_kill_refused(self):
  for key in ('oom','oom_kill','oom_group_kill'):
   self.value['memory_events'][key]=1
   with self.assertRaises(AssertionError):self.check()
   self.value['memory_events'][key]=0
 def test_wrong_uid_or_privilege_refused(self):
  self.value['process']['Uid']='0 0 0 0'
  with self.assertRaises(AssertionError):self.check()
 def test_wrong_resource_caps_refused(self):
  for key,value in [('MemoryMax','max'),('CPUQuotaPerSecUSec','2s'),('TasksMax','64'),('NoNewPrivileges','no')]:
   original=self.value['properties'][key];self.value['properties'][key]=value
   with self.assertRaises((AssertionError,ValueError)):self.check()
   self.value['properties'][key]=original
class TerminalCompletion(unittest.TestCase):
 def test_final_json_drained_even_when_child_exits_immediately(self):
  original=subprocess.Popen
  program='import sys,json;print("Type START: ",end="",flush=True);assert sys.stdin.readline().strip()=="START";print(json.dumps(dict(states=dict(proc_lifecycle="initialized_delivery_unproven"))),flush=True)'
  class FastExit:
   def __init__(self,*args,**kw):self.child=original([sys.executable,'-c',program],**kw)
   def poll(self):time.sleep(.05);return self.child.poll()
   def wait(self,**kw):return self.child.wait(**kw)
   def terminate(self):return self.child.terminate()
  with tempfile.TemporaryDirectory() as directory,patch.object(fresh_ubuntu_guest,'ROOT',Path(directory)),patch.object(fresh_ubuntu_guest.subprocess,'Popen',FastExit):
   value=fresh_ubuntu_guest.tty_action('start-process','START')
  self.assertEqual(value['states']['proc_lifecycle'],'initialized_delivery_unproven')

if __name__=='__main__':unittest.main()
