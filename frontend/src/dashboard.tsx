import {FrozenPageRecovery} from './frozen_page_recovery';
import React,{useEffect,useRef,useState,useSyncExternalStore} from 'react';
import {createRoot} from 'react-dom/client';
import {SessionClient} from './session_client';
import {SshFindings} from './ssh_findings';
import {SshRecords} from './ssh_records';
import {RecordDetails} from './record_details';
import {SourceGuidance} from './source_guidance';
import {SshCaptureEvidence} from './ssh_capture_evidence';
import {ProcessContext} from './process_context';
import {ProcessInvestigation} from './process_investigation';
import {SnapshotSearch} from './snapshot_search';
import {SnapshotPages} from './snapshot_pages';
import type {Family,Move} from './snapshot_pages';
import {SourceStatusPanel} from './source_status_panel';
import {parseStatusResponse} from './source_status';
import type {StatusPreview} from './source_status';
import {displayTime,evaluationTitle,processTitle} from './record_presentation';
import './pilot.css';
window.addEventListener('hashchange',()=>{if(location.hash.startsWith('#grant='))location.reload();});
let bootstrap:string|undefined=location.hash.startsWith('#grant=')?location.hash.slice(7):undefined;
if(location.hash)history.replaceState(null,'','/');
const session=new SessionClient(fetch.bind(window),undefined,'dashboard');
if(bootstrap){const grant=bootstrap;bootstrap=undefined;void session.authorize(grant);}
type Loaded={generation:number;data:any};
type DetailLoaded=Loaded&{intent:number};
const headings:Record<Family,string>={process:'process-activity',events:'audit-history',findings:'saved-findings'};
const names:Record<Family,string>={process:'process events',events:'Audit events',findings:'findings'};
function PageControls({family,pager,busy,error,count,navigate,retry}:{family:Family;pager:SnapshotPages;busy:boolean;error:boolean;count?:number;navigate:(move:Move)=>void;retry:()=>void}){
 const state=pager.state;
 return <nav className="page-controls" aria-label={names[family]+' pages'} aria-busy={busy}>
 <p role="status">{busy?'Loading '+names[family]+'…':state.page?'Page '+state.page+' · '+count+' records on this page':'Page not loaded'}{state.page&&!busy&&count!==undefined&&count>0?' · Snapshot rows '+(state.offset+1)+'–'+(state.offset+count):''}</p>
 {error&&<FrozenPageRecovery busy={busy} shownPage={state.page||undefined} onRetry={retry}/>}
 <div className="button-row"><button disabled={busy||!state.previous} onClick={()=>navigate('previous')}>Previous {names[family]}</button><button disabled={busy||!state.next} onClick={()=>navigate('next')}>Next {names[family]}</button></div>
 </nav>;
}
function App(){
 const view=useSyncExternalStore(session.subscribe,session.getSnapshot);
 const [summary,setSummary]=useState<Loaded>();const [process,setProcess]=useState<Loaded>();const [events,setEvents]=useState<Loaded>();const [findings,setFindings]=useState<Loaded>();const [detail,setDetail]=useState<DetailLoaded>();
 const [detailLoading,setDetailLoading]=useState(false);
 const [pagers]=useState(()=>({process:new SnapshotPages('process'),events:new SnapshotPages('events'),findings:new SnapshotPages('findings')}));
 const [pageBusy,setPageBusy]=useState<Record<Family,boolean>>({process:false,events:false,findings:false});
 const [pageErrors,setPageErrors]=useState<Record<Family,boolean>>({process:false,events:false,findings:false});
 const [pageFocus,setPageFocus]=useState<{family:Family;serial:number;intent:number;navigation:Element|null}>();
 const interaction=useRef(0),attemptedMoves=useRef<Record<Family,Move>>({process:'first',events:'first',findings:'first'});
 const accessLabel=useRef<HTMLParagraphElement|null>(null),wasAuthorized=useRef(false);
 const [status,setStatus]=useState<{generation:number;snapshot:StatusPreview;age:number;began:number}>();
 const [statusUnavailable,setStatusUnavailable]=useState(false),[statusNow,setStatusNow]=useState(0);
 const detailRequest=useRef(0),detailOrigin=useRef<HTMLButtonElement|null>(null),detailPanel=useRef<HTMLElement|null>(null);
 const current=(item:Loaded|undefined)=>view.status==='Authorized'&&item?.generation===view.generation?item.data:undefined;
 const loadPage=async(family:Family,move:Move='first',manual=false)=>{
  const active=session.getSnapshot();if(active.status!=='Authorized')return;
  const pager=pagers[family],generation=active.generation;
  let ticket:ReturnType<SnapshotPages['begin']>;
  try{ticket=pager.begin(move);attemptedMoves.current[family]=move;}catch{return;}
  setPageBusy(v=>({...v,[family]:true}));setPageErrors(v=>({...v,[family]:false}));
  const userNavigation=manual||move!=='first',intent=userNavigation?++interaction.current:interaction.current;
  const activeNavigation=document.activeElement?.closest('nav')??null;
  const navigation=activeNavigation?.getAttribute('aria-label')===names[family]+' pages'?activeNavigation:null;
  if(userNavigation){++detailRequest.current;detailOrigin.current=null;setDetail(undefined);setDetailLoading(false);}
  const result=await session.fetchProtected(ticket.path),latest=session.getSnapshot();
  if(latest.status!=='Authorized'||latest.generation!==generation||!pager.current(ticket))return;
  if(!result||result.generation!==generation){
   setPageBusy(v=>({...v,[family]:false}));setPageErrors(v=>({...v,[family]:true}));
   if(userNavigation)setPageFocus({family,serial:ticket.serial,intent,navigation});
   return;
  }
  try{
   if(result.data&&typeof result.data==='object'&&(result.data as {available?:boolean}).available===false)throw Error();
   const data=pager.accept(ticket,result.data);if(!data)return;
   ({process:setProcess,events:setEvents,findings:setFindings})[family]({generation,data});
  }catch{setPageErrors(v=>({...v,[family]:true}));}
  setPageBusy(v=>({...v,[family]:false}));
  if(userNavigation)setPageFocus({family,serial:ticket.serial,intent,navigation});
 };
 const showDetail=async(path:string,origin:HTMLButtonElement)=>{
  const request=++detailRequest.current,generation=view.generation,intent=++interaction.current;
  detailOrigin.current=origin;setDetail(undefined);setDetailLoading(true);
  const value=await session.fetchProtected(path),latest=session.getSnapshot();
  if(request!==detailRequest.current||generation!==latest.generation||latest.status!=='Authorized')return;
  setDetailLoading(false);if(value)setDetail({...value,intent});
 };
 const closeDetail=()=>{++interaction.current;++detailRequest.current;setDetail(undefined);setDetailLoading(false);detailOrigin.current?.focus();};
 useEffect(()=>{
  ++detailRequest.current;detailOrigin.current=null;setDetailLoading(false);setStatus(undefined);setStatusUnavailable(false);
  setSummary(undefined);setProcess(undefined);setEvents(undefined);setFindings(undefined);setDetail(undefined);
  attemptedMoves.current={process:'first',events:'first',findings:'first'};Object.values(pagers).forEach(p=>p.reset());setPageBusy({process:false,events:false,findings:false});setPageErrors({process:false,events:false,findings:false});setPageFocus(undefined);
  if(view.status==='Authorized')void (async()=>{
   const value=await session.fetchProtected('/v0/dashboard'),latest=session.getSnapshot();
   if(!value||value.generation!==view.generation||latest.generation!==view.generation||latest.status!=='Authorized')return;
   setSummary(value);
   if(view.statusAccess)void (async()=>{
    const began=performance.now(),result=await session.fetchProtected('/v0/source-status');
    if(!result||result.generation!==session.getSnapshot().generation||session.getSnapshot().status!=='Authorized')return;
    try{const parsed=parseStatusResponse(result.data);setStatusNow(performance.now());setStatus({generation:result.generation,snapshot:parsed.snapshot,age:parsed.age,began});}
    catch{setStatusUnavailable(true);}
   })();
   const s=value.data as any;
   if(s.process?.available)void loadPage('process');
   if(s.history?.available){void loadPage('events');void loadPage('findings');}
  })();
 },[view.status,view.generation]);
 useEffect(()=>{
  if(view.status!=='Authorized'||!status)return;
  const update=()=>setStatusNow(performance.now()),timer=setInterval(update,1000);
  document.addEventListener('visibilitychange',update);
  return ()=>{clearInterval(timer);document.removeEventListener('visibilitychange',update);};
 },[view.status,view.generation,status]);
 useEffect(()=>()=>session.dispose(),[]);
 const s=current(summary),p=current(process),e=current(events),f=current(findings),d=current(detail);
 useEffect(()=>{if(view.status==='Authorized'&&pageFocus&&pageFocus.intent===interaction.current&&pageFocus.navigation?.isConnected&&(document.activeElement===document.body||pageFocus.navigation.contains(document.activeElement))){const heading=document.getElementById(headings[pageFocus.family]);heading?.focus({preventScroll:true});heading?.scrollIntoView({block:'start'});}},[pageFocus,view.status]);
 useEffect(()=>{if(view.status==='Authorized')wasAuthorized.current=true;else if(view.status==='Locked'&&wasAuthorized.current){wasAuthorized.current=false;accessLabel.current?.focus();}},[view.status]);
 useEffect(()=>{if(d&&detail?.intent===interaction.current&&(document.activeElement===document.body||document.activeElement===detailOrigin.current||detailPanel.current?.contains(document.activeElement))){detailPanel.current?.focus({preventScroll:true});detailPanel.current?.scrollIntoView({block:'start'});}},[d,detail?.intent]);
 if(view.status==='Authorized'&&view.investigationAccess)return <><a className="skip-link" href="#process-observations">Skip to process observations</a><main className="dashboard-main"><p className="eyebrow">HIDS · saved observations</p><h1>Process investigation</h1><p role="status" data-testid="status">{view.status}</p><button onClick={()=>void session.logout()}>Log out</button><ProcessInvestigation key={view.generation} session={session} generation={view.generation}/><p>Closing or refreshing requires new authorization. Collection is unchanged.</p></main></>;
 if(view.status==='Authorized'&&view.contextAccess)return <><a className="skip-link" href="#sampled-context">Skip to sampled context</a><main className="dashboard-main"><p className="eyebrow">HIDS · saved observations</p><h1>Process context snapshot</h1><p role="status" data-testid="status">{view.status}</p><button onClick={()=>void session.logout()}>Log out</button><ProcessContext key={view.generation} session={session} generation={view.generation}/><p>Closing or refreshing requires new authorization. Collection is unchanged.</p></main></>;
 return <>{view.status==='Authorized'&&<a className="skip-link" onClick={()=>{++interaction.current;}} href="#process-activity">Skip to saved activity</a>}<main className="dashboard-main"><p className="eyebrow">HIDS · saved activity</p><h1>Overview</h1><p role="status" data-testid="status" tabIndex={-1} ref={accessLabel}>{view.status}</p>
 {view.status==='Authorized'?<section data-testid="dashboard"><nav className="section-links" aria-label="Dashboard sections"><a onClick={()=>{++interaction.current;}} href="#snapshot-overview">Snapshot overview</a>{view.statusAccess&&<a onClick={()=>{++interaction.current;}} href="#collection-status">Collection status</a>}{view.searchAccess&&<a onClick={()=>{++interaction.current;}} href="#snapshot-search">Snapshot search</a>}<a onClick={()=>{++interaction.current;}} href="#source-guide">How to use sources</a><a onClick={()=>{++interaction.current;}} href="#process-activity">Process activity</a><a onClick={()=>{++interaction.current;}} href="#audit-history">Audit history</a><a onClick={()=>{++interaction.current;}} href="#saved-findings">Findings</a>{view.evidenceAccess&&<a onClick={()=>{++interaction.current;}} href="#ssh-capture-evidence">SSH capture evidence</a>}{view.sshAccess&&<a onClick={()=>{++interaction.current;}} href="#ssh-history">SSH messages</a>}{view.sshFindingsAccess&&<a onClick={()=>{++interaction.current;}} href="#ssh-findings">SSH findings</a>}</nav><h2 id="snapshot-overview" tabIndex={-1}>Snapshot overview</h2><p>You are viewing saved records. Reopen the dashboard to load newer records. This snapshot does not assess whether collection is running.</p><button onClick={()=>void session.logout()}>Log out</button>
 {s&&<><p className="snapshot-counts" data-testid="counts">{s.process?.snapshot?.counts.events??'Unavailable'} process events · {s.history?.snapshot?.counts.events??'Unavailable'} Audit history events · {s.history?.snapshot?.counts.findings??'Unavailable'} Audit informational findings</p>
 <p>Process snapshot: {displayTime(s.process?.snapshot?.view_loaded_at)}. Audit snapshot: {displayTime(s.history?.snapshot?.view_loaded_at)}.</p>
 {s.process?.snapshot?.truncated&&<p>Process snapshot truncated to its bounded limit. Earlier retained records are outside this view.</p>}
 {!s.process?.available&&<p>Process history unavailable in this snapshot.</p>}
 {!s.history?.available&&<p>Audit history unavailable in this snapshot.</p>}</>}
 <h2 id="process-activity" tabIndex={-1}>Process activity</h2><p>Times below show when HIDS observed each event. The source provides a boot-relative timestamp, not a calendar activity time. Display times use UTC to the second; original timestamps remain in the technical record. Ordered by storage arrival; these are ordinary events.</p>
 {p?.available===false&&<p>Process page unavailable.</p>}
 {p?.items?.length===0&&<p>No process events in this snapshot.</p>}
 {p?.items&&<><ul className="activity-list">{p.items.map((item:any)=><li key={item.event_id}><button data-testid="process-event" disabled={pageBusy.process} onClick={event=>void showDetail('/v0/process/events/'+item.event_id,event.currentTarget)}>{processTitle(item.action,item.pid,item.tid)} · Process {item.pid}{item.pid!==item.tid?' · Thread '+item.tid:''}</button><p>Observed by HIDS: <time dateTime={item.observed_at} title={item.observed_at}>{displayTime(item.observed_at)}</time></p></li>)}</ul></>}
 {p?.available!==false&&(s?.process?.available||p)&&<PageControls family="process" pager={pagers.process} busy={pageBusy.process} error={pageErrors.process} count={p?.items?.length} navigate={move=>void loadPage('process',move)} retry={()=>void loadPage('process',attemptedMoves.current.process,true)}/> }
 <h2 id="audit-history" tabIndex={-1}>Audit execution history</h2><p>Ordered by import time, then event ID. This is not execution chronology.</p>
 {e?.available===false&&<p>Audit page unavailable.</p>}
 {e?.items?.length===0&&<p>No Audit execution events in this snapshot.</p>}
 {e?.items&&<><ul className="activity-list">{e.items.map((item:any)=><li key={item.event_id}><button data-testid="event" disabled={pageBusy.events} onClick={event=>void showDetail('/v0/history/events/'+item.event_id,event.currentTarget)}>{item.exe_preview.text}{item.exe_preview.truncated?'… (truncated)':''} · Process {item.pid} · {evaluationTitle(item.evaluation_state)}</button><p>Imported into history: <time dateTime={item.imported_at} title={item.imported_at}>{displayTime(item.imported_at)}</time></p></li>)}</ul></>}
 {e?.available!==false&&(s?.history?.available||e)&&<PageControls family="events" pager={pagers.events} busy={pageBusy.events} error={pageErrors.events} count={e?.items?.length} navigate={move=>void loadPage('events',move)} retry={()=>void loadPage('events',attemptedMoves.current.events,true)}/> }
 <h2 id="saved-findings" tabIndex={-1}>Findings</h2>{f?.items?.length===0&&<p>No findings in this snapshot. This is not a statement that the system is safe.</p>}{f?.items&&<><ul className="activity-list">{f.items.map((item:any)=><li key={item.finding_id}><button data-testid="finding" disabled={pageBusy.findings} onClick={event=>void showDetail('/v0/history/findings/'+item.finding_id,event.currentTarget)}>Informational finding</button><p>{item.explanation}</p><button disabled={pageBusy.findings} onClick={event=>void showDetail('/v0/history/events/'+item.event_id,event.currentTarget)}>Triggering event</button></li>)}</ul></>}
 {f?.available===false&&<p>Findings page unavailable. Other activity may still be available.</p>}
 {f?.available!==false&&(s?.history?.available||f)&&<PageControls family="findings" pager={pagers.findings} busy={pageBusy.findings} error={pageErrors.findings} count={f?.items?.length} navigate={move=>void loadPage('findings',move)} retry={()=>void loadPage('findings',attemptedMoves.current.findings,true)}/> }
 {view.searchAccess&&<SnapshotSearch key={view.generation} session={session} generation={view.generation} onSelect={(path,origin)=>void showDetail(path,origin)} onInteract={()=>{++detailRequest.current;setDetail(undefined);setDetailLoading(false);detailOrigin.current=null;return ++interaction.current;}} intent={()=>interaction.current}/>}
 {view.evidenceAccess&&<SshCaptureEvidence key={view.generation} session={session} generation={view.generation}/>}
 {view.sshFindingsAccess&&<SshFindings key={'ssh-findings-'+view.generation} session={session} generation={view.generation} onInteract={()=>{++detailRequest.current;setDetail(undefined);setDetailLoading(false);detailOrigin.current=null;return ++interaction.current;}} intent={()=>interaction.current}/>}
 {view.sshAccess&&<SshRecords key={'ssh-'+view.generation} session={session} generation={view.generation} onInteract={()=>{++detailRequest.current;setDetail(undefined);setDetailLoading(false);detailOrigin.current=null;return ++interaction.current;}} intent={()=>interaction.current}/>}
 {view.statusAccess&&<div id="collection-status" role="group" aria-label="Source-status sample" tabIndex={-1}>
 {status?.generation===view.generation&&<SourceStatusPanel snapshot={status.snapshot} elapsedSeconds={status.age+(statusNow-status.began)/1000}/>}
 {!status&&!statusUnavailable&&<p role="status">Loading the authorized source-status sample…</p>}
 {view.statusAccess&&statusUnavailable&&<p role="status">Source status unavailable. Saved history remains accessible. Reopen with root authorization to try a fresh status sample.</p>}
 </div>}
 <SourceGuidance/>
 {detailLoading&&<p role="status">Loading selected record…</p>}
 {d&&<section className="selected-detail" ref={detailPanel} tabIndex={-1} aria-label="Selected record details" data-testid="detail"><h2>Selected record</h2><button onClick={closeDetail}>Back to selected row</button>
 {d.available===false?<p role="status">This record is unavailable in this snapshot. Choose another record or reopen the dashboard.</p>:<><RecordDetails record={d}/><details className="technical-record" data-testid="technical-record"><summary>Technical record · original fields</summary><p>Interval diagnostics describe the captured historical interval, not current health. Activity, observation and receipt times have distinct meanings. Nanoseconds and arrival ordinals are lossless decimal strings. No process executable or user identity is inferred.</p><pre className="history-detail">{JSON.stringify(d,null,2)}</pre></details></>}
 </section>}
 </section>:<><p>Open a new link explicitly authorized through root or sudo.</p><p>{view.notice}</p></>}
 <p className="note">Closing or refreshing the tab requires a new authorization.</p></main></>;
}
createRoot(document.getElementById('root')!).render(<App/>);
