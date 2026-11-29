"""R-03 typed filtering of already validated frozen memory. No storage/source reads."""
import base64
import datetime as dt
import hashlib
import hmac
import json
import re
from urllib.parse import unquote_to_bytes
from api.history_view import ViewError,escaped

PATHS={'process':'/v0/search/process','events':'/v0/search/audit-events','findings':'/v0/search/findings'}
SCOPES=('dashboard:search','dashboard:inspect-search','dashboard:ssh','dashboard:ssh-findings')
FORMAT='hids.snapshot-search/1'
class InvalidSearch(ValueError):pass

def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False)
def require(value):
 if not value:raise InvalidSearch()
def instant(value):
 require(type(value) is str and re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}Z',value))
 try:return dt.datetime.strptime(value,'%Y-%m-%dT%H:%M:%S.%fZ').replace(tzinfo=dt.timezone.utc)
 except ValueError:raise InvalidSearch() from None

def query(raw,family):
 require(family in PATHS and type(raw) is bytes and len(raw)<=1024)
 values={}
 if raw:
  require(len(raw.split(b'&'))<=6)
  for pair in raw.split(b'&'):
   key,sep,value=pair.partition(b'=');require(sep and key in (b'pid',b'action',b'evaluation',b'from',b'before',b'cursor') and key.decode() not in values and value)
   require(not re.search(rb'%(?![0-9a-fA-F]{2})',value))
   try:text=unquote_to_bytes(value.replace(b'+',b' ')).decode('utf-8','strict')
   except (ValueError,UnicodeError):raise InvalidSearch() from None
   require(text and all(32<=ord(c)<127 for c in text));values[key.decode()]=text
 cursor=values.pop('cursor',None)
 if cursor is not None:require(re.fullmatch('[A-Za-z0-9_-]{1,512}',cursor))
 if 'pid' in values:
  require(re.fullmatch('[1-9][0-9]{0,9}',values['pid']));require(int(values['pid'])<=(2147483647 if family=='process' else 4294967295))
 if 'action' in values:require(family=='process' and values['action'] in ('fork','exec','exit'))
 if 'evaluation' in values:require(family!='process' and values['evaluation'] in ('unevaluated','pending','matched','no_match','unable','error'))
 for name in ('from','before'):
  if name in values:instant(values[name])
 if 'from' in values and 'before' in values:require(instant(values['from'])<instant(values['before']))
 return dict(sorted(values.items())),cursor

def fields(view,family,key):
 value=view._events[key] if family!='findings' else view._findings[key]
 if family=='process':
  event=value['envelope'];return event['native']['tgid'],event['normalized']['event']['action'],None,event['timestamps']['observed_at']
 event=value if family=='events' else view._events[value['event_id']]
 return event['execution']['pid'],None,event['evaluation_state'],value['imported_at'] if family=='events' else value['created_at']

def item(view,family,key):
 value=view.detail('process' if family=='process' else family,key)
 if family=='process':
  e=value['envelope'];return dict(event_id=key,arrival_ordinal=value['arrival_ordinal'],received_at=value['received_at'],action=e['normalized']['event']['action'],pid=e['native']['tgid'],tid=e['native']['tid'],observed_at=e['timestamps']['observed_at'],activity_wall_time=None,activity_wall_time_reason='not_emitted_by_source')
 if family=='events':
  e=value['execution'];return dict(event_id=value['event_id'],imported_at=value['imported_at'],exe_preview=escaped(e['exe_base64']),pid=e['pid'],ppid=e['ppid'],uid=e['uid'],euid=e['euid'],success=e['success'],result=e['result'],evaluation_state=value['evaluation_state'])
 value.pop('rule');return value

def page(view,family,session,raw=b''):
 filters,cursor=query(raw,family)
 order=view._finding_order if family=='findings' else view._event_order
 cap=32 if family=='findings' else 128
 if len(order)>cap:raise ViewError()
 lower=instant(filters['from']) if 'from' in filters else None;upper=instant(filters['before']) if 'before' in filters else None
 matches=[]
 for key in order:
  pid,action,evaluation,stamp=fields(view,family,key)
  if 'pid' in filters and pid!=int(filters['pid']):continue
  if 'action' in filters and action!=filters['action']:continue
  if 'evaluation' in filters and evaluation!=filters['evaluation']:continue
  if lower is not None or upper is not None:
   try:when=dt.datetime.fromisoformat(stamp);require(when.tzinfo is not None)
   except (ValueError,TypeError):raise ViewError() from None
   if lower is not None and when<lower or upper is not None and when>=upper:continue
  matches.append(key)
 fingerprint=hashlib.sha256(canonical(filters).encode()).hexdigest()
 def payload(index):return dict(v=1,view=view.id,family=family,next=index,filter=fingerprint)
 def encode(index):
  data=canonical(payload(index)).encode();mac=hmac.digest(view._cursor_key,hashlib.sha256(session.encode()).digest()+b'\0search\0'+data,'sha256')
  return base64.urlsafe_b64encode(data+mac).decode().rstrip('=')
 index=0
 if cursor is not None:
  try:
   decoded=base64.urlsafe_b64decode(cursor+'='*((-len(cursor))%4));require(len(decoded)>32 and base64.urlsafe_b64encode(decoded).decode().rstrip('=')==cursor)
   data,mac=decoded[:-32],decoded[-32:];require(hmac.compare_digest(mac,hmac.digest(view._cursor_key,hashlib.sha256(session.encode()).digest()+b'\0search\0'+data,'sha256')))
   value=json.loads(data);require(type(value) is dict and type(value.get('v')) is int and type(value.get('next')) is int and 0<value['next']<len(matches) and canonical(value).encode()==data and value==payload(value['next']));index=value['next']
  except (ValueError,KeyError,TypeError,UnicodeError):raise InvalidSearch() from None
 coverage=dict(limit=cap,truncated=view.truncated if family=='process' else None,selected_activations=json.loads(canonical(view._selected)) if family=='process' else None,selected_bindings_count=view._counts['bindings'] if family!='process' else None)
 def envelope(items,index):return dict(format=FORMAT,family=family,view_id=view.id,filters=filters,matched=len(matches),snapshot_count=len(order),ordering='storage_arrival_descending' if family=='process' else 'import_time_event_id_descending' if family=='events' else 'creation_time_finding_id_descending',loaded_at=view.loaded_at,coverage=coverage,items=items,next_cursor=encode(index) if index<len(matches) else None)
 items=[]
 while index<len(matches) and len(items)<20:
  candidate=items+[item(view,family,matches[index])]
  if len(canonical(envelope(candidate,index+1)).encode())>65536:
   if not items:raise ViewError()
   break
  items=candidate;index+=1
 result=envelope(items,index)
 if len(canonical(result).encode())>65536:raise ViewError()
 return result
