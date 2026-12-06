import {FrozenPageRecovery} from './frozen_page_recovery';
import React,{useEffect,useRef,useState} from 'react';
import type {SessionClient} from './session_client';
import {displayTime} from './record_presentation';
import {contextPage,contextDuration,contextReason,contextOutcome} from './process_context_data';
import {ObservationGuide} from './observation_guide';
export function ProcessContext({session,generation}:{session:SessionClient;generation:number}){
 const [page,setPage]=useState<any>(),[detail,setDetail]=useState<any>(),[summary,setSummary]=useState<any>();
 const [busy,setBusy]=useState(false),[error,setError]=useState(false),[index,setIndex]=useState(0);
 const [summaryError,setSummaryError]=useState(false),[pageError,setPageError]=useState(false);
 const serial=useRef(0),intent=useRef(0),trail=useRef<(string|null)[]>([null]),attempt=useRef<{index:number;cursor:string|null}>({index:0,cursor:null});
 const heading=useRef<HTMLHeadingElement>(null),nav=useRef<HTMLElement>(null),panel=useRef<HTMLElement>(null),origin=useRef<HTMLButtonElement|null>(null);
 const active=()=>session.getSnapshot().status==='Authorized'&&session.getSnapshot().generation===generation;
 async function load(next:number,cursor:string|null){
  const id=++serial.current,requestIntent=intent.current,navigated=Boolean(nav.current?.contains(document.activeElement));attempt.current={index:next,cursor};setBusy(true);setPageError(false);setError(false);setDetail(undefined);
  try{
   const result=await session.fetchProtected('/v0/process-context/samples'+(cursor?'?cursor='+cursor:''));
   if(id!==serial.current||!active())return;
   if(!result||result.generation!==generation)throw new Error();
   if((result.data as any)?.available===false)throw new Error();
   const value=contextPage(result.data,page?.view_id);
   if(next*20+value.items.length>128||value.next_cursor&&trail.current.slice(0,next+1).includes(value.next_cursor))throw new Error();
   trail.current=trail.current.slice(0,next);trail.current.push(cursor);setPage(value);setIndex(next);
   if(navigated&&requestIntent===intent.current&&(document.activeElement===document.body||nav.current?.contains(document.activeElement)))heading.current?.focus();
  }catch{if(id===serial.current&&active())setPageError(true);}
  finally{if(id===serial.current&&active())setBusy(false);}
 }
 useEffect(()=>{
  void load(0,null);
  void (async()=>{
   try{
    const result=await session.fetchProtected('/v0/process-context');if(!active())return;
    const value=result?.data as any;
    if(result?.generation!==generation||value?.format!=='hids.process.context-view/1'||typeof value.view_loaded_at!=='string'||value.view_loaded_at.length>64||typeof value.truncated!=='boolean'||value.historical_event_association!=='unverified'||!Number.isInteger(value.counts?.samples)||value.counts.samples<0||value.counts.samples>128)throw new Error();
    setSummary(value);
   }catch{if(active())setSummaryError(true);}
  })();
  return()=>{++serial.current;};
 },[generation]);
 useEffect(()=>{if(detail&&(document.activeElement===document.body||document.activeElement===origin.current)){panel.current?.focus({preventScroll:true});panel.current?.scrollIntoView({block:'start'});}},[detail]);
 async function show(key:string,button:HTMLButtonElement){
  const id=++serial.current,requestIntent=++intent.current;origin.current=button;setDetail(undefined);setBusy(true);setError(false);
  try{
   const result=await session.fetchProtected('/v0/process-context/samples/'+key);
   if(id!==serial.current||requestIntent!==intent.current||!active())return;
   if(!result||result.generation!==generation)throw new Error();
   const v=result.data as any;
   if(v?.available!==false&&(v?.sample_id!==key||v?.envelope?.historical_event_association!=='unverified'||v?.executable_display?.encoding!=='escaped_bytes'||!(v.executable_display.text===null||typeof v.executable_display.text==='string'&&/^[ -~]{0,16380}$/.test(v.executable_display.text))))throw new Error();
   setDetail(v);
  }catch{if(id===serial.current&&active())setError(true);}
  finally{if(id===serial.current&&active())setBusy(false);}
 }
 const e=detail?.envelope;
 return <section aria-labelledby="sampled-context"><h2 id="sampled-context" tabIndex={-1} ref={heading}>Sampled process context</h2>
 <p>These later observations do not prove which executable or user produced the earlier event. Matching process IDs and start ticks cannot exclude an intervening execution or user change.</p>
 <p>This frozen snapshot may be incomplete. Current collection and Stop status: Unknown. Reopen with fresh root authorization for another snapshot. No detector uses these values.</p>
 <p>Optional context sampling can stop when its time or resource limits are exceeded. Missing samples do not establish absence of activity.</p>
 {summary&&<p>Snapshot loaded: {displayTime(summary.view_loaded_at)} · {summary.counts.samples} included sample records. A recorded sample may still have unavailable fields.</p>}
 <ObservationGuide view="context"/>
 {summary?.truncated&&<p>Snapshot shortened to 128 samples across at most two selected intervals. Earlier records remain retained.</p>}
 {summaryError&&<p role="status">Snapshot summary unavailable. The truncation state is unknown; this list may omit retained samples.</p>}
 {page?.available===false?<p role="status">Sampled context is unavailable in this snapshot.</p>:<>
 {page?.items?.length===0&&<p>No samples in this snapshot. This does not prove working collection or absence of activity.</p>}
 <ul className="activity-list">{page?.items?.map((v:any,row:number)=><li key={v.sample_id}><button disabled={busy} onClick={event=>void show(v.sample_id,event.currentTarget)}>Inspect sample · page {index+1}, row {row+1}</button><p>Outcome: {contextOutcome(v.outcome)}. Executable: {contextReason(v.field_states.executable)}.</p><p>Sampling began: {displayTime(v.sampled_at)}</p><p>Executable-link bytes: <code>{v.executable_preview.text??'Unavailable'}</code>{v.executable_preview.truncated?'… (preview shortened)':''}</p></li>)}</ul>
 <nav ref={nav} aria-label="Sampled context pages" aria-busy={busy}><p role="status">{busy?'Loading sampled context…':pageError&&!page?'Page unavailable':page?'Page '+(index+1):'Loading snapshot…'}</p>{pageError&&<FrozenPageRecovery busy={busy} shownPage={page?index+1:undefined} unavailableText="Sampled context is unavailable in this snapshot." onRetry={()=>{++intent.current;void load(attempt.current.index,attempt.current.cursor);}}/>}<div className="button-row"><button disabled={busy||!page||index===0} onClick={()=>{++intent.current;void load(index-1,trail.current[index-1]);}}>Previous samples</button><button disabled={busy||!page?.next_cursor||index>=6} onClick={()=>{++intent.current;void load(index+1,page.next_cursor);}}>Next samples</button></div></nav></>}
 {error&&<p role="status">This request could not be completed. Retained records remain unchanged; reopen with root authorization if needed.</p>}
 {detail&&<section ref={panel} tabIndex={-1} className="selected-detail" aria-label="Selected sampled context"><h3>Sample observation</h3><button onClick={()=>{++serial.current;++intent.current;setDetail(undefined);origin.current?.focus();}}>Back to sample row</button>
 {detail.available===false?<p>Sample unavailable.</p>:<>
 <p>Historical event association: Unverified. Values describe the sampling endpoints only.</p>
 <p>Outcome: {contextOutcome(e?.outcome)}.</p>
 <dl className="record-fields"><dt>Sampling began · UTC</dt><dd>{displayTime(e?.timing?.begin_at)}</dd><dt>Sampling ended · UTC</dt><dd>{displayTime(e?.timing?.end_at)}</dd><dt>Sample received by HIDS · UTC</dt><dd>{displayTime(detail.received_at)}</dd><dt>Monotonic sampling duration</dt><dd>{contextDuration(e?.timing?.begin_ns,e?.timing?.end_ns)}</dd><dt>Endpoint start ticks</dt><dd>{e?.witness?.before_ticks??'Unknown'} → {e?.witness?.after_ticks??'Unknown'}</dd><dt>Ticks per second</dt><dd>{e?.witness?.ticks_per_second??'Unknown'}</dd></dl>
 <h4>Executable link · escaped bytes</h4><p>{contextReason(e?.fields?.executable?.state)}</p><pre className="history-detail">{detail.executable_display.text??'No executable value retained'}</pre>
 <dl className="record-fields">{(['real_uid','effective_uid'] as const).map(key=><React.Fragment key={key}><dt>Sampled {key==='real_uid'?'real':'effective'} numeric UID</dt><dd>{contextReason(e?.fields?.[key]?.state)}{e?.fields?.[key]?.state==='observed'?' · '+e.fields[key].value:''}</dd></React.Fragment>)}</dl>
 <details><summary>Event that requested this lookup</summary><p>Request provenance, not a verified historical actor. Opening the original event requires a separately authorized activity view.</p><dl className="record-fields"><dt>Request event ID</dt><dd>{e?.cause?.event_id}</dd><dt>Requested native process/thread IDs</dt><dd>{e?.cause?.pid} / {e?.cause?.tid}</dd><dt>Request action</dt><dd>{e?.cause?.action}</dd></dl></details>
 <details className="technical-record"><summary>Technical sample · lossless original fields</summary><pre className="history-detail">{JSON.stringify(detail,null,2)}</pre></details></>}
 </section>}
 </section>;
}
