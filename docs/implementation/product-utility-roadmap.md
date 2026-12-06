# HIDS product usefulness and accessibility roadmap

**Recorded:** November 14, 2026, Pacific time.

**Starting build:** installed development `.17` (`0.1.0~dev20261115.17`).

**Historical starting status (November14):** owner requested this roadmap. R-01 snapshots were explicitly
approved and implemented at that point. Later deliveries/approvals are recorded
below and in current-state; the original plan alone grants no new collection/access.

This is the execution map for improving the first installable build. It complements
[ADR-007/release scope](../release-scope.md) and the earlier
[v0.1 implementation plan](v0.1-implementation-plan.md). Start with
[current state](../current-state.md) for actual implementation and evidence.
Existing owner approvals remain valid; this planning request does not revoke them
or require repeated approval for routine work already covered by them.

## Current limitation priorities

Updated December 5, 2026, retaining the owner's instruction to rank work requiring
their input below all independently executable work. The current private candidate
is [.94](../validation/usability94.md), with a full retained test store;
use read-only/synthetic preparation. This order governs upcoming work; the older phase inventory below preserves its original decisions and history.
The earlier presentation/media reference is [accepted optional build .85](../validation/observation-readability.md),
with collection/reliability evidence pinned to [`.83`](../validation/process-context-reliability.md),
while installed demonstration build `.60` remains preserved on Linux 2.

Finish useful preparation independently. A pending approval holds only its
dependent action; move to the next independent task rather than stopping the
project. Prepare concrete evidence, proposed contracts, test cases and reviewable
changes before batching necessary decisions. Existing approvals remain valid;
planning does not authorize new data, permissions, rule meanings or publication.

**Checkpoint after every step:** the owner's subsequent December 2 instruction
places a tested, reviewed commit and push between each completed step, regardless
of the otherwise input-last ordering. Prepare the exact changes and validation,
request the existing specific Git approval, commit/push on `extra-development`,
and verify the remote checkpoint before beginning the next step. Do not merge or
promote the experimental build over `.60`. A commit preserves a reviewed state;
it does not substitute for passing checks or make failed evidence pass.

**Subsequent approved increment:** after steps1–5 and pushed step5 checkpoint
`744943b`, the owner separately approved D-SEARCH. Optional .87 now passed its
[bounded frozen-sample search acceptance](../validation/context-search-acceptance.md).
Its `114d76f` checkpoint and subsequent tests/tooling are approved/pushed.
Main is now the approved `6d1dc52` test checkpoint; extra-development has the published .93 checkpoint `28699e2`.
All other13 gates stay unapproved. For the current continuation only, the owner
requested combining related candidate/browser/media/documentation work into one
meaningful [usability checkpoint](../validation/usability94.md), followed
by one exact Git approval. This does not waive future checkpoints or approve a
new main update, retained-material deletion or new feature/release contract.

### Work that can proceed independently

1. **Measure and strengthen sampling reliability.** Start from the passing `.80`
   receipts. Use a predeclared, bounded matrix of approved owned fixtures: quiet
   and bursty activity, short-lived targets, repeated execution, controlled CPU/IO
   pressure, Stop, expiry and recovery. Measure admitted/rejected work, per-field
   availability, incomplete outcomes, latency and resource use. Fix reproducible
   defects within current collection, timing and resource limits. Do not repeat
   the entire acceptance ladder without a new hypothesis or relevant change.

   Complete when results have explicit workload conditions, lifecycle delivery
   remains independent, failures retain data and revoke authority safely, and
   repeatable regressions cover any fixes. Best-effort sampling remains explicit;
   expanding limits or privilege goes to the decision queue.

   **Delivered December 2:** `.83` completed the bounded matrix, Stop/ownership
   corrections, actual HTTPS trial and post-boot quiet/revocation checks. The
   [evidence](../validation/process-context-reliability.md) retains sampling gaps,
   failures and capacity refusals. The owner approved the exact checkpoint;
   `8a5220a` is pushed and verified on `extra-development`, with `main` unchanged.

