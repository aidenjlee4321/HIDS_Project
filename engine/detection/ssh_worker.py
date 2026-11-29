"""One-use ordinary SSH evaluator; no journal access, source writes or activation."""
import json
import os
from pathlib import Path
import pwd
import sys
import time
from engine.ingestion.process_control import trusted
from engine.detection import ssh_rule as r
from engine.detection.ssh_findings_store import Store,plan
from api.ssh_view import load_view

CONFIG=Path('/run/hids/ssh-rule/worker.json')
def decision(value):
    r.require(type(value) is dict and set(value)=={'version','plan','source_identity','boot','expires','invocation'})
    r.require(type(value['version']) is int and value['version']==1);plan(value['plan'])
    identity=value['source_identity'];r.require(type(identity) is list and len(identity)==2 and all(type(n) is int and n>=0 for n in identity))
    from engine.ingestion.m1_contract import uuid_valid
    r.require(uuid_valid(value['boot']) and uuid_valid(value['invocation']) and type(value['expires']) is int and 0<value['expires']-time.monotonic()<=120)
    r.require(value['boot']==Path('/proc/sys/kernel/random/boot_id').read_text().strip());return value

def isolation():
    me=pwd.getpwnam('hids-ingest');r.require(os.getuid()==os.geteuid()==me.pw_uid>0 and os.getgid()==os.getegid()==me.pw_gid and set(os.getgroups())|{me.pw_gid}=={me.pw_gid})
    fields=dict(line.split(':',1) for line in Path('/proc/self/status').read_text().splitlines() if ':' in line)
    r.require(fields['NoNewPrivs'].strip()=='1' and all(int(fields[k].strip(),16)==0 for k in ('CapEff','CapPrm','CapInh','CapBnd','CapAmb')))
    r.require(os.statvfs('/var/lib/hids/ssh').f_flag&os.ST_RDONLY and not os.statvfs('/var/lib/hids/ssh-findings').f_flag&os.ST_RDONLY)
    r.require({p.name for p in Path('/etc/hids').iterdir()}==set() and {p.name for p in Path('/var/lib/hids').iterdir()}=={'ssh','ssh-findings'})
    r.require({p.name for p in Path('/run/hids').iterdir()}=={'ssh-rule'})

def run(value):
    value=decision(value);rule=r.load_rule();p=value['plan']
    view=load_view([dict(source_id=p['source'],activation_id=p['activation'])],value['source_identity']);r.require(not view.truncated)
    events=[v['envelope'] for v in view._events.values()]
    # Recheck the invocation at transaction admission and immediately before
    # COMMIT, including empty snapshots and the final completion marker.
    store=Store(authorize=lambda:r.require(time.monotonic()<value['expires']))
    try:
        store.freeze(p,events)
        for e in events:
            r.require(time.monotonic()<value['expires']);store.put(p,e,rule)
        store.complete(p)
        return 0
    finally:store.close()
def main():
    try:
        r.require(len(sys.argv)==1);isolation();value=json.loads(trusted(CONFIG,16384,0o440));return run(value)
    except Exception:return 1
if __name__=='__main__':raise SystemExit(main())
