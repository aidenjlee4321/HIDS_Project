import React,{useEffect,useRef,useState,useSyncExternalStore} from 'react';
import {createRoot} from 'react-dom/client';
import {SessionClient} from './session_client';
import './pilot.css';
window.addEventListener('hashchange',()=>{if(location.hash.startsWith('#grant='))location.reload();});
let bootstrap:string|undefined=location.hash.startsWith('#grant=')?location.hash.slice(7):undefined;
if(location.hash)history.replaceState(null,'','/');
const session=new SessionClient(fetch.bind(window),undefined,'setup');
if(bootstrap){const grant=bootstrap;bootstrap=undefined;void session.authorize(grant);}
type Loaded={generation:number;data:any;expiresAt?:number};
const labels:Record<string,string>={audit_exec:'Audit execution',journal_auth:'Journal authentication',proc_lifecycle:'Process lifecycle'};
const readiness:Record<string,string>={eligible:'Ready for root review; delivery not assessed',blocked:'Requirements not met',unknown:'Requirements unconfirmed',unsupported:'Not supported in this setup'};
function App(){
 const view=useSyncExternalStore(session.subscribe,session.getSnapshot);const [snapshot,setSnapshot]=useState<Loaded>();const [draft,setDraft]=useState<Loaded>();const [choices,setChoices]=useState<{generation:number;ids:string[]}>();
 const [pending,setPending]=useState(false),[notice,setNotice]=useState('');const intent=useRef(0),inflight=useRef(false);const reviewHeading=useRef<HTMLHeadingElement>(null),status=useRef<HTMLParagraphElement>(null);
 const current=(item:Loaded|undefined)=>view.status==='Authorized'&&item?.generation===view.generation?item.data:undefined;
 const s=current(snapshot),d=current(draft);const ids=view.status==='Authorized'&&choices?.generation===view.generation?choices.ids:[];
 useEffect(()=>{
  ++intent.current;inflight.current=false;setPending(false);setNotice('');setSnapshot(undefined);setDraft(undefined);setChoices(undefined);
  if(view.status==='Locked')status.current?.focus();
  if(view.status==='Authorized')void session.fetchProtected('/v0/setup').then(value=>{
   if(!value||session.getSnapshot().status!=='Authorized'||value.generation!==session.getSnapshot().generation)return;
   const data=value.data as any;setSnapshot(value);
   const eligible=data.sources.filter((source:any)=>source.preflight==='eligible').map((source:any)=>source.id);
   setChoices({generation:value.generation,ids:data.confirmed.revision===0?eligible:data.confirmed.selected.filter((id:string)=>eligible.includes(id))});
  });
 },[view.status,view.generation]);
 useEffect(()=>()=>session.dispose(),[]);
 useEffect(()=>{if(!draft?.expiresAt)return;const id=setTimeout(()=>{setDraft(current=>current===draft?undefined:current);setNotice('The review reference expired. Prepare a new root review; no collection was started by this screen.');},Math.max(0,draft.expiresAt-performance.now()));return ()=>clearTimeout(id);},[draft]);
 function change(id:string,checked:boolean){++intent.current;setDraft(undefined);setNotice(pending?'Choices changed while preparing. Wait, then prepare a new review.':'Local choices changed. Prepare a new root review.');setChoices({generation:view.generation,ids:checked?[...ids,id]:ids.filter(value=>value!==id)});}
 async function stage(){
  if(!s||inflight.current)return;
  const ticket=++intent.current,generation=view.generation,started=performance.now();inflight.current=true;setPending(true);setDraft(undefined);setNotice('Preparing a review of the current local choices…');
  const value=await session.stageDraft({assessment_id:s.assessment_id,confirmed_revision:s.confirmed.revision,selected:[...ids]});
  if(session.getSnapshot().status!=='Authorized'||session.getSnapshot().generation!==generation)return;
  inflight.current=false;setPending(false);
  if(ticket!==intent.current)return;
  if(value&&value.generation===generation&&performance.now()<started+60000){setDraft({...value,expiresAt:started+60000});setNotice('Review prepared. Nothing has been saved or started by this screen.');}
  else setNotice('The review could not be prepared in time. Prepare a new review.');
 }
 useEffect(()=>{if(d)reviewHeading.current?.focus();},[d]);
 return <main className="dashboard-main"><p className="eyebrow">HIDS · source-choice review</p><h1>Choose monitoring sources</h1><p ref={status} tabIndex={-1} role="status" data-testid="status">{view.status}</p>
 {view.status==='Authorized'?<section data-testid="setup"><p>This is a stored requirements snapshot. Current monitoring and event delivery are not assessed.</p><p>Local choices are a draft, not saved consent or running collection. Only a fresh root or sudo confirmation can save or start them. Saved choices do not restart collection after reboot.</p><button onClick={()=>{++intent.current;void session.logout();}}>Log out</button>
 {!s&&<p role="status">Loading the authorized source requirements…</p>}
 {s&&<><p>Requirements prepared: <time dateTime={s.assessed_at}>{s.assessed_at}</time></p><p data-testid="saved-selection">Saved choices: {s.confirmed.selected.map((id:string)=>labels[id]??id).join(', ')||'none'} · revision {s.confirmed.revision}</p>
 {s.confirmed.revision===0&&<p>Ready sources are suggested below. A suggestion is not saved consent.</p>}
 <fieldset className="source-choices"><legend>Local choices for root review</legend><p id="choice-limits">Unavailable sources cannot be selected. A saved source with unmet requirements stays saved until root confirms a change; it is omitted from this local draft.</p>
 {s.sources.map((source:any)=><section key={source.id} aria-labelledby={'label-'+source.id}><label id={'label-'+source.id} className="source-choice"><input type="checkbox" data-testid={'source-'+source.id} checked={ids.includes(source.id)} disabled={source.preflight!=='eligible'} aria-describedby={'help-'+source.id} onChange={e=>change(source.id,e.target.checked)}/>{source.label}</label><div id={'help-'+source.id}><p>{readiness[source.preflight]}. {s.confirmed.selected.includes(source.id)?'Included in saved choices.':'Not in saved choices.'}</p><p>{source.limitation}</p></div><details><summary>Requirements details for {source.label}</summary><pre className="history-detail">{JSON.stringify({implementation:source.implementation,checks:source.checks,provenance:source.provenance},null,2)}</pre></details></section>)}
 </fieldset><p data-testid="local-selection">Local draft: {ids.map(id=>labels[id]).join(', ')||'none'}. Empty choices request no source initialization.</p>
 <button disabled={pending} aria-busy={pending} onClick={()=>void stage()}>Prepare root review</button><p role="status" data-testid="review-notice">{notice}</p><p>Preparing replaces the earlier server draft. Changing boxes hides the displayed reference but does not revoke a reference already copied elsewhere; prepare a replacement or log out to invalidate it. Closing this page is not a collection stop.</p>
 {d&&<section className="selected-detail" data-testid="draft"><h2 ref={reviewHeading} tabIndex={-1}>Root confirmation required</h2><p>Review choices: {ids.map(id=>labels[id]).join(', ')||'none'}. This reference expires within 60 seconds of the request. Use the existing root setup CLI in a separate private terminal, then enter the reference at its review or confirm/start prompt. Do not put it in command arguments or logs.</p><code className="review-reference" data-testid="review-reference">{d.reference}</code><p>Root independently rechecks the choices and requirements. Stop owned sources before editing active choices. No host logging settings change.</p></section>}</>}
 </section>:<><p>Open a new setup link explicitly authorized through root or sudo.</p><p>{view.notice}</p></>}
 </main>;
}
createRoot(document.getElementById('root')!).render(<App/>);
