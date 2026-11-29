# Bounded sustained SSH worker replay with competing CPU/memory load

Historical `.41` receipt retained below. [Current `.47` / `.48` follow-up](ssh-watchpoint-current-build-resources.md)
records the later installed artifacts; current named tiers explicitly pin `.48`.

This experiment leaves installed `.41`, runtime inputs, limits, scopes, rule
meaning and real history unchanged. It uses synthetic fixture stores only, no
journal reads/authentication attempts and no new product source or evaluation
authority. No OS logging/boot, Mac setting or package installation is included.

## Fixed experiment

The named `scripts/ssh_watchpoint_workflow.py sustained` scope runs 29 preservation
regressions followed by a 300-second Linux 2 installed-worker experiment. Each of
two profiles receives 150 seconds: a 100-match snapshot, then 100 large valid
entries with unsupported message grammar. The first invocation initializes its
private derived store; later invocations explicitly replay the completed same
binding about every three seconds. Each remains under the existing zero-capability
backend identity and 128 MiB / 120 seconds / eight-task isolation and bounds.

A separate transient DynamicUser service touches a 64-MiB byte array and computes
SHA-256 repeatedly. It is capped at one CPU (100% quota), 96 MiB, zero swap and two
tasks, hides HIDS paths, has no capabilities/network, and has a 480-second maximum
lifetime. These are experiment safeguards, not new product limits or release
performance targets. The controller holds the existing root operation lock and
records exact generated unit names; finally it stops only its test units.

Each worker completion checks process exit, cgroup peak/CPU accounting, source
hash stability, identical logical derived results, database integrity/quota,
frozen bounded projection, 32-result truncation and exact source links. Retained
fixture-store sizes are sampled after each run; this is not a transient WAL
high-water measurement. Source/reader setup is outside worker wall timings. The
first invocation includes an idle exited-worker CPU check. The background unit
must still be active and within its own cap at campaign end.

The owner-approved fixed archive and strict per-process live-prefix guard apply;
there is no archive fallback for an in-run live mutation/loss. Before/after real
configuration/source/derived/runtime hashes, choices, policy and stopped units
must match. Reports and fixtures stay private on Linux 2; nothing is deleted.

This is a five-minute, two-profile warm-cache lab replay under one controlled
background workload. It does not prove hours-long monitoring, cold storage,
representative traffic, native collector/browser resource use, universal
percentiles, maximum host contention or full release performance acceptance.

## Evidence

Final immutable source, actual measurements, reviewer disposition and preservation
receipts are recorded below after the experiment. No passing claim is made here
for an incomplete or failed run.

## Repeatable invocation

On the pinned Linux 2 lab with installed `.41` and all managed sources/viewer
stopped, use a manifest-verified source snapshot:

```sh
sudo python3 -I -B scripts/ssh_watchpoint_workflow.py sustained \
  --expected-manifest MANIFEST_SHA256 --output ROOT_PRIVATE_OUTPUT
```

The named scope is limited to five minutes and the fixed background-load profile;
it accepts no arbitrary user command, source path or product cap override. The
short `resources` tier remains a separate twenty-invocation mode, now version-
pinned to `.41` in that immutable test source. Neither tier changes the installed package.

## Passing receipt — November 16 local / November 17 UTC

Immutable test source `hids-src-20261117T030756Z-73340305f497`, **556 files**,
manifest `321c27ad877289770ca6bafc5f9e38dde2b85a701a73ded5d173a0a0525cc8e6`.
Installed `.41` source/package remains the earlier accepted snapshot, not this
new test checkout. The controller compared all backend/rule input sets and bytes
against the installed code before testing; installed payload was independently
verified afterward. No rebuild/reinstall or duplicate frontend acceptance was
needed for this test-only extension.

All stages passed:
`/opt/hids-ssh-sustained-run.d7_whrrr/report.json`. The ordinary named offline SSH
scope passed **66 checks**. The root named sustained scope passed **29 preservation
checks** plus the installed campaign:
`/opt/hids-ssh-sustained-run.d7_whrrr/workflow/run-20261117T024242Z-89034317106f/report.json`.
Detailed resource report: `/opt/hids-ssh-resources.kd8zqmps/report.json`.

