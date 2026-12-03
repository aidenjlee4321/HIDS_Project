# Process context foundation decision review

December 1, 2026. **Owner approved this R-04 amendment** by answering yes to the
specific implementation and disposable-Ubuntu-guest acceptance request.
This packet follows the expanded [context roadmap](process-context-expansion-plan.md).
It authorizes only the sampled data, optional unprivileged workers and fresh view
specified below. New rules, original-workload activation and Git publication remain
excluded. Existing C-01–04, source-choice, snapshot and SSH approvals remain valid.

## Recommended decision

Approve an optional, default-off **sampled process context** foundation, with
unprivileged sampling and storage isolated from lifecycle delivery. Retain a
separate bounded store and require fresh root authorization to view it. Keep the
original lifecycle envelope, store and old credential rights unchanged.

This deliberately adds useful inspection evidence without claiming that a later
sample proves the executable or user at an earlier event. It establishes data and
isolation boundaries for later process pages; CE-3 relationships, additional CE-4
fields, arguments, searches and detectors remain separate decisions.

## Evidence driving the proposal

The [research checkpoint](../validation/process-context-expansion-research.md)
and its continuation distinguish real fixture experiments from synthetic models.
Executable access can be denied even when numeric UID metadata is readable.
Repeated and nonleader exec can retain the process ID/start witness. A sampled
parent can change through reparenting. Credential metadata can change during the
same controlled process lifetime. These are reasons to preserve time/provenance
and uncertainty, not reasons to infer maliciousness.

The bounded queue experiment processed all 1,000 synthetic lifecycle items while
recording optional sampling overload separately. This is a design experiment,
not product throughput acceptance. The controlled blocked-pipe experiment also
demonstrated why a flag alone is not a cancellation mechanism. It did not force
a real procfs stall or establish a kernel read-latency bound.

## Data and consent boundary

The new option must be explicitly chosen with fresh root/sudo start authorization
and a separate context consent confirmation for a future `proc_lifecycle` interval.
Ordinary Start, old confirmed choices, installation, discovery, login and existing
view commands do not enable context. Context consent is not remembered across a
restart. The option depends on a selected process source; it is not a process scan
or an independent subscription. Existing source-choice contents need not change.
The exact menu placement is a reversible implementation detail; confirmations and
old numeric commands must remain intact.

For each admitted new fork/exec event, a request may identify the event's TGID for
a best-effort lookup. Do not sample exit events, enumerate processes, walk parents,
or backfill old history. Retain only:

- A new sample UUID and root-provisioned source/context-activation/boot scope.
- The triggering request's event UUID and native PID/TID, explicitly labelled
  **request provenance**, not proof that the sampled process emitted that event.
- Sample begin/end observation times and monotonic duration, with no conversion
  into calendar activity time or comparison of unverified clock bases.
- Anchored procfs endpoint start ticks and tick frequency as sampling witnesses;
  no process entity ID or historical identity guarantee.
- Executable-link bytes when readable and within the bound, plus sampled real and
  effective numeric UIDs. Do not retain other contents of `status`/`stat`.
- Per-field availability/reason, endpoint-consistency result and bounded diagnostics.
  Historical event association is always **unverified** in this first contract.

Read only fixed `stat`, `status` and `exe` entries beneath a held proc directory
for that numeric target. A pidfd may supply a liveness observation, but opening it
later cannot prove either event binding or correspondence with a previously opened
proc directory. Never use it to strengthen a claim beyond the actual evidence.
Refuse known identity/attribute changes; withhold values on an ambiguous sampling
identity. Even consistent endpoints do not exclude an intervening exec or UID ABA.

Paths may contain usernames or sensitive directory/project names. Numeric UIDs
are also newly retained identity information. No arguments, environment, cwd,
friendly account names, groups, capabilities, namespace reads, service lookup,
executable contents/hashes, parent caches or native arbitrary text are included.
No new OS permissions, capabilities, groups, root reader or logging policy change.

## Optional isolation and failure behavior

Propose a C++ context-reader service under existing `hids-process` and a Python
context-backend service under existing `hids-ingest`. These are new optional
unprivileged processes, not a privileged broker. Python validates and writes the
new private store; it never samples OS processes. Both inherit the project's
NoNewPrivileges, empty-capability/group and filesystem protections. The reader
needs AF_UNIX only, no cn_proc subscription, database access or arbitrary paths.

