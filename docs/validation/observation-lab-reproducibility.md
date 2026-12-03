# Observation lab reproducibility

December 3, 2026. Priority 3 of the
[current plan](../implementation/product-utility-roadmap.md#current-limitation-priorities).
Priority 2 checkpoint `d3122315d74eeb7356cde55f547d2ae56ef162d9` was owner-approved,
committed, pushed and remotely verified on `extra-development` before this work;
`main` remains `d8f4e19b7e4ad9c4fcb6ccea088daa2c59f5d37c`.

## Delivered scope and inputs

The [casebook recipe](../../packaging/OBSERVATION_LAB.md),
[closed scenario pack](../../packaging/observation-scenarios.json) and
[metadata-only planner](../../packaging/observation_lab.py) make the existing
Ubuntu ARM64 lab steps explicit. Preparation verifies source inventories, artifact
hashes, embedded build provenance, dependencies, fixture, browser worker and exact
compiled asset inventory, then writes a new private casebook. Verification
regenerates and compares the whole plan, including fixed case-to-driver mappings.
It does not execute cases, connect to a VM, install packages, authorize a source,
modify existing permissions or use Git. Package inspection runs only the fixed
metadata reader, with 20-second/64-MiB/4096-member ceilings and no filesystem
extraction or maintainer scripts. A verified plan is not a passing receipt.

Final source **`hids-src-20261203T091016Z-a72fe8ce9ef3`**, **672 files**, manifest
**`19370ff4aa0fbe23b7a511f72fb5a2b6b4d0c8dd27b87abe321f2e42cf7671e8`**.
All **248 existing product/build inputs** under API, engine, shared, rules,
collector, frontend and packaging match accepted `.85` source exactly. The only
new files in those directories are this lab tool, its pack and its recipe.
No new artifact/runtime behavior is needed. `.85` remains
`0.1.0~dev20261203.85`, SHA-256
`dff41ea2cc28dd640884cf795e4e34ebc139bedd964868495740b96c55c08323`;
artifact-source manifest
`7b7b60891825c7a06a83f44336abcd6de682844f6d349c27fe2bf79af0c90acb`.
The `.84` upgrade input stays
`f55632f9e40f64d11ea85be987b1268bb53a4e4307d024dd1a0836edf6f5be9b`.
Build provenance is read from the pinned package and must equal the supplied
installed `BUILD_INPUTS.json`, including exact runtime versions/source/frontend lock.
A self-digest inside an archive is not required or invented.

The controlled fixture was freshly compiled by ordinary `ivy` on Linux2 with
its existing **c++ (Ubuntu 15.2.0-16ubuntu1) 15.2.0**, C++20/O2 and
Wall/Wextra/Wpedantic/Werror. Compiler/setup changed neither the installed product
nor OS policy. The capture guest has no compiler; the documented builder-to-guest
fixture transfer is explicit rather than an undeclared install. Fixture source
`collector/research/context_reliability_fixture.cpp` SHA-256
`5a67301cfa81a9b474882dbe21bfbc8b4c10de1da77f147c2f9af237ece6b859`,
binary **`ea42b53152d32c9429fc86c3fbd778efbdfe72c24241874bb214e919a9fc3068`**.
Its source matches the final snapshot; older binary/receipts remain retained.

## Review, regressions and retained failed attempt

**18 targeted planner/archive regressions** passed locally and as the ordinary
Ubuntu build user against the final snapshot. They cover independent pins,
source additions/deletions/tamper, asset drift, changed commands despite a newly
hashed plan, scenario remapping, provenance mismatch, dependencies, symlinks,
duplicate JSON keys, private output/no overwrite, output outside source trees,
regular unique embedded metadata and a 4097-empty-member archive that remains
below the byte cap but must fail the separate member cap.

Restricted no-tools Copilot reviews identified the driver-mapping gap, raised
package/provenance binding and identified unbounded archive-member bookkeeping.
The mapping is now exact, external metadata must match the embedded copy of the
pinned package, and streaming inspection stops at 4096 members. Independent tests
and actual casebook preparation verify these fixes; no model tools, records,
credentials or publication authority were delegated. Review jobs/packet digests:

- `9adcf5149127461dbf389eda03ffcb2c` /
  `84119079c0dae8e6a737c487fbbe06e0e2a333d9a64c43d11179f403227c1c5e`.
- `be20391d1e4944bda8b064a1624d86bb` /
  `2ccccf4efd4067aabcd75afb102f3070048afd1f16f9059582cb8c58357add2d`.
- `258b6c260e18440594e50fe63c4d6239` /
  `6ff3a76bbd25b6bf881c34854a2729edb4897ad069947d0d384ec1941ffcc544`.

An initial five-case plan incorrectly placed the existing isolated installation
case in the capture guest. The installation driver's unchanged **original Linux2
UUID guard refused before creating an installation work directory**, modifying
package state or starting collection. Preserve the failed controller at
`/opt/hids-ce3a-receipts/repro-06b3c258aeee42f69de8f9754fa88d79/cases-report.json`
and its `fresh-install.stderr`. The corrected pack generates **only three capture
cases** and records fresh/upgrade as separate original-host namespace gates. Both
UUID guards remain unchanged; no test identity was spoofed or guard weakened.
The initial plan is failed evidence, not an accepted alternate recipe.

## Actual recipe exercise

The accepted casebook is private at
`/opt/hids-ce3a-receipts/repro-final-47b85fc0f2cd42119972c4715133f518/casebook/plan.json`,
SHA-256 **`02547c1b042fbce9a5b3936456affd2e1a46563bb293d6067c284a4357acff7a`**.
It was prepared from the final immutable source, with embedded artifact metadata
checked by the real dpkg reader and cached compiled assets compared to installed
`.85` assets. Each named argv array was independently reverified before execution;
no shell `eval`, automatic retry, driver substitution or full-matrix fallback ran.

The exact environment was **Ubuntu 26.04.1 LTS / aarch64 / Python3.14.4 /
Linux7.0.0-44-generic**. The kernel was installed by Ubuntu's pre-existing updater
before priority2 closeout and became active on this authorized lab boot. No HIDS
kernel, boot, logging, PAM or update-policy setting changed. A private environment
manifest records systemd259.9-0ubuntu0.1, dpkg1.23.7ubuntu1,
util-linux2.41.3-3ubuntu2.2, libc6 2.43-2ubuntu2.7,
libstdc++6 16-20260322-1ubuntu1, AppArmor5.0.2-0ubuntu1~26.04.1 and
libnss3-tools2:3.120-1ubuntu2.2. Runtime dependency versions/file hashes and
frontend/browser inputs remain pinned separately. This is an environment record,
not a claim of byte-identical builds or compatibility on another machine.

- **Fresh18 / `.84`→`.85` upgrade20** passed in Linux2's existing copy-on-write
  PID/mount/network namespace roots, with host preservation true. Final-source
  stage `/opt/hids-repro-install.p4et8yfg`; reports
  `/opt/hids-package-acceptance.ohm51a_q/report.json` and
  `/opt/hids-package-acceptance.lkob9sww/report.json`. These did not replace `.60`
  or activate its sources. Synthetic crash/downgrade/identity fixtures are confined
  to the isolated installation roots.
- **Quiet controlled future interval:**
  `/opt/hids-context-reliability.6tjkit42/report.json` passed all **17 outer /
  four scenario checks**. Initial retained counts were process7190/context1154,
  within the unchanged conservative planning reserve. One owned target produced
  **three lifecycle records** (fork/exec/exit), two requested actions and **two
  retained samples**, with executable/real UID/effective UID observed in both.
  Queue-to-sample delays were about4.64–8.31ms; native sampling about0.213–0.451ms.
  Optional peak memory was12,935,168bytes, zero OOM/kills and unchanged
  `cpu.max=1000 2000`/128MiB/eight-task limits. Interval counters also retain one
  bounded failure/revocation outcome; this is not a lossless or general-load claim.
  All prior rows/identity/keys/choice bytes and logging/PAM policy were preserved;
  only the expected new choice revision/controlled interval was added. Confirmed
  Stop removed authority/sockets. No old event was resampled.
- **Retained views:** `/opt/hids-observation-installed.8892i3mn/report.json` passed
  **ten outer checks / investigation10 / context9 browser assertions** on the new
  controlled record. It used fresh grants, ordinary sandboxed real HTTPS browsers,
  private leaf trust, keyboard/Back/logout, sampled contrast and 375/320-pixel
  200-percent layouts. It performs no collection/live PID lookup; data/keys/source
  choices/prior view archives and policy stayed exact, with only fresh view archives
  added. Viewer/source cleanup and temporary-policy removal passed.
- **Synthetic unknown/failure states:** all **nine phases / four preservation
  checks** passed at
  `/opt/hids-ce3a-receipts/browser-synthetic.iqeysys4/report.json`. Missing and
  mismatched request links, unavailable fields/context, hostile bytes, late
  responses and logout remain synthetic evidence, not fabricated native activity.

The case controller's three cases all exited zero at
`/opt/hids-ce3a-receipts/repro-final-47b85fc0f2cd42119972c4715133f518/cases-report.json`.
Final seven guest checks passed in the same directory's `final-report.json`:
exact `.85`, all cases passed, all units inactive, no context grants/sockets,
process START grant, one-use markers or optional process-view mount.

## Preservation, reuse and remaining limits

Original Linux2 independently passed **all25 checks** at
`/opt/hids-final60.z8370918/report.json`: exact `.60`, real records/keys, empty
v2/revision26 choices and all22 Desktop installers remain intact. No original
context activation or experimental promotion occurred. The isolated acceptance
VM was orderly powered off and verified **stopped/retained**; original Linux2
stayed **started**. Approved two CPUs/2GiB/HVF/GIC workaround/no sharing remains.
Private allocated lab output measured **6,287,282,176 bytes (about5.86GiB)**,
within12GiB. No history or VM was deleted, and no Mac-global setting/software,
credential configuration, quota reset or purchase changed.

Existing 885 Python/17 dashboard/28 native build receipts remain explicitly pinned
to the accepted `.85`/unchanged native inputs; they were not rerun or relabelled.
This step reran affected planner tests and exercised each documented lab gate.
Canonical product/tool/test bytes are checked against the final tested source;
later handoff/evidence edits are documentation only.

Priority3's supported-lab scope is complete. A small controlled positive sample,
retained read-only views and synthetic unavailable cases are reproducible from
pinned lab inputs. Finite history/headroom, optional timing/resource refusals,
missing calendar activity time and unverified actor association remain. There is
no turnkey VM installer, public artifact, other-platform promise, human rehearsal
or screen-reader/production acceptance. Obtain the next exact commit/push approval
on `extra-development` before priority4 portfolio preparation; this checkpoint is
not yet committed or pushed.


## Subsequent checkpoint publication

The owner approved the exact11-file checkpoint. Commit
`59b796928bf1a854ba76842b86f2f3bb13cf1957` was pushed and remotely verified on
`extra-development` before priority4 began; `main` remained `d8f4e19`. Earlier
checkpoint-pending wording describes acceptance before that subsequent approval.
