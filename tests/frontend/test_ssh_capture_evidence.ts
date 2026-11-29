import {test} from 'node:test';
import assert from 'node:assert/strict';
import {parseEvidence,evidenceStale} from '../../frontend/src/ssh_capture_evidence_model.ts';
const sample=()=>({format:'hids.ssh.capture-evidence/1',checked_at:'2026-11-17T00:00:00.000000Z',valid_for_seconds:30,snapshot_only:true,delivery:'reported',gap:'unconfirmed',capacity:'unconfirmed',sample_age_seconds:0,stale:false});
test('capture evidence validates reported and unknown separately without event recency',()=>{const v=parseEvidence(sample());assert.equal(v.delivery,'reported');assert.equal(v.gap,'unconfirmed');assert.equal(Object.hasOwn(v,'event_time'),false);});
test('capture evidence rejects added identities, missing fields, false health, and invalid age',()=>{
 for(const change of [(v:any)=>v.pid=1,(v:any)=>delete v.capacity,(v:any)=>v.gap=false,(v:any)=>v.delivery='healthy',(v:any)=>v.sample_age_seconds=-1,(v:any)=>v.sample_age_seconds=Infinity,(v:any)=>v.stale=true,(v:any)=>v.valid_for_seconds=true,(v:any)=>v.checked_at='bad']){
  const v:any=sample();change(v);assert.throws(()=>parseEvidence(v));
 }
});
test('server stale boundary remains stale without restarting its age',()=>{const v=sample();v.sample_age_seconds=30;v.stale=true;assert.equal(parseEvidence(v).stale,true);});

test('invalid or backward browser clocks suppress evidence without inventing freshness',()=>{
 const value=parseEvidence(sample());for(const now of [NaN,Infinity,999,31000])assert.equal(evidenceStale(value,1000,now),true);
 assert.equal(evidenceStale(value,1000,30999),false);assert.equal(evidenceStale(value,NaN,1000),true);
});
