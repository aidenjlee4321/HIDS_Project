import {FrozenPageRecovery} from './frozen_page_recovery';
import {findingPage} from './ssh_finding_page';
import React,{useEffect,useRef,useState} from 'react';
import type {SessionClient} from './session_client';
import {sshText} from './ssh_records';
import {displayTime} from './record_presentation';
export function SshFindings({session,generation,onInteract,intent}:{session:SessionClient;generation:number;onInteract:()=>number;intent:()=>number}){
 const [page,setPage]=useState<any>();const [detail,setDetail]=useState<any>();const [source,setSource]=useState<any>();const [busy,setBusy]=useState(false);const [error,setError]=useState(false);const [index,setIndex]=useState(0);const [pageError,setPageError]=useState(false);const attempt=useRef<{index:number;cursor:string|null}>({index:0,cursor:null});
 const serial=useRef(0),trail=useRef<(string|null)[]>([null]),origin=useRef<HTMLButtonElement|null>(null),panel=useRef<HTMLDivElement>(null),heading=useRef<HTMLHeadingElement>(null);
 const navigation=useRef<HTMLElement>(null);
 const returning=useRef<{target:HTMLButtonElement|null;intent:number}|null>(null);
 const [selectedIntent,setSelectedIntent]=useState(0);
 async function load(next:number,cursor:string|null,manual=false){
  const id=++serial.current,token=(manual||Boolean(page))?onInteract():intent(),navigated=Boolean(navigation.current?.contains(document.activeElement));attempt.current={index:next,cursor};setBusy(true);setPageError(false);setError(false);setDetail(undefined);setSource(undefined);
  let result;try{result=await session.fetchProtected('/v0/ssh/findings'+(cursor?'?cursor='+cursor:''));}catch{if(id===serial.current){setBusy(false);setPageError(true);}return;}
  if(id!==serial.current)return;
  if(!result){const active=session.getSnapshot();if(active.status==='Authorized'&&active.generation===generation){setBusy(false);setPageError(true);}return;}
  if(result.generation!==generation)return;
  const value=result.data as any;
  if(value?.available===false){setPageError(true);setBusy(false);return;}
  let checked;try{checked=findingPage(value,page);if(next*20+checked.items.length>32||checked.next_cursor&&trail.current.slice(0,next+1).includes(checked.next_cursor))throw Error();}catch{setPageError(true);setBusy(false);return;}
  trail.current=trail.current.slice(0,next);trail.current.push(cursor);setPage(checked);setIndex(next);setBusy(false);if(navigated&&token===intent()&&(document.activeElement===document.body||navigation.current?.contains(document.activeElement)))heading.current?.focus();
 }
 useEffect(()=>{void load(0,null);return()=>{++serial.current;};},[generation]);
 useEffect(()=>{if(detail&&selectedIntent===intent()&&(document.activeElement===document.body||document.activeElement===origin.current||panel.current?.contains(document.activeElement)))panel.current?.focus();},[detail]); // Source updates keep focus on their initiating control.
 // Wait until canceled loading has re-enabled the originating row.
 useEffect(()=>{const request=returning.current;if(!detail&&!busy&&request){returning.current=null;if(request.intent===intent()&&request.target?.isConnected&&(document.activeElement===document.body||document.activeElement===request.target))request.target.focus();}},[detail,busy]);
 async function show(key:string,button:HTMLButtonElement,isSource=false){
  const id=++serial.current,token=onInteract();if(!isSource)origin.current=button;else setSelectedIntent(token);setBusy(true);setError(false);setSource(undefined);
  let result;try{result=await session.fetchProtected((isSource?'/v0/ssh/events/':'/v0/ssh/findings/')+key);}catch{if(id===serial.current){setBusy(false);setError(true);}return;}
  if(id!==serial.current)return;
  if(!result){const active=session.getSnapshot();if(active.status==='Authorized'&&active.generation===generation){setBusy(false);setError(true);}return;}
  if(result.generation!==generation)return;
  setBusy(false);if(token!==intent())return;setSelectedIntent(token);if(isSource)setSource(result.data);else setDetail(result.data);
 }
 const selected=selectedIntent===intent()?detail:undefined;
 return <section aria-labelledby="ssh-findings"><h2 id="ssh-findings" tabIndex={-1} ref={heading}>SSH informational findings</h2><p>Manually evaluated saved entries only. This watchpoint reports SSH's invalid-account message; it does not establish a password check, attack or person responsible. Typos, stale configuration and account-lookup problems may explain a match.</p>
 <p>Prepare the watchpoint in menu 10 before a new SSH activation. Collect and confirm Stop using menus 7 and 4, then confirm EVALUATE in menu 10. Nothing evaluates automatically.</p>
 {page?.available===false?<p role="status">SSH findings unavailable. Saved activity and other sections may still be available.</p>:<>
 {page&&<p>Manual evaluations: {page.evaluation_counts.matched??0} matched; {page.evaluation_counts.no_match??0} did not match this condition; {page.evaluation_counts.unable??0} unable; {page.evaluation_counts.error??0} errors. {page.incomplete_bindings} incomplete intervals. These are not a safety verdict.</p>}
 {page?.truncated&&<p>Only the newest 32 findings in this selected snapshot are shown.</p>}{page?.omitted_missing_source>0&&<p>{page.omitted_missing_source} findings omitted because their selected source record is missing.</p>}
 {page?.items?.length===0&&<p>No displayed findings in this snapshot. This does not establish that the system is safe.</p>}
 <ul className="activity-list">{page?.items?.map((v:any,row:number)=><li key={v.finding_id}><button data-testid="ssh-finding" aria-describedby={'ssh-finding-time-'+v.finding_id} disabled={busy} onClick={e=>void show(v.finding_id,e.currentTarget)}>Finding {index*20+row+1}: SSH reported an invalid account name · Informational</button><p id={'ssh-finding-time-'+v.finding_id}>Manually evaluated: {displayTime(v.evaluated_at)}</p></li>)}</ul>
 <nav ref={navigation} aria-label="SSH findings pages" aria-busy={busy}><p role="status">{busy?'Loading SSH finding…':pageError&&!page?'Page unavailable':page?'Page '+(index+1)+(page.items?.length?' · Displayed findings '+(index*20+1)+'–'+(index*20+page.items.length):''):'Loading SSH findings…'}</p>{pageError&&<FrozenPageRecovery busy={busy} shownPage={page?index+1:undefined} unavailableText="SSH findings unavailable. Saved activity and other sections may still be available." onRetry={()=>void load(attempt.current.index,attempt.current.cursor,true)}/>}<div className="button-row"><button disabled={busy||!page||index===0} onClick={()=>void load(index-1,trail.current[index-1])}>Previous SSH findings</button><button disabled={busy||!page?.next_cursor} onClick={()=>void load(index+1,page.next_cursor)}>Next SSH findings</button></div></nav></>}
 {error&&<p role="status">This finding could not be loaded. Other saved activity remains independent.</p>}
 {selected&&<div className="selected-detail" tabIndex={-1} ref={panel}><h3>SSH reported an invalid account name</h3><button onClick={()=>{returning.current={target:origin.current,intent:onInteract()};++serial.current;setBusy(false);setError(false);setDetail(undefined);setSource(undefined);}}>Back to SSH finding row</button>
 {selected.available===false?<p>Finding unavailable.</p>:<><p>{sshText(selected.explanation)}</p><dl className="record-fields"><dt>Severity</dt><dd>Informational</dd><dt>Rule</dt><dd>{sshText(selected.rule?.id)} · {sshText(selected.rule?.revision)}</dd><dt>Evaluation</dt><dd>Explicit manual evaluation; {displayTime(selected.evaluated_at)}</dd></dl><button aria-disabled={busy} onClick={e=>{if(!busy)void show(selected.event_key,e.currentTarget,true);}}>Triggering SSH entry</button>
 {source&&<section aria-label="Triggering SSH entry">{source.available===false?<p>Source entry unavailable.</p>:<><h4>Original message · escaped text</h4><pre className="history-detail">{sshText(source.envelope?.fields?.MESSAGE)}</pre><p>Journal clocks and emitter IDs describe the recorded source, not proven activity time or human identity.</p></>}</section>}
 <details className="technical-record"><summary>Finding technical record</summary><pre className="history-detail">{sshText(JSON.stringify(selected,null,2))}</pre></details></>}
 </div>}
 </section>;
}
