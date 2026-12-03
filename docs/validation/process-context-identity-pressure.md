# Process context identity and pressure research

December 1, 2026. Continuation of the [first research checkpoint](process-context-expansion-research.md)
on `extra-development`. The [foundation decision packet](../implementation/process-context-foundation-review.md)
is a proposal; no product field, worker, database, permission or view was installed.

## Executed source and receipts

Final anchored source snapshot `hids-src-20261201T111002Z-3f0291ee076a`, manifest
`f4c4ab7a8c5b3a0b2d75b1779bd83aab94153916d488968e6dedff9cf00c185b`.
Private driver `/opt/hids-context-phase2-source.ou66scfx/`.
Linux 2 remains on `7.0.0-44-generic`; strict C++20/pthread/O2/Wall/Wextra/Werror
compilation passed. No VM reboot or logging configuration change was made.

| Input | SHA-256 |
| --- | --- |
| `collector/research/context_expansion_probe.cpp` | `c2142c2a0e54dc3bf228c7acaae0aa3b1c1066832427380df1ffe2859e0026d9` |
| `collector/research/context_binding_model.hpp` | `9aba46b41d39c331f641fc6fffd1a8e7db7bd9f3804d898da5e74e48108253b1` |
| `tests/integration/context_expansion_ubuntu.py` | `25f1490dc521059a82934a5cce6b636dc50c66a6d597f374bc92513963679155` |
| Compiled native probe | `8b4c1511d2c184b167d7eec34f2e671d66fb88b8e45e5e88d4dc9948d65b68ac` |

Final normal acceptance passed all **21** checks:
`/opt/hids-context-expansion.nbixe1kr/report.json`.
The controller also retained two deliberately failed runs:

- Ordinary cross-account fixture fault: **18** applicable checks passed,
  `/opt/hids-context-expansion.jshtny78/report.json`.
- Root-owned credential-fixture fault: **19** applicable checks passed,
  `/opt/hids-context-expansion.d0peuwh8/report.json`.

Both fault receipts remain **failed**, exit 1, with intentional RuntimeError and
empty cleanup-error lists. They demonstrate cleanup, not successful full research
runs. Normal and failure paths stopped research/product services and preserved
configuration, keys, choices, retained records, fixed Audit baseline and policy.
Earlier successful continuation receipts `.9lzql02h` and `.8pl3vb95` remain private
intermediate evidence; final hashes/counts above do not relabel them.
The pre-anchor normal/fault receipts `.l0ygnry6`/`.apk2b2tz`/`.ewaq4spk`
also remain intact and are superseded only by the new explicitly pinned runs.
Independent readback verified the final normal result, both exact injection flags,
intentional RuntimeErrors, all applicable checks and empty cleanup-error lists.
Afterward all 25 independent installed/preservation checks passed at
`/opt/hids-final60.gjgyli0q/report.json`: exact `.60` payload, original records/
keys/choices/logging baseline, all 22 installers and stopped services/no authority.

## What the cases establish

| Case | Actual observation and limit |
| --- | --- |
| Existing parsing and owned sampling | The original 21 offline checks and three 1,000-observation owned-child runs still passed |
| Nonleader exec | A controlled worker had a different TID before exec; after self exec the process TGID and sampled start ticks were retained. No cn_proc event was captured by this experiment |
| Parent exit/reparenting | A controlled descendant was adopted/reaped by the probe acting as a subreaper; its parent changed while start ticks stayed the same. Subreaper configuration affected only the test process |
| Credential transition | A root-controller-created fixture dropped its own real/effective/saved UID/GID to the test nobody account. The zero-capability observer read the expected UID before and after; executable access remained denied. No account/group configuration or observer privilege changed |
| Reuse/delay model | Twelve synthetic examples distinguish endpoint sample consistency from historical event association, including replacement before lookup and indistinguishable endpoint/ABA cases. This is a deliberately conservative research model, not a production identity algorithm or forced real PID reuse |
| Byte limits | A controlled anonymous memory file exceeded a 4,096-byte cap and was refused; the exact 4,097-byte cap accepted its full controlled contents |
| Allocation/FD failures | An injected allocation failure exercised exception cleanup; the lowest available descriptor was reusable afterward. Invalid FD and actual per-process FD exhaustion were refused; descriptor limit and successful self-read recovered |
| Cancellation | An uncooperative reader of a controlled empty pipe did not finish when a cancellation flag was set. Closing the owned writer released it and the thread joined. No actual procfs stall or uninterruptible-kernel deadline was tested |

Native reads are confined to self and explicitly created descendants. The root
controller's two other-account fixtures are read only by the original exact-PID
probe. The credential fixture starts with root only to drop its own credentials;
it is not a privileged data reader, installed helper or product service. Test
output contains outcomes/timings rather than paths, UIDs, PIDs or source payloads.

