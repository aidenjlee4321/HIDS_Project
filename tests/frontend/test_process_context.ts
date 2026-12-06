import test from 'node:test';
import assert from 'node:assert/strict';
import {contextReason,contextDuration,contextPage,contextDetail} from '../../frontend/src/process_context_data.ts';
test('sample context keeps lossless duration and availability separate from actor identity',()=>{
 assert.equal(contextDuration('18446744073709551613','18446744073709551615'),'0.000002 ms');
 assert.equal(contextDuration('2','1'),'Unknown');assert.equal(contextReason('__proto__'),'Unknown');
 assert.match(contextReason('denied'),/permission denied/);assert.match(contextReason('changed'),/withheld/);
});
function page(){return {format:'hids.process.context-view/1',view_id:'a'.repeat(32),next_cursor:null,items:[{sample_id:'11111111-1111-4111-8111-111111111111',historical_event_association:'unverified',outcome:'sampled',sampled_at:'2026-12-01T00:00:00.000000Z',field_states:{executable:'observed',real_uid:'observed',effective_uid:'denied'},executable_preview:{text:'\\xff</pre><img src=x>',truncated:false}}]};}
test('sample page bounds, scope witnesses and escaped display are checked before rendering',()=>{
 assert.equal(contextPage(page()).items.length,1);
 for(const mutate of [(v:any)=>v.items.push(v.items[0]),(v:any)=>v.items[0].historical_event_association='verified',(v:any)=>v.items[0].executable_preview.text='\x1bcontrol',(v:any)=>v.items[0].field_states.executable='__proto__',(v:any)=>v.next_cursor='bad%cursor',(v:any)=>v.items=Array(21).fill(v.items[0])]){
  const v=page();mutate(v);assert.throws(()=>contextPage(v));
 }
 assert.throws(()=>contextPage(page(),'b'.repeat(32)));
});

const sampleId='66666666-6666-4666-8666-666666666666',eventId='77777777-7777-4777-8777-777777777777';
function detail():any{return {sample_id:sampleId,received_at:'2026-12-01T10:00:00.000002Z',executable_display:{encoding:'escaped_bytes',text:'/controlled/\\xff executable'},envelope:{sample_id:sampleId,historical_event_association:'unverified',outcome:'sampled',cause:{event_id:eventId,pid:17,tid:19,action:'exec'},timing:{queued_ns:'1000000000',begin_ns:'1000000001',end_ns:'1000000002',clock:'CLOCK_MONOTONIC',begin_at:'2026-12-01T10:00:00.000001Z',end_at:'2026-12-01T10:00:00.000002Z'},witness:{before_ticks:'18446744073709551615',after_ticks:'18446744073709551615',ticks_per_second:100,consistency:'consistent'},fields:{executable:{state:'observed',value:['L2NvbnRyb2xsZWQ=']},real_uid:{state:'observed',value:0},effective_uid:{state:'observed',value:4294967295}}}};}
function withheld(outcome:string){const v=detail();v.envelope.outcome=outcome;v.envelope.witness={before_ticks:null,after_ticks:null,ticks_per_second:null,consistency:outcome==='changed'?'changed':'unknown'};for(const k of Object.keys(v.envelope.fields))v.envelope.fields[k]={state:outcome==='unavailable'?'denied':outcome,value:null};v.executable_display.text=null;return v;}
test('sample details preserve maximum ticks and numeric UIDs, unavailable values and wall-clock adjustments',()=>{
 assert.equal(contextDetail(detail(),sampleId).envelope.witness.before_ticks,'18446744073709551615');
 for(const outcome of ['unavailable','changed','budget','skipped_age'])assert.equal(contextDetail(withheld(outcome),sampleId).executable_display.text,null);
 const adjusted=detail();adjusted.envelope.timing.end_at='2026-12-01T09:00:00.000000Z';assert.doesNotThrow(()=>contextDetail(adjusted,sampleId));
 assert.deepEqual(contextDetail({available:false},sampleId),{available:false});
});
test('detail identity and request primitives must belong to the selected sample',()=>{
 for(const mutate of [(v:any)=>v.envelope.sample_id=eventId,(v:any)=>v.sample_id=eventId,(v:any)=>v.envelope.cause.pid={},(v:any)=>v.envelope.cause.tid=true,(v:any)=>v.envelope.cause.event_id='invalid',(v:any)=>v.envelope.cause.action='exit',(v:any)=>v.envelope.historical_event_association='verified']){const v=detail();mutate(v);assert.throws(()=>contextDetail(v,sampleId));}
});
test('witnesses and monotonic numbers reject objects, overflow and contradictory ordering',()=>{
 for(const mutate of [(v:any)=>v.envelope.witness.before_ticks={},(v:any)=>v.envelope.witness.after_ticks='18446744073709551616',(v:any)=>v.envelope.witness.ticks_per_second=null,(v:any)=>v.envelope.timing.begin_ns='18446744073709551616',(v:any)=>v.envelope.timing.end_ns='1',(v:any)=>v.envelope.timing.clock='CLOCK_REALTIME',(v:any)=>v.envelope.timing.begin_at={}]){const v=detail();mutate(v);assert.throws(()=>contextDetail(v,sampleId));}
});
test('numeric UID and executable availability labels cannot hide malformed or unknown values',()=>{
 for(const mutate of [(v:any)=>v.envelope.fields.real_uid.value={},(v:any)=>v.envelope.fields.effective_uid.value=4294967296,(v:any)=>v.envelope.fields.real_uid.value=true,(v:any)=>v.envelope.fields.executable.state='__proto__',(v:any)=>v.executable_display.text=null,(v:any)=>v.executable_display.text='\u202e',(v:any)=>v.envelope.fields.real_uid.state='denied']){const v=detail();mutate(v);assert.throws(()=>contextDetail(v,sampleId));}
});
test('withheld outcomes never display observed values or a conflicting disposition',()=>{
 const contradictory=detail();contradictory.envelope.outcome='changed';assert.throws(()=>contextDetail(contradictory,sampleId));
 for(const outcome of ['unavailable','changed','budget','skipped_age']){const v=withheld(outcome);v.envelope.fields.real_uid={state:'observed',value:0};assert.throws(()=>contextDetail(v,sampleId));}
 const v=withheld('budget');v.envelope.fields.real_uid.state='denied';assert.throws(()=>contextDetail(v,sampleId));
});
