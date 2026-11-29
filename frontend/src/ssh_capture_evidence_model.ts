export type Evidence={format:'hids.ssh.capture-evidence/1';checked_at:string;valid_for_seconds:30;snapshot_only:true;delivery:'reported'|'unconfirmed';gap:'reported'|'unconfirmed';capacity:'reported'|'unconfirmed';sample_age_seconds:number;stale:boolean};
export function parseEvidence(value:unknown):Evidence{
 if(!value||typeof value!=='object')throw new Error('evidence unavailable');
 const v=value as Record<string,unknown>;
 if(JSON.stringify(Object.keys(v).sort())!==JSON.stringify(['format','checked_at','valid_for_seconds','snapshot_only','delivery','gap','capacity','sample_age_seconds','stale'].sort()))throw new Error('evidence unavailable');
 if(v.format!=='hids.ssh.capture-evidence/1'||v.snapshot_only!==true||v.valid_for_seconds!==30||typeof v.checked_at!=='string'||!/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}Z$/.test(v.checked_at)||!Number.isFinite(new Date(v.checked_at).getTime()))throw new Error('evidence unavailable');
 if(typeof v.sample_age_seconds!=='number'||!Number.isFinite(v.sample_age_seconds)||v.sample_age_seconds<0||v.sample_age_seconds>30||v.stale!==(v.sample_age_seconds>=30))throw new Error('evidence unavailable');
 if(!['delivery','gap','capacity'].every(k=>v[k]==='reported'||v[k]==='unconfirmed'))throw new Error('evidence unavailable');
 return v as Evidence;
}
export function evidenceStale(value:Evidence,began:number,now:number):boolean{
 const age=value.sample_age_seconds+(now-began)/1000;
 return value.stale||!Number.isFinite(began)||!Number.isFinite(now)||!Number.isFinite(age)||now<began||age<0||age>=30;
}