Actual elapsed time **300.527 seconds**, **100 installed-worker runs**: each
profile ran once initially and **49 explicit replays**. Every projection and
source hash stayed stable through its profile. The VM environment remained
AArch64, four online vCPUs, 9,624,208 KiB reported RAM, kernel 7.0.0-42-generic.

| Observed metric | match | max-fields |
|---|---:|---:|
| Invocations | 50 | 50 |
| First invocation wall seconds | 0.2453 | 0.3578 |
| Replay wall-time range, seconds | 0.1310–0.3194 | 0.2383–1.0045 |
| Median wall seconds, all 50 samples | 0.1687 | 0.2979 |
| Maximum worker CPU seconds | 0.282438 | 0.709772 |
| Maximum cgroup peak bytes | 18,083,840 | 36,241,408 |
| Largest retained derived fixture store, bytes | 282,624 | 106,496 |
| Main database pages | 69 | 26 |
| Final evaluations / findings | 100 matched / 100 | 100 unable / 0 |
| Displayed finding pages | 20 / 12, explicitly truncated | 0 |

The highest worker memory peak is about **34.6 MiB**, below the unchanged 128-MiB
cap. All runs completed under the existing 120-second worker limit. These measured
ranges/medians describe this warm two-profile sample; they are not stable release
percentiles, performance targets or predictions for other machines.

The background service remained running at campaign end, accumulated
**276.866089 CPU seconds** and peaked at **73,478,144 bytes** (about 70.1 MiB), below
its 96-MiB cap. Accounted read/write I/O was zero. Its separate identity/cap proof
`/opt/hids-ssh-resources.kd8zqmps/pressure-observation.json` confirmed non-root
DynamicUser identity, all five capability sets zero, NoNewPrivs, 100% CPU quota,
96-MiB memory/zero-swap/two-task bounds. This establishes actual controlled load,
not maximum/representative host contention.

## Restricted review and independent preservation

Restricted source-only Copilot review
`hids-copilot-review-00a965a5d1394667a4d0cd54663f4a54`, packet
`c74b3dc5a11213b7fa7153dd90583336dde2daf51e389d3ecd066e67bc5ebc73`,
found no concrete defect in the supplied worker/store/reader stable-replay
invariants. It explicitly did not claim to verify external caps, the omitted
harness code, mutation guards or release performance. Actual process/cgroup and
preservation receipts provide those checks. No model tools/file edits, real
records, databases, credentials or private logs were supplied. The first request
`hids-copilot-review-e80d9f0e147f4dcc8a02af8bcd1a5d8a` failed before a model call
because of temporary DNS resolution failure. Host DNS then resolved; the same
restricted packet succeeded on one retry, without account/network-setting changes.

Independent **21-check final proof** passed:
`/opt/hids-sustained-proof.7r7xg9a_/report.json`. All 777 regular installed files and
one symlink match the accepted `.41` stage; package verification is clean. Artifact
SHA-256 remains `20a31bde8cc7855914d3ffe4997c96f4ca76d6d874224e5bfc84e30110bee83e`.
All seventeen Desktop installers still match their retained checksum list. The
original 396 HIDS/policy files/rules, accepted archive and strict live test
interval are preserved; the separately documented old raw-prefix loss remains a
failure. Configuration, keys, empty v2/revision-26 choices and real source/derived
bytes match the pre-run state. Ten real SSH records/nine activations/zero authority,
two evaluations/one finding and the eight older unevaluated records are unchanged.

All product source/evaluator/viewer and generated transient units are stopped;
no source/rule authority, permanent reader groups or temporary browser profiles
were added. The experiment leaves only private synthetic fixtures/reports and
new test/documentation source. No commit/push, deletion, Mac system, OS logging,
boot, package, new collection or real-history evaluation change occurred.
The current handoff documentation is newer than the immutable test snapshot.

The [default-boot VM prerequisite](ssh-watchpoint-reboot.md), human/assistive-
technology trials, representative actual-source fixtures, fresh full-VM release,
cold storage and hours-long/other-contention/resource gates remain open.
