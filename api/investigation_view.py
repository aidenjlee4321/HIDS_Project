"""CE-3A frozen presentation indexes; no process identity, OS reads or writes."""
import base64
import hashlib
import hmac
import os
import re
import secrets
import time
from api.history_view import ViewError, _require, _copy, _bytes
from api.history_bounds import BoundsError
from engine.ingestion import process_contract as c

FORMAT='hids.process.investigation-view/1'
PREFIX='/v0/process-investigation'
LIMITS=dict(events=128,intervals=128,samples=128,groups=128,relationships=128,request_links=128,page_items=20,response_bytes=65536,detail_bytes=32768,serialized_view_bytes=4194304,input_bytes=4194304)
KINDS=('events','samples','groups','relationships','unlinked','event-samples','group-events')


class Budget:
    def __init__(self,*,clock=time.monotonic):
        self.clock=clock;self.deadline=clock()+2;self.used=0
    def check(self):
        if self.clock()>=self.deadline:raise BoundsError('view budget exceeded')
    def consume(self,size):
        self.check()
        if size>LIMITS['input_bytes']-self.used:raise BoundsError('view byte limit exceeded')
        self.used+=size


class ContextUnavailable(ViewError):pass


def partition(event):
    s=event['source']
    return tuple(s[k] for k in ('adapter','mode','profile','source_id','activation_id','boot_id'))+(event['producer_instance_id'],)


