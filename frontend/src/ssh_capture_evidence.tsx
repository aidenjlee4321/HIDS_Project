import React,{useEffect,useState,useSyncExternalStore} from 'react';
import type {SessionClient} from './session_client';
import {displayTime} from './record_presentation';
import {parseEvidence,evidenceStale} from './ssh_capture_evidence_model';
import type {Evidence} from './ssh_capture_evidence_model';
export function SshCaptureEvidence({session,generation}:{session:SessionClient;generation:number}){
 const access=useSyncExternalStore(session.subscribe,session.getSnapshot),permitted=access.status==='Authorized'&&access.generation===generation&&access.evidenceAccess===true;
 const [sample,setSample]=useState<{value:Evidence;began:number}>();const [unavailable,setUnavailable]=useState(false);const [now,setNow]=useState(0);
 useEffect(()=>{
  let cancelled=false;setSample(undefined);setUnavailable(false);if(!permitted)return;const began=performance.now();
  void(async()=>{
   try{
    const result=await session.fetchProtected('/v0/ssh-capture-evidence'),current=session.getSnapshot();
    if(cancelled||current.generation!==generation||current.status!=='Authorized'||!current.evidenceAccess)return;
    if(!result||result.generation!==generation){setUnavailable(true);return;}
    const value=parseEvidence(result.data);setNow(performance.now());setSample({value,began});
   }catch{
    const current=session.getSnapshot();
    if(!cancelled&&current.generation===generation&&current.status==='Authorized'&&current.evidenceAccess)setUnavailable(true);
   }
  })();
  const update=()=>setNow(performance.now()),timer=setInterval(update,1000);document.addEventListener('visibilitychange',update);
  return()=>{cancelled=true;clearInterval(timer);document.removeEventListener('visibilitychange',update);};
 },[session,generation,permitted]);
 const stale=!!sample&&evidenceStale(sample.value,sample.began,now);
 const values=sample?.value;
 if(!permitted)return null;
 return <section id="ssh-capture-evidence" aria-labelledby="ssh-capture-evidence-heading" tabIndex={-1} data-testid="ssh-capture-evidence">
 <h2 id="ssh-capture-evidence-heading">SSH capture evidence</h2>
 <p>This is one activation-scoped sample, separate from saved records and findings. It does not establish recent activity, complete capture or current delivery.</p>
 {values&&<p>Checked: {displayTime(values.checked_at)}. This time describes the sample, not when an SSH entry occurred.</p>}
 {stale?<p role="status">SSH capture evidence stale — current evidence unknown. Reopen with root authorization for a new sample.</p>:unavailable?<p role="status">SSH capture evidence unavailable. Saved history remains accessible.</p>:!values?<p role="status">Loading the authorized SSH evidence sample…</p>:<dl className="record-fields">
 <dt>Entry retention</dt><dd>{values.delivery==='reported'?'An SSH entry was retained since this activation began.':'Not confirmed by this sample.'}</dd>
 <dt>Reported capture interruption</dt><dd>{values.gap==='reported'?'A capture gap or interruption was reported since this activation began.':'Not confirmed by this sample.'}</dd>
 <dt>Reported source capacity</dt><dd>{values.capacity==='reported'?'The SSH source store reported a capacity limit since this activation began.':'Not confirmed by this sample.'}</dd>
 </dl>}
 <p>A quiet source is not automatically broken. Unconfirmed means unknown; it does not mean no gaps or available space. Viewing this sample does not start collection or evaluate a rule.</p>
 </section>;
}