2. **Improve accessibility and explanations using existing information.** Address
   demonstrated gaps in keyboard navigation, focus, labels, contrast, enlarged
   text and narrow layouts. Make snapshot scope, truncation, unavailable fields
   and time roles easy to understand. In particular, replace the unlinked-sample
   claim that the requesting event is absent with wording that also covers an
   existing event whose source/request details do not match. Preserve uncertainty
   rather than inferring why a sample is missing. Clarify the existing fresh-root
   reopening workflow for newer data.

   Complete when affected critical flows pass automated keyboard/semantic and
   200-percent narrow-layout checks, late responses cannot restore logged-out
   data, and labels agree with actual evidence. Show observation, receipt and
   sampling times distinctly; keep unavailable calendar activity time unavailable.
   Human and screen-reader acceptance remain in the deferred queue.

   **Delivered December 3:** `.85` passed the automated keyboard, layout, label,
   stale-response and installed-view gates, with no collection or new data/access.
   [Contract](observation-readability.md) and [results/retained failures](../validation/observation-readability.md).
   Original `.60` is preserved; the test VM is stopped/retained. Exact owner-approved
   commit/push checkpoint `d312231` is now approved, pushed and verified on
   `extra-development`, before step3.

3. **Make the supported installation and demonstration reproducible.** Prepare
   a small controlled scenario pack using already approved fixtures and existing
   fields, dependency/input manifests, clear prerequisites, installation/upgrade
   instructions, failure guidance and private artifact checksums. Exercise the
   existing approved clean-install/upgrade environments. Keep fixture setup
   separate from Linux 2's retained records and credentials, and preserve host
   identity guards and fixed protected product paths.

   Complete when the documented Ubuntu ARM64 lab workflow can reproduce useful
   observations and honest unavailable states from disposable fixture data, with
   exact inputs and stopped-source cleanup. This does not claim compatibility
   with untested architectures, distributions or machines.

   **Delivered December3:** [pinned casebook and two-host lab recipe](../../packaging/OBSERVATION_LAB.md)
   passed18 targeted regressions, fresh18/upgrade20, quiet17+4, actual browser10+9/
   outer10 and synthetic9/outer4. [Evidence and retained refusal](../validation/observation-lab-reproducibility.md).
   Existing `.85` product inputs and original `.60` are preserved; the test VM is
   stopped/retained. Owner-approved checkpoint `59b7969` is pushed/verified on
   `extra-development` before step4.

4. **Finish automated portfolio preparation and a reviewable checkpoint.** Align
   the README, architecture, capability matrix, operator guide, walkthrough and
   presentation notes with the chosen tested artifact. Prepare private, inspected
   demonstration material using synthetic or already approved controlled data.
   Use focused Copilot source review, targeted verification and explicitly pinned
   reuse of unchanged tests. Prepare the exact proposed commit contents and
   release handoff without committing, pushing, publishing or promoting a build
   over the original installation.

   Complete when features, limitations and tested environments agree across the
   materials, private information is excluded, and the owner's later review can
   approve a concrete result. Manual presentation acceptance is not inferred.

   **Delivered December3:** [review handoff](../PORTFOLIO_HANDOFF.md), capability
   matrix, aligned documents and seven privately inspected synthetic `.85` PNGs;
   existing `.60` recording remains separately pinned. [Validation](../validation/portfolio-observation-preparation.md)
   passed synthetic6/outer5, real browser10+9/outer10, final8 and original25 with
   no collection/runtime change. Media remains private and human gates remain
   open. Owner-approved checkpoint `48034dd` is pushed/verified before step5.

5. **Prepare the remaining feature decisions without implementing them.** Reuse
   existing studies and sanitized synthetic models to investigate process lifetime
   ambiguity, PID reuse, parent relationships and what trustworthy event-time
   information would require. Draft candidate rule meanings and benign/negative
   fixtures, richer-context/search/refresh access contracts, and a compatibility
   test matrix. Specify privacy, bounds, failure behavior and the smallest useful
   increment for each proposal. Keep unrelated decisions separately selectable.

   Complete when each remaining limitation has an evidence-backed proposal and
   acceptance criteria. No real identity graph, new source field, new rule,
   broader query/refresh surface or historical enrichment is implemented here.

   **Delivered December3:** [fourteen separate decision gates](next-development-decisions.md),
   evidence/options for identity/parent/time/reliability, two watchpoint meanings,
   privacy/bounded data/search/refresh/export/retention proposals and compatibility/
   release gates. Forty-nine fictional cases cover all14 gates; unchanged pure
   replay passed21 offline/12 model checks. [Preparation evidence](../validation/next-decision-preparation.md)
   distinguishes structural/model checks from unimplemented feature acceptance.
   No new runtime behavior was approved by proposal preparation. The step5
   checkpoint `744943b` is approved/pushed; independent items1–5 are complete.
   D-SEARCH was subsequently approved separately; the other13 gates stay open.

### Work deferred until owner input

