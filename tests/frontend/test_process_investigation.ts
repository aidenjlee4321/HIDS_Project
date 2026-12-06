import test from 'node:test';
import assert from 'node:assert/strict';
import {investigationPage,investigationSummary,investigationDetail} from '../../frontend/src/process_investigation_data.ts';
const id='11111111-1111-4111-8111-111111111111';
const event={event_id:id,pid:41,tid:42,action:'exec',activity_wall_time:null,group_handle:'abc',sample_count:0};
const page=(kind:string,items:any[])=>({format:'hids.process.investigation-view/1',view_id:'a'.repeat(32),kind,items,next_cursor:null});
test('investigation pages retain separate thread IDs and require number-only group claims',()=>{
 assert.equal(investigationPage(page('events',[event]),'events').items[0].tid,42);
 const group={handle:'abc',pid:41,event_count:2,source:{activation_id:id},producer_instance_id:id,identity_claim:'number_only_may_be_reused'};
 investigationPage(page('groups',[group]),'groups');
 assert.throws(()=>investigationPage(page('groups',[{...group,identity_claim:'process_entity'}]),'groups'));
 for(const change of [{pid:true},{sample_count:129},{action:'attack'},{activity_wall_time:'made up'}])assert.throws(()=>investigationPage(page('events',[{...event,...change}]),'events'));
 assert.throws(()=>investigationPage(page('events',[event,event]),'events'));
 assert.throws(()=>investigationPage(page('events',[event]),'samples'));
 assert.throws(()=>investigationPage(page('events',[event]),'events','b'.repeat(32)));
});
test('unlinked sample pages preserve escaped bytes and unverified actor association',()=>{
 const sample={sample_id:id,request_event_id:id,linked_event_id:null,outcome:'sampled',historical_event_association:'unverified',executable_preview:{text:'\\xff<script>',truncated:false}};
 assert.equal(investigationPage(page('unlinked',[sample]),'unlinked').items[0].linked_event_id,null);
 for(const bad of [{...sample,historical_event_association:'verified'},{...sample,linked_event_id:'17'},{...sample,outcome:{}},{...sample,executable_preview:{text:'\u202e',truncated:false}}])assert.throws(()=>investigationPage(page('unlinked',[bad]),'unlinked'));
});
test('unavailable and loaded empty families cannot be confused or imply healthy monitoring',()=>{
 const summary={format:'hids.process.investigation-view/1',view_id:'a'.repeat(32),stores_frozen_separately:true,historical_event_association:'unverified',monitoring_status:'not_assessed',control_status:'unknown',history_may_be_incomplete:true,counts:{events:0,samples:0,groups:0,relationships:0,unlinked:0},families:{process:{available:true,snapshot:{view_loaded_at:'date',truncated:false}},context:{available:false,snapshot:null}}};
 assert.equal(investigationSummary(summary).families.context.available,false);
 for(const change of [{monitoring_status:'healthy'},{counts:{...summary.counts,samples:'0'}},{families:{...summary.families,context:{available:false,snapshot:{}}}}])assert.throws(()=>investigationSummary({...summary,...change}));
});

test('investigation sample details also reject malformed shared projection fields',()=>{
 const sample={sample_id:id,linked_event_id:null,executable_display:{encoding:'escaped_bytes',text:null},envelope:{sample_id:id,historical_event_association:'unverified',outcome:'unavailable',cause:{event_id:id,pid:41,tid:42,action:'exec'},timing:{queued_ns:'0',begin_ns:'1',end_ns:'2',clock:'CLOCK_MONOTONIC',begin_at:'2026-12-01T00:00:00Z',end_at:'2026-12-01T00:00:00Z'},witness:{before_ticks:null,after_ticks:null,ticks_per_second:null,consistency:'unknown'},fields:{executable:{state:'denied',value:null},real_uid:{state:'denied',value:null},effective_uid:{state:'denied',value:null}}}};
 assert.doesNotThrow(()=>investigationDetail(sample,'samples',id));
 for(const change of [{cause:{...sample.envelope.cause,pid:{}}},{outcome:'invented'},{witness:{...sample.envelope.witness,before_ticks:{}}},{sample_id:'22222222-2222-4222-8222-222222222222'}])assert.throws(()=>investigationDetail({...sample,envelope:{...sample.envelope,...change}},'samples',id));
 assert.throws(()=>investigationDetail({...sample,linked_event_id:'invalid'},'samples',id));
 assert.deepEqual(investigationDetail({available:false},'samples',id),{available:false});
});
