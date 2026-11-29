import test from 'node:test';
import assert from 'node:assert/strict';
import {SnapshotPages} from '../../frontend/src/snapshot_pages.ts';
const frame=(count=20,next:string|null='next',view='a'.repeat(32),family='process')=>({format:family==='process'?'hids.process.history-view/1':'hids.m4.history-view/1',view_id:view,items:Array.from({length:count},(_,i)=>family==='process'?{event_id:'11000000-0000-4000-8000-'+String(i).padStart(12,'0'),action:'exec',pid:i+1,tid:i+1,observed_at:'2026-11-14T12:00:00.000000Z'}:family==='events'?{event_id:String(i).padStart(64,'0'),pid:i+1,imported_at:'2026-11-14T12:00:00.000000Z',evaluation_state:'unevaluated',exe_preview:{text:'/synthetic',truncated:false}}:{finding_id:String(i+1).padStart(64,'0'),event_id:String(i).padStart(64,'0'),explanation:'Synthetic condition'}),next_cursor:next});
test('previous and next reuse only fixed authorized routes and opaque cursors',()=>{
 const p=new SnapshotPages('process');let t=p.begin('first');assert.equal(t.path,'/v0/process/events');p.accept(t,frame());
 t=p.begin('next');assert.equal(t.path,'/v0/process/events?cursor=next');p.accept(t,frame(5,null));assert.deepEqual(p.state,{page:2,previous:true,next:false,offset:20});
 t=p.begin('previous');assert.equal(t.path,'/v0/process/events');p.accept(t,frame());assert.equal(p.state.page,1);assert.equal(p.state.previous,false);
});
test('reset and superseded completions cannot resurrect navigation metadata',()=>{
 const p=new SnapshotPages('events'),old=p.begin('first'),latest=p.begin('first');assert.equal(p.accept(old,frame(2,null,'b'.repeat(32),'events')),undefined);p.accept(latest,frame(2,null,'b'.repeat(32),'events'));p.reset();assert.equal(p.accept(latest,frame()),undefined);assert.equal(p.state.page,0);assert.throws(()=>p.begin('next'));
});
test('response shape, family, view and unsafe cursor are rejected without altering current page',()=>{
 const p=new SnapshotPages('process');p.accept(p.begin('first'),frame());
 for(const bad of [{available:false},frame(21),frame(20,'bad&path=x'),frame(20,'a','b'.repeat(32)),frame(20,'a','a'.repeat(32),'events'),{...frame(),secret:true},{...frame(),items:[null]}]){
  assert.throws(()=>p.accept(p.begin('next'),bad));assert.equal(p.state.page,1);
 }
});
test('byte-limited pages can contain one item without assuming seven pages',()=>{
 const p=new SnapshotPages('findings');
 for(let i=0;i<32;i++)p.accept(p.begin(i?'next':'first'),frame(1,i===31?null:'cursor_'+i,'b'.repeat(32),'findings'));
 assert.equal(p.state.page,32);assert.equal(p.state.offset,31);assert.equal(p.state.next,false);
});
test('item and empty-page bounds prevent unbounded trails or empty continuation loops',()=>{
 const p=new SnapshotPages('process');p.accept(p.begin('first'),frame());
 for(let i=1;i<6;i++)p.accept(p.begin('next'),frame(20,'cursor_'+i));
 assert.throws(()=>p.accept(p.begin('next'),frame(9,null)));assert.throws(()=>p.accept(p.begin('next'),frame(8,'overflow')));assert.throws(()=>p.accept(p.begin('next'),frame(0,null)));
 p.accept(p.begin('next'),frame(8,null));assert.equal(p.state.next,false);assert.equal(p.state.offset,120);
 const empty=new SnapshotPages('events');empty.accept(empty.begin('first'),frame(0,null,'b'.repeat(32),'events'));assert.equal(empty.state.page,1);
});
test('repeated cursors cannot create a navigation loop',()=>{
 const p=new SnapshotPages('process');p.accept(p.begin('first'),frame(1,'first'));
 assert.throws(()=>p.accept(p.begin('next'),frame(1,'first')));assert.equal(p.state.page,1);
});
test('unknown family and unavailable direction cannot construct a route',()=>{
 assert.throws(()=>new SnapshotPages('__proto__' as any));const p=new SnapshotPages('findings');assert.throws(()=>p.begin('previous'));assert.throws(()=>p.begin('next'));assert.throws(()=>p.begin('other' as any));
});

test('malformed render fields fail before a page can reach React',()=>{
 for(const family of ['process','events','findings'] as const){
  const p=new SnapshotPages(family),good=frame(1,null,'a'.repeat(32),family);
  for(const item of [{},null,{...good.items[0],event_id:'not an id'},family==='events'?{...good.items[0],exe_preview:{text:{bad:true},truncated:false}}:family==='process'?{...good.items[0],pid:{bad:true}}:{...good.items[0],explanation:{bad:true}}]){
   assert.throws(()=>p.accept(p.begin('first'),{...good,items:[item]}));assert.equal(p.state.page,0);
  }
 }
});
