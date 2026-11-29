import React from 'react';
import {parentContext,evaluationContext,matchConditions,intervalValue} from './record_context.ts';
import {displayTime,displayValue,evaluationTitle,pathPreview,processTitle} from './record_presentation';

function Fields({items}:{items:Array<[string,unknown]>}){
 return <dl className="record-fields">{items.map(([label,value])=><React.Fragment key={label}><dt>{label}</dt><dd>{displayValue(value)}</dd></React.Fragment>)}</dl>;
}
function Program({value}:{value:unknown}){const preview=pathPreview(value);return <span className="program-preview">{preview.text}{preview.truncated?'… (preview shortened)':''}</span>;}
export function RecordDetails({record}:{record:any}){
 if(record.envelope?.native){
  const event=record.envelope,n=event.native,action=event.normalized?.event?.action;
  return <div data-testid="readable-detail"><h3>{processTitle(action,n.tgid,n.tid)}</h3>
   <p>{action==='fork'?'The kernel reported a new process or thread.':action==='exec'?'The kernel reported a program execution in this process.':action==='exit'?'The kernel reported one task exiting. This does not establish that every thread in the process stopped.':'A process lifecycle event was recorded.'}</p>
   <Fields items={[
    ['Process ID',n.tgid],['Thread ID',n.tid],['Parent process ID',n.parent?.tgid>0?n.parent.tgid:'Not supplied'],
    ['Observed by HIDS',displayTime(event.timestamps?.observed_at)],['Saved by HIDS',displayTime(record.received_at)],['Source','Linux process connector'],
   ]}/>
   <p className="record-note">This source does not supply an executable path, user identity or calendar activity time. Observation time records when HIDS saw the event.</p>
   {!(n.parent?.tgid>0)&&<p className="record-note" data-testid="parent-context">{parentContext(n)}</p>}
   {record.historical_interval&&<details className="record-context"><summary>Historical capture evidence for this interval</summary><p>These are stored interval facts, not current collection health. Acknowledgment and observed delivery are separate; these flags do not count missing events.</p><Fields items={[
    ['Subscription acknowledgment',intervalValue(record.historical_interval.acknowledged,'Recorded','Not observed')],
    ['Event delivery',intervalValue(record.historical_interval.delivery,'Observed in the captured interval','Not observed in the captured interval')],
    ['Incomplete capture',intervalValue(record.historical_interval.incomplete,'Reported','Not reported; complete capture is not established')],
    ['Interval stop',intervalValue(record.historical_interval.stopped,'Recorded','Not recorded as stopped')],
   ]}/></details>}
   {record.historical_interval?.incomplete===true&&<p className="record-notice">An incomplete capture was reported for this historical interval. Some events may be missing.</p>}
  </div>;
 }
 if(record.execution){
  const e=record.execution;
  return <div data-testid="readable-detail"><h3>Recorded program execution</h3><p className="program-line"><Program value={e.exe_base64}/></p>
   <Fields items={[
    ['Process ID',e.pid],['Parent process ID',e.ppid],['User ID',e.uid],['Effective user ID',e.euid],
    ['Execution result',e.success===true?'Reported success':e.success===false?'Reported failure':'Not recorded'],
    ['Audit login user ID',e.auid],['Audit session ID',e.session],
    ['Evaluation',evaluationTitle(record.evaluation_state)],['Imported into history',displayTime(record.imported_at)],['Source','Linux Audit'],
   ]}/>
   {(e.auid===null||e.auid===undefined)&&<p className="record-note" data-testid="audit-identity-context">The stored event has no Audit login user ID. Its cause is not recorded; do not infer a particular user or access failure.</p>}
   <details className="record-context"><summary>Recorded evaluation and field limits</summary>
   <p>{evaluationContext(record.evaluation_state,Array.isArray(record.evaluations)&&record.evaluations.length===1?record.evaluations[0]?.reason:undefined,Array.isArray(record.evaluations)&&record.evaluations.length===0)}</p>
   <Fields items={[
    ['Collector profile',record.metadata?.profile],['Received by HIDS',displayTime(record.metadata?.received_at)],
   ]}/>
   {!record.metadata?.profile&&<p>Collector-profile metadata was not recorded for this event. The record does not identify why it is unavailable.</p>}
   {Array.isArray(record.evaluations)&&record.evaluations.length>0&&<ul>{record.evaluations.slice(0,16).map((evaluation:any,index:number)=><li key={index}><p>Rule {displayValue(evaluation?.rule_id)} · revision {displayValue(evaluation?.revision)} · {evaluationTitle(evaluation?.state)}.</p><p>{evaluationContext(evaluation?.state,evaluation?.reason)}</p><p>Evaluated: {displayTime(evaluation?.evaluated_at)}.</p></li>)}</ul>}
   <p>Audit user IDs describe recorded numeric identities. A login user ID, real user ID and effective user ID have different meanings; none establishes the person responsible or their intent. Source fields depend on the existing Audit profile and configuration.</p></details>
   <p className="record-note">Program text is an escaped preview. User IDs are numeric identities, not resolved names. Import time is not execution time.</p>
  </div>;
 }
 if(record.finding_id){
  const conditions=matchConditions(record);
  const value=(field:string,v:unknown)=>field==='exe_base64'?<Program value={v}/>:field==='success'?(v===true?'Reported success':v===false?'Reported failure':'Not recorded'):displayValue(v);
  const labels:Record<string,string>={exe_base64:'Program (escaped preview)',euid:'Effective user ID',success:'Execution result'};
  return <div data-testid="readable-detail"><h3>Informational finding</h3><p>{record.explanation}</p>
   <Fields items={[
    ['Rule',record.rule_id],['Rule revision',record.revision],['Finding recorded',displayTime(record.created_at)],
   ]}/>
   {conditions.length>0?<><h4>Condition matched</h4><p>Every listed condition belongs to the stored rule. Recorded match values are shown separately; no rule is rerun by opening this view.</p><div className="match-comparison" data-testid="match-comparison">{conditions.map((condition,index)=><section key={index}><h5>{Object.hasOwn(labels,condition.field)?labels[condition.field]:'Recorded rule field'}</h5><dl className="record-fields"><dt>Required by rule</dt><dd>{value(condition.field,condition.expected)}</dd><dt>Recorded match value</dt><dd>{condition.hasObserved?value(condition.field,condition.observed):'Not recorded'}</dd></dl></section>)}</div></>:<p>Stored condition details are unavailable. Inspect the original record; no condition is inferred.</p>}
   <Fields items={[['Applicable collector profile',record.rule?.profile]]}/>
   <details className="record-context"><summary>How to interpret this finding</summary><p>This is an informational match on one stored Audit execution event. The triggering-event button opens that already-selected record; finding creation time is not execution time.</p><p>Authorized administration, maintenance scripts and other legitimate uses can meet the same condition. This record alone does not establish which explanation applies.</p><p>The condition does not establish command arguments, user intent, later behavior, persistence or a relationship to another event. If a login identity is absent, this view does not reconstruct it. Current collection health must be checked separately.</p></details>
   <p className="record-note">A stored event matched this configured condition. A match alone does not establish malicious activity; authorized administration can match too.</p>
  </div>;
 }
 return <div data-testid="readable-detail"><h3>Stored record</h3><p>Expand the technical record to inspect its original fields.</p></div>;
}
