# Installed SSH worker resource verification — `.47` and `.48`

This follow-up targets the actual accepted `.47` installation, independently of
the historical [`.41` five-minute receipt](ssh-watchpoint-sustained-load.md).
It changes only the test harness version pin. Production worker, rule, retained
fields, source/view scopes and resource limits remain unchanged. No new installer
or real-source collection is needed for this test-only follow-up.

## Fixed method and authority

The verified workflow runs 66 ordinary offline SSH checks, twenty installed-worker
invocations across two synthetic 100-record profiles, then 29 source-preservation
checks and the existing fixed 300-second competing-load campaign. Each profile
gets one initialization followed by explicit stable replay of its completed
binding. One matches the approved informational condition; the other uses large
valid fields and unsupported message grammar. Neither contains real journal
records or evaluates existing history.

The installed worker retains its separate `hids-ingest` identity, zero
capabilities/NoNewPrivs and 128-MiB/120-second/eight-task limits. A separate
DynamicUser load task has one CPU, 96 MiB, zero swap and two tasks, no network or
HIDS paths. Its active identity and cgroup limits are independently inspected.
The operation lock prevents concurrent normal HIDS source changes. Only generated
test units are stopped; fixtures/logs are retained privately.

Before execution, the controller checks exact backend/rule input sets and bytes
against installed code, the accepted fixed Audit archive plus strict live-prefix
guard, stopped product units and clean package verification. Final checks preserve
real source/derived bytes, choices, identities/keys and policy. A separate final
proof also verifies the complete accepted installed payload and all retained
Desktop installers. No package update, Mac/system/boot change or Git publication
is part of the experiment.

Test source: `hids-src-20261117T191637Z-40d388e6f9f7`, 565 files, manifest
`f93c1c29db35f396d3fd6c268a458fa07f909d7a7d70099b6d49d1edf4729139`.
Artifact remains `hids-development_0.1.0~dev20261117.47_arm64.deb`, SHA-256
`281949758a506d7a7fe50ec8907e9145541001bcbed1788046c24b709bd03799`.
The current documentation is newer than both immutable snapshots.

## Passing `.47` result

All campaign stages passed: **66 offline checks, 20 short installed-worker runs,
29 preservation checks and 100 five-minute installed-worker runs**. The campaign
took **300.882 seconds**, with 50 invocations per profile (one initialization and
49 explicit replays). Source bytes, logical results and bounded projections stayed
stable. Real state and stopped units were preserved; package verification stayed
clean. Workflow: `/opt/hids-resource47-run.lpv42kyd/report.json`; detailed sustained
receipt: `/opt/hids-ssh-resources.9_wy06x3/report.json`. The short resource scope
finished in 13.568 seconds, separate from the timed campaign.

| Measurement | match | max-fields |
| --- | ---: | ---: |
| First invocation, seconds | 0.2755 | 0.3453 |
| Replay wall range, seconds | 0.1367–0.7212 | 0.2491–0.6439 |
| Median wall time, seconds | 0.14395 | 0.25885 |
| Maximum worker CPU, seconds | 0.542905 | 0.509012 |
| Maximum cgroup memory, bytes | 18,083,840 | 36,331,520 |
| Largest retained derived store, bytes | 282,624 | 106,496 |
| Evaluations | 100 matched | 100 unable |

The background task consumed 277.236998 CPU seconds and peaked at 73,736,192
bytes, within its 96-MiB cap. Independent live inspection confirmed a non-root
DynamicUser, all five capability sets zero, NoNewPrivs and actual one-CPU/96-MiB/
zero-swap/two-task bounds: `pressure-observation.json` beside the detailed receipt.
Host remained kernel 7.0.0-42-generic / AArch64, four online CPUs and 9,624,208 KiB
reported RAM. These measured sample medians/ranges are not universal percentiles.

Restricted source-only Copilot review
`hids-copilot-review-3b2eebe4f8244b378f33c3dd3ea4b14a`, normalized packet
`0d6df238b4f019c8f0f896bbe77d0172dab738696918b7f8a2559be14f503a8d`,
flagged a deadline edge case outside ordinary replay. Independent reproduction
confirmed that an empty snapshot could complete after expiry during freeze.
The passing load campaign does not disprove this boundary defect. Follow-up work
adds transaction authority checks and targeted rollback/empty-snapshot regressions;
its separate artifact/acceptance receipt must pass before promotion. The reviewer
received selected source only, with no model tools/edits or real records/secrets.

Independent **19-check** post-campaign proof passed before the later `.48`
update: `/opt/hids-resource47-proof.w8sv7e1x/report.json`. The `.47` payload,
original data/keys/empty choices, all eighteen Desktop hashes and stopped units
were preserved. This remains historical `.47` evidence.

## Passing `.48` corrected-worker follow-up

After [the expiry correction](ssh-watchpoint-deadline.md), the installed `.48`
worker passed both named tiers again: twenty short invocations and **100 runs over
300.594 seconds** under the same controlled background profile. Every profile
retained stable source bytes/logical results and bounded views. These are new
corrected-worker measurements; the earlier `.47` results remain unchanged.

| Measurement | match | max-fields |
| --- | ---: | ---: |
| Invocations | 50 | 50 |
| First invocation, seconds | 0.2688 | 0.4096 |
| Replay wall range, seconds | 0.1397–0.4155 | 0.2591–0.7649 |
| Median wall time, seconds | 0.16355 | 0.30605 |
| Maximum worker CPU, seconds | 0.323374 | 0.669749 |
| Maximum cgroup memory, bytes | 17,977,344 | 36,249,600 |
| Largest retained derived store, bytes | 282,624 | 106,496 |

Background task: **277.111295 CPU seconds / 73,990,144 peak bytes**; independent
live UID/capability/NoNewPrivs and actual limit checks passed. Environment and caps
were unchanged from the `.47` run. All generated units ended stopped.

Installed workflow `/opt/hids-install48.5nlspi0b/report.json` passed status,
browser, resource and sustained stages. Detailed sustained report:
`/opt/hids-ssh-resources.u8vhwen6/report.json`, with separate independent
`pressure-observation.json`. Final preservation proof:
`/opt/hids-final48.ofnom6ua/report.json` (**19 checks**). It verifies the exact `.48`
installed payload, real history/keys/choices and absent authority, stopped units,
all nineteen Desktop installer hashes/current README and the accepted Audit guard.

`.48` artifact SHA-256:
`3a04462a91b14bc025f4d0365a051997ece4f80972efe5699adb21ad4ef902f2`;
source manifest:
`f6c19e20c5ab4aa7412e23d3bd6fb5283e1398614111cc1f9ed6c1f73115a526`.
Current `resources` and `sustained` harnesses explicitly pin installed `.48`.
These test-only follow-ups and selected-source reviews add no live collection,
retained source field, rule meaning or new access permission. Earlier `.41` /
`.47` measurements are scoped historical observations, not comparisons proving
an optimization or regression.

## Limits

This is bounded warm synthetic replay under one controlled CPU/memory load. It
measures the installed evaluator and frozen readers, not live collector/browser
resource use, cold-storage/WAL high-water behavior, representative SSH traffic,
hours-long monitoring, worst host contention or full release performance.
Engineering caps are safeguards, not new release thresholds. The direct fresh
Ubuntu install/browser/reboot gate has separately passed; human/screen-reader,
representative workload and original-VM default-boot gates remain open.
