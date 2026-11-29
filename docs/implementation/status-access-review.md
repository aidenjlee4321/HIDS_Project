# R-01: source-status access and freshness review

**Prepared:** November 14, 2026, Pacific time.

**Status:** accepted by the owner: “Approve snapshots (Recommended).”
The explicit metadata-only snapshot slice is implemented and has passed installed
authorization/expiry and actual HTTPS browser acceptance. See
[implementation evidence](../validation/status-snapshot-acceptance.md).
[Roadmap Phase 1](product-utility-roadmap.md#phase-1--make-monitoring-and-coverage-understandable).

## Why a separate decision was required

P-01–P-04 authorizes the exact frozen stored-history dashboard. D-14a separately
allows root/source metadata and a bounded setup draft view. Neither grants an
existing `dashboard:read` credential general current source/configuration access.
The new roadmap/get-started instruction authorizes preparing this work while
preserving the standing boundary on new access/product decisions.

We can already inspect root metadata without collecting events. The proposed
browser panel would communicate additional sensitive source/configuration facts.
It needs an explicit permission boundary, not a silent extension of old tokens.
VM administration authority does not itself settle that product policy.

## Recommended first implementation: explicit status-enabled snapshots

The owner approved this narrow metadata-only option when root opens/reopens the dashboard:

1. A fixed root launcher option such as `--with-status` explicitly requests a
   status-enabled session. Plain existing dashboard opening retains its current
   frozen-history behavior. No extra privileged daemon is introduced.
2. Root performs one bounded metadata assessment through fixed helpers. No event
   reader, source/control activation, database event query, `/proc` context sampling,
   logging modification or new privilege is needed for the first producer.
3. Publish only the closed sanitized status sample, with private root ownership,
   designated backend read access, exact path binding and validated version/size.
   No artifact/config paths, unit override text, UUID ownership journal, PID or
   invocation witness, passwords or security-event payloads go into the response.
4. Mint a fresh distinct permission, `dashboard:inspect`, covering the
   already approved frozen history plus this read-only sample. A new one-use grant
   and volatile session are required. Existing `dashboard:read`, `history:read`,
   `setup:draft` and pilot credentials gain no new rights.
5. Add one authenticated GET-only endpoint, `/v0/source-status`, with no
   query/body/path selection and a 16 KiB response maximum for exactly three
   recognized source entries. Every handler independently checks its permitted
   scope. No HTTP source save/start/stop/retry operation is added.
6. Root opening/reopening explicitly recollects status. This first slice does not
   silently refresh privileged metadata, promise a live event feed or add unattended
   root work. Status failure leaves valid stored history/session access usable.

The approved scope/flag/route names are implemented in the explicit status-enabled
app/session mode. They do not broaden a previously minted credential's rights.
Existing root-only eligibility, ordinary isolated browser, unprivileged backend,
TLS/direct-leaf trust, idle/absolute expiry and explicit collection consent stay.

## Exact initial information and claims

| Field/group | Allowed first-producer evidence | What it does not prove |
|---|---|---|
| Catalog/capabilities | Fixed supported-source catalog and documented field limits | Current field presence or delivery |
| Saved choice | Bounded existing root selection metadata | Permission to restart or actual collection |
| Start eligibility | Existing recognized preflight metadata | Runtime success; an active source may be ineligible for another start |
| Managed component state | Fixed relevant unit state/load metadata, collected over a bounded interval | Subscription success or event delivery |
| Ownership applicability | Existing root journal plus live invocation checks when available; otherwise unconfirmed | A status file alone cannot identify a live owner |
| Delivery | **Unconfirmed** in the initial reader | Neither READY nor service liveness establishes receiving events |
| Gap/capacity | **Not assessed** in the initial reader | An old DB interval or generic process exit is not a fresh current gap/capacity signal |
| Freshness | Checked-at label plus verified monotonic sample age | Continuous monitoring after the sample |

The synthetic preview includes delivery/gap/capacity cases to test future semantics.
They are hypothetical evidence inputs, not claims that such telemetry exists today.
A later evidence producer must prove the current source/activation/boot/invocation
binding, data origin and freshness before populating them. Any extra collector IPC,
root helper, DB metadata access, background refresh or scope expansion needs its
concrete contract/security review; it is not automatically approved here.

At the original R-01 review, recognized entries were process lifecycle, installed
Audit execution and undeployed authentication logs. R-06 subsequently approved
and delivered the optional SSH profile; its current static coverage description
must reflect that implementation, without implying general authentication-log
coverage or current delivery. [Wording reconciliation](../validation/source-coverage-wording.md). Normalize the actual source-specific unit roles
explicitly: an Audit health timer or socket alone must not be represented as an
active execution reader. Do not apply the prototype's abstract runtime/collector/
backend/socket grouping to arbitrary source units without this mapping review.

## Accepted freshness contract

Use the accepted **30-second maximum sample age** as a conservative presentation
limit, not a measured availability/release threshold. The UI must show the checked
instant and say **Status stale / current state unknown** at the deadline. It must
suppress current delivery/gap/capacity claims once stale. Old historical event
intervals remain separately labelled in the frozen history.

The sample's UTC value is for display, not freshness arithmetic. The producer and
service must validate a same-boot, nonfuture monotonic collection witness, bound
collection/startup delay, and include verified sample age at response creation.
The browser adds elapsed monotonic time conservatively from request start. Missing,
negative, nonfinite, expired or cross-boot age fails to unknown/stale. Do not reset
an old sample to fresh when a page reloads, a server restarts or a file is copied.
No persisted status file can silently become a new current sample after reboot.

The pure prototype currently accepts supplied elapsed fixture age; it is not a
production transport/clock witness verifier. The production network/file consumer
independently validates the closed shape, bounds and semantic combinations.

## Alternatives and tradeoffs

- **Recommended snapshot slice:** small access surface, no background root work,
  answers stopped/failed/selected/preflight questions at explicit open. It becomes
  stale quickly and cannot yet confirm ongoing delivery or current capture gaps.
- **Live-updating status:** more useful over a long session, but requires separately
  designed trusted runtime telemetry, freshness/heartbeat failure handling and
  authorization for repeated metadata access. No new polling/root daemon is implied
  by choosing the first slice.
- **Keep status in root CLI only:** preserves the current permission boundary but
  leaves the dashboard unable to answer its operational-status question.

## Acceptance required before enabling the first slice

- Existing tokens still cannot read status; the explicit new root-authorized mode
  can read only the allowed metadata; unauthorized/expired/replayed requests fail.
- All-stopped, selected/restart-required, failed, transitioning, unknown ownership,
  source unavailable/unsupported and partial-source cases use truthful wording.
- Active components without evidence stay delivery-unconfirmed. No gap report is
  not a completeness claim, and all-unsupported is not reported as stopped support.
- File/producer identity, size/type/shape, replacement/race, sample age/boot, timeout,
  invalid clock and missing status all fail to unavailable/stale without breaking
  history or starting/restarting a source.
- Existing data, IDs, keys, choices, logging policy, source permissions and native
  collection remain unchanged. Keyboard/narrow-window/stale-state tests pass.
- Copilot reviews the applied integration, relevant named tests and bounded actual
  Ubuntu authorization/metadata-only acceptance pass, then prepare the package.
  Git commit/push and Mac system changes keep their separate approval rules.

**Decision recorded:** the owner explicitly approved the snapshot slice. This
settles R-01 for one explicit root sample, the new inspection scope and 30-second
freshness contract. Live polling, positive delivery/gap/capacity telemetry, broader
source access and source control remain outside this approval. Existing approvals
and separate Git/Mac system boundaries are preserved.
