# R-01b: explicit SSH capture-evidence snapshot

**Status: owner-approved.** In response to the specific R-01b permission request,
the owner answered **“yes. continue”**. Implementation and acceptance within this
packet's limits are authorized. This extends the [accepted R-01 snapshot slice](status-access-review.md),
not R-06 source payloads or R-07 rule meaning. The `.49` installed baseline remains
preserved until a tested replacement passes its promotion gates.

## Problem and inspected evidence

The existing panel can establish selected sources and some service/ownership
state. It deliberately cannot certify delivery, gaps or capacity. Those unknowns
are accurate, but leave users unable to distinguish service initialization from
an entry actually reaching storage.

Inspected implementation:

- `api/source_status.py` validates the first producer as delivery-unconfirmed with
  null gap/capacity. It samples once under the root operation lock and checks live
  coordinator identity. Existing browser parsing enforces the same restriction.
- `engine/ingestion/m2_service.py` serializes root control and data handling. A
  boundary, reconciliation or reader connection is not an event commit.
- `engine/database/m2_store.py` returns `ack/result=stored` only after its SQLite
  transaction returns for a new `journal_event`. A `duplicate` is replay;
  `rejected_record` is a retained rejection, not a successfully retained event.
  Checkpoint revision can outlive activation; it is not a delivery counter.
- `engine/ingestion/ssh_service.py` has the existing fixed record/storage/lifecycle
  capacity reasons, independently of the optional evaluator's derived store.
- Existing SSH control uses a PID-1 socket-activated listener. A dashboard probe
  must not use that endpoint: connecting could start the backend, whose startup
  expires old authority. Checking unit state first does not remove that race.

No real source content was inspected to prepare this packet. Existing source
payload, log policy and source/rule selection approvals remain unchanged.

## Recommended bounded slice

Add SSH-only capture evidence at an explicit root dashboard opening. Process and
Audit evidence remain unconfirmed. Keep the existing `/v0/source-status` response
and all existing permissions exactly as they are. This is one additional sample,
not live polling, an event feed, or a replacement for current source status.

### Producer and endpoint

The existing ordinary SSH backend maintains tiny in-memory, activation-local
latches after successful operations. They reset on backend invocation or activation
change. Do not scan retained events or recover latches from old history.

| Latch | Allowed trigger | Display meaning |
| --- | --- | --- |
| Delivery | Valid new `journal_event` with successful post-COMMIT `stored` outcome in this invocation/activation | At least one new SSH entry was retained since this activation began |
| Gap | Successful supported gap/interruption transaction for this invocation/activation | A capture gap/interruption was reported since this activation began |
| Capacity | Exact existing record/storage/lifecycle capacity failure observed by this backend for the same activation | The collector's source store reported a capacity limit since this activation began |

Use only **reported / unconfirmed** states: absence is not proof of zero gaps,
available capacity, a healthy source, or failed collection. Rejected records,
duplicates, READY, a lease, connection, boundary and generic progress revision
cannot set the delivery latch. Derived-evaluator capacity is separate and excluded.
An uncertain transaction outcome must not manufacture positive evidence. Capture
capacity failures from the exact failing operation and its source/activation
context; a lingering `ManagedStore.failure_reason` from another operation is not
evidence for the current operation. Reset the new ephemeral operation context
between operations without changing existing retained/coordinator failure state. Earlier
committed delivery remains true if a later operation fails; report both facts.

Add a dedicated non-socket-activated AF_UNIX diagnostic endpoint owned by the
running backend at `/run/hids/ssh-ingest/evidence.sock`, mode 0600. This uses the
backend's existing writable runtime directory, UID, supplementary group and
128-MiB/eight-task limits; no new service, role, journal group or capability.
The endpoint is created by the backend process, never PID 1. Root cannot start a
service by connecting to it. Missing/dead/refused diagnostics become unavailable.

Only UID 0 may ask one closed `snapshot` request with a fresh random challenge.
The response includes internal source/activation/boot/backend invocation identity,
PID, challenge, finite monotonic sample instant and the three latches, at most
4,096 bytes. No command, path, SQL, source selection or grant operation is accepted.
No journal text, username, address, cursor, event ID or event count is returned.

