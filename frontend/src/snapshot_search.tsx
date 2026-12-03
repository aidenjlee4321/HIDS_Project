import React,{useEffect,useRef,useState} from 'react';
import {SessionClient} from './session_client';
import {SearchPages,filters} from './search_pages';
import type {Filters,Result} from './search_pages';
import type {Family} from './snapshot_pages';
import {processTitle,evaluationTitle,displayTime} from './record_presentation';
const titles={process:'Process activity',events:'Audit execution events',findings:'Findings'};
const roles={process:'Observed by HIDS',events:'Imported into history',findings:'Finding recorded'};
// Picker fields are explicitly labelled literal UTC, independent of device timezone.
function utc(value:string){if(!value)return '';if(!/^\d{4}-\d\d-\d\dT\d\d:\d\d(?::\d\d)?$/.test(value))throw Error('Enter a UTC date and time to the second');return (value.length===16?value+':00':value)+'.000000Z';}
export function SnapshotSearch({session,generation,onSelect,onInteract,intent}:{session:SessionClient;generation:number;onSelect:(path:string,origin:HTMLButtonElement)=>void;onInteract:()=>number;intent:()=>number}){
 return <section aria-labelledby="snapshot-search"><h2 id="snapshot-search" tabIndex={-1}>Search this authorized snapshot</h2><p>Search checks the whole loaded snapshot, including rows beyond the visible page. It does not search all retained disk history or load newer activity. Process IDs can repeat across boots and activations; a numeric match does not establish one process identity. Empty results do not mean the machine is safe.</p>{(['process','events','findings'] as Family[]).map(family=><SearchFamily key={family} {...{session,generation,onSelect,onInteract,intent,family}}/>)}</section>;
}
function SearchFamily({session,generation,family,onSelect,onInteract,intent}:{session:SessionClient;generation:number;family:Family;onSelect:(path:string,origin:HTMLButtonElement)=>void;onInteract:()=>number;intent:()=>number}){
 const [edited,setEdited]=useState<Filters>({}),[result,setResult]=useState<Result>(),[busy,setBusy]=useState(false),[error,setError]=useState('');
 const pager=useRef(new SearchPages(family)),request=useRef(0),heading=useRef<HTMLHeadingElement>(null);
 const resultFocus=useRef<{request:number;intent:number;origin:Element|null}|null>(null);
 useEffect(()=>()=>{++request.current;pager.current.reset();},[]);
 useEffect(()=>{
  const focus=resultFocus.current,active=session.getSnapshot();
  if(focus&&focus.request===request.current&&focus.intent===intent()&&active.status==='Authorized'&&active.generation===generation&&(document.activeElement===focus.origin||document.activeElement===document.body)){heading.current?.focus({preventScroll:true});heading.current?.scrollIntoView({block:'start'});}
 },[result]);
 const edit=(key:string,value:string)=>{onInteract();setEdited(v=>({...v,[key]:value}));};
 async function search(move:'first'|'next'|'previous',clear=false){
  const active=session.getSnapshot();if(active.status!=='Authorized'||active.generation!==generation||!active.searchAccess)return;
  const id=++request.current,focus=onInteract(),origin=document.activeElement;let candidate=pager.current,ticket:ReturnType<SearchPages['begin']>;
  try{
   if(move==='first'){
    const value=clear?{}:Object.fromEntries(Object.entries(edited).map(([k,v])=>[k,k==='from'||k==='before'?utc(v):v]));
    const applied=filters(family,value);candidate=new SearchPages(family);ticket=candidate.begin('first',applied);
    if(clear)setEdited({});
   }else ticket=candidate.begin(move);
  }catch(exc){setError(exc instanceof Error?exc.message:'Invalid filters');setBusy(false);return;}
  setBusy(true);setError('');
  const reply=await session.search(family,ticket.query),latest=session.getSnapshot();
  if(id!==request.current||latest.status!=='Authorized'||latest.generation!==generation)return;
  setBusy(false);
  const value=reply?.data as any;
  if(!reply||reply.generation!==generation||value?.available===false){setError('Search unavailable. Any previous results below still use their displayed applied filters. Other saved activity remains accessible.');return;}
  if(value?.invalid===true){setError('These filters were rejected. Correct them and apply again; previous results keep their displayed filters.');return;}
  try{const accepted=candidate.accept(ticket,value);if(!accepted)throw Error();pager.current=candidate;resultFocus.current={request:id,intent:focus,origin};setResult(accepted);}
  catch{setError('Search response unavailable. Previous results keep their displayed filters.');return;}
 }
 return <section className="search-family" aria-labelledby={'search-'+family} data-testid={'search-'+family}>
 <h3 id={'search-'+family}>{titles[family]}</h3><form autoComplete="off" onSubmit={e=>{e.preventDefault();void search('first');}}>
 <p>{family==='findings'?'Process ID and evaluation refer to the already-loaded triggering Audit event. ':''}Time filters use {roles[family].toLowerCase()} in UTC, not execution time. End time is exclusive. Enter the date and time as UTC numbers; your device timezone is not applied.</p>
 <div className="search-fields"><label>{family==='findings'?'Triggering process ID':'Process ID'}<input inputMode="numeric" autoComplete="off" value={edited.pid??''} onChange={e=>edit('pid',e.target.value)}/></label>
 {family==='process'?<label>Event type<select value={edited.action??''} onChange={e=>edit('action',e.target.value)}><option value="">All types</option>{['fork','exec','exit'].map(v=><option key={v}>{v}</option>)}</select></label>:<label>{family==='findings'?'Triggering evaluation':'Evaluation'}<select value={edited.evaluation??''} onChange={e=>edit('evaluation',e.target.value)}><option value="">All outcomes</option>{['unevaluated','pending','matched','no_match','unable','error'].map(v=><option key={v} value={v}>{evaluationTitle(v)}</option>)}</select></label>}
 <label>From · UTC (inclusive)<input type="datetime-local" step="1" value={edited.from??''} onChange={e=>edit('from',e.target.value)}/></label><label>Before · UTC (exclusive)<input type="datetime-local" step="1" value={edited.before??''} onChange={e=>edit('before',e.target.value)}/></label></div>
 <div className="button-row"><button type="submit">Apply {titles[family]} filters</button><button type="button" onClick={()=>void search('first',true)}>Clear {titles[family]} filters</button></div></form>
 {busy&&<p role="status">Searching the whole authorized snapshot… Previous results, if present, retain their applied filters.</p>}{error&&<p role="status">{error}</p>}
 {result&&<div aria-busy={busy}><h4 ref={heading} tabIndex={-1}>Search results · {titles[family]}</h4><p role="status" data-testid="search-count">{result.matched} matches in {result.snapshot_count} authorized snapshot records · Page {pager.current.state.page}</p><p>Applied filters: {Object.entries(result.filters).map(([k,v])=>k+' = '+v).join('; ')||'All records in this snapshot'}. Captured {displayTime(result.loaded_at)}.</p><p>Snapshot limit: {result.coverage.limit}. {result.coverage.truncated===true?'Earlier retained process records are outside this truncated snapshot.':result.coverage.truncated===null?'Completeness of older disk history is not assessed.':'This loaded process snapshot was not truncated; it still covers only the root-selected activations.'}</p>
 {result.matched===0&&<p>No matching records in this authorized snapshot. This is not a safety verdict.</p>}
 <ul className="activity-list">{result.items.map((row:any)=><li key={row.finding_id??row.event_id}><button disabled={busy} onClick={e=>onSelect(family==='process'?'/v0/process/events/'+row.event_id:family==='events'?'/v0/history/events/'+row.event_id:'/v0/history/findings/'+row.finding_id,e.currentTarget)}>{family==='process'?processTitle(row.action,row.pid,row.tid)+' · Process '+row.pid:family==='events'?row.exe_preview.text+' · Process '+row.pid+' · '+evaluationTitle(row.evaluation_state):'Informational finding'}</button>{family==='findings'&&<p>{row.explanation}</p>}</li>)}</ul>
 <div className="button-row"><button disabled={busy||!pager.current.state.previous} onClick={()=>void search('previous')}>Previous {titles[family]} search results</button><button disabled={busy||!pager.current.state.next} onClick={()=>void search('next')}>Next {titles[family]} search results</button></div></div>}
 </section>;
}
