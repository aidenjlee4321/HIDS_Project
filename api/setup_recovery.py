"""Explicit root archival of validated interrupted choice files. No deletion."""
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import uuid
from api.setup_contract import require,MAX_PENDING

ARCHIVES=Path('/etc/hids/setup-interrupted')
MAX_ARCHIVES=16
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def sync(path):
 fd=os.open(path,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
 try:os.fsync(fd)
 finally:os.close(fd)
def private(path,owner):
 require(path.is_absolute() and path.resolve()==path)
 info=path.lstat();require(stat.S_ISDIR(info.st_mode) and info.st_uid==owner and stat.S_IMODE(info.st_mode)==0o700)
 for parent in path.parents:
  info=parent.lstat();require(info.st_uid in (0,owner) and stat.S_ISDIR(info.st_mode) and (not info.st_mode&0o022 or info.st_uid==0 and info.st_mode&stat.S_ISVTX))
def pending(store):
 current=store.load() # Validates the entire history, identity, modes and bounds.
 paths=sorted(p for p in store.directory.iterdir() if re.fullmatch(r'pending-[0-9a-f]{32}\.tmp',p.name))
 require(len(paths)<=MAX_PENDING)
 return current,paths
def _archive(store,parent,*,fault=lambda _:None):
 # Internal fixture seam only. Production fixes both paths under root_lock.
 require(os.geteuid()==store.owner)
 current,paths=pending(store)
 if not paths:return dict(archived=0,revision=current['revision'])
 if not parent.exists():parent.mkdir(mode=0o700);parent.chmod(0o700);sync(parent.parent)
 private(parent,store.owner);require(parent.stat().st_dev==store.directory.stat().st_dev)
 with os.scandir(parent) as entries:
  for count,entry in enumerate(entries):
   require(count<MAX_ARCHIVES-1 and re.fullmatch(r'archive-[0-9a-f]{32}',entry.name))
   private(parent/entry.name,store.owner)
 before={p.name:digest(p) for p in store.directory.glob('selection-*.json')}
 manifest=[dict(name=p.name,sha256=digest(p),mode=stat.S_IMODE(p.stat().st_mode),gid=p.stat().st_gid,bytes=p.stat().st_size) for p in paths]
 job=parent/('archive-'+uuid.uuid4().hex);job.mkdir(mode=0o700);job.chmod(0o700);sync(parent)
 fd=os.open(job/'manifest.json',os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 try:
  raw=json.dumps(dict(format='hids.interrupted-choices/1',revision=current['revision'],files=manifest),separators=(',',':')).encode();offset=0
  while offset<len(raw):n=os.write(fd,raw[offset:]);require(n>0);offset+=n
  os.fsync(fd)
 finally:os.close(fd)
 sync(job);fault('before_archive_move')
 for path,item in zip(paths,manifest):
  require(digest(path)==item['sha256']);target=job/path.name;require(not target.exists());os.rename(path,target)
  sync(job);sync(store.directory);fault('after_archive_move')
  require(digest(target)==item['sha256'])
 require(store.load()==current and before=={p.name:digest(p) for p in store.directory.glob('selection-*.json')})
 return dict(archived=len(paths),revision=current['revision'],archive=str(job))
def idle(view,owned):
 from api.setup_manager import HELD
 audit=next(s for s in view['sources'] if s['id']=='audit_exec')
 require(audit['checks'].get('hids_collection')=='inactive' and not any(v['state'] in HELD for v in owned['instances'].values()))
def main():
 try:
  require(os.getuid()==os.geteuid()==0 and sys.stdin.isatty() and sys.stdout.isatty())
  from api.setup_manager import root_lock,Ownership
  from api.setup_store import root_store
  from api.setup_preflight import assess
  with root_lock():
   store=root_store();current,paths=pending(store);idle(assess(current),Ownership().load())
   if not paths:print('No interrupted choice files need archival.');return 0
   print(str(len(paths))+' interrupted choice files will move to a private root archive. Contents and all saved choices are retained.')
   print('No source starts, history deletion or automatic retry. Archive storage has 16 slots.')
   require(input('Type ARCHIVE to preserve these files outside the active choice directory: ')=='ARCHIVE')
   idle(assess(store.load()),Ownership().load())
   print(json.dumps(_archive(store,ARCHIVES)));return 0
 except Exception:
  print('Choice archival refused or incomplete; files remain in the choice directory or private archive. Inspect before retrying; no source was started.',file=sys.stderr);return 1
