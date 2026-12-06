import test from 'node:test';
import assert from 'node:assert/strict';
import {ContextSearchPages,contextFilters,appliedContextFilters} from '../../frontend/src/context_search_data.ts';
import {SessionClient} from '../../frontend/src/session_client.ts';
const id=(n:number)=>n.toString(16).padStart(8,'0')+'-aaaa-4aaa-8aaa-aaaaaaaaaaaa';
function result(filters={},start=0,count=3,matched=5,next:string|null='next'){
 return {format:'hids.process.investigation-search/1',family:'samples',view_id:'a'.repeat(32),filters,matched,snapshot_count:25,ordering:'context_storage_arrival_descending',loaded_at:'2026-12-03T10:00:00.000000Z',coverage:{truncated:true},items:Array.from({length:count},(_,i)=>({sample_id:id(i+start),request_event_id:id(9),linked_event_id:null,outcome:'sampled',historical_event_association:'unverified',executable_preview:{text:'\\xff<script>',truncated:false}})),next_cursor:next};
}
test('typed context filters distinguish zero, unavailable and canonical values',()=>{
 assert.deepEqual(contextFilters({real_uid:'0',effective_uid:'4294967295',executable_state:'denied'}),{effective_uid:'4294967295',executable_state:'denied',real_uid:'0'});
 for(const values of [{real_uid:'00'},{effective_uid:'4294967296'},{executable_state:'unknown'},{pid:'17'},{real_uid:'-1'},{real_uid:' 0'}])assert.throws(()=>contextFilters(values));
});
test('short pages use actual counts and apply supersedes old responses',()=>{
 const p=new ContextSearchPages('a'.repeat(32));let t=p.begin('first',{real_uid:'0'});p.accept(t,result(t.filters));
 const old=p.begin('next');t=p.begin('first',{real_uid:'7'});assert.equal(p.accept(old,result(old.filters,3,2,5,null)),undefined);
 p.accept(t,result(t.filters));t=p.begin('next');p.accept(t,result(t.filters,3,2,5,null));assert.equal(p.state.next,false);
 t=p.begin('previous');p.accept(t,result(t.filters));assert.equal(p.state.page,1);
 p.invalidate();assert.equal(p.accept(t,result(t.filters)),undefined);
});
test('inconsistent view, counts, unavailable coverage, cursors and repeated IDs refuse',()=>{
 for(const change of [{view_id:'b'.repeat(32)},{matched:129},{family:'events'},{filters:{real_uid:'7'}},{coverage:null},{historical_event_association:'verified'}]){
  const p=new ContextSearchPages('a'.repeat(32)),t=p.begin('first');assert.throws(()=>p.accept(t,{...result(),...change}));
 }
 const p=new ContextSearchPages('a'.repeat(32));p.accept(p.begin('first'),result());
 const t=p.begin('next');assert.throws(()=>p.accept(t,result({},0,2,5,null)));
 assert.throws(()=>p.accept(t,result({},3,2,5,'next')));
});
test('only the fresh search scope can request sample search; logout rejects a late result',async()=>{
 const time={now:()=>0,set:()=>0,clear:()=>{}};
 for(const scope of ['process-investigation:read','process-investigation:search']){
  let resolve:(r:Response)=>void=()=>{};let calls=0;
  const fetcher=async(path:any)=>{
   if(path==='/v0/auth/redeem')return Response.json({token:'B'.repeat(43),scope,idle_seconds:300,absolute_seconds:1800});
   if(path==='/v0/dashboard')return Response.json({format:'hids.dashboard-view/1',history_only:true,monitoring_status:'not_assessed'});
   if(path==='/v0/auth/logout')return Response.json({logged_out:true});
   ++calls;return new Promise<Response>(r=>{resolve=r;});
  };
  const client=new SessionClient(fetcher as typeof fetch,time,'dashboard');await client.authorize('A'.repeat(43));
  assert.equal(client.getSnapshot().contextSearchAccess,scope.endsWith(':search'));
  const pending=client.searchContext('real_uid=0');
  if(scope.endsWith(':read')){assert.equal(await pending,undefined);assert.equal(calls,0);}
  else{await client.logout();resolve(Response.json(result()));assert.equal(await pending,undefined);assert.equal(client.getSnapshot().status,'Locked');assert.equal(client.getSnapshot().contextSearchAccess,false);}
 }
});

test('applied filters describe observed zero and availability without raw field names',()=>{
 assert.equal(appliedContextFilters({}), 'None');
 assert.equal(appliedContextFilters({real_uid:'0',executable_state:'denied'}),'Executable availability: Read permission denied; Sampled real UID: 0');
 assert.equal(appliedContextFilters({effective_uid:'4294967295'}),'Sampled effective UID: 4294967295');
 assert.throws(()=>appliedContextFilters({real_uid:'00'}));
});

function searchSession(){
 let now=0;const queue:(Response|Promise<Response>)[]=[];
 const transport=async(path:any)=>{
  if(path==='/v0/auth/redeem')return Response.json({token:'B'.repeat(43),scope:'process-investigation:search',idle_seconds:300,absolute_seconds:1800});
  if(path==='/v0/dashboard')return Response.json({format:'hids.dashboard-view/1',history_only:true,monitoring_status:'not_assessed'});
  if(path==='/v0/auth/logout')return Response.json({logged_out:true});
  if(!queue.length)throw Error('unexpected request');return await queue.shift()!;
 };
 return {client:new SessionClient(transport as typeof fetch,{now:()=>now,set:()=>0,clear:()=>{}},'dashboard'),queue,advance:()=>{now=300000;}};
}
test('context search distinguishes recoverable faults from denied authorization',async()=>{
 for(const status of [400,404,500,401,403]){
  const s=searchSession();await s.client.authorize('A'.repeat(43));s.queue.push(Response.json({}, {status}));const r=await s.client.searchContext('');
  if(status===401||status===403){assert.equal(r,undefined);assert.equal(s.client.getSnapshot().status,'Locked');}
  else{assert.deepEqual(r?.data,status===400?{invalid:true}:{available:false});assert.equal(s.client.getSnapshot().status,'Authorized');s.queue.push(Response.json(result()));assert.ok(await s.client.searchContext(''));}
 }
});
test('old search denial cannot lock a newer authorization',async()=>{
 const s=searchSession();await s.client.authorize('A'.repeat(43));let resolve!:(v:Response)=>void;s.queue.push(new Promise(r=>{resolve=r;}));const pending=s.client.searchContext('');await s.client.authorize('C'.repeat(43));resolve(Response.json({}, {status:403}));assert.equal(await pending,undefined);assert.equal(s.client.getSnapshot().status,'Authorized');assert.equal(s.client.getSnapshot().contextSearchAccess,true);
});
test('expiry blocks both success and unavailable responses from pending context search',async()=>{
 for(const status of [200,404,500]){
  const s=searchSession();await s.client.authorize('A'.repeat(43));let resolve!:(v:Response)=>void;s.queue.push(new Promise(r=>{resolve=r;}));const pending=s.client.searchContext('');s.advance();resolve(Response.json(status===200?result():{}, {status}));assert.equal(await pending,undefined);assert.equal(s.client.getSnapshot().status,'Locked');assert.equal(s.client.getSnapshot().contextSearchAccess,false);
 }
});
