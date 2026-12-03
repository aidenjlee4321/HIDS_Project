# Controlled process-context reliability matrix

December 2, 2026. Priority 1 of the
[limitation plan](../implementation/product-utility-roadmap.md#current-limitation-priorities).

## Predeclared scope

Exercise the already accepted `.80` package, unchanged, on the authenticated
retained **HIDS Context Acceptance** VM. Original Linux 2 `.60`, retained records,
keys, source choices and all installers stay untouched. No new product fields,
privileges, rules, resource limits or timing allowance are introduced.

The fixed order is quiet held child, twelve rapid-exit children, twelve held
children created in a burst, one child with five same-PID executable transitions,
one held child with one bounded CPU-pressure worker, one with a private 8-MiB
file I/O-pressure worker, owned reader crash, shortened owned-grant expiry,
ordinary lifecycle-only recovery, then freshly consented context recovery.
Each interval starts from stopped sources and uses newly created fixture targets.
Pressure workers start before collection and finish at interval cleanup; they
never read security data. The external controller has a finite service timeout.

`collector/research/context_reliability_fixture.cpp` provides zero-capability,
no-new-privileges owned workloads with parent-death signals, at most twelve
children per controller and explicit cleanup. The I/O file is a disposable
fixture output, not a product database or retained evidence. The worker
`tests/integration/context_reliability_ubuntu.py` pins the guest UUID, lab marker,
package version/integrity and compiled fixture digest before starting sources.

## Gates and measurements

- Require fork/exec/exit delivery for every controlled target, including after
  optional reader failure or expiry, and five exec events in the repeated case.
- Validate every persisted controlled sample and its exact requesting event.
  Quiet and fresh-consent recovery require an observed owned executable. Other
  workloads measure best-effort behavior without inventing a completeness target.
- Report per-field states, sample outcomes, queue-to-native-begin and native
  sampling durations separately. These do **not** measure response receipt,
  commit latency, calendar activity time or historical actor identity.
- Report fixed-slice CPU/memory observations and admission/rejection/release/failure
  diagnostics. A removed failed slice has unavailable later resource measurements;
  its startup snapshot is not relabelled a workload peak. Counters and persisted
  samples measure different boundaries and need not reconcile after revocation.
- Require confirmed Stop, removed optional authority, no consent reuse on ordinary
  recovery, prior-row preservation, unchanged prior configuration/key/choice bytes/OS policy
  and exact installed package. Preserve failed receipts and cleanup results.

No repeated full acceptance ladder is needed: runtime, native sampler, UI and
package are unchanged from `.80`'s pinned receipts. This matrix tests a distinct
workload hypothesis, not broad release or continuous-monitoring acceptance.

## Results

The initial `.80` investigation produced two complete bounded matrix passes at
`/opt/hids-context-reliability.xyfy6y08/report.json` and
`/opt/hids-context-reliability.ko5qbsuh/report.json`. They include all ten workload
and recovery cases, prior-row preservation, unchanged installed package and fixed
slice limits. These do not close the later failure below.

The first run, `/opt/hids-context-reliability.8hs8alo6/report.json`, remains failed:
its final assertion incorrectly prohibited the immutable source-choice revisions
created by explicitly confirmed Start commands. All old configuration hashes
matched the accepted baseline. The corrected verifier preserves every prior byte,
validates the source-choice store and permits only the expected new process-only
revisions. No history was deleted or rewritten to satisfy the verifier.

Copilot's restricted fixture reviews prompted fixed-size command input,
append/read-only descriptor refusal, fixed self-execution, normalized termination
signals and explicit refusal of unsupported pressure-worker release commands.
The final helper passed all nine input/I/O/cleanup refusal assertions, but its
subsequent ordinary matrix **failed** at I/O-pressure Stop:
`/opt/hids-context-reliability.6ek9o_lb/report.json`. All controlled lifecycle events
and prior rows were retained; optional grants and sockets were removed, and every
worker PID exited. The coordinator nevertheless reported `UNCONFIRMED`, leaving
owned startup slots and failed service states. This is an open Stop-verification
failure, not a passing cleanup or reason to weaken the gate.

The failed control state and all owned startup/diagnostic slots were copied into
that private report directory before a separately recorded manual lab cleanup.
The cleanup verified matching invocation IDs, zero worker PIDs, absent grants and
socket endpoints, and source-matching slots; it then used the existing owned Stop
path. It succeeded. That is safe lab recovery, not evidence that normal Stop or
an automatic product recovery feature passed.

A bounded, temporary root-coordinator wrapper recorded only Stop line numbers,
relative monotonic time, exception types and confirmation booleans. It records no
samples, event IDs, paths, credentials or source payloads and changes no sampler,
backend deadline or resource allowance. Its single I/O-pressure trial is diagnostic
only. The exact hash-pinned override and its empty owned directory were removed,
followed by reload and verification of the normal packaged entry. The trace was
retained privately before reboot. The first diagnostic launch had a private
quoting error; two subsequent attempts correctly refused the still-unconfirmed
owned interval. After all units/PIDs/grants were verified closed and the exact
single test ownership slot was archived under the operation lock, the one-case
diagnostic passed. Neither manual cleanup nor tracing is ordinary acceptance.

## Stop correction and review

A controlled transient root service with the existing **CAP_CHOWN-only** bound
confirmed `pidfd_send_signal` raises `PermissionError` for a live owned fixture
under the worker UID. The coordinator previously made that denial permanently
fail Stop, even if revocation/EOF subsequently caused every pinned worker to exit
within the existing wait. This independently reproduces a real failure path;
the original untraced I/O failure does not establish a unique causal trace.

The correction catches only permission/no-longer-existing-process refusals at
the actual signal call. Invocation checks stay outside that catch. Existing
5-second grace/5-second forced-exit observation, survivor refusal, grant/path
removal, ownership and final state checks remain. No CAP_KILL, broader privilege,
larger timing allowance or automatic history deletion was added.

Restricted Copilot review also identified two concrete supervision gaps:
final verification omitted sockets, and `MainPID` could change before pidfd
acquisition. Final verification now checks all fixed parts, including unrecorded
active sockets. A pidfd is retained only after live-handle checks, exact unified
cgroup membership matching systemd's fixed context-service ControlGroup, and a
repeated identical MainPID/invocation witness. This reads only fixed worker
supervision metadata and stores no new process-context field.

Regressions exercise denied signals followed by observed exit, denied signals
with surviving workers, an unrecorded active socket, wrong cgroup, changed MainPID
and an already exited handle. The first two new behavioral tests both fail against
the old `.80` Stop implementation. Final local focused checks passed with the
explicit Linux-only cold-start skip; actual Linux verification below has no skips.

Copilot jobs `8b53b6feb7df4ba09f543011257ed246` and
`12151230cfcf4b74b9e3338b0c267591` supplied socket/pidfd findings. Its later
other-privileged-actor advisory was independently scoped against root locks,
fresh source grants/claim slots and the trusted-root threat model. Focused
follow-up `1ab82f0ba1094a038a49a0b013585253`, packet
`aa6d051075a66015efefad1099853dfdd564d1a1608c49b1026c70cd57075152`,
found no concrete defect within that boundary. This does not claim protection
from a privileged actor bypassing operation locks or a compromised root.

## Corrected build acceptance

Candidate **`.83`**, `0.1.0~dev20261202.83`, 3,231,580 bytes / 827 payload files,
SHA-256 `b631e2f90a60148071277d5df58270f12b036a5ac4a0e282df437bc9e32e7bab`.
Source `hids-src-20261202T151435Z-ac37d8c7fcf5`, manifest
`113d0d7ffc9a0cb58d074e0d8542b2221d70fe8df890537b288fd7064df8e063`.
Passed **885 Python tests** and **17 dashboard phases**; build root
`/home/ivy/hids-reliability-build-20261202-p1/`, workflow
`ui83/run-20261202T151541Z-7cd995232e61/report.json`.

Native workflow passed all **28 phases** at
`native81/run-20261202T151007Z-e22c38dbbdfc/report.json`. The builder explicitly
verified byte equality of all required collector/workflow/native-test inputs
before reusing those compiled artifacts for `.83`. This does not relabel old
Python tests: the final Python/context/UI tests were run on the final source.
The first aggregate `.81` Python command failed because its private driver omitted
`HIDS_PROCESS_SENDER` and imposed a different test-fixture umask. Both harness
errors were corrected; the failed logs remain. Intermediate `.82` passed its
checks but was superseded by the worker-identity correction before VM installation.

Isolated fresh **18** / `.80`→`.83` upgrade **20** passed at
`/opt/hids-package-acceptance.p73qpif3/report.json` and
`/opt/hids-package-acceptance.9g_x9vse/report.json`, preserving Linux 2. The first
root staging attempt correctly failed the immutable snapshot-name guard; a new,
correctly named root-verified stage was used without weakening it. The isolated
VM's first local apt attempt failed internally with `--no-download` before
unpacking. The established local-package invocation then succeeded, preserving
all previous stored bytes/IDs/keys/choices and stopped sources.

The uninstrumented `.83` matrix passed all **ten scenarios / 39 scenario checks /
17 outer checks** at `/opt/hids-context-reliability.7wmywjqc/report.json`. All
controlled targets retained fork/exec/exit; the repeated case retained five exec
transitions. Normal Stop under CPU/I/O pressure, owned reader failure, shortened
grant expiry, ordinary no-context recovery and fresh-consent recovery passed.

| Owned workload | Eligible fork/exec events | Persisted samples | Executable observation states |
|---|---:|---:|---|
| Quiet child | 2 | 1 | 1 observed |
| Twelve rapid exits | 24 | 15 | 15 exited |
| Twelve held children in a burst | 24 | 23 | 20 observed / 3 skipped age |
| Same-PID repeated exec | 6 | 6 | 6 observed |
| CPU pressure | 2 | 2 | 2 observed |
| I/O pressure | 2 | 2 | 2 observed |
| After reader crash / expiry / ordinary recovery | 2 each | 0 each | No resampling |
| Fresh context consent | 2 | 2 | 2 observed |

Eligible events are not a claim that the producer emitted/admitted every request.
An outcome called `sampled` does not mean every field was observed: the rapid-exit
samples reported an exited executable. The burst's skipped-age records honestly
exceeded 250 ms; no lookup retry or field fabrication followed. Maximum observed
native sampling duration in the warm matrix was **3,680,606 ns**. The slice's cumulative peak reached
**17,031,168 bytes**, with no memory maximum/OOM/kill events. Slice peaks and CPU
counters persist across intervals; these are snapshots, not independent per-case
peaks or whole-product benchmarks. Stop counters include unrelated guest activity
and revocation boundaries and do not establish lossless capture.

The actual source/composed HTTPS trial subsequently passed **52 checks plus seven
real-browser assertions** at `/opt/hids-investigation-guest.l0vaw1yp/report.json`
using the ordinary packaged coordinator. Explicit reuse
of the unchanged nine-phase synthetic browser receipt is pinned in
`/home/ivy/hids-reliability-build-20261202-p1/browser-reuse83.json`: all 76 selected
API/frontend inputs and all three compiled frontends are byte-identical to `.80`.
The older synthetic receipt remains named as such, not relabelled `.83`.

The isolated VM then rebooted unassisted in **34.200 seconds**, preserving every
retained HIDS file hash (excluding transient SHM), exact package/keys/choices and
stopped services without collection authority. The requested full post-boot
repeat correctly refused its conservative test headroom guard before collection:
7,135 process rows / 1,139 context rows were already retained. No product cap was
increased and no history was deleted.

The test harness now accepts explicit fixed-name scenario subsets and reserves
512 rows per selected case plus one reserve interval, under the unchanged
10,000-row ceiling. The guard produces a terminal failed receipt with preservation
checks even before collection. This is test planning, not a guarantee against
arbitrary host traffic. Its separately pinned post-build worker SHA-256 is
`9407d129c3d6aaf6d5458cbdd8721ff12d4c269aed3a1d0ed762071238794014`;
product runtime inputs still match `.83` exactly.

The explicit post-boot **quiet** subset passed **17 outer / four scenario checks**
at `/opt/hids-context-reliability.uewm4med/report.json`, with two executable/UID
observations, fork/exec/exit retained and confirmed Stop. Maximum native duration
was 3,879,787 ns, slice peak 11,710,464 bytes, no memory maximum/OOM/kill events.
This is not a second full ten-case matrix. A separate expected full-matrix
headroom refusal passed its negative controller assertions at
`/opt/hids-context-reliability.84y58i44/report.json`: the raw result remains failed,
with no started source, no scenarios and every preservation check true.

Final private controller receipt
`/Users/aidenlee/Documents/ChatGPT/HIDS Project/lab-vms/reliability/acceptance83.json`
passed all **eight** checks. The exact package, normal entry, stopped units and
absent authority were verified before orderly poweroff. The test VM is retained
and stopped, with unchanged two CPUs/2 GiB/HVF/approved GIC workaround and no
display/sharing/clipboard/USB. Private allocated lab output is **5,300,641,792
bytes** (about 4.94 GiB), below 12 GiB. The `.83` installer is retained privately;
no original promotion, Mac global change, quota reset or purchase occurred.

Original Linux 2's independent 25-check proof passed at
`/opt/hids-final60.mx0q1170/report.json`, repeated after the final build/install
checks at `/opt/hids-final60.hctqwvcr/report.json`: `.60`, original records/keys/empty
v2/revision-26 choices and all 22 installers remain intact and sources/viewer stay
stopped. Before the Stop correction, all 234 selected runtime/UI/packaging inputs
hash-matched accepted `.80`; the later change above is limited to the optional
root coordinator and its regression tests. Priority 1's bounded measurement/fix
work is complete. Best-effort gaps, capacity, sustained/general-workload claims
and human acceptance remain explicit limitations. Prepare the per-step Git
checkpoint before beginning priority 2; no commit/push has occurred.


## Subsequent checkpoint publication

The owner approved the exact 119-file checkpoint. Commit
`8a5220ab8e77211f9d8a9e8ce02cff1c09f1d8aa` was pushed to
`extra-development` and its remote tip verified before priority 2 began; `main`
remained `d8f4e19b7e4ad9c4fcb6ccea088daa2c59f5d37c`. The preceding no-publication
statement describes the acceptance closeout before that later approval.
