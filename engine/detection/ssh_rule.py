"""R-07 content-pinned informational predicate on already validated SSH data."""
import hashlib
import ipaddress
import json
from pathlib import Path
import re
import stat
from engine.ingestion import m2_contract as c

RULE_ID='linux.ssh.invalid-account-message'
RULE_HASH='21164f680e35cedb25f703f32abf6d0a85679d7941b61043fa90363ae53cc91d'
REFERENCE=dict(id=RULE_ID,revision='1',hash=RULE_HASH)
PATH=Path(__file__).resolve().parents[2]/'rules/ssh/invalid-account.json'
PREDICATE='openssh.invalid-user.ipv4-ascii/1'
PRODUCER=dict(_COMM='sshd-session',_EXE='/usr/lib/openssh/sshd-session')
EXPLANATION='SSH emitted an Invalid user message for this connection. Typos, stale configuration or account-lookup problems may explain it. This does not establish a password check or malicious intent.'

def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False)
def digest(value):return hashlib.sha256(canonical(value).encode('ascii')).hexdigest()
def require(value):
    if not value:raise ValueError('ssh_rule_contract')
def validate_rule(value):
    require(type(value) is dict and digest(value)==RULE_HASH)
    return json.loads(canonical(value))
def reference(value):require(type(value) is dict and canonical(value)==canonical(REFERENCE));return dict(REFERENCE)
def load_rule():
    require(PATH.resolve()==PATH)
    for parent in PATH.parents:
        info=parent.lstat();require(info.st_uid==0 and stat.S_ISDIR(info.st_mode) and not info.st_mode&0o022)
    info=PATH.lstat();require(stat.S_ISREG(info.st_mode) and info.st_uid==0 and info.st_nlink==1 and stat.S_IMODE(info.st_mode)==0o644 and info.st_size<=4096)
    return validate_rule(json.loads(PATH.read_text()))
def evaluate(event,rule):
    validate_rule(rule)
    try:c.validate_event(event)
    except Exception:return 'error','invalid_source_entry',{}
    if event['message_type']=='journal_rejection':return 'unable','source_entry_rejected',{}
    f=event['fields']
    if any(f[k]!=v for k,v in PRODUCER.items()):return 'unable','unsupported_rule_producer',{}
    text=f['MESSAGE']
    if not text.startswith('Invalid user'):return 'no_match','not_invalid_account_message',{}
    match=re.fullmatch(r'Invalid user ([A-Za-z0-9_.@-]{1,32}) from ([0-9.]{7,15}) port ([0-9]{1,5})',text)
    if not match:return 'unable','unsupported_message_shape',{}
    try:
        address=str(ipaddress.IPv4Address(match[2]));port=int(match[3])
        require(address==match[2] and str(port)==match[3] and 1<=port<=65535)
    except (ValueError,ipaddress.AddressValueError):return 'unable','unsupported_message_shape',{}
    return 'matched','exact_invalid_account_message',dict(predicate=PREDICATE,producer=dict(PRODUCER))
