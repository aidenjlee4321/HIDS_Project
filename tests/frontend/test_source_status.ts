import {test} from 'node:test';
import assert from 'node:assert/strict';
import {statusPresentation} from '../../frontend/src/source_status.ts';
import type {StatusPreview,SourceState} from '../../frontend/src/source_status.ts';
function sample(state:SourceState='stopped'):StatusPreview{return {format:'hids.status-preview/1',checked_at:'2026-11-14T12:00:00.000000Z',valid_for_seconds:30,snapshot_only:true,sources:[{id:'proc_lifecycle',label:'Process lifecycle',selected:false,preflight:'eligible',state,delivery:'unconfirmed',gap:null,capacity:null}]};}
test('stale boundary and invalid elapsed time suppress current-status claims',()=>{
 assert.equal(statusPresentation(sample('receiving'),29.999).stale,false);
 for(const age of [30,31,-1,NaN,Infinity]){const view=statusPresentation(sample('receiving'),age);assert.equal(view.stale,true);assert.match(view.title,/stale/);}
});
test('active without delivery is never presented as receiving',()=>{
 assert.match(statusPresentation(sample('delivery_unconfirmed'),0).title,/not yet confirmed/);
});
test('unknown source takes precedence over delivery from another source',()=>{
 const value=sample('receiving');value.sources.push({...value.sources[0],id:'audit_exec',state:'unknown'});
 assert.match(statusPresentation(value,0).title,/not fully assessed/);
});
test('saved choices awaiting authorization are distinct from stopped components',()=>{
 assert.notEqual(statusPresentation(sample('activation_required'),0).title,statusPresentation(sample(),0).title);
});

test('all unsupported is not a stopped-source verdict',()=>{
 assert.match(statusPresentation(sample('unsupported'),0).title,/No supported sources/);
});

import {parseStatusResponse} from '../../frontend/src/source_status.ts';
function reply(){
 const value=sample();value.sources=[{...value.sources[0],id:'audit_exec',label:'Audit execution'},{...value.sources[0],id:'journal_auth',label:'Authentication logs',state:'unsupported',preflight:'unsupported'},value.sources[0]];
 return {...value,format:'hids.source-status/1',sample_age_seconds:0,stale:false};
}
test('production status parser accepts only closed initial-producer data',()=>{
 assert.equal(parseStatusResponse(reply()).age,0);
 for(const edit of [(v:any)=>v.extra=true,(v:any)=>v.sources.pop(),(v:any)=>v.sources[0].delivery='observed',(v:any)=>v.sources[0].gap=false,(v:any)=>v.sample_age_seconds=-1,(v:any)=>v.stale=true,(v:any)=>v.sources[0].label='changed']){
  const value=reply();edit(value);assert.throws(()=>parseStatusResponse(value));
 }
});
test('server stale boundary survives client parsing without resetting age',()=>{
 const value={...reply(),sample_age_seconds:30,stale:true};const parsed=parseStatusResponse(value);
 assert.equal(statusPresentation(parsed.snapshot,parsed.age).stale,true);
});