The lifecycle collector submits bounded requests outside its native callback using
nonblocking, separately scoped IPC. Native's fixed 256-slot queue, lifecycle
protocol/ACK path and store stay intact. Context uses separate root-provisioned Unix
stream JSON Lines channels, independent peer UID checks and fresh context-activation
scope. No request/output is sent through stdout/journal, the ordinary browser or
the lifecycle ACK stream. No durable request spool or automatic reconnect/restart.

Context failure, full queue/store, missed budget or unavailable fields must never
silently drop lifecycle events or disable other selected sources. Record bounded
context diagnostics and disable/refuse the affected optional component as needed;
fresh root authorization is required after a component restart. Preserve the
existing lifecycle failure behavior when its own independent limits are reached.

Stop revokes context authority and requests teardown of both optional services.
Use fresh root-owned per-activation authority files for both worker identities;
checks must fail closed if either current generation is missing, invalid or stale.
Reopen the fixed current authority path for checks; a cached valid object or an
open descriptor to an old unlinked grant is insufficient. This is product admission
control, not a claim that logical revocation removes the service UID's existing
OS read permissions from a compromised process.
Stop first revokes both generations, closes listeners and all accepted/request/
worker endpoints, then requests orderly exit. Existing connected FDs and cached
peer checks do not grant authority after revocation. Use a five-second TERM wait,
then KILL and another five-second observation window. Require confirmed worker
exit, removed authority and closed endpoints before reporting confirmed Stop.
Persist a root-owned metadata-only **UNCONFIRMED** control outcome if workers
survive; if even that status cannot be saved/read, report Unknown rather than
claiming completion. A new activation uses a fresh generation and cannot revive
old queued messages or connected sessions.
Never claim complete Stop while an optional worker is still alive or shutdown is
unconfirmed. Process isolation protects the lifecycle path from an ordinary stuck
context read, but SIGKILL is not advertised as an absolute bound on an uninterruptible
kernel operation. The view/status must explain that exceptional pending state.

## Proposed initial bounds

These are implementation ceilings to validate, not measurements or release SLOs.
Tighten them if needed; expanding data, access or privilege beyond this packet
requires another decision. Do not ship until the relevant bounds pass acceptance.

| Resource | Proposed ceiling and behavior |
| --- | --- |
| Request admission | 32 requests/second, burst 32, at most 32 queued; no producer wait for a sample |
| Request age | 250 ms maximum before starting a read; older work becomes an explicit skipped/budget outcome |
| Per-file reads | stat 4 KiB, status 8 KiB, executable link 4 KiB; full-buffer/truncated or invalid results are unavailable, not silently shortened values |
| Sampling attempts | One attempt per admitted request; no lookup retries, ancestor walks or unbounded cache |
| Time budget | 20 ms checked between operations; 50 ms supervision target stops the affected context component on overrun. These are not guarantees that a started syscall can be cancelled within that time |
| IPC | Request at most 1 KiB; sample result at most 16 KiB; closed versioned formats; canonical encoding and independently enforced field/byte limits |
| Optional worker resources | Dedicated root-owned context slice capped at 128 MiB, eight tasks and 50% of one CPU in total; use event-driven waits rather than the research model's spin loops |
| Retained context | Separate private directory/store, at most 10,000 sample/outcome rows and 64 MiB including associated files; 256 MiB minimum free reserve; refuse further context retention at capacity, never prune automatically |
| Frozen viewing | At most two authorized context activations, 128 rows, 20 per page, 64 KiB per response and 4 MiB serialized view; mark truncation |