All of the following ranks below items 1–5. Order within this deferred queue
favors finishing the portfolio presentation before additional product scope.

6. **Personal walkthrough and human accessibility acceptance.** Provide a concise
   ready-to-run script and a small batch of specific checks for the owner or an
   agreed human tester. Finish the longer walkthrough and human/assistive-
   technology checks without treating automated results as equivalent.

7. **Promotion and publication.** Per-step commits/pushes follow the checkpoint
   rule above instead of waiting here. Request installation-promotion and
   media/release destinations separately as needed.
   Do not replace original `.60`, activate context against its workload, or make
   Mac system changes without the applicable authorization.

8. **Process lifetime, relationships and activity-time semantics.** Obtain the
   required architecture decisions before implementing durable process identity,
   parent/lifetime edges or a clock-calibration/time-estimate contract. Keep PID
   groups and reported parent numbers useful meanwhile. Calendar activity time
   may require new source evidence; it cannot be repaired by renaming receipt time.

9. **Broader data, detection and viewing.** Obtain separate decisions for new
   collected fields or sources, exact new rule meanings, context-aware searches,
   exports or live/automatic refresh. Current viewing rights remain unchanged.
   Arguments stay default-off behind their independent privacy decision;
   environment/memory collection and automatic remediation remain excluded.
   A frozen view's limitations are explained independently in item 2.

10. **Expanded platform and release commitments.** Agree on additional supported
    systems and any new VM, hardware, storage, Mac change or material budget needed
    outside current approvals, then execute the prepared compatibility matrix.
    Independent preparation and testing that already fit the approved lab belong
    in item 3 and must not wait for this decision.

An unresolved safety problem needing the owner's attention, or the existing
pause-at-18-percent-weekly-remaining checkpoint, still takes precedence. Routine
fixes, ordinary test-VM access and already approved reversible work do not create
new permission checkpoints. This update changes planning/documentation only.

## Outcome we are working toward

A user should be able to open HIDS, understand whether it is watching, find a
relevant record, understand what was observed and inspect why a supported rule
matched. Missing data and failures must be understandable. A long event list or
passing test suite alone does not satisfy this outcome.

Three workstreams run through the plan:

1. **Access and operation:** fewer memorized commands, clear authorization, usable
   source selection, keyboard/text-size support and deliberate refresh.
2. **Communication:** truthful collection status, source coverage, capture limits,
   searchable history, explicit missing-data reasons and explainable findings.
3. **Useful evidence:** bounded process context, identity/race safeguards,
   calibrated time estimates and supported existing authentication/system records.

No numerical confidence/coverage score, threat remediation, correlation, new
logging policy, cloud dependency or broader human access is added by this plan.

## Starting point: preserve what already works

The installed build collects explicitly authorized process lifecycle metadata into
private SQLite and exposes protected bounded snapshots. M3/M4 have separate scoped
lab acceptance and retained Audit history; the current fresh package does not
create that history or provide a supported process threat detector. The dashboard
is frozen, not a live collection-health assessment. Process records lack executable
and user context and lack calendar activity time. Current source-choice history
has a finite revision limit.

Readability is already delivered: summaries, labelled fields, UTC display dates,
explicit task-exit/finding meanings and collapsed original records. Selection focus,
return navigation and stale-response protection must survive every later phase.
[Readability evidence](../validation/dashboard-readability.md).

Preserve root-only human access; ordinary browser/unprivileged backend; C++ native
OS collection and normalization; independent Python validation/SQLite ownership;
Unix sockets/JSON Lines; explicit source consent; fresh root activation after
restart; manual rule activation; and no automatic history deletion. Keep existing
M3/M4 data, IDs, source choices, keys and policy intact.

## Delivery order and dependencies