The model's always-unverified event association is a **policy restriction**, not
empirical proof that PID reuse or ABA can be detected. Equal endpoints may conceal
intervening changes. The live nonleader and parent cases are separate OS evidence.

## Bounded synthetic pressure

A paced synthetic producer submits 1,000 numeric lifecycle items into a 256-slot
single-producer/single-consumer queue. A separate 32-slot queue feeds optional
sampling of one owned fixture. The sample worker is deliberately delayed 2 ms
per completed sample. Nothing subscribes to a real event source or writes a store.

| Final normal run | Context disabled | Context enabled |
| --- | ---: | ---: |
| Synthetic lifecycle processed / rejected | 1,000 / 0 | 1,000 / 0 |
| Optional sample completed / rejected | 0 / 0 | 119 / 881 |
| Wall time, microseconds | 196,685 | 272,622 |
| Process/thread CPU time, microseconds | 200,824 | 200,635 |

All requests were accounted for; sampler overload was explicit. Enabled wall time
includes draining admitted samples after the producer finished. An earlier variant
unnecessarily spun an idle sampler in disabled mode; its CPU comparison is not
reused. The final disabled sampler exits immediately. Lifecycle waiting still uses
research spin/yield loops; these numbers do not justify a product polling design.

This experiment supports separating optional work and accounting for refusals.
It does **not** establish production event rate, real netlink loss behavior, IPC/
SQLite latency, cold-cache overhead, worst-case read latency or release budgets.
The anchored warm 1,000-observation loops took 10,530 / 9,295 / 8,972 microseconds;
they remain a warm controlled-read measurement only. Actual implementation must
use bounded event-driven waits and repeat pressure tests with real IPC/storage.

## Review and decision consequence

An earlier restricted Copilot review covered the pre-anchor native probe/model,
tools disabled and zero reported edits. Job `hids-copilot-review-9b6cba3fdce24ef9830a0d79b8e592d5`,
packet `56a3daab0a518f0eee2ebc1f113ecad67924485fcc61cc7e042a8a3acb8d46a0`;
no concrete safety/correctness defect was reported. Python controller source stays
outside its packet-prefix allowance and was independently inspected, syntax
checked, and exercised through normal and both intentional failure paths.

The combined design/source review
`hids-copilot-review-69f9d14bcb0a44abac9060def62c9083`, packet
`9e667ec59d3352e825e2a6f7db9c41ec6bba6cc4db158b663595358e77fbfa55`,
recommended held-directory reads throughout and more concrete revocation/capacity
semantics. The old owned fixtures stayed alive/unreaped until their reads ended;
no recycled-process read was observed. The research was nevertheless changed to
use `openat`/`readlinkat` consistently beneath held descriptors, including the
nonleader and pressure cases, and all final receipts above were rerun.

The proposal now explicitly revokes current generations rather than trusting old
connected FDs, specifies exit confirmation and UNCONFIRMED/Unknown Stop outcomes,
charges all store files/WAL capacity, and distinguishes pending reservations,
committed samples and volatile failure counters. Pending slots are reserved before
work; a durable-success acknowledgment occurs only after commit. This preserves
bounded admission rather than blindly delaying every reservation until insertion.

Final follow-up `hids-copilot-review-619b601357044fec9df8e0d57bceab73`, packet
`f967bc023af88468577ff746e79b9ec251cd363f488b16be45f9f0ca585c9e9c`,
reported no concrete fixture/model defect and acknowledged the anchored reads.
It explicitly noted that the proposal is unimplemented: this is not approval or
implementation-level acceptance of the future context services. All reviews used
tools disabled and reported zero edits; no native records or credentials were sent.

The bounded research is now sufficient to bring the proposed **data and process-
isolation decision** to the owner. It does not complete product CE-2 or establish
general process identity. The recommendation is default-off later observations,
separate unprivileged optional workers/store and a fresh scoped view. Reader stalls
must not block lifecycle delivery; Stop must not falsely confirm while workers live.
No new privileged reader or detector is proposed.

Implementation gates still include actual IPC/storage under pressure, deadline/
Stop fault injection, cold/varied field availability, consent/scope refusal,
installation/recovery and preservation. CE-3 relationships and CE-4 additional
fields remain separately reviewed work, not consequences of a passing fixture.

Primary references used to design the controlled cases:
[exec semantics](https://man7.org/linux/man-pages/man2/execve.2.html),
[subreaper behavior](https://man7.org/linux/man-pages/man2/PR_SET_CHILD_SUBREAPER.2const.html),
and [credential changes](https://man7.org/linux/man-pages/man2/setresuid.2.html).
Reference behavior is distinct from the actual measurements above.
