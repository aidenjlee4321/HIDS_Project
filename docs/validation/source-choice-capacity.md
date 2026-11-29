# Source-choice capacity and interrupted-write recovery

November 14, 2026 (Pacific). The owner directed continued work after `.20`.
The [bounded capacity contract](../implementation/source-choice-capacity.md)
extends the existing immutable-file design without changing collection consent,
source fields, browser permissions, automatic restart or deletion policy.

## Delivered behavior

Installed development `.21` permits **1,024 immutable choice revisions**, preserving
all existing files. Version 1 remains revisions 0–16; separately confirmed revisions
17–1,024 use version 2 in choices/ownership metadata. Installation/read-only checks
do not rewrite old records. Older readers reject extended records; package
downgrades remain refused. Actual Linux 2 choices remain empty at **revision 8,
version 1**. No real choice was appended merely to demonstrate the extension.

Reads are incremental and bounded to 1,040 entries / 4,259,840 file bytes: 1,024
revisions plus 16 interrupted files, each at most 4 KiB. Pending capacity is checked
before creating another stage. Safe pre-chown/post-chmod interruption states remain
readable and non-authoritative. Full valid history/pending capacity still allows
scoped Stop; exhaustion never deletes or recycles a revision.

The menu's **6**, or root `hids-sources archive-pending`, requires inactive managed
components, no held/unconfirmed ownership and explicit `ARCHIVE`. It moves only
validated interrupted choice files to a same-filesystem private root archive,
preserving contents/inodes/modes/groups, a synced manifest and the unchanged
published prefix. There are 16 archive slots, with no automatic pruning. Interrupted
archival preserves each file in the active directory or private archive. Source
activity is reassessed after confirmation; recovery cannot initialize a source.

Ownership and status publication now each use one validated reusable scratch slot,
not an unbounded series of random files. Old random stages remain untouched.
Unsafe identities/types/modes/links/sizes fail before truncation. No torn contents
are promoted; complete replacement/synchronization is required. Dangling ownership
or status paths fail closed. An unavailable Audit backend cannot be reported as a
verified Stop; matching source/activation/generation, revocation and reader
disconnection are required before scoped unit cleanup.

## Copilot review and fixes

All reviews used one auto-selected `gpt-6-luna` request each, no tools or applied
changes. Packets contained only inspected source, not records, private status
samples, passwords, keys or credentials.

| Job | Packet SHA-256 | Result/action |
|---|---|---|
| `hids-copilot-review-ddf3a1ef22d841a59856b967dc26a12a` | `bed06febafca7581f004d801f06bc1519abb6859dec629f7cce6ded29f569b0b` | Found unbounded ownership stages; replaced with one validated scratch slot |
| `hids-copilot-review-9fc8515a0efe4fddbcba9720509d1b05` | `6729e4ef50dcafcf63d4c670a40f9f673cb21ce29fc0b12fe7a9a610641c186f` | FIFO opening was independently fixed with nonblock flags; added dangling-journal refusal |
| `hids-copilot-review-223524926be644fa80164dcbeba24b98` | `842272156a75cf60b2c28c5f897a264dae7dc0ce3a010e3d8a34b8ce3ff1f8f4` | Added explicit non-deleting pending recovery; bounded status staging |
| `hids-copilot-review-c886c157a2684a0fb3edb4c841749425` | `fbdb579bb42a09af53ab390500548561cceb5cb42b4187b8cfac6c273f5e3712` | Added explicit status lstat guard; existing resolve guard already rejected dangling links |
| `hids-copilot-review-a63e4444966e4ee78aa1850aed182db2` | `9af7a6fb59f26ad469d9246b4b11627436570187bf4e6b75beed0dec518243a8` | Found inactive Audit Stop truthfulness issue; require verified revocation |
| `hids-copilot-review-0b77d23c415f4d2aa0724e01d2e8814e` | `cb68b7c5998876afee122f00e7272ceed7ec5b68cf408e940eb99e8822bff7c0` | No concrete defect in scoped final Audit Stop correction |

Follow-ups were scoped to applied changes; these reviews are not a claim of a
complete product security audit. The additional recovery/Stop fixes preserve the
existing fail-closed design rather than silently changing source/rule meanings.

## Final executable evidence

Immutable source: `hids-src-20261115T041802Z-70285dfdb6c0`, 476 files.
Manifest: `fe4c713be75f38009f6c7f3e1f28446f3884738c3ae4b434951adf942bfaaf22`.
The UTC snapshot ID and Pacific document date are deliberately distinct.