| Phase | User-visible result | Depends on | Completion gate |
|---|---|---|---|
| 0 — Baseline | Working `.17` and trustworthy evidence | Already delivered | Preserve/recheck relevant baseline before each change |
| 1 — Status and coverage | “Is HIDS watching, and what can it see?” | Status/access design R-01 | Truthful fresh/stale/failure cases, protected read-only metadata |
| 2 — Easier operation | Desktop entry, guided sources, clear refresh | Phase 1 concepts; R-02 | Ordinary-user trial without memorizing commands or surprise collection |
| 3 — Find and interpret | Snapshot search/filters, missing-data explanations, finding layout | Existing frozen views; R-03 | Search all authorized snapshot rows, bounded queries, clear scope |
| 4 — Process context | Best-effort executable/identity context with binding limitations | R-04 and intended-role source evidence | Race/privacy/versioning/overload tests and live bounded trial |
| 5 — Event-time estimates | Clearly labelled calibrated calendar estimates for new events | R-05; can run independently of Phase 4 | Clock/boot/suspend/VM-pause tests; no invented historical values |
| 6 — Existing logs | Useful supported authentication/system activity | R-06; can advance ahead of Phases 4–5 | Actual source/parser/access evidence and independent-source failure isolation |
| 7 — Useful rules | Supported one-event finding with explanation and triggering record | R-07; trustworthy fields from Phase 4 or 6/existing approved Audit | Positive, negative, incomplete and benign cases plus explicit activation |
| 8 — Optional arguments | Deliberately opted-in, bounded command arguments | Phase 4 identity controls and R-08 | Privacy decision and secret-handling acceptance; off by default |
| 9 — Product acceptance | A repeatable installation and useful user workflow | Delivered core phases; optional scope recorded | End-to-end acceptance, measured resource gates, user trial and publication approval |

This is a priority order, not a claim that every row is serial. If a source or new
contract is blocked, continue independent approved UI/fixture/documentation work.
Do not invent a missing field or broaden privileges just to satisfy the sequence.
If process context cannot support a reliable one-event condition, advance existing
logs rather than force a weak process detector. Phase 8 is explicitly conditional;
a declined privacy proposal is a documented scope decision, not unfinished secret
collection. No calendar delivery estimate is assigned before the evidence gates.

## Phase 1 — Make monitoring and coverage understandable

Work started: [inventory/model/UI evidence](../validation/status-preview-foundation.md).
The owner subsequently approved [R-01 status snapshots](status-access-review.md).
The root producer, private transport, explicit inspection scope, 30-second expiry
and protected panel passed installed/API/actual-browser acceptance.
[Integration evidence](../validation/status-snapshot-acceptance.md). This delivers
the first snapshot slice, not all Phase 1: no live refresh or positive delivery,
gap or capacity producer exists, and the separate Audit reader remains unassessed.

**Deliver:** a prominent status banner, protected source coverage panel and capture
quality explanations. Separate current operational metadata from historical event
interval diagnostics and from the frozen snapshot's capture time.

Model independent facts: source availability/access, saved selection, activation
authority, service lifecycle, observed delivery, reported gaps/capacity, and status
freshness. Derive plain explanations such as Stopped, Activation required, Starting,
Receiving events, Delivery unconfirmed, Degraded, Capacity reached or Status stale.
These are proposed presentation labels; the versioned status contract must define
what evidence permits each label before implementation.

Show last status check separately from last event received. A quiet machine is not
necessarily broken. A running process is not proof of delivery, a missing ACK is
not proof no events arrived, and no reported gap is not proof of complete capture.
Explain exactly which fields a source supplies and which remain unavailable.
Never collapse all these facts into a healthy boolean or a coverage percentage.

**Implementation boundary:** inventory existing process/M3 health/root metadata,
then specify an allowlisted read-only status surface, freshness/expiry behavior,
request budgets and authorization. Existing frozen dashboard tokens must not
silently acquire new status permissions. No before-consent event sampling or
independent Python `/proc`/journal reader. Reassessment never starts a source.

**Done when:** stopped, empty choice, failed initialization, running/no delivery,
actual delivery, gap, capacity, one unavailable source and stale status all render
truthfully. Unauthorized requests fail; valid history remains usable through source
failure. Closing the viewer does not imply collection stopped.

## Phase 2 — Make opening and operating HIDS approachable

First slice delivered: the ordinary-user HIDS application/terminal menu wraps
existing root operations, explains source metadata, preserves separate START/STOP
and reports capacity/prerequisite refusals before START. [Contract](operation-workflow.md),
[installed verification](../validation/operator-menu-acceptance.md). This does not
complete a browser source wizard or all Phase 2 accessibility/user trials. The
later [capacity/recovery slice](source-choice-capacity.md) is also delivered:
1,024 append-only revisions, explicit non-deleting interrupted-file archival and
bounded crash recovery, with [installed evidence](../validation/source-choice-capacity.md).

The `.22` [navigation/guidance slice](dashboard-navigation.md) is delivered and
[verified](../validation/dashboard-navigation.md): separate frozen-view paging,
section/skip links, visible/guarded focus, enlarged-text wrapping and terminal
source/refresh instructions. This is explanatory guidance, not a browser choice
wizard. Broader hands-on accessibility and full Phase 2 acceptance remain open.

