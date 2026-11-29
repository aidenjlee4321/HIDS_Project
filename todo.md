# HIDS TODO

Current implementation: M1 owner-reported acceptance; separate M2 runtime evidence;
M3 bounded integration closeout; implemented/tested M4 fixture rule/alert/handoff,
actual backend sandbox and approved bounded 16-event real import. [Current state](docs/current-state.md) links exact
scopes and remaining gates. This backlog mixes historical design tasks and later
evidence; dated counts are historical runs. Checked documentation is not feature
acceptance, and superseded file-tail work is not a plugin requirement.

Release planning follows [release scope](docs/release-scope.md) and
[ADR-007](docs/decisions/007-initial-release-scope.md). v0.1 is the minimal complete
pipeline with individual-event rules; v0.2 correlation/evidence work is planned,
not committed. Planning labels below do not grant implementation authority;
current explicit owner approvals and recorded scope govern ongoing work.

## Completed documentation

- [x] Reconcile architecture and repository guidance with detection-only scope.
- [x] Establish ECS 9.5.0 as initial reference, preferring Core/relevant Extended fields.
- [x] Put the proposed schema at [docs/event-schema.md](docs/event-schema.md); retain the old path as a pointer.
- [x] Document [schema research process](docs/schema-design-process.md) and initial coverage matrix.
- [x] Document [evidence-first policy](docs/confidence.md), preserving indicators without confidence scores or automatic labels.
- [x] Update threat model and amend ADR-004, preserving superseded reasoning.
- [x] Document existing-logging constraint, root-only human access, provisional namespace, and unresolved authentication/sudo eligibility.
- [x] Refresh documentation index, links, and requirement/proposal/implementation distinctions.
- [x] Record initial [sudo authentication observations](docs/research/authentication.md) without claiming parser-ready fixtures.
- [x] Establish [broad field discovery](docs/research/field-discovery.md), independent catalog, scoped availability states, and rule-specific importance/sensitivity.
- [x] Establish separate capability-manager, field-analyzer, detection-engine and dashboard responsibilities (unimplemented).

- [x] Clarify native C++ processing versus Python normalized-event receipt/validation, preserving both IPC validation boundaries.
- [x] Establish graceful degradation and lifecycle-wide logging restrictions; mechanisms remain open.
- [x] Preserve raw/native information without forced ECS mapping; leave missing activity-time policy unresolved.
- [x] Reconcile privilege research status, primary pinned ECS references, ADR-002 access policy, and monitoring-versus-remediation recommendations.

- [x] Record additional SSH journald observations, sanitized message excerpts, native keys, query overlap and unresolved logout semantics; retain candidate mappings.

- [x] Define accepted v0.1 scope and completion criteria; defer correlation and multi-event evidence to v0.2 while preserving per-event provenance and alert/rule traceability.

- [x] Record owner-reported Ubuntu production-adapter offline validation and prepare the [v0.1 readiness plan](docs/implementation/v0.1-implementation-plan.md) with permission/decision gates; no new application functionality.

- [x] Document the agreed [product experience](docs/product-experience.md): confirmed source subsets before collection, Overview/Activity/alert-feed direction, progressive disclosure and measured lightweight operation.

## Research tooling — separate from HIDS

- [x] Add [temporary inventory/process utilities](scripts/research/README.md) with private timestamped reports, bounded read-only checks and optional scoped sudo reads.
- [x] Check Bash syntax, local simulated report permissions/failure continuation and owned-child cleanup; these are not Ubuntu source tests.
- [ ] Run both scripts as an ordinary user on Ubuntu 26.04; compare optional privileged reads, verify no leftover child, and inspect permissions/diagnostics.
- [ ] Review and sanitize VM reports; collect complete representative source fixtures separately when bounded reports are insufficient.
- [ ] Consider future authentication, filesystem, service, privilege-change and network research scripts; none are implemented now.

- [x] Add a separate single-subscription [C++ process connector experiment](scripts/research/process-connector-test.cpp), with explicit unsubscribe, child-only output and offline ARM64 validation.
- [x] Record the owner-reported Ubuntu ordinary-user cn_proc run: all three child lifecycle types, exact timestamps, ACK/cleanup limits and two diagnostic discontinuities; [research record](docs/research/process-connector.md).
- [x] Review first-observation/per-CPU accounting offline without repeating the kernel experiment; displayed child trace alone yields zero, so the aggregate two remains unattributed.
- [ ] Obtain original sanitized report, compiler identity/version, exact build flags and source/binary digest; preserve provenance without rerunning merely to change diagnostics.

## Source and schema research — not completed

- [ ] Study the pinned ECS 9.5.0 Core and relevant Extended field definitions.
- [ ] Repeat reported sudo cases with complete protected records, exact journal keys/types, timestamps and capture commands; inspect intended collector permissions.
- [ ] Investigate Linux Audit availability, existing records, grouping, and read paths without configuration changes.
- [ ] Establish actual visibility under existing logging; document missing sources/fields and unsupported activities.
- [ ] Collect sanitized representative Ubuntu fixtures, including incomplete/duplicate cases.
- [ ] Map authentication and process records to ECS only where source evidence supports them.
- [ ] Update the coverage matrix with findings; distinguish stock and preconfigured test environments.
- [ ] Compare extracted native fields against the catalog, with per-source/event availability evidence; do not treat unmentioned keys as absent.
- [ ] Capture full sanitized SSH journal exports with exact commands/windows, per-record keys/types and cursor/boot/time values; validate `sshd-session` selection across versions and methods.
- [ ] Distinguish overlapping-query duplicates from paired PAM/SSH failure records and correlated activities; validate attempt boundaries with retries/failure followed by success.
- [ ] Research the SSH logout error and normal closure evidence; compare corresponding existing Audit records and distinct systemd/Audit session identities.
- [ ] Investigate console/other login paths, SSH methods/invalid users/disconnects, cached sudo credentials, cancellation, alternate accounts and cross-source duplicates.
- [ ] Research metadata/non-collecting startup probes and periodic access freshness; actual field samples/subscriptions only after confirmed selection or separately authorized research. Keep gap/recovery evidence distinct without logging changes.