class InvestigationView:
    def __init__(self,process,context,*,budget=None):
        self.budget=budget or Budget();self.budget.check()
        self.events=_copy(process._events) if process is not None else {}
        self.samples=_copy(context._events) if context is not None else {}
        _require(len(self.events)<=128 and len(self.samples)<=128)
        self.families=dict(process=dict(available=process is not None,snapshot=process.summary() if process is not None else None),context=dict(available=context is not None,snapshot=context.summary() if context is not None else None))
        self.event_order=sorted(self.events,key=lambda k:int(self.events[k]['arrival_ordinal']),reverse=True)
        self.sample_order=sorted(self.samples,key=lambda k:int(self.samples[k]['arrival_ordinal']),reverse=True)
        self.groups=[];self.group_index={};self.event_group={};self.relations=[];self.links={};self.event_samples={key:[] for key in self.events}
        for key in self.event_order:
            self.budget.check();event=self.events[key]['envelope'];number=partition(event)+(event['native']['tgid'],)
            if number not in self.group_index:
                self.group_index[number]=len(self.groups);self.groups.append(dict(pid=number[-1],source=_copy(event['source']),producer_instance_id=event['producer_instance_id'],event_ids=[]))
            index=self.group_index[number];self.groups[index]['event_ids'].append(key);self.event_group[key]=index
        scopes={}
        for key in self.sample_order:
            self.budget.check();sample=self.samples[key]['envelope'];s=sample['source'];activation=(s['source_id'],s['activation_id'])
            if activation in scopes and scopes[activation]!=s:raise ContextUnavailable()
            scopes[activation]=s
            cause=sample['cause'];original=self.events.get(cause['event_id']);linked=None
            if original is not None:
                event=original['envelope'];e=event['source'];n=event['native']
                if (s['mode']==e['mode'] and s['source_id']==e['source_id'] and s['boot_id']==e['boot_id'] and s['lifecycle_activation_id']==e['activation_id']
                    and (cause['pid'],cause['tid'],cause['action'])==(n['tgid'],n['tid'],event['normalized']['event']['action'])):
                    linked=cause['event_id'];self.event_samples[linked].append(key)
            self.links[key]=linked
        for key in self.event_order:
            self.budget.check();event=self.events[key]['envelope'];native=event['native'];parent=native['parent']
            if parent is not None and parent['tgid']>0:
                candidate=self.group_index.get(partition(event)+(parent['tgid'],))
                self.relations.append(dict(event_id=key,action=event['normalized']['event']['action'],pid=native['tgid'],tid=native['tid'],reported_parent=_copy(parent),candidate_index=candidate))
        self.unlinked=[key for key in self.sample_order if self.links[key] is None]
        self.serialized_bytes=_bytes(dict(events=self.events,samples=self.samples,families=self.families,groups=self.groups,relations=self.relations,links=self.links,event_samples=self.event_samples))
        _require(self.serialized_bytes<=LIMITS['serialized_view_bytes']);self.budget.check()
        self.id=secrets.token_hex(16);self.loaded_at=c.utc_now();self.secret=secrets.token_bytes(32)

    def summary(self):
        return dict(format=FORMAT,view_id=self.id,view_loaded_at=self.loaded_at,history_only=True,monitoring_status='not_assessed',control_status='unknown',history_may_be_incomplete=True,historical_event_association='unverified',ordering='lifecycle_storage_arrival_descending',stores_frozen_separately=True,families=_copy(self.families),counts=dict(events=len(self.events),samples=len(self.samples),groups=len(self.groups),relationships=len(self.relations),unlinked=len(self.unlinked)),limits=dict(LIMITS))

    def seal(self,payload,session):
        raw=c.dump(dict(v=1,view=self.id,**payload)).encode('ascii')
        mac=hmac.digest(self.secret,hashlib.sha256(session.encode()).digest()+b'\0'+raw,'sha256')
        return base64.urlsafe_b64encode(raw+mac).decode().rstrip('=')

    def open(self,text,session):
        try:
            _require(type(text) is str and re.fullmatch('[A-Za-z0-9_-]{1,512}',text))
            data=base64.urlsafe_b64decode(text+'='*((-len(text))%4));_require(len(data)>32 and base64.urlsafe_b64encode(data).decode().rstrip('=')==text)
            raw,mac=data[:-32],data[-32:];_require(hmac.compare_digest(mac,hmac.digest(self.secret,hashlib.sha256(session.encode()).digest()+b'\0'+raw,'sha256')))
            value=c.decode(raw);_require(c.dump(value).encode()==raw and type(value['v']) is int and value['v']==1 and value['view']==self.id)
            return value
        except Exception:raise ViewError() from None

    def group_handle(self,index,session):return self.seal(dict(kind='group',index=index),session)
    def group_number(self,handle,session):
        value=self.open(handle,session)
        _require(set(value)=={'v','view','kind','index'} and value['kind']=='group' and type(value['index']) is int and 0<=value['index']<len(self.groups))
        return value['index']
    def group(self,index,session):
        value=self.groups[index]
        return dict(handle=self.group_handle(index,session),pid=value['pid'],source=_copy(value['source']),producer_instance_id=value['producer_instance_id'],event_count=len(value['event_ids']),label='Other observations with this reported PID',identity_claim='number_only_may_be_reused')
    def event_item(self,key,session):
        value=self.events[key];event=value['envelope'];n=event['native']
        return dict(event_id=key,action=event['normalized']['event']['action'],pid=n['tgid'],tid=n['tid'],observed_at=event['timestamps']['observed_at'],received_at=value['received_at'],arrival_ordinal=value['arrival_ordinal'],activity_wall_time=None,group_handle=self.group_handle(self.event_group[key],session),sample_count=len(self.event_samples[key]))
    def sample_item(self,key):
        value=self.samples[key];s=value['envelope'];text=value['executable_display']['text']
        return dict(sample_id=key,sampled_at=s['timing']['begin_at'],outcome=s['outcome'],linked_event_id=self.links[key],request_event_id=s['cause']['event_id'],historical_event_association='unverified',executable_preview=dict(text=text[:160] if text is not None else None,truncated=text is not None and len(text)>160))
    def detail(self,kind,key,session):
        if kind=='events':
            _require(key in self.events);value=_copy(self.events[key]);value.update(self.event_item(key,session));value['sample_list_path']=PREFIX+'/events/'+key+'/samples'
            parent=value['envelope']['native']['parent'];index=self.group_index.get(partition(value['envelope'])+(parent['tgid'],)) if parent and parent['tgid']>0 else None
            value['parent_number_group']=self.group_handle(index,session) if index is not None else None
        elif kind=='samples':
            _require(key in self.samples);value=_copy(self.samples[key]);value['linked_event_id']=self.links[key]
        elif kind=='groups':value=self.group(self.group_number(key,session),session)
        else:raise ViewError()
        _require(_bytes(value)<=32768);return value
    def page(self,kind,session,cursor=None,*,key=None):
        _require(kind in KINDS)
        if kind=='event-samples':_require(key in self.events);order=self.event_samples[key]
        elif kind=='group-events':_require(type(key) is int and 0<=key<len(self.groups));order=self.groups[key]['event_ids']
        else:
            _require(key is None)
            order={'events':self.event_order,'samples':self.sample_order,'unlinked':self.unlinked,'groups':list(range(len(self.groups))),'relationships':self.relations}[kind]
        index=0
        if cursor is not None:
            value=self.open(cursor,session)
            _require(set(value)=={'v','view','kind','key','next'} and value['kind']==kind and type(value['key']) is type(key) and value['key']==key and type(value['next']) is int and 0<value['next']<len(order));index=value['next']
        items=[]
        for entry in order[index:index+20]:
            if kind in ('events','group-events'):item=self.event_item(entry,session)
            elif kind in ('samples','event-samples','unlinked'):item=self.sample_item(entry)
            elif kind=='groups':item=self.group(entry,session)
            else:
                item={k:_copy(v) for k,v in entry.items() if k!='candidate_index'};number=entry['candidate_index'];item['parent_number_group']=self.group_handle(number,session) if number is not None else None;item['relationship_claim']='reported_numbers_only'
            items.append(item)
        index+=len(items)
        result=dict(format=FORMAT,view_id=self.id,kind=kind,items=items,next_cursor=self.seal(dict(kind=kind,key=key,next=index),session) if index<len(order) else None)
        _require(_bytes(result)<=65536);return result
    def continuation(self,session,cursor):
        value=self.open(cursor,session);_require(set(value)=={'v','view','kind','key','next'})
        return self.page(value['kind'],session,cursor,key=value['key'])


def load_view(config,*,clock=time.monotonic):
    from api.process_view import _load as process_load,STORE
    from api.context_view import _load as context_load,PATH
    budget=Budget(clock=clock)
    def family(name,path,loader):
        part=config[name]
        if part is None:return None
        try:
            budget.check();_require(os.statvfs(path.parent).f_flag&os.ST_RDONLY)
            return loader(path,part['selected'],part['identity'],budget=budget)
        except Exception:return None
    process=family('process',STORE,process_load);context=family('context',PATH,context_load);budget.check()
    try:return InvestigationView(process,context,budget=budget)
    except (ViewError,ContextUnavailable):
        budget.check()
        if context is None:raise
        return InvestigationView(process,None,budget=budget)
