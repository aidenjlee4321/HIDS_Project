import test from 'node:test';
import assert from 'node:assert/strict';
import {contextReason,contextDuration,contextPage} from '../../frontend/src/process_context_data.ts';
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