## M3 offline build and production decisions

Some entries below preserve pre-plugin design decisions and earlier acceptance
gates. The current plugin source amendment and scoped executed evidence take
precedence: file-generation replay/retirement mechanics are superseded, while
broader native coverage and external source-retention guarantees remain open.

- [x] Build and test offline reconstruction, provisional RAW lexical checks, and EOE-closed EXECVE completeness. See [M3 build and verification](tests/integration/M3-README.md).
- [x] Verify the original offline reconstruction build on Ubuntu AArch64, with and without sanitizers.
- [x] Validate the synthetic execution fixture end to end and produce a sanitized internal event on macOS.
- [x] Rerun the expanded semantic fixture suite on Ubuntu AArch64 with and without sanitizers.
- [x] Smoke-test the installed Ubuntu libauparse runtime with synthetic BUFFER input.
- [x] Exercise offline durable admission, interleaved checkpoint advancement, restart suppression, and transaction rollback in SQLite.
- [x] Commit sanitized fixture executions atomically with their checkpoint and verify lost-ACK retry after reopen.
- [x] Exercise the linked C++ libauparse adapter with synthetic fixtures on Ubuntu AArch64.
- [x] Connect the C++ fixture producer to Python over private pipes and kill the producer before and after final commit.
- [x] Implement the production Unix socket protocol, bounded progress tracking, lease and stream-generation checks. Exercise actual backend termination/live reader acceptance and scoped administrative rotation; see the M3 verification and rotation records for exact limits.
- [x] Observe a scoped native Ubuntu execution with fragmented EXECVE and restore the VM Audit configuration.
- [x] Resolve the live source/completion conflict. The owner approved an outbound auditd plugin and retained EOE-only completion.
- [x] Add bounded framing for auditd string-mode plugin input and test split/coalesced reads and incomplete input.
- [x] Verify plugin framing, live EOE delivery and a non-root probe on Ubuntu. Require the observed EOE delimiter in the plugin profile.
- [x] Verify a bounded Linux 2 auditd-to-C++-to-authenticated-named-socket-to-SQLite execution, including fragmented EXECVE and distinct non-root reader/backend identities. See [M3 validation](tests/integration/M3-README.md#ubuntu-named-socket-and-live-delivery).
- [x] Add durable M3 activation and restart state, a root control/data service loop, launcher/current-tail gate and source systemd artifacts. Validate 31 local and Ubuntu Python tests and 17 linked native sanitizer groups on Ubuntu.
- [x] Validate the installed runtime on Linux 2 with systemd, real root control/service identities, pre-activation exclusion, live revocation, backend SIGKILL/restart, storage contention, source-failure reports and configured capacity limits. See [installed-runtime acceptance](tests/integration/M3-README.md#installed-runtime-ubuntu-acceptance).
- [x] Compare quiet-source EOE delivery after clean Audit startup versus plugin removal/re-addition by reload. Reproduce the Audit 4.1.2 one-record delay with an independent metadata observer, verify durable timeout/gap reporting and no late acceptance, and preserve EOE-only completion. See [quiet-source evidence](tests/integration/M3-README.md#quiet-source-delivery-and-dispatcher-reload-regression).
- [x] Implement separate monotonic inactivity/lifetime checks and nested intentional-pause accounting; freeze both during production durable admission/finalization waits. Exact thresholds remain provisional.
- [x] Add atomic per-event timeout evidence/rejection, durable late-position suppression, independent event continuation and safe native payload retirement behind durable progress. Verify 35 Python tests, 21 native sanitizer groups, complete installed-runtime acceptance and paired real-source quiet probes. Known incomplete/late evidence survives revocation/reopen; no resurrection or automatic tombstone deletion.
- [x] Run 4,096-execution full-speed and five-minute paced installed workloads with exact identity/position/frontier checks and measured memory/database growth. Exercise 32 real bounded SQLite writer locks over 16.744/17.001 wall seconds while an incomplete A and independent B events remain correctly handled. See [load evidence](tests/integration/M3-README.md#per-event-timeouts-and-sustained-workloads). Multi-hour/mixed real-host workloads and release thresholds remain open.
- [x] Implement and validate the owner-approved separate privileged health checker: scoped health-only IPC, passive kernel/dispatcher snapshots, bounded durable baselines/incidents, freshness/reset/gap handling, schema migration, failure isolation and backend-bound lifecycle. Verify 46 Python tests, native metadata sanitizers, actual unit isolation, fresh/stale/malformed/symlink cases, real periodic reports, source continuity during health failures, and checker shutdown on backend SIGKILL. See [health acceptance](tests/integration/M3-README.md#installed-health-checker-acceptance). Kernel samples work on the current host; dispatcher freshness depends on externally published reports and remains unknown with the restored default report_interval=0.
- [x] Implement bounded live resource discard at the provisional 16 MiB/event and 32 MiB aggregate limits, durable incident-before-release, independent event retirement and unknown historical counters. Validate actual Ubuntu limits, oldest-blocker fallback, EOE/late suppression and incident-write failure; 52 Python tests and 24 native sanitizer groups pass. See [resource acceptance](tests/integration/M3-README.md#installed-resource-pressure-acceptance). Release thresholds and broader crash/host workload evidence remain open.
- [x] Add and run 55 deterministic actual SIGKILL cases locally and on Ubuntu across registration/EOE, execution/rejection, timeout/resource causes, late suppression, activation orphan files and control/event reconciliation. Verify exact rollback/committed state, independent B preservation, no resurrection, lost-ACK deduplication and fresh authorization after restart. See [crash acceptance](tests/integration/M3-README.md#deterministic-process-crash-acceptance). Power-loss/device faults and broader native/source injection remain separate.
- [x] Exercise actual Linux 2 reboots with committed B/unresolved A and kernel-health history; preserve evidence, interrupt A, require fresh generation/lease, and commit C after explicit authorization. Fix persistent tmpfiles provisioning, prove automatic directory creation on a second reboot, and fix unknown historical health age for overlapping boot uptimes. Verify 53 Python tests and installed checker failure/lifecycle isolation. See [reboot acceptance](tests/integration/M3-README.md#reboot-provisioning-and-recovery).
- [x] Add 124 native-profile boundary cases and actual AArch64 UAPI assertions; run them linked to Ubuntu libauparse with sanitizers. Fix typed allocation failure handling and parser-unavailability interruption; verify 124 allocation cuts, 11 API faults, both installed native gap paths, 54 Python tests, 24 linked native groups and full live/capacity regression. Record target library/header provenance and remaining narrow-grammar/distribution limits. See [parser acceptance](tests/integration/M3-README.md#native-contract-boundaries-and-parser-failure-acceptance).
- [x] Review current M3 authorization, privilege boundaries, durability/replay and test/documentation claims. Fix interrupted replay EOE integrity; pass 55 M3 tests and the 55-case Ubuntu crash matrix. Verify a pinned-reader WAL growth gap and record missing per-event observation/receipt/persistence timestamps, explicit architecture provenance and ordinary rejection causes. Reconcile stale M1-only guidance without weakening existing approvals. See [focused review](tests/integration/M3-README.md#focused-m3-build-review).
- [ ] Verify native RAW field coverage, sentinels, encodings, and libauparse behavior before emitting normalized M3 events.
- [x] Consolidate the [canonical M3 specification/register](docs/implementation/m3-linux-audit-spec.md#11-owner-decision-register) using **Owner-approved**, **Provisional**, **Evidence-dependent** and **Future goal**, without implementation authorization.
- [x] Record **Owner-approved** RAW local files/native AArch64 execution, root activation/current-tail/no-backfill intervals, EOE-only completion, absent/incomplete EXECVE rejection, required identities/GID omission, strict fields and fresh BUFFER/temporary truncation.
- [x] Record **Owner-approved** exe/comm byte-preserving Base64, no argc/argv or CWD/PATH/PROCTITLE contents, presence/count metadata, additive M3 protocol/database routing, conservative source-position scanning, atomic Python persistence, rename rotation and no automatic deletion/cleanup.
- [x] Supersede earlier assembly candidates with **Provisional** owner-approved 16 MiB/event and 32 MiB aggregate ceilings; exe/comm decoded-byte ceilings 4096/256, tuning pending. Keep other approved transport bounds explicit.
- [ ] **Evidence-dependent:** actual RAW coverage, non-root read permissions, package/header/ABI/license, Event metadata, fragment/encoding grammar, ranges/sentinels and remaining native/parser/diagnostic limits.
- [x] Document the [owner-approved state-machine addendum](docs/implementation/m3-linux-audit-spec.md#12-owner-approved-evidence-and-state-machine-addendum): independent collection/event lifecycles, EOE-only completeness, interruption discard/report, durable sanitized admission, bounded suppression, generation transitions and resolved-range/frontier transactions.
- [ ] **Evidence-dependent:** exact progress-ledger batching/registration/ACK ordering, suppression/range schema and bounds, complete-but-uncommitted reconciliation, safe oversize/aggregate continuation and failure-injection proof before implementation. Never reconstruct interrupted events into acceptance.
- [ ] Run the separately authorized [M3 state-machine acceptance plan](docs/implementation/v0.1-implementation-plan.md#m3-state-machine-acceptance-plan--future-tests-only) only after implementation/test authorization: crash at every durable boundary, interrupted suppression, independent B preservation, physical replay versus late records, paused monotonic deadlines, resource fallback and storage/core isolation.
- [ ] **Evidence-dependent:** actual service/endpoint/filesystem controls, additive routing/control/configuration and SQLite schema/migrations, same-activation reset/reboot recovery, resource/storage thresholds and independent health evidence.
- [ ] **Future goal:** incomplete EXECVE, separate failed-execution representation, PROCTITLE completion, validated-discard unknown fields, compressed archives and a separately reviewed fallback M3 worker if justified.
- [ ] **Future goal:** exe/comm encryption/key management and independent category retention/collection controls. Exact toggle policy and later archival remain deferred; initial privacy/no-automatic-deletion rules continue.
- [x] Record **Owner-approved** original Audit source preservation and no automatic source deletion/cleanup/overwrite; durable full-generation coverage and ranges/frontiers establish processing, never deletion permission. See [source preservation](docs/implementation/m3-linux-audit-spec.md#64-original-source-evidence-and-retirement-eligibility).
- [ ] **Evidence-dependent:** verify owner-observed finite Auditd ROTATE retention and external cleanup, safest supported preservation configuration, terminal-boundary/full-generation coverage without backfill, and source/database capacity and suspension thresholds. No production logging-policy changes authorized; separately approved lab tests restore their exact baseline. Historical terminal-boundary/full-file coverage mechanics are superseded by the plugin decision.
- [x] Verify two real administrative rotations under the approved plugin architecture: reader/stream continuity, three known EOE-backed executions, a short writer stall and retention of original source inodes/byte prefixes; restore exact host policy. See [rotation evidence](docs/validation/m3-rotation-validation.md).
- Historical file-tail generation retirement/replay/missing-file gates are superseded by the plugin source decision; do not implement them as unresolved plugin requirements. External finite retention and any future archival/preservation guarantee remain separately unresolved.
- [ ] **Future goal:** verified original-generation archival handoff with complete coverage, integrity/provenance, durable retrieval and recoverable state; failed/incomplete/corrupt archives cannot qualify. Exact archive/privacy and any later cleanup policy need separate review/approval.

- [x] Exercise real single/empty/encoded/fragmented arguments, byte-path/script,
  descriptor execveat and non-root native executions; durably reject failed exec
  without EXECVE. Correct quoted native PROCTITLE and unrelated shared-stream
  record grammar while preserving strict execution semantics and private metadata.
  See [native workload evidence](docs/validation/m3-native-workload-validation.md).
  This does not close all native grammar/workload or release gates.

- [x] Exercise real bounded private-ext4 capacity and SQLite FULL after admission;
  retain committed B, roll back A atomically, suppress A after explicit restart,
  reject cold startup on a read-only mount and recover without auto-authorization.
  See [filesystem evidence](docs/validation/m3-filesystem-validation.md). Root
  status on read-only startup, installed transport under all VFS errors, hard
  quotas/device faults and release storage thresholds remain separate gates.

- [x] Keep root metadata control available on known read-only state with existing
  private history; hold writer ownership, honour readable WAL, report unavailable
  history honestly, reject activation/leases and require writable restart. Actual
  private Service/root-client IPC and WAL/ownership/fallback regressions passed.
  See [read-only status evidence](docs/validation/m3-readonly-status-validation.md).
  This supersedes the earlier cold read-only startup/status limitation within the
  tested scope; arbitrary corrupted storage and installed systemd VFS faults remain open.

- [x] Verify real ext4 per-user EDQUOT and SQLite write failure with ample global
  free space: preserve B, roll back A, explicit release/restart, interruption and
  late suppression. Fence the root-only test helper to its private image and
  reject unsafe devices/mounts/images/limits/backing inodes. [Quota evidence](docs/validation/m3-quota-validation.md).
  Project/inode/grace-time quota variants, quota-aware proactive admission,
  native installed collector/systemd quota variants and broader VFS faults remain separate.
- [x] Exercise actual private Service/root-client and reader/backend quota IPC:
  withhold success ACK, latch failure after release, deny activation/leases and
  preserve B/interrupt A on restart. See the appended quota evidence.
- [x] Document a [finite M3 integration closeout](docs/implementation/m3-closeout.md),
  separating M4 entry from preserved release gates.
- [x] Owner accepted the [M4 fixture pilot contract](docs/implementation/m4-pilot-contract.md)
  after its walkthrough; implement/test the one-event, one-rule, saved demo-alert
  path. 23 pilot tests, three actual SIGKILL cases, 87 M3 regressions and the demo
  passed locally and on Ubuntu. [Evidence](docs/validation/m4-pilot-validation.md).
- [x] Prepare [M3→M4 handoff proposal](docs/implementation/m4-handoff-contract.md)
  and reproduce/test the late-commit cursor issue against synthetic M3 ledgers.
  Seven design cases + 23 pilot tests, 87 M3 regressions and demo passed on Ubuntu.
  [Design evidence and local low-space limitation](docs/validation/m4-handoff-design-validation.md).
- [x] Owner accepted independent read-only worker/separate destination, explicit
  activation selection and frontier-safe sweep for synthetic implementation.
- [x] Implement/test the handoff and actual backend-identity/read-only sandbox:
  19 new adapter tests, all 49 M4 + 87 M3 regressions and demo passed on Ubuntu;
  four transient worker starts preserve late A after B with rules disabled.
  [Evidence](docs/validation/m4-handoff-implementation-validation.md).
- [x] Audit repository documentation/status/local links and preserve dated evidence;
  [review record](docs/validation/documentation-review.md).
- [x] Prepare [exact production storage/trial packet](docs/implementation/m4-production-review.md)
  from tested DDL and existing admission rules; statically validate proposed limits.
- [x] Owner accepted D-07/D-09 schema/protected copy/bounded trial scope.
- [x] Implement fixed-path real entry and verify 53 M4 + 87 M3 tests, synthetic
  production-shaped sandbox and 16 actual kernel executions imported exactly once;
  preserve all 355 old databases plus one new activation and restore policy.
  [Evidence](docs/validation/m4-real-data-trial.md). Real rules remain disabled.
- [x] Prepare [first non-demo rule/schema proposal](docs/implementation/m4-first-rule-review.md)
  from retained native/real-trial data; verify 15 test-only semantic/migration cases,
  including WAL-aware backup and two actual migration SIGKILL cuts. Ubuntu scope
  passed 68 M4 + 87 M3 tests and demo; real v1 store remains unchanged/unevaluated.
- [x] Owner accepted D-08/D-07 review of the opt-in informational root-shell condition,
  schema-v2 migration and frozen prospective rule plans before implementation/live
  findings; no unattended-monitoring approval.

- [x] Implement the approved v2 rule/migration/frozen-plan scope; observed 86 M4
  and 87 M3 tests, namespace checks and bounded one-finding live trial passed.
- [x] Resolve VM identity/history concern: guest UUID, all 357 M3 databases, v2 M4
  store/v1 backup, original 16 events, installed files and key reports verified; [incident/evidence](docs/validation/m4-first-rule-acceptance.md).

- [x] Verify v2 worker crash boundaries and synthetic SQLite writer-lock/page-full/
  pinned-reader recovery: 93 M4 + 87 M3 tests and actual sandboxed SIGKILL scope
  passed; [evidence/remaining limits](docs/validation/m4-recovery-contention.md).

- [x] Verify selected installed M3 Service/real peer IPC correctness beside M4
  destination lock and pinned source reader; record finite ACK/WAL/CPU/RSS
  observations and require exact guest UUID before setup. [Evidence and limits](docs/validation/m4-ipc-contention.md).

- [x] Measure the actual bounded M4 polling loop under idle/burst and held source
  snapshot conditions; prove private-fixture checkpoint recovery and duplicate-free
  cap restart. [Short measurement and limits](docs/validation/m4-continuous-polling.md).

- [x] Exercise M4 normal admission against real private-image critical space,
  genuine full-write errors at import/finding boundaries and readonly startup;
  preserve pending/history and verify retry, namespace fences and loop cleanup.
  [Evidence/limits](docs/validation/m4-filesystem-failures.md).

- [x] Fix runtime retained-backup accounting and verify normal WAL/aggregate
  admission, blocked progress/pending work and recovery; 96 M4 + 87 M3 tests,
  actual sandbox/crash/budget and real-filesystem regressions passed.
  [Evidence/remaining limits](docs/validation/m4-budget-admission.md).

- [x] Verify actual sandbox per-binding failure/backoff/recovery and healthy-source
  one-event pagination with unchanged fixture bytes and duplicate-free sweeps.
  [Evidence](docs/validation/m4-binding-isolation.md).
- [x] Reconcile [bounded M4 acceptance](docs/implementation/m4-acceptance-review.md)
  and prepare the reserved [dashboard eligibility decision](docs/implementation/dashboard-access-eligibility-review.md).

- [x] Fix stale UI responses/timing and add bounded SQLite value guards; synthetic
  tests, actual Firefox race and existing regressions passed.
  [Evidence/TLS blocker](docs/validation/dashboard-security-fixes.md).
- [x] Compare compatible no-CA browsers: sandboxed Chromium direct-leaf verification
  and synthetic HTTPS authorization passed. [Evidence](docs/validation/no-ca-browser-comparison.md).
  Firefox is optional; the [CA branch](docs/implementation/dashboard-ca-trust-amendment.md)
  remains unapproved and unnecessary for the tested Chromium path.

## Open design decisions — require explicit resolution

- [x] Owner D-12a: accept explicit UID-0 authorization per new session, including
  OS-authorized sudo; group membership alone grants nothing.
- [x] Owner approved [D-12b session mechanism](docs/implementation/dashboard-session-mechanism-review.md);
  implement/test the synthetic-only pilot, including actual Firefox/expiry and preservation.
  [Executed scope](docs/validation/dashboard-session-pilot.md).
- [x] Owner accepted [D-12c](docs/implementation/m4-history-view-review.md); implement
  and verify the exact bounded frozen HTTPS history view in an isolated ordinary
  browser. [Synthetic/real acceptance](docs/validation/m4-history-view-acceptance.md)
  passed; collection stayed stopped, all history preserved and activation removed.
- [x] Owner accepted [D-14a consent/control](docs/implementation/first-run-control-review.md);
  implement/test bounded source setup, volatile browser drafts and root confirmation,
  immutable preferences, no automatic resume and stop-before-edit behavior.
  [Actual bounded acceptance](docs/validation/first-run-acceptance.md) passed.
- [ ] Validate/deploy a usable native source under its intended identity and the new
  controller; current real setup trial is empty/blocked, not live-source acceptance.
- [ ] Production access/certificate lifecycle, normal-browser setup and first-run
  source-confirmation/health UX remain separate work; no CA or collection is implied.
- [ ] Finalize custom namespace only if ECS gaps justify custom fields; `hids.*` remains provisional.
- [ ] Define event contracts, raw-record representation, and schema compatibility strategy.
- [ ] Research missing/unreliable activity timestamps and explicitly decide representation/handling; no invented time or silent collection-time fallback.
- [ ] Select concurrency, source-isolation and supervision mechanisms for established graceful degradation.
- [ ] Determine minimum per-adapter privileges, service identities, and tested hardening.
- [ ] Define IPC socket ownership, acknowledgments, retry/backpressure, checkpoints, and gap reporting.
- [ ] Set retention and disk limits; decide encryption/key management requirements.
- [ ] Finalize rule configuration format (YAML proposed), supported scenarios, and severity defaults.
- [ ] Select build/dependency tooling and production asset serving/packaging details.
- [ ] Define catalog/assessment versions, persistence, sampling bounds, refresh schedules and component placement/interfaces.
- [ ] Finalize rule requirement syntax, missing-evidence/readiness behavior and recovery/replay semantics.
- [ ] Define protected raw-record references and separate existence discovery from value retention/redaction.
- [ ] Resolve recommendation eligibility, confirmation persistence, draft/apply/retry and boot-resume policy without unconfirmed collection (readiness D-14).
- [ ] Review proposed severity labels/mapping, alert-feed recency clock/tie-break and Sources navigation without finalizing event/IPC/DB contracts.
- [ ] Define benchmark protocol and set acceptance thresholds after prototype measurement, with no invented CPU/memory budgets (D-15).

## v0.1 implementation — native adapter exists; complete pipeline pending

- [x] Authorize and implement a narrow C++ cn_proc adapter/native parser with bounded polling, explicit cleanup, source status/diagnostics and offline tests; [adapter scope](collector/README.md).
- [x] Record successful Ubuntu 26.04.1 / kernel 7.0.0-42-generic / aarch64 / GCC 15.2.0 strict compilation, both offline unit suites and complete production link smoke test; [validation evidence](docs/validation/collector-ubuntu-validation.md).
- [ ] Validate live production connector operation, intended service-account access, shutdown and runtime reliability under a separately approved bounded plan; neither offline tests nor the research experiment closes this gate.
- [x] Owner approved constrained synthetic M1 P-01–08 on November 7, 2026; broader production decisions remain in the [readiness register](docs/implementation/v0.1-implementation-plan.md#decision-register).
- [x] Record owner-reported M1 Ubuntu acceptance; preserve the historical local/pre-acceptance [M1 record](docs/validation/m1-pilot-validation.md). This is not an independently reconstructed private transcript.
- [ ] Design best-effort `/proc` enrichment, process/boot identity and privacy policy; no automatic collection of arguments or environments.
- [ ] Resolve shared normalization/IPC contracts and integration after the native milestone.

- [ ] Define machine-readable schemas after source validation.
- [x] Implement M2 journald/native and Python validation with separate lifecycle and owner-reported runtime evidence; broader supported datasets remain open.
- [x] Implement scoped M1/M2/M3 transport and SQLite persistence with recorded failure/recovery tests; complete-product integration and distribution remain open.
- [x] Implement/test the synthetic one-event rule/alert pilot, including positive/negative/unknown cases. Supported real-data security rules/basic categorization remain open; no counts/windows/sequences.
- [ ] Link each v0.1 alert to its one triggering event and generating rule; explain the matched condition, provenance and limitations without a multi-event evidence manager.
- [ ] Implement separate metadata-only discovery, availability assessment, explained usable-source recommendations and individual draft selection/confirmation under root-only authorization; no payload sampling or collector initialization before confirmation.
- [ ] Enforce selected-only collector start in backend/C++ orchestration, test failed initialization/subset operation and expose actual runtime status separately from static support/configuration.
- [ ] Add observed-field analysis only after confirmation or separately authorized research; preserve unknown/unverified fields before collection.
- [ ] Provide descriptive field/rule limitation reports, including startup reassessment, source changes, gaps and recovery; no overall security percentage.
- [ ] Implement the root-authorized Overview landing and proposed Alerts/Activity/Sources/System Health/Settings views; use progressive disclosure and keep ordinary events out of the alert feed.
- [ ] Test severity-first, recency-second alert order and event/rule/condition links after final label/clock decisions; no confidence/suspiciousness score.
- [ ] Demonstrate a complete real-event pipeline and expose collection limitations.
- [ ] Verify graceful degradation: other sources, authorized dashboard/stored-data access, affected-source status, rule limitations and detectable recovery.
- [ ] Ensure installation, startup, discovery and runtime do not change journald/PAM/auditd configuration or Linux Audit rules; HIDS application setup is distinct.

- [ ] Benchmark idle CPU, typical CPU, memory, disk growth, event bursts and slow receiver/database behavior; record conditions/results, then approve and validate actual acceptance thresholds before v0.1 release. Offline/simulated bursts first; no implicit connector stress test.
- [ ] Validate all [v0.1 release completion criteria](docs/release-scope.md#v01-completion-criteria), including root-only search/detail/basic alerts and source health; no criterion depends on correlation.

## v0.2 planning — deferred, not an implementation commitment

- [ ] Separately design multi-event relationships, time windows, repeated-failure/success authentication sequences, cross-source and process/behavioral correlation.
- [ ] Design multiple supporting events per alert, aggregation and evidence relationship management; the historical `alert_events` table remains a candidate, not an approved schema.
- [ ] Plan richer investigation timelines/behavioral explanations and advanced/context-dependent evaluation with explicit timing/gap/missing-data semantics.
- [ ] Review v0.2 scope, contracts, bounded storage/retention and candidate acceptance tests before implementation; preserve v0.1 identifiers and provenance without building graphs/aggregation early.

## Stretch goals / future proposals — separate from v0.1 and v0.2 planning

- [ ] Investigate additional logging/auditing configuration only with separate design and approval.
- [ ] Evaluate additional filesystem monitoring interfaces after the existing-log pipeline.
- [ ] Consider optional AI interpretation with explicit privacy and data-flow design.

Monitoring coverage recommendations are within initial scope; threat remediation
recommendations and automatic remediation are outside initial scope. Accepted
technology choices remain unchanged and require explicit approval for reconsideration.
No automatic remediation. This backlog is not execution authorization. The owner's
later M3 implementation, testing and Linux 2 VM approvals supersede the historical
M1-only task restriction; consult [current repository guidance](AGENTS.md#working-constraints)
and the active user instructions. Preserve existing approvals and limits. New
fundamental architecture/product decisions and specific commits/pushes still need
owner approval; future milestone entries do not grant additional scope by themselves.


### M3 review continuation (November 11)

- [x] Enforce EOE classification during interrupted-position replay.
- [x] Add proactive state/WAL/free-space admission, non-deleting checkpoints,
  recovery reserves and readable status-only degraded startup.
- [x] Persist separate collector observation/backend receipt/persistence-start
  clocks and native architecture/profile without guessing historical values.
- [x] Atomically retain closed sanitized rejection reasons and bounded root diagnostics.
- [ ] Approve broader release workloads/thresholds, distribution and remaining
  milestone gates; the scoped checks above do not close these requirements.

Executed evidence and compatibility details are in the
[M3 continuation record](tests/integration/M3-README.md#storage-admission-and-event-metadata-continuation).


### Development-efficiency workflow

Current task details and standing approvals: [session handoff](docs/current-state.md).
Historical M3 evidence remains chronological. Broad unchecked research/release items
above refer to remaining coverage, not a reversal of later scoped implementation
and acceptance results; use the current summary to distinguish them.

- [x] Add compact current checkpoint/authority/VM handoff.
- [x] Reuse verified snapshots and include timer plus the explicit sanitized fixture.
- [x] Add VM preflight, dependency-aware matched build/deploy and cleanup runner.
- [x] Define test tiers, private structured reports, bounded failure output and binary cache.
- [x] Index current documentation separately from chronological evidence.
- [x] Complete actual safe-failure/retry and uncached/cached full live VM pilot measurements;
  all required phases passed twice, cleanup verified, six cached builds avoided.
  See [workflow acceptance](docs/validation/m3-workflow-validation.md).

Do not infer product-release sign-off from completion of these tooling tasks.


### M3 controlled performance and longer-workload follow-up

- [x] Use named workflow experiments and verified read-only historical source snapshots
  for isolated before/after trials; old code never opens installed M3 databases.
- [x] Measure the combined safeguard/metadata cost with alternating paired trials.
- [x] Optimize repeated retained-file accounting without weakening inspections,
  reserves, thresholds, durability or history preservation; pass component and paired tests.
- [x] Add supervised transient VM jobs, explicit dispatched/running/final states,
  private progress and a compact read-only watcher for disconnect-independent runs.
- [x] Verify shared native-cache reuse across two independent detached jobs;
  all component tests rerun, six verified artifact rebuilds avoided each time.
- [x] Finish two-hour installed varied fixture workload: all 4096 executions/metadata,
  24,576 positions, checkpoint and policy/data/cleanup checks passed.
- [x] Re-run full live checkpoint acceptance for the guard and workload changes.
- [x] Complete scoped plugin-stream rotation/source-preservation acceptance; preserve its explicit finite-retention limits.
- [ ] Separately close remaining representative workload,
  release-threshold and packaging/distribution gates before claiming M3/release readiness.

Current results and pending scope: [performance record](docs/validation/m3-performance-validation.md).

### Intended-account process adapter gate

- [x] Prepare bounded native trial driver and target offline compilation/tests.
- [x] Document proposed zero-capability identity and exact transient/retained data scope.
- [x] Obtain owner decision on the [trial packet](docs/implementation/process-adapter-trial-review.md).
- [x] After approval, implement/verify the private supervisor and perform one bounded live trial.
- [x] Evaluate native evidence and obtain the separate process pipeline approval.

First installable-build priority: review the [narrow live-pipeline contract](docs/implementation/process-live-pipeline-review.md),
then implement/test normalization→IPC→storage→selected runtime before protected
display and packaging. Existing broader v0.1 completion criteria remain in force.

### First installable process pipeline

- [x] Owner-approved native/normalized/ID/time/private-store contract C-01–04.
- [x] C++/Python validators, bounded queue/IPC, commit ACK and separate WAL store.
- [x] Actual root confirmation, separate zero-capability service identities and one-use lease.
- [x] Bounded installed owned-child live trial and no-grant restart refusal.
- [x] Recover final evidence after interruption; recheck three stored events and old preservation.
- [x] Complete the final focused failure/boot-directory checkpoint and stopped package update.
- [x] Review and obtain authorization for protected process presentation/access lifecycle (P-01–P-04).
- [x] Implement and validate the combined dashboard and installable development build; [scoped evidence and remaining release work](docs/validation/combined-dashboard-acceptance.md).
- [x] Reassess investment after the first installable trial: owner reviewed usefulness, approved readability and requested the bounded product-improvement roadmap.

[Exact evidence and remaining boundaries](docs/validation/process-pipeline-acceptance.md).


### Fresh Ubuntu functional closeout — `.47`

- [x] Reproduce/fix exited failed-part Stop with exact child invocation witnesses.
- [x] Reproduce cold backend activation against the unchanged exchange deadline;
  initialize storage before starting the native source.
- [x] Bound cold HTTPS readiness in a killable fixed-origin probe; test TLS,
  redirects, interruption and a real stalled process group.
- [x] Finish fresh OS first installation plus preserved candidate upgrades, actual
  owned-child capture, protected browser and reboot; retain all failed attempts.
- [x] Independently pass direct final `.47` first installation, live/browser and
  actual reboot on a HIDS-absent fresh OS (29 guest / 15 outer checks).
- [x] Install/verify `.47` on Linux 2, preserve real records/keys/empty choices,
  and retain all seventeen old Desktop installers alongside the new one.
- [ ] Complete separate human/screen-reader, representative workload/release and
  original-VM default-boot gates before a full release claim.

[Exact path, receipts and limitations](docs/validation/fresh-ubuntu-guest-acceptance.md).

### Installed `.48` evaluator deadline and resource follow-up

- [x] Repin/verify `.47` resource tiers; pass 20 short and 100 controlled-load worker
  runs, retain the `.41` receipt and independently preserve original state.
- [x] Reproduce Copilot's empty-snapshot expiry finding; guard transaction admission,
  pre-commit and initialization/publication; add seven deadline/recovery regressions.
- [x] Accept/install `.48`: 402 Python/60 client/13 HTTPS, fresh18/upgrade20,
  installed25/browser16+8, 20 short/100 five-minute worker runs and final19 proof.
- [x] Preserve eighteen older installers, add verified `.48`, update Desktop instructions,
  keep empty choices/stopped services and record [scope/limits](docs/validation/ssh-watchpoint-deadline.md).

### Installed `.49` source coverage reconciliation

- [x] Correct the obsolete undeployed-authentication-source claim and explain the
  existing manual SSH watchpoint; add synthetic/actual-browser checks and Copilot review.
- [x] Accept installed `.49`, six browser phases and independent20 preservation;
  retain all nineteen older installers, current instructions and stopped collection.

### Post-first-build usefulness and accessibility

Use [the execution roadmap](docs/implementation/product-utility-roadmap.md) for
phase details, acceptance and new decision gates. These checkboxes are progress
tracking, not implementation/collection/access authorization.

- [x] Deliver the first installable build and owner-requested readable summaries.
- [x] Document all brainstorm items, dependencies, decision gates and user checkpoints.
- [ ] Phase 1: protected current status, source coverage and capture/freshness explanations.
  - [x] Inventory existing metadata; implement/test synthetic status model/panel with Copilot.
  - [x] Owner approved [R-01 snapshots](docs/implementation/status-access-review.md); implement/verify producer, explicit scope, stale handling and protected integration with Copilot.
  - [x] Prepare the evidence-backed [R-01b SSH capture-evidence review](docs/implementation/ssh-capture-evidence-review.md), including socket-activation risk and a separately authorized metadata-only sample.
  - [x] Obtain the R-01b runtime/access decision: owner answered “yes. continue” to the specific request. Implementation and scoped acceptance passed; `.59` is installed. See [exact evidence](docs/validation/ssh-capture-evidence-acceptance.md).
  - [ ] Complete remaining Phase 1 telemetry evidence; snapshot delivery/gaps/capacity remain unconfirmed, not healthy.
- [ ] Phase 2: desktop entry, guided source workflow, deliberate refresh and accessibility checks.
  - [x] Install ordinary-user HIDS entry/menu over fixed sudo operations, readable metadata and pre-START refusal; verify real sudo/cancellation with Copilot.
  - [x] Deliver bounded 1,024-revision append-only capacity, interrupted-file archival and scratch recovery; verify root crash/installed/Copilot gates.
  - [x] Deliver/test bounded dashboard paging, section/skip links, guarded focus, enlarged-text wrapping and source/refresh guidance; verify Copilot and installed preservation.
  - [x] Improve separate approved setup review labels/keyboard/reflow and stale-choice references; tighten atomic draft expiry/revocation and verify Copilot/installed tests.
  - [x] Add everyday menu 7 guided terminal source review with separate START/SAVE NONE, unlocked prompts and failed-instance cleanup guard; verify synthetic/installed/Copilot gates.
  - [ ] Complete broader hands-on accessibility/user acceptance; the separately authorized browser setup remains an optional trial path.
- [ ] Phase 3: full authorized-snapshot search/filtering, missing-data reasons and finding explanations.
  - [x] Prepare R-03 closed search contract, source-backed scope/ordering/budget evidence and Copilot design review.
  - [x] Owner approved R-03; implement/verify fresh scoped whole-snapshot search, typed filters/cursors, UI races and actual installed HTTPS; old rights unchanged.
  - [x] Deliver/test existing-field finding comparisons, evaluation/missing-data explanations and historical flags, with Copilot and actual installed finding checks.
  - [ ] Complete broader hands-on user/accessibility acceptance; new field/reason availability cannot be inferred from existing records.
- [ ] Phase 4: bounded process executable/UID context with identity/race and migration safeguards.
  - [x] Run controlled intended-role C++ context fixtures twice; record cross-UID denial and same-incarnation exec ambiguity without product enrichment.
  - [ ] Production R-04 deferred pending a justified collection/binding design; no privilege fallback.
- [ ] Phase 5: separately reviewed calibrated activity-time estimates for new events.
- [ ] Phase 6: one supported existing authentication/system source with independent failure behavior.
  - [x] Prepare bounded SSH source/access proposal, Copilot dispositions, three passing M2 offline phases and metadata-only preservation evidence.
  - [x] Obtain owner R-06 collection/access decision before source groups, live payload inspection or SSH product integration; see [readiness](docs/validation/ssh-source-readiness.md).
  - [x] Deliver and verify the approved bounded SSH source, fresh scoped snapshot, actual Stop/restart/denied roles and installed browser; preserve older data/rights.
  - [ ] Complete broader representative source/parser coverage, user trials and release/resource gates; no SSH detector or parsed auth outcome is implied.
- [ ] Phase 7: one evidence-backed supported single-event rule, exact explanation and explicit activation.
  - [x] Prepare the exact R-07 informational SSH-message condition from read-only controlled records and inspect old rule/access boundaries; no new implementation.
  - [x] Obtain explicit owner R-07 approval for the manual preparation/evaluation policy, derived state and fresh finding-view scope.
  - [x] Implement and verify the exact bounded watchpoint, private worker/store, future-only live interval and separately authorized browser finding links; [evidence](docs/validation/ssh-watchpoint-acceptance.md).
  - [x] Add 30 constructed grammar cases and private-ext4 pressure/transaction/initialization-FULL/readonly recovery, with no real source activation; [recovery evidence](docs/validation/ssh-watchpoint-recovery.md).
  - [x] Verify actual boot persistence, expired authority, separate synthetic pending/staged recovery and real post-boot HTTPS without real collection; [18 checks and remaining VM prerequisite](docs/validation/ssh-watchpoint-reboot.md).
  - [x] Verify exact 100-result/32-binding refusal and stable replay; measure 20 installed-worker runs under existing limits, preserving real state; [bounded resources](docs/validation/ssh-watchpoint-resources.md).
  - [ ] Resolve default-boot VM usability separately; unattended/default boot, power loss, real-source fixtures, long-duration/competing-load/user/release gates remain open.
- [ ] Phase 8: decide optional default-off argument capture; implement only if the privacy contract is approved.
- [ ] Phase 9: integrated usability/resource/fresh-host/upgrade acceptance and an approved publication checkpoint.
  - [x] Reproduce and fix delayed-response keyboard focus, add scoped finding navigation/context, and verify installed `.38` with Copilot and preserved history; [evidence](docs/validation/finding-navigation-accessibility.md).
  - [x] Build and synthetically verify `.40` wrapping/source-focus/cancellation corrections, including 26 finding-browser checks and Copilot; [candidate evidence](docs/validation/dashboard-display-accessibility.md).
  - [x] Obtain explicit replacement lab-baseline approval, preserve the historical failure and add pinned-archive plus strict live-interval checks; [decision](docs/validation/audit-retention-preservation-blocker.md).
  - [x] Finish `.41` fresh/upgrade/installed HTTPS acceptance and 17 final preservation checks; verified Desktop handoff now `.41`, all sixteen older installers retained.
  - [x] Run fixed five-minute controlled CPU/memory-load campaign: 100 installed-worker invocations, stable projections, unchanged real state and 21 final proof checks; [evidence](docs/validation/ssh-watchpoint-sustained-load.md).
  - [ ] Fresh supported VM gate passed on `.47`; broader human/assistive-technology trial, representative fixtures and hours-long/other-contention acceptance remain open.

No environment-variable, broad file/network collection, automatic remediation,
correlation, global trust change or automatic history deletion is implied.
