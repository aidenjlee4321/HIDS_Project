import copy
import hashlib
import os
from types import SimpleNamespace
import unittest
from unittest.mock import patch
from api.investigation_view import InvestigationView,Budget,ContextUnavailable,load_view,LIMITS
from api.history_bounds import BoundsError
from api.history_view import ViewError
from api.process_view import ProcessView
from api.context_view import ContextView
from engine.ingestion import context_contract as c
from test_process_view import rows as process_rows
from test_context_view import rows as context_rows


def fixture(events=25,samples=25,*,change=None,process_change=None):
    pr,ps=process_rows(events)
    if process_change:process_change(pr)
    process=ProcessView(pr,ps)
    cr,cs=context_rows(samples)
    event=next(iter(process._events.values()))['envelope'] if process._events else None
    for row in cr:
        sample=c.decode(row['envelope'].encode());s=sample['source']
        if event:
            source=event['source'];s.update(mode='live',source_id=source['source_id'],lifecycle_activation_id=source['activation_id'],boot_id=source['boot_id'])
            sample['cause']=dict(event_id=event['event_id'],pid=event['native']['tgid'],tid=event['native']['tid'],action=event['normalized']['event']['action'])
        else:s['mode']='live'
        if change:change(sample,row)
        raw=c.c.dump(sample);row.update(envelope=raw,digest=hashlib.sha256(raw.encode()).hexdigest(),request_event_id=sample['cause']['event_id'],**{key:s[key] for key in ('source_id','activation_id','boot_id','generation')})
    selected=[dict(source_id=c.decode(row['envelope'].encode())['source']['source_id'],activation_id=row['activation_id']) for row in cr[:1]] or [dict(cs[0])]
    return process,ContextView(cr,selected)


def rewrite(row,event):
    raw=c.c.dump(event);n=event['native']
    row.update(envelope=raw,digest=hashlib.sha256(raw.encode()).hexdigest(),pid=n['tgid'],tid=n['tid'],producer_id=event['producer_instance_id'])