Use the existing serial loop with root deactivate/control first, native data next,
diagnostics last. Bound diagnostic admission to one client (reject extra peers
before consuming native/control slots), one frame and a short connection lifetime;
never displace a live reader or wait for a slow diagnostic reader. No thread or
background root poller. A diagnostic failure must not revoke a source, change ACK
semantics, block event processing or stop the backend. Failure to create/serve
this optional endpoint leaves collection and existing control usable.

### Root sampling and binding

A new explicit root launcher path samples only an already active selected SSH
interval with matching root-owned source/activation/generation and live coordinator
PID/InvocationID. Sample fixed systemd identities before and after the exchange.
Require the endpoint peer's SO_PEERCRED UID and PID to match the exact currently
running SSH backend; independently match its InvocationID and response boot,
source, activation, PID and fresh challenge. Reject owner drift, PID reuse,
replacement, missing metadata and mismatches. Do not trust a socket pathname or
backend UID alone: other HIDS services share that UID.

Use a hard **500-ms total diagnostic exchange**, bounded request/4-KiB response,
no retry and the existing **four-second accepted root sample-window budget**,
with the launcher's existing **five-second outer helper timeout**. Do not extend
those budgets; cleanup must reap the helper and its owned descendants so no late
publisher continues after failure. A response
must be same-boot, nonfuture and sampled inside that exchange. The capture start
monotonic instant conservatively ages the exported sample. Unavailable or late
evidence leaves retained history and the original status sample usable.

Only accept evidence for a still-matched active interval. After a source exits,
its old backend evidence is unavailable, even if an old socket remains. This first
slice does not promise a persistent last-failure explanation. The existing status
panel can still report stopped/failed/unknown components. Root administrator or
fully compromised backend behavior is outside a guarantee of truthful telemetry;
SO_PEERCRED binds the responding process, not truth about the kernel.

### Fresh authorization and browser view

Add one explicit launcher option, `--with-ssh-evidence`, requiring `--with-status`.
For the first slice it is incompatible with search/SSH-record/SSH-finding flags.
A separate fixed menu 12 opens this mode; menu 1 and old menus remain unchanged.

Issue a fresh `dashboard:ssh-evidence` grant/session: existing bounded main saved
history + the existing status sample + this one new sanitized sample. It grants
no SSH message, finding, search, source-control or journal-reading route. All old
scopes remain unable to call a new exact GET `/v0/ssh-capture-evidence`; reject
query/body/path variants and do not add this privilege to old tokens.

Root publishes only the projected three reported/unconfirmed values and sample
freshness in a private fixed file, proposed
`/etc/hids/dashboard-ssh-evidence.json`: root-owned, 0440 for designated backend
read-only access, one reserved stage slot, no history accumulation. Internal
source/activation/boot/PID/invocation/challenge witnesses stay outside the browser
payload. Use an independently bound sample ID and same-boot monotonic witness in
the internal envelope, as the accepted status path does. Bind exactly that file
read-only in the view service only for the new mode. Closed versioned validation,
4-KiB file and response budgets; unavailable evidence is not replaced by old data.

The view expires at the existing **30-second sample-age boundary**, measured from
root capture start. Reopening with root authorization is the only refresh. Keep
existing 60-second grants, 300-second idle and 1,800-second absolute session expiry.
Logout/restart/revocation remove access. No background endpoint or producer refresh
from page reloads. Browser time adds elapsed monotonic time conservatively.

Use precise text: **“An SSH entry was retained since this activation began.”**
Do not say “receiving now,” “all events captured,” “healthy,” or “no gaps.” If
no positive latch is available, say **“Not confirmed by this sample.”** An old
historical finding and a current capture sample remain separate evidence. The
30-second age describes when these activation-scoped latches were sampled, not
when an event happened. An activation may be long lived; reopening must never
make an old event sound recent. Apply the same “since this activation began”
qualification to reported gaps and capacity.

## Acceptance before promotion

1. Pure synthetic boundaries: identity/type/shape/size/challenge and exact clock
   checks; wrong activation/boot/PID/invocation, stale/future/nonfinite values,
   replayed/replaced endpoint and ordinary/shared-UID impostors fail closed.