Bound interval/diagnostic rows and physical SQLite/WAL rewrite needs within the
same storage cap before implementation acceptance. Request/frame size is an upper
bound, not a reason to add unused fields. Encode link bytes losslessly and display
escaped text; represent wide tick values losslessly rather than as JavaScript
floating-point numbers. Final schema examples must preserve these exact semantics.
Admission rejections increment bounded interval counters; do not create one retained
row per rejected PID/event or let overload evade the retention cap. Reaching the
cap must remain diagnosable without requiring another successful database write.
Account DB, WAL, SHM, journal, staging and every other file in the dedicated store
directory together; unknown files cause refusal rather than an exemption/deletion.
Start with 4 KiB pages and at most 4,096 database pages within the 64 MiB total
cap. Reserve physical space pessimistically for WAL/rewrite/sidecars before an
admission; do not equate the row cap or current DB file size with available quota.
Recheck before transaction/commit; external disk consumption can still cause an
ordinary write failure and must not become a fabricated successful result.

Distinguish a bounded pending-work reservation from a durably committed sample.
Reserve pending slots before accepting work; release/acknowledge durable success
only after canonical insertion commits. Failure leaves no successful sample claim,
and retries cannot turn the same sample ID into newly read data. Keep bounded
volatile failure/full counters and root control metadata outside the context DB;
mark them volatile and possibly lost after interruption. If those are unavailable,
the operator view must say status Unknown/history potentially incomplete. A frozen
history snapshot never promises that every requested sample was persisted, and
displaying failure never depends on a new successful context-DB write.

## Storage, viewing and rule boundaries

Use a separate versioned context store rather than editing accepted lifecycle
rows/digests. Unique sample IDs and canonical payload digests make retries
idempotent. Never resample on retry; a sample failure/outcome is its own immutable
result. Unknown versions, malformed payloads, changed same-ID payloads and
source/activation mismatches reject. Existing retention/keys/data stay unchanged.

Check current context authority at admission, before native reads/publication and
at backend transaction admission/pre-COMMIT. Reject queued/late work after revocation
or expiry; already committed observations remain retained. Do not promise physical
cancellation of a database commit already in progress. Use an explicitly named,
validated common monotonic clock for queue age/deadlines, independent of the native
event timestamp, and reject wrong-boot or incompatible timing witnesses.

A new freshly root-authorized `process-context:read` view may expose only the bounded
frozen context snapshot/list/details. Each route independently checks that scope.
Old tokens and menu-generated sessions gain no new fields or endpoint rights.
Retain localhost HTTPS, Host/Origin checks, expiry/logout and isolated ordinary-user
browser operation. No arbitrary PID, proc path, shell, SQL or file query endpoint.

Start with a separate **Sampled process context** section. Label its event link
“Event that requested this lookup”; do not title an old event with the sampled
executable or label it the actor. Show denied, exited, changed, skipped and unknown
states plainly. No sampled value is an input to a detector, process graph or
automatic historical join in this increment. Search extensions remain deferred.

## Acceptance and decision requested

After approval, implement the closed schemas and synthetic native/Python/IPC,
storage, scope, fault, overload and UI checks before any actual new data trial.
Verify component startup failure, cancellation, unchanged lifecycle behavior,
capacity/readonly/FULL/crash recovery, Stop/expiry, and no reusable authority.
Run isolated fresh-install and upgrade acceptance; use a disposable controlled
Ubuntu guest for the initial future-interval capture test. Keep Linux 2's real
stores/choices and stable `.60` intact. Installing a default-off later build does
not authorize activating context against the owner's existing live workload.

Obtain restricted Copilot review of changed source; independently verify findings.
Reassess resources with real IPC/storage rather than claiming the synthetic queue
numbers are production benchmarks. Keep all failures and original receipts.

**Requested owner decision:** permit this exact new retained sampled-data scope,
separate unprivileged reader/backend isolation, explicit future-interval consent
and freshly authorized view, for implementation and controlled guest acceptance.
This approval would not include privileged collection, arguments, graph semantics,
new detectors, original-workload context activation, Mac system changes or commits/
pushes. If declined, retain the research and the stable portfolio build.

## Review readiness

Restricted Copilot reviewed the selected native research plus a bounded summary
of this proposal. Its requests to anchor proc reads and clarify open-connection
revocation, Stop confirmation and quota/write-failure reporting were addressed
above; [exact reviews and rerun evidence](../validation/process-context-identity-pressure.md#review-and-decision-consequence).
The final follow-up reported no concrete fixture/model defect and explicitly
distinguished this unimplemented proposal from implementation acceptance. Runtime,
wire/schema, privacy/access and failure tests remain required after owner approval.
