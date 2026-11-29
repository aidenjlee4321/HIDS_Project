"""Pinned Linux 2 source-free capacity/SIGKILL fixtures and preservation proof.

Only private newly created fixture paths are written. No production choices,
sources, status samples, events, logging or host clocks are changed.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import pwd
import signal
import statistics
import sys
import tempfile
import time
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[2]
OLD=Path('/home/ivy/hids-copilot-build.uwa242qg/verified/hids-src-20261115T023711Z-97c1d91eac49')
def main():
 p=argparse.ArgumentParser();p.add_argument('--expected-manifest',required=True);p.add_argument('--installed',action='store_true');a=p.parse_args()
 assert os.getuid()==os.geteuid()==0 and Path('/sys/class/dmi/id/product_uuid').read_text().strip().lower()=='46330e53-4a53-4a94-b9d4-0adefd192ab7'
 sys.path[:0]=[str(ROOT),str(ROOT/'scripts'),str(ROOT/'tests/integration')]
 import dev,status_snapshot_ubuntu as status,dashboard_pilot_ubuntu as lab
 from api import setup_contract as c,setup_store as s,setup_manager as m,source_status as producer
 dev.verify(ROOT,a.expected_manifest);assert status.inactive(status.SOURCES+status.VIEW)
 baseline=lab.preserved();before=status.hashes('/etc/hids','/var/lib/hids/process')
 work=Path(tempfile.mkdtemp(prefix='hids-choice-capacity.',dir='/opt'));work.chmod(0o700)
 checks={};report=dict(result='running',source_manifest=a.expected_manifest,installed_code=a.installed,checks=checks);gid=pwd.getpwnam('hids-ingest').pw_gid
 def check(k,v):assert v,k;checks[k]=True
 def store(name,count,*,padded=False):
  directory=work/name;directory.mkdir(mode=0o750);directory.chmod(0o750);os.chown(directory,0,gid)
  for n in range(1,count+1):
   value=dict(version=c.revision_version(n),revision=n,selected=[],registry_sha256=c.LEGACY_REGISTRY_HASH if n<=16 else c.REGISTRY_HASH)
   raw=c.canonical(value).encode()
   if padded:raw+=b' '*(c.RECORD_BYTES-len(raw))
   path=directory/f'selection-{n:04d}.json';path.write_bytes(raw);os.chown(path,0,gid);path.chmod(0o440)
  return s._Store(directory,0,gid)
 def files(directory):return {p.name:status.sha(p) for p in directory.iterdir()}
 try:
  if a.installed:
   for name in ('setup_contract.py','setup_store.py','setup_manager.py','sources_cli.py'):
    assert status.sha(ROOT/'api'/name)==status.sha(Path('/opt/hids-dashboard/code/api')/name)
   check('installed_capacity_code_matches_snapshot',True)
  import uuid
  check('inactive_audit_backend_stop_unconfirmed_without_commands',m.AuditAdapter().stop(dict(source=str(uuid.uuid4()),activation=str(uuid.uuid4()),generation=str(uuid.uuid4()))) is False)
  boundary=store('boundary',16);old=files(boundary.directory);new=boundary.save([],16)
  check('sixteen_to_seventeen_append_only',new['version']==2 and new['revision']==17 and all(status.sha(boundary.directory/p)==h for p,h in old.items()))
  dev.verify(OLD,'12a096896d5949325504bc8c5275cd2a4e08c22fb2330c1083ef2b4254461b1f')
  spec=importlib.util.spec_from_file_location('legacy_capacity_contract',OLD/'api/setup_contract.py');legacy=importlib.util.module_from_spec(spec);spec.loader.exec_module(legacy)
  try:legacy.selection_record(new);raise AssertionError('old reader accepted extended record')
  except c.Denied:pass
  check('older_selection_reader_rejects_v2',True)
  full=store('full',c.MAX_REVISIONS,padded=True)
  for n in range(c.MAX_PENDING):
   path=full.directory/('pending-'+format(n,'032x')+'.tmp');path.write_bytes(b' '*c.RECORD_BYTES);path.chmod(0o600)
  initial=files(full.directory);durations=[]
  for _ in range(5):
   began=time.monotonic();assert full.load()['revision']==c.MAX_REVISIONS;durations.append(time.monotonic()-began)
  report['full_scan_seconds']=durations;report['median_full_scan_seconds']=statistics.median(durations)
  report['fixture_file_bytes']=sum(p.stat().st_size for p in full.directory.iterdir());report['fixture_file_count']=len(initial)
  check('full_padded_scan_bounded',len(initial)==1040 and report['fixture_file_bytes']==1040*4096 and max(durations)<2)
  for action in (full.require_capacity,lambda:full.save([],c.MAX_REVISIONS)):
   try:action();raise AssertionError('full store admitted a write')
   except c.Denied:pass
  check('full_store_refuses_without_pruning',initial==files(full.directory))
  reserved=store('pending-full',16)
  for n in range(c.MAX_PENDING):
   path=reserved.directory/('pending-'+format(n,'032x')+'.tmp');path.write_bytes(b'');path.chmod(0o600)
  old_reserved=files(reserved.directory)
  try:reserved.save([],16);raise AssertionError('pending budget exceeded')
  except c.Denied:pass
  check('pending_limit_checked_before_create',reserved.load()['revision']==16 and files(reserved.directory)==old_reserved)
  from api import setup_recovery as recovery
  archived=recovery._archive(reserved,work/'archived-choices');job=Path(archived['archive'])
  check('explicit_archive_preserves_pending_and_legacy_bytes',archived['archived']==16 and all(status.sha((job if name.startswith('pending-') else reserved.directory)/name)==h for name,h in old_reserved.items()))
  reserved.require_capacity();check('archived_pending_capacity_restored_without_auto_start',reserved.save([],16)['revision']==17)
  points=('after_pending_create','after_pending_owner','before_file_sync','before_publish','after_pending_mode','after_publish','after_directory_sync')
  for index,point in enumerate(points):
   instance=store('kill-'+str(index),16);prefix=files(instance.directory);pid=os.fork()
   if pid==0:
    def fault(at):
     if at==point:os.kill(os.getpid(),signal.SIGKILL)
    instance.fault=fault
    try:instance.save([],16)
    except BaseException:os._exit(2)
    os._exit(3)
   _,exit_status=os.waitpid(pid,0);assert os.waitstatus_to_exitcode(exit_status)==-signal.SIGKILL
   current=instance.load();assert current['revision']==(17 if point in ('after_publish','after_directory_sync') else 16)
   assert all(status.sha(instance.directory/p)==h for p,h in prefix.items())
   retained_pending={p.name:status.sha(p) for p in instance.directory.glob('pending-*')}
   instance.save([],current['revision']);assert all(status.sha(instance.directory/p)==h for p,h in retained_pending.items())
  report['sigkill_cases']=len(points);check('seven_sigkill_boundaries_readable_and_retry_preserves_history',True)
  owned_points=('after_owned_stage_open','before_owned_stage_sync','after_owned_stage_sync','after_owned_publish','after_owned_directory_sync')
  for index,point in enumerate(owned_points):
   runtime=work/('owned-kill-'+str(index));runtime.mkdir(mode=0o700)
   with patch.object(m,'RUNTIME',runtime):
    owned=m.Ownership();old_value=dict(version=1,revision=16,instances={});new_value=dict(version=2,revision=17,instances={});owned.write(old_value)
    pid=os.fork()
    if pid==0:
     def fault(at):
      if at==point:os.kill(os.getpid(),signal.SIGKILL)
     try:m.Ownership(fault=fault).write(new_value)
     except BaseException:os._exit(2)
     os._exit(3)
    _,exit_status=os.waitpid(pid,0);assert os.waitstatus_to_exitcode(exit_status)==-signal.SIGKILL
    assert owned.load()==(new_value if point in ('after_owned_publish','after_owned_directory_sync') else old_value)
    assert len(list(runtime.glob('owned-stage-*')))<=1;owned.write(new_value);assert owned.load()==new_value
  report['ownership_sigkill_cases']=len(owned_points);check('five_ownership_sigkill_boundaries_old_or_new_and_retry',True)
  runtime=work/'owned-repeated';runtime.mkdir(mode=0o700)
  with patch.object(m,'RUNTIME',runtime):
   owned=m.Ownership();old_value=dict(version=1,revision=16,instances={});owned.write(old_value);raw=(runtime/'owned.json').read_bytes()
   legacy_pending=runtime/('pending-'+'a'*32);legacy_pending.write_bytes(b'legacy stage');legacy_pending.chmod(0o600)
   for _ in range(20):
    pid=os.fork()
    if pid==0:
     def fault(at):
      if at=='after_owned_stage_sync':os.kill(os.getpid(),signal.SIGKILL)
     try:m.Ownership(fault=fault).write(dict(version=2,revision=17,instances={}))
     except BaseException:os._exit(2)
     os._exit(3)
    _,exit_status=os.waitpid(pid,0);assert os.waitstatus_to_exitcode(exit_status)==-signal.SIGKILL;assert (runtime/'owned.json').read_bytes()==raw
   check('twenty_interrupted_ownership_writes_one_slot_no_legacy_deletion',len(list(runtime.glob('owned-stage-*')))==1 and legacy_pending.read_bytes()==b'legacy stage' and owned.load()==old_value)
   owned.write(dict(version=2,revision=17,instances={}));assert owned.load()['revision']==17
  runtime=work/'runtime';runtime.mkdir(mode=0o700)
  with patch.object(m,'RUNTIME',runtime):
   owned=m.Ownership();value=dict(version=2,revision=c.MAX_REVISIONS,instances={});owned.write(value)
   check('actual_root_ownership_v2_roundtrip',owned.load()==value)
   import uuid
   entry=dict(source=str(uuid.uuid4()),activation=str(uuid.uuid4()),generation=str(uuid.uuid4()),state='initialized_delivery_unproven')
   owned.write(dict(value,instances={'proc_lifecycle':entry}));calls=[]
   class StopOnly:
    def stop(self,interval):calls.append(dict(interval));return True
   manager=m._Manager(full,owned,lambda _:None,{'proc_lifecycle':StopOnly()})
   check('scoped_stop_available_at_full_history',manager.stop()=={'proc_lifecycle':'stopped'} and len(calls)==1 and owned.load()['instances']['proc_lifecycle']['state']=='stopped')
   with patch.object(s,'root_store',return_value=full),patch.object(producer,'FILE',work/'status.json'):
    import uuid
    sample_id=str(uuid.uuid4());began=time.monotonic();producer.capture(sample_id);report['full_history_status_capture_seconds']=time.monotonic()-began
    sample=producer.load_sample(sample_id);response=sample.response()
    check('full_v2_history_status_sample_compatible',response['stale'] is False and len(response['sources'])==3 and all(not v['selected'] and v['delivery']=='unconfirmed' for v in response['sources']))
    original_status=producer.read_file()
  check('full_history_unchanged_after_stop_and_status',files(full.directory)==initial)
  runtime=work/'dangling-journal';runtime.mkdir(mode=0o700);(runtime/'owned.json').symlink_to(runtime/'missing')
  with patch.object(m,'RUNTIME',runtime):
   try:m.Ownership().load();raise AssertionError('dangling journal accepted as empty')
   except c.Denied:pass
  check('dangling_root_journal_refuses_without_empty_fallback',(runtime/'owned.json').is_symlink() and not (runtime/'missing').exists())
  status_points=('after_status_stage_open','before_status_stage_sync','after_status_stage_sync','after_status_publish','after_status_directory_sync')
  for index,point in enumerate(status_points):
   directory=work/('status-kill-'+str(index));directory.mkdir(mode=0o700)
   with patch.object(producer,'FILE',directory/'status.json'):
    new_status=dict(original_status,sample_id=str(uuid.uuid4()))
    with m.root_lock():producer.publish(original_status)
    pid=os.fork()
    if pid==0:
     def fault(at):
      if at==point:os.kill(os.getpid(),signal.SIGKILL)
     try:
      with m.root_lock():producer.publish(new_status,fault=fault)
     except BaseException:os._exit(2)
     os._exit(3)
    _,exit_status=os.waitpid(pid,0);assert os.waitstatus_to_exitcode(exit_status)==-signal.SIGKILL
    expected=new_status if point in ('after_status_publish','after_status_directory_sync') else original_status
    assert producer.read_file()==expected
    with m.root_lock():producer.publish(new_status)
    assert producer.read_file()==new_status
  report['status_sigkill_cases']=len(status_points);check('five_status_publish_kills_old_or_new_and_retry',True)
  directory=work/'status-repeated';directory.mkdir(mode=0o700)
  with patch.object(producer,'FILE',directory/'status.json'):
   with m.root_lock():producer.publish(original_status)
   for _ in range(20):
    pid=os.fork()
    if pid==0:
     def fault(at):
      if at=='before_status_stage_sync':os.kill(os.getpid(),signal.SIGKILL)
     try:
      with m.root_lock():producer.publish(new_status,fault=fault)
     except BaseException:os._exit(2)
     os._exit(3)
    _,exit_status=os.waitpid(pid,0);assert os.waitstatus_to_exitcode(exit_status)==-signal.SIGKILL;assert producer.read_file()==original_status
   check('twenty_status_interruptions_one_bounded_slot',len(list(directory.iterdir()))==2)
   with m.root_lock():producer.publish(new_status)
   assert producer.read_file()==new_status
  directory=work/'status-dangling';directory.mkdir(mode=0o700);link=directory/'status.json';link.symlink_to(directory/'missing')
  with patch.object(producer,'FILE',link):
   try:
    with m.root_lock():producer.publish(original_status)
    raise AssertionError('dangling status path replaced')
   except c.Denied:pass
  check('dangling_status_path_not_replaced',link.is_symlink() and not (directory/'missing').exists())
 except BaseException as exc:
  import traceback
  report['error_type']=type(exc).__name__; (work/'failure.txt').write_text(traceback.format_exc())
 finally:
  checks['production_config_keys_choices_process_preserved']=before==status.hashes('/etc/hids','/var/lib/hids/process')
  checks['m3_m4_logging_preserved']=baseline==lab.preserved()
  checks['sources_and_viewer_stopped']=status.inactive(status.SOURCES+status.VIEW)
  from engine.ingestion.process_control import GRANT
  checks['no_start_grant']=not GRANT.exists()
  dev.verify(ROOT,a.expected_manifest)
  report['result']='passed' if checks and all(checks.values()) and 'error_type' not in report else 'failed';(work/'report.json').write_text(json.dumps(report,indent=2));print(json.dumps(dict(report=str(work/'report.json'),**report)))
 return int(report['result']!='passed')
if __name__=='__main__':os.umask(0o077);raise SystemExit(main())