The `.23` [setup-review usability slice](setup-review-usability.md) clarifies saved
versus local choices, pending/expired references and root confirmation, with
[synthetic/installed lifecycle evidence](../validation/setup-review-usability.md).
This remains a separate setup entry; wiring a user-facing source wizard into the
normal menu and broader hands-on acceptance remain incomplete.

The `.25` [guided terminal choices](guided-source-choices.md) connect source review
to everyday menu 7, using existing root consent/manager checks and no browser
permission expansion. [Acceptance](../validation/guided-source-choices.md) covers
cancellation, eligibility, unlocked prompts and failed-instance cleanup. The
terminal guided path is delivered; separate browser integration and broader
hands-on acceptance remain outside this slice.

**Deliver:** a desktop “Open HIDS” entry using the existing explicit root/sudo flow,
a guided source view, clear activation/stop instructions and deliberate reload of
a saved snapshot. Start with a fixed installed launcher wrapping the current narrow
CLI; do not introduce a new privileged service or web password form by default.

Explain what each source can supply, prerequisites, access limitations and privacy
before selection. Distinguish recommended/preselected from confirmed and running.
The browser may inspect or stage a draft under the approved model; authoritative
save/start/stop remains a fresh root action unless separately approved. Show the
result per source and preserve working confirmed subsets when another fails.

A refresh action must say whether it refreshes status or captures a new history
snapshot. Preserve fresh root authorization for reopening; no hidden polling of
security records, background collection or automatic credential persistence.

Resolve the finite source-choice revision limit for practical repeated use. Prefer
a bounded, history-preserving capacity expansion/migration. Never silently recycle
old revisions or bypass an exhausted store; any retention/deletion change needs a
separate decision. Report capacity exhaustion before asking the user to start.

**Accessibility checks:** useful accessible names, logical keyboard order, visible
focus, return focus, no color-only state meanings, readable contrast, text zoom,
narrow windows and understandable loading/empty/error states. Existing detail
scroll/focus, source distinctions and logout clearing are regression requirements.
Automated checks support, but do not replace, a hands-on keyboard/text-size trial.

**Done when:** an authorized user can open HIDS, explain the chosen sources,
explicitly activate/stop an eligible source, identify a failure, reopen fresh history
and log out without remembering the long command. Installing/opening/rebooting
still does not start collection or alter OS logging or global browser trust.

## Phase 3 — Search existing evidence and explain its limits

R-03 now has a [concrete access/query/cursor proposal](snapshot-search-review.md)
and [pre-implementation source/Copilot evidence](../validation/snapshot-search-review.md).
It proposes fresh search-only/inspect-search authority over the existing selected
snapshot, preserving old token rights. The owner approved this contract on November 15. The bounded typed search slice
is installed in `.26` with [synthetic/package/actual HTTPS acceptance](../validation/snapshot-search-acceptance.md).
Old credentials/menu 1 retain their meanings; separate menu 8 requests fresh search
authority. This does not complete every Phase 3 interpretation/user-acceptance task. The typed first slice defers text,
UID/name and wider disk-history search explicitly.

The `.27` [existing-record interpretation slice](record-interpretation.md) is
[verified](../validation/record-interpretation.md): stored rule/match comparisons,
evaluation reasons, unknown missing causes and historical interval flags. It adds
no data collection or retrospective evaluation. Broader hands-on acceptance remains.

**Deliver:** search/filter by process ID, event type, source, appropriate observation
or import-time range, and evaluation outcome. Show field explanations and precise
missing-data reasons: not supplied, not requested, access denied, process gone,
unsupported, ambiguous identity, or collection budget exceeded where actually known.
Do not retrofit a specific reason into old records that only say unavailable.

First search scope is the whole **authorized frozen snapshot**, not just the visible
20-item page and not all retained disk history. Clearly display truncation, selected
activations and capture time. Recommend filtering the already validated server-side
in-memory view; define bounded closed query parameters, sorting, pagination and
cursor binding to filter + session + view + family. No arbitrary SQL, regex or path
input. Searching beyond the snapshot cap needs its own later storage/read contract.

Time filters must name their time role. Observation time, import time and an
estimated activity time cannot be mixed into an implied execution chronology.
PID reuse and multiple boots/activations must not silently merge identities.

Extend the readable finding layout with: rule identity/revision, matched condition,
triggering-event link, applicable source/field limitations and documented benign
explanations. Separate ordinary activity, informational findings and unavailable
families. Empty results are not a clean bill of health.

