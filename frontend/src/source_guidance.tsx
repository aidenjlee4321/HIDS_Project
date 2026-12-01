import React from 'react';
export function SourceGuidance(){
 return <section aria-labelledby="source-guide"><h2 id="source-guide" tabIndex={-1}>Use sources deliberately</h2>
 <p>Viewing saved activity does not start collection. This browser cannot save source choices or start or stop a collector.</p>
 <details className="source-instructions"><summary>Source actions, permissions and field limits</summary>
 <p>Close this isolated browser to return to the HIDS terminal menu. You can then choose a source action; the terminal handles its authorization and confirmation.</p>
 <ol><li>In the Linux HIDS terminal menu, choose <strong>2</strong> to check source requirements and saved choices.</li>
 <li>Choose <strong>7</strong> for guided source choices. Review the requirements, enter eligible numbers or none, then use the separate <strong>START</strong> or <strong>SAVE NONE</strong> confirmation. Cancel at either prompt to keep choices unchanged.</li>
 <li>Choose <strong>3</strong> to request process collection. Read its field and privacy limits, then confirm <strong>START</strong> only if you want that collection.</li>
 <li>Choose <strong>4</strong> to request a stop of this setup's owned collection, with a separate <strong>STOP</strong> confirmation. An unconfirmed stop needs investigation.</li></ol>
 <p>Closing this browser or the terminal menu does not stop independently authorized collection. Remembered choices do not restart it after reboot.</p>
 <h3>Search saved activity</h3><p>Close this browser, then choose <strong>8</strong> in the HIDS menu for a new root-authorized snapshot with search. Search covers its whole loaded snapshot, not all older disk history. Menu <strong>1</strong> keeps ordinary paging without search.</p>
 <h3>Check SSH capture evidence</h3><p>Menu 12 opens a separately authorized evidence sample from an already running selected SSH source. It does not start collection or include saved SSH messages. Reported facts apply since that activation began; they do not establish recent activity, complete capture or current delivery.</p>
 <h3>Load a new snapshot</h3><p>Close the isolated browser, then choose <strong>1</strong> in the HIDS menu and authorize the new opening. It loads bounded saved history and a source-status sample. A status sample becomes stale after 30 seconds; this is not a live refresh.</p>
 <p>Process collection supplies lifecycle and process/thread IDs, not executable paths, user identities, arguments or calendar activity time. Existing approved Audit history is separate. Optional SSH message collection uses a separate 100-record trial store and explicit source selection/START in menu 7. Messages can contain sensitive text; the running reader has broader journal access than its exact filter. Menu 9 requests a fresh saved SSH snapshot. The optional SSH watchpoint reports one exact message condition. Menu 10 separately prepares a future interval and evaluates it after collection and confirmed Stop; menu 11 opens a fresh findings snapshot. Evaluation is manual and does not establish a password check or attack. There is no live refresh. Missing information is not evidence that the system is safe.</p>
 </details>
 </section>;
}