All 13 named workflow phases passed without skips: **258 Python tests, 40 client
tests, 13 HTTPS assertions, TypeScript and three frontend builds**.
Report: `/home/ivy/hids-copilot-build.uwa242qg/capacity-install-checks/run-20261115T033748Z-4567eca2c7d2/report.json`.
New cases cover version/type bounds, legacy bytes, full padded history, pending
admission/modes, ownership recovery, dangling paths, source consent, full-store Stop,
extended drafts, archive interruption/capacity/idle/cancellation and Audit Stop.
Relevant local standard-library groups also passed; no Mac dependency was installed.

The root fixture harness is `tests/integration/setup_capacity_ubuntu.py`. Final
installed-code run: **all 24 checks passed** at
`/opt/hids-choice-capacity.r_sflu90/report.json`.
It requires the fixed VM UUID, verified source, stopped services and installed
capacity-code match. Every write is inside a new private fixture tree. Production
choices/configuration/keys/process bytes and original M3/M4/logging are compared
before/after. No native event or source-control action is used for fixture setup.

The run performs **57 actual SIGKILL cases**: seven choice-publication boundaries,
five ownership boundaries plus 20 repeated ownership interruptions, five status
boundaries plus 20 repeated status interruptions. It verifies old-or-new complete
publication, readable retry, bounded scratch counts, unchanged old choices and
unmodified legacy temporary contents. These are process-crash tests, not new
whole-VM power-loss or reboot acceptance.

Full padded fixture: 1,040 files / 4,259,840 bytes. Installed median full scan was
**0.0602 seconds**; full-history status capture was **0.1642 seconds**, below its
four-second producer bound. These are measurements on Linux 2, not release CPU/
latency guarantees. A full history exercised real ownership-v2 writes and the
manager's Stop path through a synthetic Stop-only adapter; no real source started.
Private Root archival preserved every pending inode/byte and restored write room;
older selection readers rejected v2; real root dangling paths were left intact.

Fresh `.21` install/reinstall: all 18 checks passed, host preserved:
`/opt/hids-package-acceptance.wpp7c5id/report.json`.
`.20`→`.21` upgrade/reinstall/downgrade refusal: all 20 checks passed, host preserved:
`/opt/hids-package-acceptance.3uc7274l/report.json`.
Existing configuration SIGKILL/retry, identities, no grant/collection and package
runtime/TLS checks remain included. Native/dependency code was unchanged and reused
only after existing recipe/source/binary/provenance verification.

The normal stopped install then passed all **25** actual status/history access,
expiry/restart, private-file/namespace and failure-independence checks:
`/opt/hids-status-install.tf5byxfl/report.json`.
The actual ordinary-user/sudo menu passed all **16** checks, including recovery's
empty/no-mutation branch and cancelled START/STOP:
`/opt/hids-operator-acceptance.mbwzx1fy/report.json`.
Archival with real pending contents was exercised in private root fixtures;
the live choices directory was not deliberately polluted to trigger recovery.

A transient automatic-approval reviewer usage-limit error prevented one root test
from executing. The already running regressions/review were collected and local
work continued; a later normal request passed that same approval path. No alternate
access path was used to bypass review. All required final root checks subsequently
ran and passed.

## Artifact and final preservation

Installed version: **`0.1.0~dev20261115.21`**, 3,084,018 bytes.
SHA-256: `c52e38a0812cec40b4afc1bf25e835e05761e52ed64398e25506ff5d70bc239a`.
VM artifact: `/home/ivy/hids-copilot-build.uwa242qg/development-packages/hids-development_0.1.0~dev20261115.21_arm64.deb`.
Verified private Mac copy: `/private/tmp/hids-first-build/hids-development_0.1.0~dev20261115.21_arm64.deb`.

All **12** final independent checks passed:
`/opt/hids-capacity-final.96nng6be/report.json`.
The original 396-file/logging/source-prefix baseline matches, package verification
is clean, installed code matches the immutable build, browser assets are unchanged,
choices remain empty/v1/revision 8, no process grant exists, and installed/trial
instructions match the new bound/recovery. Sources/viewer were required inactive.
Existing six process events and M3/M4 history remain intact.

The Linux 2 desktop trial folder now holds `.21`, updated instructions/checksums
and all five earlier desktop installers. Previous instructions/checksums were
privately backed up. No retained history, prior choice revision or legacy stage was deleted;
no OS logging/global trust/Mac system setting, commit or push changed. This final
evidence and handoff follow the immutable build snapshot rather than claiming
the result bytes already existed inside it.