class InvestigationTests(unittest.TestCase):
    def test_exact_request_links_multiple_samples_lossless_values_and_immutable_detail(self):
        p,cx=fixture();v=InvestigationView(p,cx);s='session'
        self.assertEqual(v.summary()['counts']['unlinked'],0)
        event=next(iter(p._events));d=v.detail('events',event,s)
        self.assertEqual(d['sample_count'],25);self.assertIsNone(d['activity_wall_time'])
        page=v.page('event-samples',s,key=event);self.assertEqual(len(page['items']),20)
        self.assertEqual(len(v.continuation(s,page['next_cursor'])['items']),5)
        sample=v.detail('samples',page['items'][0]['sample_id'],s)
        self.assertEqual(sample['linked_event_id'],event);self.assertEqual(sample['envelope']['historical_event_association'],'unverified')
        self.assertEqual(sample['envelope']['witness']['before_ticks'],str(2**64-1));self.assertIn('\\xff',sample['executable_display']['text'])
        p._events.clear();cx._events.clear();d['envelope']['native']['tgid']=99
        self.assertEqual(v.detail('events',event,s)['envelope']['native']['tgid'],41)
        self.assertTrue(v.summary()['stores_frozen_separately']);self.assertNotIn('entity_id',d)

    def test_wrong_boot_source_activation_event_number_thread_or_action_never_pid_join(self):
        changes=[lambda v,r:v['source'].update(boot_id='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa'),lambda v,r:v['source'].update(source_id='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa'),lambda v,r:v['source'].update(lifecycle_activation_id='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa'),lambda v,r:v['cause'].update(event_id='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa'),lambda v,r:v['cause'].update(pid=43),lambda v,r:v['cause'].update(tid=43),lambda v,r:v['cause'].update(action='exec')]
        for change in changes:
            p,cx=fixture(samples=1,change=change);v=InvestigationView(p,cx)
            self.assertEqual(v.summary()['counts']['unlinked'],1)
            self.assertIsNone(v.page('unlinked','s')['items'][0]['linked_event_id'])

    def test_conflicting_generation_per_context_activation_refused(self):
        p,cx=fixture(samples=2,change=lambda v,r:v['source'].update(generation='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa') if r['ordinal']==2 else None)
        with self.assertRaises(ContextUnavailable):InvestigationView(p,cx)

    def test_number_groups_preserve_reuse_thread_events_and_producer_partition(self):
        p,cx=fixture(samples=0);v=InvestigationView(p,cx)
        self.assertEqual(v.summary()['counts']['groups'],1)
        group=v.page('groups','s')['items'][0]
        self.assertEqual(group['identity_claim'],'number_only_may_be_reused')
        self.assertEqual(group['event_count'],25);self.assertNotIn('state',group)
        handle=group['handle'];index=v.group_number(handle,'s')
        page=v.page('group-events','s',key=index);self.assertEqual(len(v.continuation('s',page['next_cursor'])['items']),5)
        for session in ('other',):
            with self.assertRaises(ViewError):v.group_number(handle,session)
        def separate(rows):
            event=c.c.decode(rows['events'][1]['envelope'].encode());event['producer_instance_id']='aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa';rewrite(rows['events'][1],event)
            interval=copy.deepcopy(rows['intervals'][0]);interval['producer_id']=event['producer_instance_id'];rows['intervals'].append(interval)
        p,cx=fixture(process_change=separate,samples=0);self.assertEqual(InvestigationView(p,cx).summary()['counts']['groups'],2)

    def test_parent_fields_are_record_facts_and_candidate_is_number_navigation_only(self):
        def parent(rows):
            event=c.c.decode(rows['events'][2]['envelope'].encode());event['native'].update(tgid=29,tid=30);event['normalized']['process'].update(pid=29,thread={'id':30});rewrite(rows['events'][2],event)
        p,cx=fixture(process_change=parent,samples=0);v=InvestigationView(p,cx)
        values=v.page('relationships','s')['items'];self.assertTrue(values)
        self.assertTrue(all(item['relationship_claim']=='reported_numbers_only' for item in values))
        self.assertTrue(any(item['parent_number_group'] is not None for item in values))
        for item in values:self.assertNotIn('parent_entity_id',item)

    def test_cursor_kind_session_view_handle_and_unknown_id_denial(self):
        p,cx=fixture();v=InvestigationView(p,cx);cursor=v.page('events','s')['next_cursor']
        for kind,session in [('samples','s'),('events','other')]:
            with self.assertRaises(ViewError):v.page(kind,session,cursor)
        for token in ('x',cursor+'x',v.seal(dict(kind='events',key=None,next=True),'s')):
            with self.assertRaises(ViewError):v.continuation('s',token)
        with self.assertRaises(ViewError):InvestigationView(p,cx).continuation('s',cursor)
        with self.assertRaises(ViewError):v.detail('events','aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa','s')

    def test_missing_families_remain_distinct_from_loaded_empty(self):
        p,cx=fixture(events=0,samples=0)
        for process,context in ((p,None),(None,cx),(None,None)):
            v=InvestigationView(process,context);summary=v.summary()
            self.assertEqual(summary['families']['process']['available'],process is not None)
            self.assertEqual(summary['families']['context']['available'],context is not None)
            self.assertTrue(summary['history_may_be_incomplete']);self.assertEqual(summary['control_status'],'unknown')

    def test_shared_input_budget_fallback_and_deadline_not_reset(self):
        p,cx=fixture(samples=2);config=dict(process=dict(selected=[],identity=[]),context=dict(selected=[],identity=[]));clock=[0.]
        def lifecycle(*args,budget):budget.consume(10);clock[0]=1.;return p
        def context(*args,budget):self.assertEqual(budget.used,10);self.assertEqual(budget.deadline,2.);budget.consume(LIMITS['input_bytes']);return cx
        with patch('api.process_view._load',side_effect=lifecycle),patch('api.context_view._load',side_effect=context),patch('api.investigation_view.os.statvfs',return_value=SimpleNamespace(f_flag=os.ST_RDONLY)):
            view=load_view(config,clock=lambda:clock[0]);self.assertTrue(view.families['process']['available']);self.assertFalse(view.families['context']['available'])
        def slow(*args,budget):clock[0]=3.;return cx
        clock[0]=0.
        with patch('api.process_view._load',side_effect=lifecycle),patch('api.context_view._load',side_effect=slow),patch('api.investigation_view.os.statvfs',return_value=SimpleNamespace(f_flag=os.ST_RDONLY)):
            with self.assertRaises(BoundsError):load_view(config,clock=lambda:clock[0])

if __name__=='__main__':unittest.main()
