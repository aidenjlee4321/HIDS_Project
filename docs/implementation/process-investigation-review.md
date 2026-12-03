# CE-3A process investigation decision

December 2, 2026. **Owner approved this exact implementation and combined-view
permission** by answering continue to the explicit implementation/test request.
Implementation and acceptance are in progress. This follows the accepted [R-04 foundation](../validation/process-context-native-vm-acceptance.md)
and [CE-3 roadmap](process-context-expansion-plan.md#ce-3--process-pages-and-observed-relationships).

## Recommended first slice

Build a protected **Process observations** workspace over bounded frozen lifecycle
records and context samples. Start from an event, inspect its recorded request
links and browse other observations reporting the same process number. Display
reported parent fields as source facts with carefully labeled navigation.

Use event identity for the dossier. Do not create a process entity, lifetime,
parent/child entity edge or graph in this slice. PID reuse, missing observations
and thread events make those stronger claims unsupported by the current contract.
This delivers a coherent investigation workflow while leaving CE-3B identity /
graph semantics and the v0.2 correlation boundary for a separate decision.

## What the repository and accepted evidence establish

| Evidence | Consequence for this design |
| --- | --- |
| `engine/ingestion/process_contract.py` retains source/activation/boot, producer UUID, event UUID, TGID/TID, native parent fields where present, raw native time and observation time | Exact event navigation and number-based browsing are possible; no durable process entity is retained |
| `engine/ingestion/context_contract.py` retains source/context activation/lifecycle activation/boot/generation, request event UUID/PID/TID/action and sample observations | A sample can refer to a recorded lookup request; its historical actor association remains unverified |
| `context_control.consume` uses the lifecycle source ID and records its activation in the separate context scope | Matching must include source, lifecycle activation and boot; UUID or PID alone is insufficient |
| Context samples contain no producer UUID | Producer partition comes only from a matched lifecycle event, never an invented sample field |
| R-04's controlled trials passed sample consistency, isolation and explicit unverified association | Useful sampled values are available; that does not establish event-time executable/user identity |
| The identity research observed nonleader exec, reparenting and credential transitions; reuse/ABA cases were synthetic | Do not infer process birth/death, original parent or immutable identity from equal numbers/start witnesses |
| Current `ProcessView` / `ContextView` each freeze bounded data independently | A composed view must state that the stores were read separately; no shared atomic observation time is established |
| `dashboard_service.config` version 8 and `dashboard_launch.prepare` explicitly exclude lifecycle/history from context-only mode | Combining these stores is a new access-policy decision, not an extension of existing credentials |

Authority comes from the accepted contracts and owner decisions. The examples and
limits below are recommendations for this new slice, not executed acceptance.

## Event and request-link semantics

The primary dossier key is the existing event UUID inside the selected frozen
lifecycle view, validated with its full source scope and producer UUID. Its header
says **Reported PID N · event type**, with TID and source interval available.
Sampled executable or UID values never replace that header or become normalized
event fields.

Attach a sample only if all of these recorded facts match a selected event:

1. Both closed source profiles/modes and envelopes validate independently.
2. Source ID, boot ID and the sample's lifecycle activation equal the event scope.
3. Request event UUID equals the event UUID, and request PID/TID/action equal the
   event's TGID/TID/action. Only fork/exec can match a context request.
4. The sample's own context activation is in the freshly authorized context
   selection. Require one consistent full scope, including boot/generation, per
   selected activation; conflicting scopes make that family unavailable. Do not
   substitute a context activation for the lifecycle activation. Generation is
   validated from the sample scope, not invented as a producer or event witness.

The resulting link means **Event that requested this lookup**. Historical actor
association remains unverified, even when start ticks and sampled fields agree.
Multiple valid samples referring to one event remain separate observations; do
not silently select a representative executable, user or "latest identity."

A valid sample whose event is absent stays in an **Unlinked request observations**
list inside the authorized context slice. State **Request event is not included
in this snapshot**. Do not look up omitted disk history, query a live PID, attach
by numeric PID, or conclude that the event never existed. No linked sample means
**No matching retained sample in this snapshot**, not proof that no lookup ran.

December 2 presentation correction: the later owner-approved limitation plan
requires neutral unlinked wording for both an omitted event and an included event
whose request/source facts differ. The active label is **No exact match for the
requesting event in this snapshot.** The binding/access contract above is unchanged;
[readability contract](observation-readability.md). The original absent-only wording
is retained here as historical reasoning, not the current display instruction.

## Number-based navigation and reported relationships

Build only volatile, view-local indexes. Partition a number group by the complete
lifecycle source scope, producer UUID and reported TGID. Keep thread IDs visible.
The label is **Other observations with this reported PID**, with the explanation
that the same number may have been reused. No duration, running/exited state,
incarnation ID, graph node or inferred exec chain follows from group membership.

For fork/exit records with positive native parent numbers, show **Parent numbers
reported in this record**, preserving both TGID and TID. A navigation action may
open the matching number group in that same partition; its label must describe
number matching, not a verified parent process. If there is no group, show
**No matching observations in this snapshot**. Zero remains available in raw
details but never becomes a navigable process. Exec has no parent field here.

A fork with TID different from TGID must not automatically create a new process
entity; a thread exit must not mark the whole group dead. Parent fields from
different records are independent observations, not proof of a lifelong edge.
Same-number groups can include recycled PIDs even within one producer/activation.

These indexes and request links exist only for the frozen view's lifetime. No new
database table/index, background cache, retained edge or entity identifier is added.
Source collection, normalization, rules and durable lifecycle/context rows stay
under their existing contracts.

## Ordering and missing evidence

Show a readable event list in lifecycle storage-arrival order, with request-linked
sample cards beneath the event and unmatched samples in a separate list. Samples
retain their own store order and begin/end observation times. Never merge ordinals
from different stores into a global order or lay the records out on an invented
calendar activity axis. Native source time, observed time and received time remain
separately labeled; activity wall time stays unavailable.

Each family retains its load time, selected activations, truncation and availability.
Explain that the two stores were frozen separately; concurrent writes can leave
unmatched records. A new root-opened view is the only refresh. No live polling or
automatic retry that expands the selected data is proposed.

If context is absent, refused, corrupt, over its allocation or slow, keep a valid
lifecycle-only workspace with context **Unavailable/Unknown**. If lifecycle is
unavailable, keep authorized context observations without inferred links/groups.
A loaded empty family is distinct from an unavailable family. Retain history-may-
be-incomplete and unassessed monitoring/control status; the normal-Stop diagnostic
noted in R-04 does not become a healthy or zero-loss claim.

## Fresh access and fixed resource contract

Recommend a new exclusive **`process-investigation:read`** scope and closed view
format **`hids.process.investigation-view/1`**, configured through a new version 9
root configuration. Old formats/configurations and old token rights stay intact.
New investigation tokens likewise gain no general history, SSH, rule, setup,
search or collection endpoint rights.

Add an explicit root command `hids-dashboard open --with-process-investigation`
and an additional menu action 15, preserving actions 0–14. It opens only retained
data and uses the existing root-issued grant, HTTPS/origin protections, isolated
ordinary browser, expiry/logout and session capacity. It ends the previous viewer
session as existing root-open commands do. It does not Stop or Start a source.
The flag is mutually exclusive with the existing optional view flags.

| Resource | Initial ceiling / behavior |
| --- | --- |
| Root selection | Most recent two retained lifecycle activation pairs and most recent two context activation pairs, selected independently by existing fixed metadata queries; no older-history search or browser-supplied selection |
| Frozen rows | At most 128 lifecycle events, 128 lifecycle interval rows and 128 context samples; preserve independent truncation indicators |
| Derived state | At most 128 PID-number groups, 128 source-record relationship entries and 128 request links; each sample links to at most one event; bounded references rather than Cartesian combinations |
| Input and serialized projection | Shared 4 MiB materialization-input budget and shared 4 MiB serialized-view ceiling; count both families, displayed byte escapes and derived state; do not grant each family another 4 MiB |
| Load work | Shared two-second cooperative read/assembly deadline, existing 50-ms SQLite busy timeout, progress checks and fixed bounded queries; no hard syscall cancellation claim or larger viewer service limit |
| HTTP | 20 items/page, 64 KiB response, 32 KiB detail; overlarge linked lists paginate rather than embedding every sample in one event detail |
| Routes | Fixed summary/event/sample/group/relationship lists and opaque in-view handles; no arbitrary PID, path, SQL, filters, graph query, live OS lookup or unbounded parameter |
| Lifetime | Existing grant 60 seconds; idle 300 / absolute 1,800 seconds; capacity four; cursors and opaque group handles bound to session and view |

Apply one shared read/byte budget while loading. Try lifecycle first; allocate
only remaining budget to context and assembly. If context cannot fit, discard the
context projection, mark it unavailable and publish the already-valid lifecycle
view only if the complete result fits and the shared deadline has not expired.
If lifecycle is unavailable early, bounded context-only loading may use the
remaining budget. A shared deadline breach refuses the whole load; no fallback
gets a fresh deadline. No late or partial joined view is published.

Expose events/samples only by IDs present in this authorized view. Group handles
are opaque navigation references, not persistent process IDs; invalidate them
on a new view/logout/expiry. Every route independently checks the new scope and
current session. List cursors remain kind/session/view-bound. Config version 9
must not accidentally enable existing list/search/control routes.

This new viewer temporarily receives read-only access to both private stores.
It increases the data available together to that viewer and its authorized human;
existing tokens retain their rights. The configuration must bind both existing
store identities and exact activation selections, mask unrelated stores, preserve
the existing zero-capability service hardening and remove its mounts/authority
on Stop or failed launch. Never log records/tokens or persist the composed view.

## Verification and implementation sequence if approved

1. Implement a pure frozen projection using existing validated event/sample
   representations, with explicit family availability, strict matching and bounded
   view-local indexes. No collector, store schema or live worker change.
2. Add closed version-9 configuration, fresh scope, exact root launch flag/menu
   action and read-only mount lifecycle. Verify all old scopes/routes remain denied
   access to the new surface, and the new scope cannot reach unrelated routes.
3. Add the event dossier, storage-order list, sample cards and labeled number /
   reported-parent navigation. All controls need real button/link semantics,
   keyboard focus/return, readable unavailable states, hostile-byte escaping,
   lossless wide values, 200-percent/narrow reflow and data clearing after logout.
4. Exercise synthetic duplicate/malformed/oversized inputs; matching UUID with
   wrong source/boot/activation/PID/TID/action; reused PID within one group;
   different producers/boots/activations; nonleader exec/thread fork/exit; differing
   parent observations; missing/truncated/late data; same event with several
   samples; missing families, shared deadline/byte exhaustion and cross-session
   handle/cursor/old-token denial. Examples must never turn into entity claims.
5. Use restricted selected-source Copilot review and the named native/dashboard /
   browser/install test workflows. Extend their explicit scopes as needed; retain
   failed receipts. Run actual frozen-data HTTPS/browser, old/new-scope denial,
   partial-family and restart/revocation acceptance in the retained isolated test
   VM, within its approved two-CPU/2-GiB/8-GiB-disk/12-GiB-output limits. Use existing
   R-04 consent for any controlled new guest fixtures; activate nothing on original
   Linux 2. Keep `.60`, real data/keys/choices and all 22 installers intact.

No runtime implementation has been made for this packet. Approval would cover
this bounded display/access slice and the controlled acceptance above. It would
not approve a durable process identity/graph, v0.2 correlation/detectors, additional
collection, privilege, arguments, wider Mac changes, deletion, commit or push.

## Completed design review

The packet was checked against six current contract/view/launch/service source
files and the R-04 approval and acceptance records. Restricted Copilot review
`hids-copilot-review-19e6e5bc356f41d7a7445eef90588ca7` returned **no concrete defect**
in the proposed identity, ordering, shared-budget or exclusive-access boundaries.
Normalized packet SHA-256:
`cc4c732892d91d64b7c0786cd3dc8024b61fb3cefae25dfe726403e6b306f28c`.
It used one request, reported zero file changes and ran with tools disabled.
The supplied material was this proposed contract and selected source; no native
records, databases, session tokens or fixture credentials were sent. This review
is advisory and supplies neither owner approval nor implementation acceptance.

Local documentation link and whitespace checks passed. No feature code, service
configuration, source activation, VM setup or Git publication was changed for
this design review. The previously accepted `.75` candidate and preserved `.60`
installation remain the relevant implementation checkpoints.
