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
const object=(value:any)=>value!==null&&typeof value==='object'&&!Array.isArray(value);
const integer=(value:any,min:number,max:number)=>Number.isSafeInteger(value)&&value>=min&&value<=max;
const decimal=(value:any)=>typeof value==='string'&&/^(0|[1-9][0-9]{0,19})$/.test(value)&&BigInt(value)<=18446744073709551615n;
// Check the existing display projection before React receives nested values.
// The backend remains authoritative for the full native contract and budgets.
export function contextDetail(value:any,key:string){
 if(value?.available===false)return value;
 const e=value?.envelope,w=e?.witness,t=e?.timing,f=e?.fields,c=e?.cause,display=value?.executable_display;
 if(!object(value)||!uuid.test(key)||value.sample_id!==key||!object(e)||e.sample_id!==key||e.historical_event_association!=='unverified'||typeof e.outcome!=='string'||!Object.hasOwn(outcomes,e.outcome))throw Error('Sample unavailable');
 if(!object(c)||typeof c.event_id!=='string'||!uuid.test(c.event_id)||!integer(c.pid,1,2147483647)||!integer(c.tid,1,2147483647)||!['fork','exec'].includes(c.action))throw Error('Sample request unavailable');
 if(!object(t)||t.clock!=='CLOCK_MONOTONIC'||!['begin_at','end_at'].every(k=>typeof t[k]==='string'&&t[k].length<=64)||!['queued_ns','begin_ns','end_ns'].every(k=>decimal(t[k]))||BigInt(t.queued_ns)>BigInt(t.begin_ns)||BigInt(t.begin_ns)>BigInt(t.end_ns))throw Error('Sample timing unavailable');
 if(!object(w)||!['consistent','changed','unknown'].includes(w.consistency)||!['before_ticks','after_ticks'].every(k=>w[k]===null||decimal(w[k]))||!(w.ticks_per_second===null||integer(w.ticks_per_second,1,1000000))||((w.before_ticks!==null||w.after_ticks!==null)&&w.ticks_per_second===null))throw Error('Sample witness unavailable');
 if(!object(f)||!['executable','real_uid','effective_uid'].every(k=>object(f[k])&&typeof f[k].state==='string'&&Object.hasOwn(labels,f[k].state)&&((f[k].state==='observed')||(f[k].value===null))))throw Error('Sample fields unavailable');
 for(const k of ['real_uid','effective_uid'])if(f[k].state==='observed'&&!integer(f[k].value,0,4294967295))throw Error('Sample UID unavailable');
 if(!object(display)||display.encoding!=='escaped_bytes'||(f.executable.state==='observed'?typeof display.text!=='string'||!/^[ -~]{1,16380}$/.test(display.text):display.text!==null))throw Error('Sample executable unavailable');
 if(e.outcome==='sampled'){
  if(w.consistency!=='consistent'||w.before_ticks===null||w.before_ticks!==w.after_ticks||['executable','real_uid','effective_uid'].some(k=>['changed','budget','skipped_age','unavailable_identity'].includes(f[k].state)))throw Error('Sample outcome unavailable');
 }else{
  if(w.consistency!==(e.outcome==='changed'?'changed':'unknown')||['executable','real_uid','effective_uid'].some(k=>f[k].state==='observed'||f[k].value!==null))throw Error('Withheld sample values unavailable');
  if(['changed','budget','skipped_age'].includes(e.outcome)&&['executable','real_uid','effective_uid'].some(k=>f[k].state!==e.outcome))throw Error('Sample disposition unavailable');
  if(e.outcome==='unavailable'&&['executable','real_uid','effective_uid'].some(k=>['changed','budget','skipped_age'].includes(f[k].state)))throw Error('Sample disposition unavailable');
 }
 return value;
}