**Done when:** filters examine all rows within the declared snapshot, pagination
cannot skip/duplicate or cross sessions/filters, unsafe/oversized input refuses,
empty versus unavailable is clear, and authorized data erases on logout/expiry.

## Phase 4 — Add best-effort process context safely

December 1 planning follow-up: [process context expansion sequence and approval gates](process-context-expansion-plan.md).
The broader `extra-development` roadmap targets a process investigation workspace,
including separately reviewed relationships, execution-environment/provenance,
search and optional arguments. It starts with expanded controlled evidence; it
does not approve product collection, change the v0.1/v0.2 boundary or supersede
the limits below. Later graph/relationship and R-08 work retain their own gates.

Later December 1 decision: the owner approved the exact
[R-04 foundation](process-context-foundation-review.md). Its bounded implementation
has passed [scoped controlled native-VM acceptance](../validation/process-context-native-vm-acceptance.md),
after separately approved Mac-side VM creation. The
[chronological record](../validation/process-context-foundation.md) preserves the
earlier failed nested-guest trials. This supersedes the historical deferral only
for the approved fields, consent, isolation and controlled-guest scope; original
Linux 2 workload activation and CE-3–6 expansion remain excluded.

November 15 evidence: [controlled native study](../research/process-context-feasibility.md)
passed two fixture runs but found cross-UID executable denial and executable
changes within a pinned start identity. At that checkpoint production context was
deferred and no new fields or privileges were approved. That historical deferral
does not override the later exact R-04 approval above.

**Deliver, subject to R-04:** executable path, real/effective user IDs and a scoped
endpoint-start-tick sampling witness when accessible, with no entity/event-time
identity claim. Preserve source
bytes, existing native fields and explicit missing/race reasons. Numeric IDs remain
authoritative; friendly name lookup is separate optional presentation work.

C++ performs bounded native context reads only after source consent under the
intended identity. Python validates the new closed contract and stores it; it does
not independently collect OS context. Do not silently fall back to root/capabilities,
read other fields or change `/proc`/logging policy when access fails.

Research actual `/proc` access and timing before finalizing fields. Boot + PID alone
is not a durable identity. Verify clock bases and units before comparing event
monotonic time with process-start ticks; do not assume equality. Consider a pinned
process handle, before/after identity checks and a bounded sampling interval, but
treat ambiguous binding as unavailable. Matching a process incarnation still does
not prove that a later executable path reflects an earlier exec event: another
exec can happen without changing PID/start identity. Label sampled context by its
observation role and prevent rules from treating it as authoritative event-time
executable/user data without adequate evidence.

Version the source/envelope/IPC/storage changes narrowly; do not finalize the whole
global ECS schema. Old records keep their original fields/IDs and remain readable.
Do not fabricate context during migration. Test exec races, exit-before-read,
thread/nonleader events, PID reuse, access denial, odd path bytes, read budgets,
slow consumers and capture pressure. Resource bounds must be measured and explicit.

**Done when:** intended-account source evidence supports every advertised field,
known/ambiguous bindings are distinguished, migration preserves old history, and
new context cannot turn a misbound record into a finding. Sampled context remains
useful for inspection even when unsuitable for a particular security rule.

## Phase 5 — Calibrated estimated activity time

**Deliver, subject to R-05:** a clearly marked wall-clock estimate for new events,
while preserving raw source monotonic time and observation/receipt times.

Specify contemporaneous monotonic/realtime calibration samples, boot scope,
sampling precision, maximum usable age and invalidation on clock discontinuity.
Verify source clock semantics experimentally. Handle clock steps, drift, suspend,
VM pause/resume, reboot and delayed receipt. Do not use “boot time + timestamp” or
observation time as an unexplained exact conversion. Do not modify the host clock.

Keep estimate, provenance and failure reason separate from source-emitted time.
Only provide a precision/error bound when justified by measurements; never present
it as a threat-confidence score. Missing calibration stays unavailable. Existing
records cannot be advertised as accurately backfilled without the evidence needed
for that conversion. Filters/display must preserve time-role distinctions.

**Done when:** clock/boot/failure fixtures and bounded VM experiments demonstrate
expected availability/invalidation, native precision stays lossless, old data is
unchanged, and the UI visibly distinguishes estimates from observed/source times.
This phase does not block useful context or existing-log work.

## Phase 6 — Supported existing authentication and system records

Owner approved the [bounded SSH source/access contract](ssh-source-integration-review.md).
The first collection/display slice is now implemented with actual source, restart,
package and protected browser acceptance. [Evidence](../validation/ssh-source-acceptance.md).
Old scope/data/source approvals are preserved. This is recorded message evidence;
representative outcome parsing, useful SSH rules, broader sources and full release
acceptance remain separate work. No detector is implied by message collection.

