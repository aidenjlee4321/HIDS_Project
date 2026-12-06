import {useEffect,useRef,useState} from 'react';
import type {SessionClient} from './session_client';
import {ContextSearchPages,executableStates,contextFilters,appliedContextFilters} from './context_search_data';
import type {ContextFilters} from './context_search_data';
import {contextReason,contextOutcome} from './process_context_data';
import {displayTime} from './record_presentation';

export function ContextSearch({session,generation,view,available,onSelect,onNavigate}:{session:SessionClient;generation:number;view:string;available:boolean;onSelect:(kind:'samples',key:string,button:HTMLButtonElement)=>void;onNavigate:()=>void}){
 const pages=useRef(new ContextSearchPages(view));
 const [editing,setEditing]=useState<ContextFilters>({real_uid:'',effective_uid:'',executable_state:''}),[page,setPage]=useState<any>(),[busy,setBusy]=useState(false),[error,setError]=useState(''),[invalidFilters,setInvalidFilters]=useState(false);
 const heading=useRef<HTMLHeadingElement>(null),nav=useRef<HTMLElement>(null);
 const active=()=>session.getSnapshot().status==='Authorized'&&session.getSnapshot().generation===generation;
 async function load(move:'first'|'next'|'previous',values?:ContextFilters){
  onNavigate();const focus=Boolean(nav.current?.contains(document.activeElement));
  let ticket:ReturnType<ContextSearchPages['begin']>;
  try{ticket=pages.current.begin(move,values);}catch(e){pages.current.invalidate();setPage(undefined);setBusy(false);setInvalidFilters(true);setError(e instanceof Error?e.message:'Invalid filters');return;}
  setPage(undefined);setBusy(true);setError('');setInvalidFilters(false);
  try{
   const r=await session.searchContext(ticket.query);
   if(!active()||!pages.current.current(ticket))return;
   if(!r||r.generation!==generation||(r.data as any)?.available===false||(r.data as any)?.invalid)throw Error();
   const result=pages.current.accept(ticket,r.data);if(!result)return;setPage(result);
   if(focus&&(document.activeElement===document.body||nav.current?.contains(document.activeElement)))heading.current?.focus();
  }catch{if(active()&&pages.current.current(ticket))setError('Search unavailable. Other saved views remain available; reopen with root authorization if needed.');}
  finally{if(active()&&pages.current.current(ticket))setBusy(false);}
 }
 useEffect(()=>{if(available)void load('first',{});return()=>pages.current.invalidate();},[generation,available]);
 function invalidUid(key:string){try{contextFilters({[key]:editing[key]});return false;}catch{return invalidFilters;}}
 function edit(key:string,value:string){setEditing({...editing,[key]:value});setError('');setInvalidFilters(false);}
 const describedBy='context-search-help'+(error&&invalidFilters?' context-search-error':'');
 if(!available)return <p role="status">Context records are unavailable in this snapshot. A complete search result cannot be shown.</p>;
 return <section aria-labelledby="context-search-heading"><h3 id="context-search-heading" tabIndex={-1} ref={heading}>Search included context observations</h3>
 <p>All filters must match the same later sample. User IDs must have been observed; unavailable values never equal zero. Results do not identify the actor in an earlier event or establish safety.</p>
 <p id="context-search-help">Leave a user ID blank to include any value. Enter whole numbers from 0 to 4294967295 without spaces or leading zeroes. An unavailable ID is never the value 0.</p>
 <form onSubmit={e=>{e.preventDefault();void load('first',editing);}}><fieldset className="search-fields context-search-fields"><legend>Edit sample filters</legend>
 <label>Sampled real UID <input inputMode="numeric" maxLength={10} aria-describedby={describedBy} aria-invalid={invalidUid('real_uid')} value={editing.real_uid} onChange={e=>edit('real_uid',e.target.value)}/></label>
 <label>Sampled effective UID <input inputMode="numeric" maxLength={10} aria-describedby={describedBy} aria-invalid={invalidUid('effective_uid')} value={editing.effective_uid} onChange={e=>edit('effective_uid',e.target.value)}/></label>
 <label>Executable availability <select aria-label="Executable availability" value={editing.executable_state} onChange={e=>edit('executable_state',e.target.value)}><option value="">Any recorded state</option>{executableStates.map(s=><option key={s} value={s}>{contextReason(s)}</option>)}</select></label>
 <button type="submit">Apply sample filters</button><button type="button" onClick={()=>{setEditing({real_uid:'',effective_uid:'',executable_state:''});void load('first',{});}}>Clear sample filters</button>
 </fieldset></form>
 <p>Edits take effect when you choose Apply. Applied filters and counts below describe the frozen snapshot only.</p>
 {error&&<p id="context-search-error" role="alert">{error}</p>}
 <p role="status" aria-atomic="true">{busy?'Searching the frozen sample snapshot…':page?`${page.matched} matching samples out of ${page.snapshot_count} included samples. Applied filters: ${appliedContextFilters(page.filters)}.`:''}</p>
 {page&&<>
 {page.coverage.truncated&&<p>The context snapshot was shortened to its limits; this search cannot include omitted history.</p>}
 {!page.items.length&&<p>No matching sample in this slice. This does not establish absence of activity or complete collection.</p>}
 <ul className="activity-list">{page.items.map((item:any,index:number)=><li key={item.sample_id}><button aria-label={`Inspect matching context sample, page ${pages.current.state.page}, row ${index+1}`} onClick={e=>{pages.current.invalidate();onSelect('samples',item.sample_id,e.currentTarget);}}>Inspect matching context sample</button><p>Sampling began: {displayTime(item.sampled_at)} · {contextOutcome(item.outcome)}</p><pre className="history-detail">{item.executable_preview.text??'Executable unavailable'}{item.executable_preview.truncated?'… (preview shortened)':''}</pre></li>)}</ul></>}
 <nav ref={nav} aria-label="Context search pages" aria-busy={busy}><p>Page {page?pages.current.state.page:'—'}</p><button disabled={busy||!page||!pages.current.state.previous} onClick={()=>void load('previous')}>Previous matching samples</button><button disabled={busy||!page||!pages.current.state.next} onClick={()=>void load('next')}>Next matching samples</button></nav>
 </section>;
}
