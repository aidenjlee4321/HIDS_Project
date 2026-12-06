import {FrozenPageRecovery} from './frozen_page_recovery';
import React,{useEffect,useRef,useState} from 'react';
import type {SessionClient} from './session_client';
import {displayTime} from './record_presentation';
export function sshText(value:unknown):string{
 if(typeof value!=='string')return 'Not recorded';
 return Array.from(value,ch=>ch==='\\'?'\\\\':/[\p{C}\u2028\u2029]/u.test(ch)?'\\u{'+ch.codePointAt(0)!.toString(16)+'}':ch).join('');
}
export function SshRecords({session,generation,onInteract,intent}:{session:SessionClient;generation:number;onInteract:()=>number;intent:()=>number}){
 const [page,setPage]=useState<any>();const [detail,setDetail]=useState<any>();const [busy,setBusy]=useState(false);const [error,setError]=useState(false);const [index,setIndex]=useState(0);const [pageError,setPageError]=useState(false);const attempt=useRef<{index:number;cursor:string|null}>({index:0,cursor:null});
 const heading=useRef<HTMLHeadingElement>(null);const navigation=useRef<HTMLElement>(null);
 const trail=useRef<(string|null)[]>([null]);const serial=useRef(0);const panel=useRef<HTMLDivElement>(null);const origin=useRef<HTMLButtonElement|null>(null);
 async function load(next:number,cursor:string|null,manual=false){
  const id=++serial.current;const requestIntent=(manual||Boolean(page))?onInteract():intent();const navigated=Boolean(navigation.current?.contains(document.activeElement));attempt.current={index:next,cursor};setBusy(true);setPageError(false);setError(false);setDetail(undefined);
  let result;try{result=await session.fetchProtected('/v0/ssh/events'+(cursor?'?cursor='+cursor:''));}catch{if(id===serial.current){setBusy(false);setPageError(true);}return;}
  if(id!==serial.current)return;
  if(!result){const active=session.getSnapshot();if(active.status==='Authorized'&&active.generation===generation){setBusy(false);setPageError(true);}return;}
  if(result.generation!==generation)return;
  const data=result.data as any;
  if(data?.available===false){setPageError(true);setBusy(false);return;}
  if(data?.format!=='hids.ssh.history-view/1'||!Array.isArray(data.items)||data.items.length>20||next*20+data.items.length>128||typeof data.view_id!=='string'||!/^[0-9a-f]{32}$/.test(data.view_id)||page?.view_id&&page.view_id!==data.view_id||data.items.some((v:any)=>typeof v.event_key!=='string'||!/^[0-9a-f]{64}$/.test(v.event_key)||typeof v.message_preview?.text!=='string'||v.message_preview.text.length>400||typeof v.message_preview.truncated!=='boolean')||data.next_cursor!==null&&(typeof data.next_cursor!=='string'||!/^[A-Za-z0-9_-]{1,512}$/.test(data.next_cursor)||trail.current.slice(0,next+1).includes(data.next_cursor))){setPageError(true);setBusy(false);return;}
  trail.current=trail.current.slice(0,next);trail.current.push(cursor);setIndex(next);setPage(data);setBusy(false);if(navigated&&requestIntent===intent()&&(document.activeElement===document.body||navigation.current?.contains(document.activeElement)))heading.current?.focus();
 }
 useEffect(()=>{void load(0,null);return()=>{++serial.current;};},[generation]);
 useEffect(()=>{if(detail?.intent===intent()&&(document.activeElement===document.body||document.activeElement===origin.current||panel.current?.contains(document.activeElement)))panel.current?.focus();},[detail]);
 async function show(key:string,button:HTMLButtonElement){
  const id=++serial.current;const requestIntent=onInteract();origin.current=button;setDetail(undefined);setBusy(true);setError(false);
  let result;try{result=await session.fetchProtected('/v0/ssh/events/'+key);}catch{if(id===serial.current){setBusy(false);setError(true);}return;}
  if(id!==serial.current)return;
  if(!result){const active=session.getSnapshot();if(active.status==='Authorized'&&active.generation===generation){setBusy(false);setError(true);}return;}
  if(result.generation!==generation)return;
  if(requestIntent===intent())setDetail({data:result.data,intent:requestIntent});setBusy(false);
 }
 const selected=detail?.intent===intent()?detail.data:undefined;const envelope=selected?.envelope;
 return <section aria-labelledby="ssh-history"><h2 id="ssh-history" tabIndex={-1} ref={heading}>SSH journal messages</h2>
 <p>Selected saved SSH messages only; this is a frozen snapshot. Journal timestamps are not proven login activity time. Messages may contain sensitive or untrusted text. A message is not an authentication outcome or a finding.</p>
 <p>Control and directional characters are shown as visible escapes. Emitter user/process IDs describe the logging process, not necessarily the account mentioned in its message.</p>
 {page?.available===false?<p role="status">SSH history is unavailable in this snapshot. Other sections remain independent.</p>:<>
 {page?.items?.length===0&&<p>No SSH messages in this selected snapshot. Quiet or empty does not establish source health or safety.</p>}
 <ul className="activity-list">{page?.items?.map((item:any)=><li key={item.event_key}><button disabled={busy} onClick={e=>void show(item.event_key,e.currentTarget)}>{item.kind==='journal_rejection'?'Source record rejected: '+sshText(item.reason):sshText(item.message_preview.text)||'(Empty message)'}{item.message_preview.truncated?'… (preview shortened)':''}</button><p>Observed by HIDS: {displayTime(item.observed_at)}. Received: {displayTime(item.received_at)}.</p></li>)}</ul>
 <nav ref={navigation} aria-label="SSH history pages" aria-busy={busy}><p role="status">{busy?'Loading SSH record…':pageError&&!page?'Page unavailable':page?'Page '+(index+1):'Loading SSH history…'}</p>{pageError&&<FrozenPageRecovery busy={busy} shownPage={page?index+1:undefined} unavailableText="SSH history is unavailable in this snapshot. Other sections remain independent." onRetry={()=>void load(attempt.current.index,attempt.current.cursor,true)}/>}<div className="button-row"><button disabled={busy||!page||index===0} onClick={()=>void load(index-1,trail.current[index-1])}>Previous SSH messages</button><button disabled={busy||!page?.next_cursor||index>=6} onClick={()=>void load(index+1,page.next_cursor)}>Next SSH messages</button></div></nav></>}
 {error&&<p role="alert">This record could not be loaded. Other saved activity remains independent.</p>}
 {selected&&<div className="selected-detail" tabIndex={-1} ref={panel}><h3>Recorded SSH source entry</h3><button onClick={()=>{onInteract();++serial.current;setDetail(undefined);origin.current?.focus();}}>Back to SSH row</button>
 {selected.available===false?<p>Record unavailable in this snapshot.</p>:<>
 {envelope?.message_type==='journal_rejection'?<p>The native source rejected this entry: {sshText(envelope.reason)}. No message payload was retained for this disposition.</p>:<><h4>Message · escaped text</h4><pre className="history-detail">{sshText(envelope?.fields?.MESSAGE)}</pre><dl className="record-fields"><dt>Emitter process ID</dt><dd>{sshText(envelope?.fields?._PID)}</dd><dt>Emitter user ID</dt><dd>{sshText(envelope?.fields?._UID)}</dd><dt>Journal realtime · microseconds</dt><dd>{sshText(envelope?.journal?.realtime_us)}</dd><dt>Journal monotonic · microseconds</dt><dd>{sshText(envelope?.journal?.monotonic_us)}</dd><dt>Observed by HIDS</dt><dd>{displayTime(envelope?.observation?.observed_at)}</dd><dt>Saved by HIDS</dt><dd>{displayTime(selected.stored_at)}</dd></dl></>}
 <details className="technical-record"><summary>Technical record · escaped original fields</summary><pre className="history-detail">{sshText(JSON.stringify(selected,null,2))}</pre></details></>}
 </div>}
 </section>;
}
