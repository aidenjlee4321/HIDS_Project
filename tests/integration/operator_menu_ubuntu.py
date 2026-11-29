"""Installed Linux 2 operator menu, real sudo/PTTY and cancellation acceptance.

The existing VM password is read once from the controlling terminal, held only
in memory, and sent solely to sudo's disabled-echo PTY prompt. No transcript or
credential is persisted. Source activation is never confirmed in this test.
"""
import argparse
import fcntl
import getpass
import json
import os
from pathlib import Path
import pty
import pwd
import select
import signal
import subprocess
import sys
import tempfile
import termios
import time

ROOT=Path(__file__).resolve().parents[2]
def main():
 p=argparse.ArgumentParser();p.add_argument('--expected-manifest',required=True);a=p.parse_args()
 sys.path[:0]=[str(ROOT/'scripts'),str(ROOT/'tests/integration'),'/opt/hids-dashboard/code']
 import dev,status_snapshot_ubuntu as status,dashboard_pilot_ubuntu as lab
 assert os.getuid()==os.geteuid()==0 and Path('/sys/class/dmi/id/product_uuid').read_text().strip().lower()==status.VM
 dev.verify(ROOT,a.expected_manifest);assert status.inactive(status.SOURCES+status.VIEW)
 lock=os.open('/run/lock/hids-m3-workflow.lock',os.O_RDWR|os.O_NOFOLLOW);fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 before=status.hashes('/etc/hids','/var/lib/hids/process');baseline=lab.preserved()
 work=Path(tempfile.mkdtemp(prefix='hids-operator-acceptance.',dir='/opt'));work.chmod(0o700)
 user=pwd.getpwnam('ivy');checks={};report=dict(result='running',checks=checks,source_manifest=a.expected_manifest)
 master=slave=None;child=None;password=None
 def check(k,v):assert v,k;checks[k]=True
 try:
  for name in ('operator_menu.py','sources_cli.py'):assert status.sha(ROOT/'api'/name)==status.sha(Path('/opt/hids-dashboard/code/api')/name)
  check('installed_runtime_matches_snapshot',True)
  for path,mode in [(Path('/usr/bin/hids-menu'),0o755),(Path('/usr/share/applications/hids.desktop'),0o644)]:
   s=path.lstat();assert path.resolve()==path and s.st_uid==0 and s.st_mode&0o777==mode
  assert Path('/usr/bin/hids-menu').read_bytes()==(ROOT/'packaging/hids-menu').read_bytes()
  assert Path('/usr/share/applications/hids.desktop').read_bytes()==(ROOT/'packaging/hids.desktop').read_bytes()
  check('root_owned_fixed_desktop_entry',True)
  desktop="from gi.repository import Gio;app=Gio.DesktopAppInfo.new_from_filename('/usr/share/applications/hids.desktop');assert app is not None and app.get_executable()=='/usr/bin/hids-menu' and app.get_boolean('Terminal') and not app.supports_uris() and not app.supports_files()"
  subprocess.run(['/usr/bin/python3','-I','-B','-c',desktop],user=user.pw_uid,group=user.pw_gid,extra_groups=[],capture_output=True,check=True,timeout=5)
  check('ordinary_desktop_parser_accepts_terminal_entry',True)
  for args in (['/usr/bin/hids-menu'],['/usr/bin/hids-menu','1'],['/usr/bin/hids-sources','overview']):
   result=subprocess.run(args,stdin=subprocess.DEVNULL,capture_output=True,user=user.pw_uid,group=user.pw_gid,extra_groups=[],timeout=5);assert result.returncode!=0
  check('nonterminal_arguments_and_direct_unprivileged_source_access_refused',True)
  result=subprocess.run(['/usr/bin/hids-menu'],stdin=subprocess.DEVNULL,capture_output=True,timeout=5);check('root_menu_refused',result.returncode!=0)
  # Do not invalidate or change sudo policy/tickets. A fresh test PTY requires
  # ordinary account authorization; existing sudo may legitimately cache it.
  password=getpass.getpass('HIDS-SUDO:',stream=sys.stdout).encode()
  master,slave=pty.openpty()
  code="import os,fcntl,termios;os.setsid();fcntl.ioctl(0,termios.TIOCSCTTY,0);os.initgroups('ivy',"+str(user.pw_gid)+");os.setgid("+str(user.pw_gid)+");os.setuid("+str(user.pw_uid)+");os.execve('/usr/bin/hids-menu',['hids-menu'],{'PATH':'/usr/bin:/bin','HOME':'/home/ivy','TERM':'xterm-256color','LANG':'C.UTF-8'})"
  child=subprocess.Popen(['/usr/bin/python3','-I','-B','-c',code],stdin=slave,stdout=slave,stderr=slave);os.close(slave);slave=None
  pending=b'';auths=0
  def until(needle):
   nonlocal pending,auths
   needle=needle.encode();deadline=time.monotonic()+30
   while needle not in pending:
    assert time.monotonic()<deadline and len(pending)<65536
    if not select.select([master],[],[],.2)[0]:continue
    data=os.read(master,8192);assert data;pending+=data
    prompt=b'HIDS authorization (Linux password): '
    if prompt in pending:
     auths+=1;assert auths<=3
     assert not termios.tcgetattr(master)[3]&termios.ECHO
     os.write(master,password+b'\n');pending=pending.replace(prompt,b'[authorized]')
   end=pending.index(needle)+len(needle);value=pending[:end];pending=pending[end:];return value
  def send(value):os.write(master,value.encode()+b'\n')
  until('Choose 0');send('1;invalid');text=until('Choose 0');check('invalid_menu_input_never_dispatches',b'Choose one of the listed numbers' in text)
  send('5');text=until('Choose 0');check('help_without_root_action',b'calendar activity time are absent' in text and b'30 seconds' in text)
  send('2');text=until('Choose 0');check('real_sudo_readable_source_check',b'Source check: metadata only' in text and b'Current event delivery is not confirmed' in text and b'8 of 1024' in text)
  probe="import sys;sys.path.insert(0,'/opt/hids-dashboard/code');from api.setup_manager import root_lock;lock=root_lock();lock.__enter__();lock.__exit__(None,None,None)"
  send('3');until('Type START: ');subprocess.run(['/usr/bin/python3','-I','-B','-c',probe],capture_output=True,check=True,timeout=3);send('CANCEL');text=until('Choose 0');check('start_cancel_returns_to_menu',b'no automatic retry' in text)
  send('4');until('Type STOP: ');subprocess.run(['/usr/bin/python3','-I','-B','-c',probe],capture_output=True,check=True,timeout=3);send('CANCEL');text=until('Choose 0');check('stop_cancel_returns_to_menu',b'no automatic retry' in text)
  send('7');until('Local choices (blank or cancel to return): ')
  probe="import sys;sys.path.insert(0,'/opt/hids-dashboard/code');from api.setup_manager import root_lock;lock=root_lock();lock.__enter__();lock.__exit__(None,None,None)"
  subprocess.run(['/usr/bin/python3','-I','-B','-c',probe],capture_output=True,check=True,timeout=3)
  send('cancel');text=until('Choose 0');check('guided_cancel_preserves_choices_and_releases_lock',b'Choices and collection unchanged' in text)
  send('7');until('Local choices (blank or cancel to return): ');send('none');until('Type SAVE NONE: ');send('CANCEL');text=until('Choose 0');check('guided_empty_final_cancel_without_mutation',b'Choices and collection unchanged' in text)
  send('7');until('Local choices (blank or cancel to return): ');send('3');text=until('Choose 0');check('guided_unsupported_source_refused',b'Nothing was saved or started' in text)
  send('6');text=until('Choose 0');check('explicit_recovery_empty_no_mutation',b'No interrupted choice files need archival' in text)
  send('0');child.wait(timeout=5);check('ordinary_menu_exits_cleanly',child.returncode==0)
  report['sudo_prompt_count']=auths
 except BaseException as exc:
  import traceback
  report['error_type']=type(exc).__name__; (work/'failure.txt').write_text(traceback.format_exc())
 finally:
  password=None
  if master is not None:os.close(master)
  if slave is not None:os.close(slave)
  if child and child.poll() is None:
   child.terminate()
   try:child.wait(timeout=5)
   except subprocess.TimeoutExpired:
    os.killpg(child.pid,signal.SIGKILL);child.wait(timeout=3)
  checks['config_choices_keys_process_bytes_preserved']=before==status.hashes('/etc/hids','/var/lib/hids/process')
  checks['original_m3_m4_logging_preserved']=baseline==lab.preserved()
  checks['sources_and_viewer_stopped']=status.inactive(status.SOURCES+status.VIEW)
  from engine.ingestion.process_control import GRANT
  checks['no_start_grant']=not GRANT.exists()
  dev.verify(ROOT,a.expected_manifest)
  report['result']='passed' if checks and all(checks.values()) and 'error_type' not in report else 'failed';(work/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(dict(report=str(work/'report.json'),**report)))
 return int(report['result']!='passed')
if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
