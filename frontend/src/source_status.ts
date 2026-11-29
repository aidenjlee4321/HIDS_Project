// R-01 status snapshot; production input is validated before presentation.
export type SourceState='stopped'|'activation_required'|'starting'|'stopping'|'delivery_unconfirmed'|'receiving'|'attention'|'unknown'|'unsupported';
export type StatusSource={id:'audit_exec'|'journal_auth'|'proc_lifecycle';label:string;selected:boolean;preflight:'eligible'|'blocked'|'unknown'|'unsupported';state:SourceState;delivery:'observed'|'unconfirmed';gap:boolean|null;capacity:boolean|null};
export type StatusPreview={format:'hids.status-preview/1'|'hids.source-status/1';checked_at:string;valid_for_seconds:30;snapshot_only:true;sources:StatusSource[]};
export const statusLabels:Record<SourceState,string>={stopped:'Managed components stopped',activation_required:'Activation required',starting:'Starting',stopping:'Stopping',delivery_unconfirmed:'Components active; delivery unconfirmed',receiving:'Event delivery observed',attention:'Needs attention',unknown:'Monitoring not confirmed',unsupported:'Not supported in this build'};
export function statusPresentation(snapshot:StatusPreview,elapsedSeconds:number):{title:string;stale:boolean}{
 if(!Number.isFinite(elapsedSeconds)||elapsedSeconds<0||elapsedSeconds>=snapshot.valid_for_seconds)return {title:'Status stale — check again',stale:true};
 const states=snapshot.sources.map(s=>s.state);
 if(states.includes('attention'))return {title:'Some monitoring needs attention',stale:false};
 if(states.includes('unknown'))return {title:'Monitoring is not fully assessed',stale:false};
 if(states.includes('receiving'))return {title:'Event delivery observed',stale:false};
 if(states.some(s=>s==='starting'||s==='stopping'||s==='delivery_unconfirmed'))return {title:'Monitoring not yet confirmed',stale:false};
 if(states.includes('activation_required'))return {title:'Saved sources need activation',stale:false};
 if(states.length>0&&states.every(s=>s==='unsupported'))return {title:'No supported sources in this sample',stale:false};
 return {title:'Managed collection components stopped',stale:false};
}

export function parseStatusResponse(value:unknown):{snapshot:StatusPreview;age:number}{
 if(!value||typeof value!=='object')throw new Error('status unavailable');
 const v=value as Record<string,unknown>,keys=Object.keys(v).sort();
 if(JSON.stringify(keys)!==JSON.stringify(['checked_at','format','sample_age_seconds','snapshot_only','sources','stale','valid_for_seconds'].sort()))throw new Error('status unavailable');
 if(v.format!=='hids.source-status/1'||v.valid_for_seconds!==30||v.snapshot_only!==true||typeof v.checked_at!=='string'||!/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}Z$/.test(v.checked_at)||!Number.isFinite(new Date(v.checked_at).getTime()))throw new Error('status unavailable');
 if(typeof v.sample_age_seconds!=='number'||!Number.isFinite(v.sample_age_seconds)||v.sample_age_seconds<0||v.sample_age_seconds>30||v.stale!==(v.sample_age_seconds>=30))throw new Error('status unavailable');
 if(!Array.isArray(v.sources)||v.sources.length!==3)throw new Error('status unavailable');
 const labels:Record<string,string>={audit_exec:'Audit execution',journal_auth:'Authentication logs',proc_lifecycle:'Process lifecycle'};
 const seen:string[]=[];
 for(const item of v.sources){
  if(!item||typeof item!=='object'||JSON.stringify(Object.keys(item).sort())!==JSON.stringify(['id','label','selected','preflight','state','delivery','gap','capacity'].sort()))throw new Error('status unavailable');
  if(typeof item.id!=='string'||!Object.hasOwn(labels,item.id)||item.label!==labels[item.id]||typeof item.selected!=='boolean'||!['eligible','blocked','unknown','unsupported'].includes(item.preflight)||!Object.hasOwn(statusLabels,item.state))throw new Error('status unavailable');
  // Only the approved first producer is accepted; no guessed positive telemetry.
  if(item.state==='receiving'||item.delivery!=='unconfirmed'||item.gap!==null||item.capacity!==null)throw new Error('status unavailable');
  seen.push(item.id);
 }
 if(JSON.stringify(seen)!==JSON.stringify(Object.keys(labels).sort()))throw new Error('status unavailable');
 const {sample_age_seconds,stale,...snapshot}=v;
 return {snapshot:snapshot as StatusPreview,age:sample_age_seconds as number};
}
