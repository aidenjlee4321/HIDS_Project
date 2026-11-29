import React from 'react';
import {displayTime} from './record_presentation';
import {statusLabels,statusPresentation} from './source_status';
import type {StatusPreview} from './source_status';

// Status data is separate from event history and never grants collection control.
export function SourceStatusPanel({snapshot,elapsedSeconds,preview=false}:{snapshot:StatusPreview;elapsedSeconds:number;preview?:boolean}){
 const view=statusPresentation(snapshot,elapsedSeconds);
 const capabilities={proc_lifecycle:'Native fork, execution and exit metadata with process/thread IDs. Executable paths and user identities are not supplied.',audit_exec:'Execution fields depend on existing Audit configuration. This status check does not sample event contents or assess the separate Audit reader.',journal_auth:'Optional SSH journal messages from the supported local profile. Explicit source selection and START are required. Other authentication logs are not covered by this adapter.'};
 return <section aria-labelledby="collection-status-heading" data-testid="source-status-preview">
  <p className="eyebrow">{preview?'Status design preview · synthetic evidence':'Read-only source status'}</p><h2 id="collection-status-heading">Collection status</h2>
  <p role="status" data-testid="collection-banner">{view.title}</p>
  <p>Checked: {displayTime(snapshot.checked_at)}. This is a status sample, separate from the saved event snapshot.</p>
  {view.stale&&<p>The last sample is no longer current. Historical labels below do not establish what is running now.</p>}
  <ul className="activity-list">{snapshot.sources.map(source=><li key={source.id}>
   <h3>{source.label}</h3><p>{capabilities[source.id]}</p><p><strong>{view.stale?'Current state unknown':statusLabels[source.state]}</strong></p>
   <dl className="record-fields"><dt>Saved choice</dt><dd>{source.selected?'Selected':'Not selected'}</dd><dt>Start eligibility at check</dt><dd>{source.preflight==='eligible'?'Eligible to attempt activation':source.preflight==='blocked'?'Requirements not satisfied':source.preflight==='unsupported'?'Not supported':'Not established'}</dd></dl>
   {!view.stale&&source.delivery==='observed'&&<p>Delivery was observed for the matched active interval; this does not establish complete capture.</p>}
   {!view.stale&&source.gap===true&&<p>A gap was reported for the matched active interval. Some events may be missing.</p>}
   {!view.stale&&source.capacity===true&&<p>A capacity limit was reported. Inspect source status before attempting a fresh activation.</p>}
   {!view.stale&&source.gap===false&&<p>No gap was reported in this sample. Complete coverage is not established.</p>}
   {!view.stale&&source.delivery==='unconfirmed'&&<p>This sample does not confirm current event delivery.</p>}
  </li>)}</ul>
  <p className="record-note">Availability, saved choice, running components and event delivery are separate facts. A quiet source is not automatically broken. Viewing status does not start or stop collection. Reopen with root authorization for a fresh sample.</p>
 </section>;
}
