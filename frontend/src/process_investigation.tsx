import React,{useEffect,useId,useRef,useState} from 'react';
import type {SessionClient} from './session_client';
import {displayTime} from './record_presentation';
import {contextDuration,contextReason,contextOutcome,unlinkedRequestMessage} from './process_context_data';
import {ContextSearch} from './context_search';
import {ObservationGuide} from './observation_guide';
import {investigationPage,investigationDetail,investigationSummary,investigationPrefix as P} from './process_investigation_data';
type Select=(kind:'events'|'samples'|'groups',key:string,button:HTMLButtonElement)=>void;
const lists:Record<string,{title:string;pages:string;records:string}>={
 events:{title:'Lifecycle observations',pages:'Lifecycle observation pages',records:'lifecycle observations'},
 samples:{title:'Context observations',pages:'Context observation pages',records:'context observations'},
 'event-samples':{title:'Requested context observations',pages:'Requested context observation pages',records:'requested samples'},
 'group-events':{title:'Observations with this reported PID',pages:'Reported PID observation pages',records:'PID observations'},
 groups:{title:'Reported process numbers',pages:'Reported process number pages',records:'reported process numbers'},
 relationships:{title:'Parent numbers reported in records',pages:'Reported parent number pages',records:'reported parent numbers'},
 unlinked:{title:'Unlinked request observations',pages:'Unlinked request observation pages',records:'unlinked samples'},
};
function Rows({session,generation,kind,path,view,onSelect,onNavigate,available,contextAvailable}:{session:SessionClient;generation:number;kind:string;path:string;view:string;onSelect:Select;onNavigate:()=>void;available:boolean;contextAvailable:boolean}){
 const [page,setPage]=useState<any>(),[busy,setBusy]=useState(false),[error,setError]=useState(false),[index,setIndex]=useState(0);
 const serial=useRef(0),trail=useRef<(string|null)[]>([null]),attempt=useRef<{index:number;cursor:string|null}>({index:0,cursor:null});const heading=useRef<HTMLHeadingElement>(null),nav=useRef<HTMLElement>(null);
 const headingId=useId(),labels=Object.hasOwn(lists,kind)?lists[kind]:{title:'Saved observations',pages:'Saved observation pages',records:'observations'};
 const active=()=>session.getSnapshot().status==='Authorized'&&session.getSnapshot().generation===generation;
 async function load(next:number,cursor:string|null){
  const ticket=++serial.current,focus=Boolean(nav.current?.contains(document.activeElement));attempt.current={index:next,cursor};setPage(undefined);setBusy(true);setError(false);
  try{
   const result=await session.fetchProtected(cursor?P+'/page?cursor='+cursor:path);
   if(ticket!==serial.current||!active())return;
   if(!result||result.generation!==generation||(result.data as any)?.available===false)throw new Error();
   const value=investigationPage(result.data,kind,view);
   if(next*20+value.items.length>128||value.next_cursor&&trail.current.slice(0,next+1).includes(value.next_cursor))throw new Error();
   trail.current=trail.current.slice(0,next);trail.current.push(cursor);setPage(value);setIndex(next);
   if(focus&&(document.activeElement===document.body||nav.current?.contains(document.activeElement)))heading.current?.focus();
  }catch{if(ticket===serial.current&&active())setError(true);}
  finally{if(ticket===serial.current&&active())setBusy(false);}
 }
 useEffect(()=>{if(available)void load(0,null);return()=>{++serial.current;};},[path,generation,available]);
 return <section aria-labelledby={headingId}><h3 id={headingId} tabIndex={-1} ref={heading}>{labels.title}</h3>
 {error&&<p role="status">This page is unavailable. Retry reads the same frozen page; other views and saved data remain available.</p>}
 {!available?<p role="status">These records are unavailable in this snapshot. This does not mean none were retained.</p>:<>
 {page?.items.length===0&&<p>{kind==='event-samples'?'No matching retained samples in this snapshot. This does not tell us whether a lookup ran or why a sample is missing.':'No matching retained records in this snapshot. This does not establish absence of activity or complete collection.'}</p>}
 <ul className="activity-list">{page?.items.map((item:any,row:number)=>{
  if(['events','group-events'].includes(kind))return <li key={item.event_id}><button disabled={busy} onClick={e=>onSelect('events',item.event_id,e.currentTarget)}>Inspect {item.action} · Reported PID {item.pid} · TID {item.tid}</button><p>Observed by HIDS: {displayTime(item.observed_at)} · {contextAvailable?item.sample_count+' matching context observations in this snapshot':'Context records unavailable in this snapshot'}</p></li>;
  if(kind==='groups')return <li key={item.handle}><button disabled={busy} onClick={e=>onSelect('groups',item.handle,e.currentTarget)}>Browse reported PID {item.pid} · {item.event_count} observations</button><p>Interval {item.source?.activation_id} · Producer {item.producer_instance_id}</p></li>;
  if(kind==='relationships')return <li key={item.event_id}><p>{item.action} record · PID {item.pid} / TID {item.tid} · Reported parent TGID {item.reported_parent.tgid} / TID {item.reported_parent.tid}</p><button disabled={busy} onClick={e=>onSelect('events',item.event_id,e.currentTarget)}>Inspect reporting event</button>{item.parent_number_group?<button disabled={busy} onClick={e=>onSelect('groups',item.parent_number_group,e.currentTarget)}>Other records with the reported parent number</button>:<p>No matching observations in this snapshot.</p>}</li>;
  return <li key={item.sample_id}><button disabled={busy} onClick={e=>onSelect('samples',item.sample_id,e.currentTarget)}>Inspect context sample · page {index+1}, row {row+1}</button><p>Outcome: {contextOutcome(item.outcome)}.</p><p>Sampling began: {displayTime(item.sampled_at)}</p><pre className="history-detail">{item.executable_preview.text??'Executable unavailable'}{item.executable_preview.truncated?'… (preview shortened)':''}</pre>{item.linked_event_id===null&&<p>{unlinkedRequestMessage}</p>}</li>;
 })}</ul>
 <nav ref={nav} aria-label={labels.pages} aria-busy={busy}><p role="status">{busy?'Loading…':error?'Page unavailable':page?'Page '+(index+1)+' · '+page.items.length+' records on this page':'Waiting for records…'}</p><div className="button-row">{error&&<button onClick={()=>{onNavigate();void load(attempt.current.index,attempt.current.cursor);}}>Retry this page</button>}<button disabled={busy||!page||index===0} onClick={()=>{onNavigate();void load(index-1,trail.current[index-1]);}}>Previous {labels.records}</button><button disabled={busy||!page?.next_cursor||index>=6} onClick={()=>{onNavigate();void load(index+1,page.next_cursor);}}>Next {labels.records}</button></div></nav></>}
 </section>;
}
export function ProcessInvestigation({session,generation}:{session:SessionClient;generation:number}){
 const [summary,setSummary]=useState<any>(),[mode,setMode]=useState('events'),[error,setError]=useState(false),[busy,setBusy]=useState(false);
 const [stack,setStack]=useState<{kind:'events'|'samples'|'groups';key:string;data:any;origin:HTMLButtonElement}[]>([]);
 const serial=useRef(0),heading=useRef<HTMLHeadingElement>(null),panel=useRef<HTMLElement>(null),returnTo=useRef<HTMLElement|null>(null);
 const active=()=>session.getSnapshot().status==='Authorized'&&session.getSnapshot().generation===generation;
 useEffect(()=>{void (async()=>{
  try{
   const r=await session.fetchProtected(P);if(!active())return;const v=r?.data as any;
   if(!r||r.generation!==generation)throw new Error();setSummary(investigationSummary(v));
  }catch{if(active())setError(true);}
 })();return()=>{++serial.current;};},[generation]);
 const select:Select=async(kind,key,button)=>{
  const ticket=++serial.current;if(stack.length>=8){setError(true);return;}
  returnTo.current=button;setBusy(true);setError(false);
  try{
   const r=await session.fetchProtected(P+'/'+kind+'/'+key);if(ticket!==serial.current||!active())return;
   if(!r||r.generation!==generation)throw new Error();const data=investigationDetail(r.data,kind,key);setStack(old=>[...old,{kind,key,data,origin:button}]);
  }catch{if(ticket===serial.current&&active())setError(true);}
  finally{if(ticket===serial.current&&active())setBusy(false);}
 };
 useEffect(()=>{
  const target=stack.length?panel.current:returnTo.current?.isConnected?returnTo.current:heading.current;
  if(document.activeElement===document.body||document.activeElement===returnTo.current||panel.current?.contains(document.activeElement)){target?.focus({preventScroll:true});target?.scrollIntoView({block:stack.length?'start':'nearest'});}
 },[stack]);
 function back(){++serial.current;const item=stack[stack.length-1];returnTo.current=item.origin;setStack(stack.slice(0,-1));setBusy(false);setError(false);}
 function navigate(){++serial.current;setBusy(false);setError(false);}
 const current=stack[stack.length-1],v=current?.data,e=v?.envelope;
 return <section aria-labelledby="process-observations"><h2 ref={heading} tabIndex={-1} id="process-observations">Process observations</h2>
 <p>Browse saved events and the later samples requested by them. Process numbers may be reused; these views do not establish a process lifetime or verified parent entity.</p>
 <p>Ordered by lifecycle storage arrival. Calendar activity time is unavailable. The two stores were frozen separately, and their clocks and storage ordinals are not a shared chronology.</p>
 <p>History may be incomplete. Optional context sampling can stop when its time or resource limits are exceeded. Missing samples do not establish absence of activity.</p>
 <p>Current collection and Stop status: Unknown. Reopen with root authorization for a new snapshot.</p>
 <ObservationGuide view="investigation"/>
 {summary&&<><p>Lifecycle: {summary.families.process.available?summary.counts.events+' included events':'Unavailable / Unknown'} · Context: {summary.families.context.available?summary.counts.samples+' included samples':'Unavailable / Unknown'}</p><p>Lifecycle snapshot loaded: {displayTime(summary.families.process.snapshot?.view_loaded_at)} · Context snapshot loaded: {displayTime(summary.families.context.snapshot?.view_loaded_at)}</p>
 {(summary.families.process.snapshot?.truncated||summary.families.context.snapshot?.truncated)&&<p>Snapshot shortened to its bounded limits; omitted records remain outside this view.</p>}
 <nav className="button-row" aria-label="Investigation lists">{[['events','Saved events'],['groups','Reported PIDs'],['relationships','Reported parent numbers'],['unlinked','Unlinked samples'],['samples','All included samples']].map(([kind,label])=><button key={kind} aria-pressed={mode===kind} onClick={()=>{++serial.current;setStack([]);setBusy(false);setError(false);setMode(kind);}}>{label}</button>)}</nav>
 {session.getSnapshot().contextSearchAccess&&<button aria-pressed={mode==='search'} onClick={()=>{navigate();setStack([]);setMode('search');}}>Search included samples</button>}
 {mode==='unlinked'&&<p>An unlinked sample may refer to an event outside this view or to different source/request details. This view does not infer which case applies.</p>}
 {mode==='search'?<ContextSearch session={session} generation={generation} view={summary.view_id} available={summary.families.context.available} onSelect={select} onNavigate={()=>{navigate();setStack([]);}}/>:<Rows key={mode} session={session} generation={generation} kind={mode} path={P+'/'+mode} view={summary.view_id} onSelect={select} onNavigate={navigate} available={summary.families[['events','groups','relationships'].includes(mode)?'process':'context'].available} contextAvailable={summary.families.context.available}/>}</>}
 {error&&<p role="status">This view could not be opened, or the eight-step navigation limit was reached. Return to a list or reopen with root authorization.</p>}
 {busy&&<p role="status">Loading selected observation…</p>}
 {current&&<section ref={panel} className="selected-detail" tabIndex={-1} aria-label="Selected investigation record"><h3>{v.available===false?'Unavailable record':current.kind==='events'?'Reported PID '+v.pid+' · '+v.action:current.kind==='groups'?'Reported PID '+v.pid:'Sample observation'}</h3><button onClick={back}>Back to {stack.length>1?'prior observation':'selected row'}</button>
 {v.available===false?<p>Record unavailable in this snapshot.</p>:<>
 {current.kind==='events'&&<><p>Event {v.event_id}</p><dl className="record-fields"><dt>Reported process / thread</dt><dd>{v.pid} / {v.tid}</dd><dt>Observed by HIDS</dt><dd>{displayTime(v.observed_at)}</dd><dt>Received into lifecycle storage</dt><dd>{displayTime(v.received_at)}</dd><dt>Activity wall time</dt><dd>Unavailable · not emitted by source</dd><dt>Native source timestamp · raw nanoseconds</dt><dd>{e?.native?.timestamp_ns}</dd></dl><button onClick={event=>select('groups',v.group_handle,event.currentTarget)}>Other observations with this reported PID</button>
 <h4>Parent numbers reported in this record</h4>{e?.native?.parent?<><p>TGID {e.native.parent.tgid} / TID {e.native.parent.tid}. These fields do not establish a lifetime parent edge.</p>{v.parent_number_group?<button onClick={event=>select('groups',v.parent_number_group,event.currentTarget)}>Other records with the reported parent number</button>:<p>No matching parent-number observations in this snapshot.</p>}</>:<p>This event has no reported parent fields.</p>}
 <p>Context cards describe later observation endpoints, with unverified historical actor association.</p><Rows key={current.key+'-samples'} session={session} generation={generation} kind="event-samples" path={v.sample_list_path} view={summary.view_id} onSelect={select} onNavigate={navigate} available={summary.families.context.available} contextAvailable={summary.families.context.available}/></>}
 {current.kind==='groups'&&<><p>Number-only grouping: the same PID may have been reused, including within this source interval. Fork, exec and thread-exit records remain separate observations.</p><p>Interval {v.source?.activation_id} · Producer {v.producer_instance_id}</p><Rows key={current.key+'-events'} session={session} generation={generation} kind="group-events" path={P+'/groups/'+current.key+'/events'} view={summary.view_id} onSelect={select} onNavigate={navigate} available={summary.families.process.available} contextAvailable={summary.families.context.available}/></>}
 {current.kind==='samples'&&<><p>Historical event association: Unverified. Executable and numeric-user values describe the sample only.</p><p>Outcome: {contextOutcome(e?.outcome)}.</p><dl className="record-fields"><dt>Sampling began · UTC</dt><dd>{displayTime(e?.timing?.begin_at)}</dd><dt>Sampling ended · UTC</dt><dd>{displayTime(e?.timing?.end_at)}</dd><dt>Sample received by HIDS · UTC</dt><dd>{displayTime(v.received_at)}</dd><dt>Monotonic sampling duration</dt><dd>{contextDuration(e?.timing?.begin_ns,e?.timing?.end_ns)}</dd></dl><p>Endpoint start ticks: {e?.witness?.before_ticks??'Unknown'} → {e?.witness?.after_ticks??'Unknown'} · tick frequency: {e?.witness?.ticks_per_second??'Unknown'}</p><h4>Executable link · escaped bytes</h4><p>{contextReason(e?.fields?.executable?.state)}</p><pre className="history-detail">{v.executable_display.text??'Executable value unavailable'}</pre><dl className="record-fields">{['real_uid','effective_uid'].map(key=><React.Fragment key={key}><dt>Sampled {key==='real_uid'?'real':'effective'} numeric UID</dt><dd>{contextReason(e?.fields?.[key]?.state)}{e?.fields?.[key]?.state==='observed'?' · '+e.fields[key].value:''}</dd></React.Fragment>)}</dl><p>Event that requested this lookup: {e?.cause?.event_id}</p>{v.linked_event_id?<button onClick={event=>select('events',v.linked_event_id,event.currentTarget)}>Open requesting event</button>:<p>{unlinkedRequestMessage}</p>}</>}
 <details className="technical-record"><summary>Technical record · original fields and provenance</summary><pre className="history-detail">{JSON.stringify(v,null,2)}</pre></details></>}
 </section>}
 </section>;
}
