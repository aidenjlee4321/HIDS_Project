# Process context expansion research checkpoint

December 1, 2026. First implementation increment of the
[expanded context roadmap](../implementation/process-context-expansion-plan.md),
on `extra-development`. **Fixture-only research**, not product context collection
or completion of CE-1/2. Installed `.60` and its source/access contracts are unchanged.

Later continuation: [nonleader exec, credentials, reparenting, model, IO faults and pressure](process-context-identity-pressure.md).
The counts, hashes and open experiments below describe this first checkpoint.

## Implemented harness

`collector/research/context_expansion_probe.cpp` adds strict bounded stat/UID
parsing, offline malformed-input cases and controlled lifetime/access experiments.
It reads only self and its direct child. It never subscribes to cn_proc, scans
processes, reads arguments/environment or writes product state. Output contains
fixed outcomes and timings, not executable text, raw identifiers or native metadata.

`tests/integration/context_expansion_ubuntu.py` verifies an immutable source
snapshot and the fixed Linux 2 identity, locks the research run, compiles strictly
and runs the probe under the existing `hids-process` identity. Services have zero
capabilities, no additional groups, NoNewPrivileges, private temporary/device
namespaces, filesystem restrictions and 128 MiB/8-task/20-second limits. The old
probe supplies the cross-account case against one root-controller-created fixture.
No source, privilege, package, OS logging or Mac setting changes are made.

Every teardown action and preservation guard runs independently even if another
fails. The controller can inject an intentional error while its cross-account
fixture is alive to verify failure cleanup. Failed receipts are retained.

## Pinned executed source

Snapshot `hids-src-20261201T105034Z-de86c0fba564`, manifest
`78ea4ce81efe0bee5065b8bb57c954e6da78e8b10b2ba8923e81a63a6b6914a4`.
Native source SHA-256:
`55b976caeb1da133a433679a6084a34f775c4145adb9012a3fc3b46716215106`.
Native binary SHA-256:
`39119f6481b4373286ff0bd17221fa763cfcfd3ff901d289749883a2e1f9dfcf`.
Linux 2 was on `7.0.0-44-generic`; compiler flags were C++20, pthread, O2,
Wall/Wextra/Werror. No reboot was initiated.

| Check | Observed result |
| --- | --- |
| Offline parser/counterexample group | 21 checks passed: malformed/overflow/truncated/NUL/duplicate UID metadata, difficult task names, and simple start-identity counterexamples |
| Owned child sampling | Three runs of 1,000 bounded stat/UID/executable observations passed |
| Dumpability transition | Same-UID child executable access became denied; UID data remained readable; restoring the fixture's dumpability restored executable access |
| Repeated exec | Controlled self re-exec and then a different executable retained start ticks; a start witness is not an executable-at-event-time witness |
| Quick voluntary exit | Anchored proc descriptor refused executable access after reaping; no numeric PID lookup was made after reap |
| Thread leader exit | Executable became unavailable while a controlled worker kept the process alive; process pidfd did not yet report full exit |
| Other-UID fixture | Executable denied; UID line and start ticks readable under the intended collector role |
| Normal controller | All 13 checks passed; `/opt/hids-context-expansion.0opw_3uu/report.json` |
| Intentional failure | Receipt remains **failed**, exit 1 as intended; its 12 applicable checks all passed, fixture reaped and cleanup errors empty. `/opt/hids-context-expansion.ynjyt4oi/report.json` |
| Independent installed preservation | All 25 checks passed after both experiments. `/opt/hids-final60.bntx_ppe/report.json` |

The intentional failure is a cleanup test, not a passing full research run or a
product crash. An independent readback verified its injection marker, RuntimeError,
failed result, all applicable checks and empty cleanup errors. Earlier successful
incremental receipts remain `/opt/hids-context-expansion.pz98zcq7/report.json`
and `/opt/hids-context-expansion.o3b1qq06/report.json`; they are not relabelled as
the final source run. Private final driver logs: `/opt/hids-context-source.isaf5v_0/`.

Final normal sampling loops took **10,169 / 9,153 / 9,140 microseconds** for
1,000 repeated observations each. These are warm reads of one deliberately
long-lived owned child. They do not measure netlink capture overhead, queue
contention, cold cross-account sampling or a sustainable event rate. Reported
18,520 KiB process peak RSS includes the test process lifetime; it is not an
incremental context-memory measurement or a product memory benchmark.

## Copilot review and preservation

Restricted Copilot reviewed the final native source with tools disabled and zero
reported edits. Job `hids-copilot-review-085a934482c8405fb21a4e6e5f9d0868`, packet
`a8e25d1c7f441d275bf76ec470ae98fe48227e2dcfb07f854350aaa4dc82bbad`;
no concrete defect was reported. The packet guard excludes the `tests/` prefix;
the Python controller was independently inspected, syntax checked and exercised
by normal and deliberate-failure runs. The guard was not broadened or bypassed.
An initial two-file packet was refused locally before any model request; only
the permitted native source was subsequently submitted. No fixture metadata,
records or credentials were supplied to Copilot.

The installed-payload check still pins 789 regular files and one symlink to `.60`.
All original records, keys, empty v2/revision-26 choices, Audit policy/baseline and
22 Desktop installers are intact. Sources, evaluator, viewer and research services
are stopped; no reusable source/rule authority is present. Historical native/full
VM `.47`, resource `.48` and live SSH `.59` receipts retain their original versions.

## What remains before the implementation contract

- Exercise actual nonleader exec, controlled credential changes and parent
  exit/reparenting; leader exit alone does not cover those semantics.
- Add deterministic delayed-event/reused-PID association fixtures. Current start
  counterexamples do not demonstrate an event-binding algorithm or real PID reuse.
- Measure cold reads, denied/oversized reads, cancellation, descriptor/allocation
  faults and synthetic lifecycle pressure with sampling enabled versus disabled.
- Research bounded service/namespace/credential fields without adding production
  reads or changing privileges. Prepare CE-3 identity requirements alongside CE-2.
- Use those results to propose the exact R-04 fields, consent, representation,
  storage/view versions, budgets and unavailable/ambiguous behavior for approval.

The results support richer **sampled observations with explicit limitations**.
They do not establish authoritative historical executable/user identity, complete
process relationships or general cross-account executable availability. No new
production field, detector, access scope, installer, commit or push is included.
