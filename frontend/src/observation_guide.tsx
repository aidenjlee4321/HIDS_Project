import React from 'react';

export function ObservationGuide({view}:{view:'context'|'investigation'}){
 const menu=view==='context'?'Open sampled process context':'Open process observations workspace';
 return <>
 <details className="source-instructions"><summary>How to load newer records</summary>
 <p>Previous and Next browse this frozen snapshot. They do not refresh it or start collection.</p>
 <ol><li>Log out, then close this isolated viewer.</li><li>Open the HIDS menu and choose <strong>{menu}</strong>.</li><li>Authorize a new view through root or sudo. It loads a new bounded snapshot of the records already saved.</li></ol>
 <p>Viewing starts no collection. Closing a viewer does not stop independently authorized collection. To check current collection or Stop status, use Check sources, saved choices and requirements in the HIDS menu.</p>
 </details>
 <details className="source-instructions"><summary>What these times mean</summary>
 <dl className="record-fields"><dt>Snapshot loaded</dt><dd>When saved records were frozen for this view. It does not show current collection status.</dd>
 {view==='investigation'&&<><dt>Observed by HIDS</dt><dd>When HIDS observed a lifecycle notification, rather than when the earlier activity necessarily happened.</dd></>}
 <dt>Received by HIDS</dt><dd>Backend receipt of a record. It is not activity time or confirmation that disk commit finished at that instant.</dd>
 <dt>Sampling began / ended</dt><dd>The later sampling endpoints. They do not identify the actor at the earlier event.</dd>
 <dt>Sampling duration</dt><dd>Elapsed monotonic time between those endpoints, preserved without rounding away nanoseconds.</dd></dl>
 <p>Displayed dates use UTC to the second; exact recorded timestamps remain in the technical record. A short sample can begin and end in the same displayed second.</p>
 <p>Calendar activity time is unavailable. Raw native nanoseconds and start ticks are technical source values, not calendar dates; HIDS does not convert them into activity time.</p>
 </details>
 </>;
}