**Deliver, subject to R-06:** a narrow documented source/profile for authentication,
sudo or service records already produced by the supported Ubuntu environment.
Choose actual fields/events only after inspecting authorized source evidence.
Existing M2 work is reusable evidence, not blanket production coverage approval.

Before confirmation, assess metadata/access only. After scoped consent, collect
bounded representative records and sanitized structural fixtures under the intended
service identity. Define parser/normalizer and independent receipt contracts, IDs,
time roles, cursors/checkpoints, restart/gap behavior, privacy and storage bounds.
Keep native source reading in C++; no Python journal/log collector.

No new Audit rules, journald/PAM/auditd changes, permission escalation or installation
of missing logging components to manufacture coverage. A missing/inaccessible log
source must be visible and leave supported process/history paths working. Source
recovery does not establish historical backfill. M4 import/rule activation remains
separate from merely selecting a collector.

**Done when:** actual existing supported records pass collection→validation→private
storage→protected display, duplicate/restart/rotation cases are covered, one source
can fail independently, and unsupported deployments are described truthfully.

## Phase 7 — One supported, useful single-event rule

**Bounded R-07 slice delivered:** the owner approved the exact default-off manual
[SSH-message watchpoint](ssh-watchpoint-review.md). Installed `.36` passed
[synthetic, live, browser and preservation acceptance](../validation/ssh-watchpoint-acceptance.md).
Older SSH history remains unevaluated; broader representative fixtures, owner
usability and release/resource gates remain open. No automatic evaluation or
authentication-outcome parsing is implied.

**Original planned deliverable:** one condition chosen from fields the available source
can actually support, with one triggering event, versioned rule identity, matched
values, limitations and benign explanations. Keep the existing informational Audit
rule and old 16 unevaluated records unchanged unless separately authorized.

Choose the rule after source evidence. Possible review candidates include a
particular source-reported authentication failure or an execution matching an
explicit configured program/identity condition. These are candidates, not new
rule definitions or claims that such an event is malicious. Unverified later
`/proc` context must not masquerade as the executable at event time.

Require positive, negative, missing/ambiguous data, malformed input and legitimate
administration cases. Define unable-to-evaluate separately from no match, and
approve severity meaning and explicit activation/defaults. Do not auto-evaluate
old history or turn every process event into an alert.

**Done when:** a real supported event generates the intended finding, its link
resolves to the exact stored event, missing prerequisites do not produce a match,
and ordinary activity remains separately browsable. No thresholds over events,
sequences, time-window detection, process graph or cross-source correlation.

## Phase 8 — Optional command arguments: privacy gate

**Deliver only if R-08 is approved:** a separately selected, default-off argument
capture option with clear field/privacy consent, bounded size/time and explicit
absence/truncation reasons. This is not an implicit addition to source selection.

Arguments can contain credentials and personal information. Redaction cannot
promise removal of all secrets. Compare the usefulness against that unavoidable
risk, and choose whether capture is appropriate at all. Define raw-byte handling,
access, display, storage/retention and migration before collection. No environment
variables, full process memory, broad files or new network collection are included.

Reuse Phase 4's identity/race limits; later `/proc` arguments are sampled context,
not automatically the command line at the historical event. Test secret-like
fixtures, unusual bytes, missing access, rapid exec/exit, truncation and opt-out.
No raw arguments in journal/stdout, reviewer packets or unprotected test artifacts.
No new automatic deletion/pruning policy is implied.

**Done when:** explicit consent/opt-out work, all unapproved paths remain off,
privacy limitations are understandable, and approved bounded capture is verified.
If declined, document that decision and omit the feature from the release; do not
let it block the safer core improvements.

## Phase 9 — Integrated product acceptance and handoff

At each useful checkpoint, update the installer, source/input provenance, operator
instructions and known limits. Preserve earlier immutable artifacts and evidence.
Run relevant named test tiers; reuse unchanged verified native/dependency inputs.
Broaden tests for changed contracts or unresolved risks, not to inflate test counts.

Before calling the resulting product complete:

- Trial opening, selection, explicit collection, status, search, detail, finding,
  refresh, expiry/logout, stop, restart and upgrade as a user, including keyboard,
  zoom and narrow-window use. No hidden source/rule activation after any operation.
- Exercise denied access, unavailable source, stale status, malformed records,
  gaps/capacity, interrupted migration and slow/storage-limited operation while
  keeping authorized history and functioning subsets usable.
