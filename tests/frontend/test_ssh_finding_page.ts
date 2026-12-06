import test from 'node:test';
import assert from 'node:assert/strict';
import {findingPage} from '../../frontend/src/ssh_finding_page.ts';
const row=(n=1)=>({finding_id:String(n).padStart(64,'0'),event_key:'e'.repeat(64)});
const frame=():any=>({format:'hids.ssh.findings-view/1',view_id:'a'.repeat(32),items:[row()],next_cursor:null,truncated:false,omitted_missing_source:0,incomplete_bindings:0,evaluation_counts:{matched:1}});
test('existing sparse counts and a genuine empty evaluation snapshot remain valid',()=>{
 assert.equal(findingPage(frame()).evaluation_counts.matched,1);
 const empty={...frame(),items:[],evaluation_counts:{}};assert.deepEqual(findingPage(empty).evaluation_counts,{});
});
test('missing count objects and malformed or unknown counters are not invented zeroes',()=>{
 for(const counts of [undefined,null,[],{matched:-1},{matched:1.5},{matched:'1'},{matched:NaN},{matched:Infinity},{matched:1,confidence:1}])assert.throws(()=>findingPage({...frame(),evaluation_counts:counts}));
});
test('finding rows cannot contradict a reported zero match count',()=>{
 for(const counts of [{},{matched:0}])assert.throws(()=>findingPage({...frame(),evaluation_counts:counts}));
});
test('page envelope and bounded identifiers, rows and cursors are validated',()=>{
 for(const patch of [{view_id:'bad'},{truncated:'false'},{incomplete_bindings:-1},{omitted_missing_source:0.5},{next_cursor:'?cursor'},{next_cursor:'x'.repeat(513)},{items:[row(),row()]},{items:[{...row(),event_key:'bad'}]},{items:Array.from({length:21},(_,i)=>row(i+1)),evaluation_counts:{matched:21}},{extra:true}])assert.throws(()=>findingPage({...frame(),...patch}));
});
test('all pages retain frozen view and counter metadata',()=>{
 const first=findingPage(frame());
 for(const patch of [{view_id:'b'.repeat(32)},{truncated:true},{incomplete_bindings:1},{omitted_missing_source:1},{evaluation_counts:{matched:2}},{evaluation_counts:{matched:1,error:1}}])assert.throws(()=>findingPage({...frame(),...patch},first));
});
test('explicit zero and omitted sparse zero have the same metadata meaning',()=>{
 const first=findingPage(frame());const next={...frame(),evaluation_counts:{matched:1,no_match:0,error:0,unable:0}};
 assert.doesNotThrow(()=>findingPage(next,first));
});
