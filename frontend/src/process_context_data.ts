const uuid=/^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/;
const labels:Record<string,string>={observed:'Observed during sampling',denied:'Read permission denied',exited:'Endpoint disappeared',changed:'Changed; values withheld',invalid:'Unreadable or invalid bounded data',budget:'Sampling budget exceeded; values withheld',skipped_age:'Request too old; no lookup started',unavailable_identity:'Sampling identity unavailable; values withheld',not_observed:'Not observed'};
export function contextReason(state:unknown){return typeof state==='string'&&Object.hasOwn(labels,state)?labels[state]:'Unknown';}
const outcomes:Record<string,string>={sampled:'Sample recorded; check each field',unavailable:'Values unavailable',changed:'Changed during sampling; values withheld',budget:'Sampling budget exceeded; values withheld',skipped_age:'Request too old; no lookup started'};
export function contextOutcome(value:unknown){return typeof value==='string'&&Object.hasOwn(outcomes,value)?outcomes[value]:'Outcome unknown';}
export const unlinkedRequestMessage='No exact match for the requesting event in this snapshot.';
export function contextPage(data:any,view?:string){
 if(data?.format!=='hids.process.context-view/1'||typeof data.view_id!=='string'||!/^[0-9a-f]{32}$/.test(data.view_id)||view&&data.view_id!==view||!Array.isArray(data.items)||data.items.length>20||data.next_cursor!==null&&(typeof data.next_cursor!=='string'||!/^[A-Za-z0-9_-]{1,512}$/.test(data.next_cursor)))throw new Error();
 const ids=new Set();
 for(const v of data.items){
  if(typeof v.sample_id!=='string'||!uuid.test(v.sample_id)||ids.has(v.sample_id)||v.historical_event_association!=='unverified'||!['sampled','unavailable','changed','budget','skipped_age'].includes(v.outcome)||typeof v.sampled_at!=='string'||v.sampled_at.length>64||!v.field_states||Object.keys(v.field_states).sort().join(',')!=='effective_uid,executable,real_uid'||Object.values(v.field_states).some(state=>typeof state!=='string'||!Object.hasOwn(labels,state))||!(v.executable_preview?.text===null||typeof v.executable_preview?.text==='string'&&/^[ -~]{0,160}$/.test(v.executable_preview.text))||typeof v.executable_preview?.truncated!=='boolean')throw new Error();
  ids.add(v.sample_id);
 }
 return data;
}
export function contextDuration(begin:unknown,end:unknown){
 try{if(typeof begin!=='string'||typeof end!=='string'||!/^\d{1,20}$/.test(begin)||!/^\d{1,20}$/.test(end))return 'Unknown';
  const ns=BigInt(end)-BigInt(begin);return ns<0?'Unknown':`${ns/1000000n}.${String(ns%1000000n).padStart(6,'0')} ms`;
 }catch{return 'Unknown';}
}