- Measure idle/typical/burst CPU, memory, disk growth and slow-receiver/database
  behavior. Set actual release thresholds from evidence; engineering caps alone
  are not acceptance thresholds.
- Validate a fresh supported Ubuntu installation and whole-VM boot separately
  from the existing copy-on-write root tests. Document exact architecture/browser/
  permission prerequisites and reproducibility limits.
- Independently verify preserved history, IDs/choices/keys and OS logging policy;
  confirm old tokens do not gain new powers and no private payloads/keys/credentials
  enter artifacts, reviewer packets or Git.
- Reconcile the delivered scope against ADR-007 before claiming full v0.1. A
  useful development checkpoint may ship sooner with explicit remaining gates.
- Prepare a concrete source/artifact checkpoint. Obtain specific commit/push
  approval; no publication follows from implementing or testing a phase.

## Decisions to resolve before dependent implementation

| ID | Decision packet | Recommendation to evaluate | Existing boundary to preserve |
|---|---|---|---|
| R-01 | Current-status metadata, freshness, authorization and allowed routes | Small read-only status contract with explicit evidence/freshness; decide session scope before exposure | Frozen tokens gain no powers; no payload sampling before consent |
| R-02 | Desktop/source/refresh workflow; practical configuration capacity | Reuse fresh root CLI confirmation; history-preserving bounded capacity expansion | No HTTP source control, password storage, unattended resume or old-revision deletion |
| R-03 | Search/filter contract and declared search scope | Full authorized in-memory snapshot, bounded parameters and filter-bound cursors | Existing selected-record scope/budgets; no arbitrary DB queries |
| R-04 | Context fields, sampling/identity evidence, role permissions and version migration | Minimal executable/UID context; ambiguous bindings remain explicit | C++ collection, no privilege fallback, no fabricated legacy values |
| R-05 | Estimated-time field, calibration/error semantics and compatibility | Separate labelled estimate for new events; retain all raw/observed times | Current C-02 null activity time remains until an explicit amendment |
| R-06 | Which existing log source/profile, fields, identity and privacy | One evidence-backed existing source at a time | No logging/policy modifications or assumed access/backfill |
| R-07 | Exact first supported condition, severity, defaults and activation | One event with trustworthy required fields and an explanation | No correlation, guilt/confidence claims or retrospective evaluation |
| R-08 | Whether and how argument capture is acceptable | Off by default; explicit separate consent; decline if benefit does not justify exposure | No secret-free guarantee, environment collection or automatic pruning |

These are design topics, not eight mandatory permission interruptions. Resolve
routine reversible implementation details autonomously within existing approvals.
Prepare each packet with code/source evidence and concrete tradeoffs; ask only
where a new access/collection/privacy/retention/product decision actually remains.
Do not re-ask already settled D-12a/b/c, D-14a, C-01–04 or P-01–04 decisions.
VM work remains authorized; Mac system changes and specific commits/pushes retain
their separate standing approval rules. Optional gates do not block independent
approved work.

## Practical checkpoints and next action

| Checkpoint | Required result | What the user should try |
|---|---|---|
| A — Understand and operate | Phases 1–3 | Open without memorized flags; identify coverage/freshness; find and inspect a record |
| B — Useful process evidence | Phase 4; Phase 5 when approved | Explain which context is known, missing or sampled; distinguish time roles |
| C — A useful finding | Phase 7 plus a supporting Phase 4/6/approved Audit path | Understand why a condition matched and inspect its one triggering record |
| D — Repeatable development release | Phase 9 for delivered core scope; Phase 8 decision recorded | Install/use/restart/upgrade independently on the supported target |

**Next work packet:** continue integrated usability/accessibility and resource/
availability acceptance of the delivered core, preserving the installed scoped
status/search/source/finding approvals. Guided source choices, snapshot search and
the bounded manual SSH watchpoint are already implemented; do not restart their
old design gates. Representative real-source fixtures, owner/assistive-technology
trials, representative/longer/other-contention evidence and the VM-specific
default-boot prerequisite remain open. Direct fresh-supported-VM acceptance
passed on `.47`; `.48` adds separately validated evaluator expiry checks and
five-minute controlled installed-worker load, not hours-long release evidence. Optional context/time/argument
collection still requires its own decision; it does not block safer core work.
Remaining live delivery/gap/capacity telemetry stays unconfirmed until separate
source evidence/authority supports it. Git publication and Mac system changes
retain their separate gates.