2. Actual store outcomes: new committed event, duplicate, rejection, empty source,
   boundary-only, post-COMMIT uncertainty, gap commit, failed gap transaction,
   exact operation-bound source-capacity reasons, later failure and invocation reset.
   A long-lived activation with an old committed event and a new sample must not
   imply recent delivery; refreshing sample age cannot refresh event recency. Never infer
   delivery from revision, connection or ACK transmission alone.
3. Actual Linux IPC isolation, one-client/frame/deadline limits and interrupted/
   slow readers; diagnostic floods cannot consume native/control slots or starve
   deactivate/normal event handling. No activation when service/socket is absent.
4. Old grants/routes remain unchanged; new grants independently authorize only the
   new fixed read-only surface. Test expiry, logout, service restart, root revocation,
   private file safety and sample/launch binding. Stale/failed evidence does not
   remove valid saved-history access.
5. Browser keyboard/narrow/enlarged-text/stale/late-response tests and actual TLS
   view; source controls remain absent and current delivery wording stays scoped.
6. Restricted Copilot source review; named regression/package/install/upgrade and
   installed evidence checks. Use private synthetic service fixtures and an
   explicitly authorized isolated test guest for live collection, preserving
   original Linux 2 records/keys/empty choices/stopped end state and OS policy.
   Reuse unchanged verified inputs; do not claim human/screen-reader acceptance.

## Alternatives and tradeoffs

- **Recommend this explicit SSH sample:** one responding backend identity, no
  automatic activation, no payload exposure or background refresh. It adds a
  diagnostic IPC surface, one volatile publisher file and an explicit permission.
- **Keep current status only:** smallest surface, but delivery/gaps/capacity remain
  unknown. This is safe and already works; selecting it is not a failure.
- **Polling or root event-database inspection:** avoid for this slice. Polling adds
  unattended access/lifecycle work; root payload/store queries widen collection
  and read boundaries unnecessarily. Neither is implied by this proposal.

## Owner decision — accepted

The owner approved this specific SSH-only diagnostic producer, root-only snapshot
exchange and fresh read-only dashboard mode by answering “yes. continue”. This is a new runtime/access-policy
boundary outside the original R-01 approval, not permission to change rule meaning,
retain new event fields, broaden old tokens, change OS policy, delete history or
publish Git changes. Exact implementation choices within these limits can be made
autonomously after approval. All broader live telemetry remains separate.

Restricted design review is recorded below. [Implementation, review dispositions and acceptance status](../validation/ssh-capture-evidence-acceptance.md) distinguish completed gates from the remaining live/promotion work.


## Restricted design review and disposition

Initial source-only Copilot review
`hids-copilot-review-b02fc142e765406cbb63ff76c310b92e`, normalized packet
`38232598dfafb58ca885733c2bb37a5b05e6edf8c9be16c8cb5419174fdd9cbc`,
identified the ambiguity between an activation-long delivery latch and the phrase
“during this sampled interval.” The contract now explicitly says **since this
activation began** for delivery/gap/capacity and distinguishes sample age from
last-event time. No activity timestamp or recent-delivery claim is introduced.

The review also correctly emphasized implementation gates: set delivery only after
a successful `stored` handler result, and tie capacity to the exact failing
operation/activation rather than a stale store-wide field. Both are explicit
requirements above. Process binding, non-activated endpoint, scheduling/freshness
and separate scope still require actual acceptance; design review proves none of
those runtime properties by itself. No model tools/edits, actual records, VM
credentials, keys or private logs were supplied.


Follow-up source-only design review
`hids-copilot-review-90fad1410ea8483d8b1c7a48c6c3ade0`, normalized packet
`9e73ec80b777e369ef07f867c2b87865efb614718f53714ed17045c5b9565cac`,
found no concrete contract defect in the supplied corrected proposal. It explicitly
states that design review establishes none of the runtime properties. A final
independent source check also clarified the existing timing distinction: four
seconds is the accepted sample window; the launcher has a five-second outer
helper timeout. The contract preserves both and requires owned-child cleanup.

**Historical preparation checkpoint (before approval):** the packet was ready for the owner's R-01b access/runtime decision.
No implementation, service configuration, new source sampling, scope registration,
installer change or live test was performed for this packet. Existing `.49`
remains the accepted installed build. Tests listed above are implementation
acceptance requirements, not executed results. Current project/runtime files and
the installer remain unchanged; documentation links/whitespace were checked.
