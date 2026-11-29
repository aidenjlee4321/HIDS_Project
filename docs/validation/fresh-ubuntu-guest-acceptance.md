# Fresh Ubuntu kernel/OS guest acceptance inside Linux 2

**Final bounded functional acceptance passed on `.47` through two paths:** a
normal `.44` first installation with preserved `.45` / `.47` updates, then a
separate direct `.47` first installation after proving no HIDS installation or
state existed. Both passed actual owned-child capture, zero-capability roles,
confirmed Stop, protected HTTPS, ordinary sandboxed browser and an actual reboot.
This completes the bounded fresh-OS first-build gate, not the complete v0.1 release.
See the final receipts below. Intervening failed attempts and pending plans remain
chronological evidence, superseded only where these final receipts apply.


This is a separate fresh Ubuntu Server 26.04 AArch64 guest inside the authorized
Linux 2 lab. It is not the existing overlay-root acceptance, a clone of its HIDS
installation, a new Mac/UTM VM, a fresh desktop user trial or proof that Linux 2's
own default boot is repaired. Product architecture/access/collection approvals
remain unchanged. The existing development VM is never rebooted by this test.

## Inputs and isolation

Official [released arm64 cloud image](https://cloud-images.ubuntu.com/releases/resolute/release/),
`ubuntu-26.04-server-cloudimg-arm64.img`, 943,232,000 bytes, SHA-256
`cf3b8472b84e7de37cdc2d2e9a9bf82b3edf0ab97113a1422eff048f26688e2f`.
The downloaded SHA256SUMS signature was verified using the existing Ubuntu
cloud-image keyring before the entire image digest was checked, following the
[official verification mechanism](https://ubuntu.com/docs/public-images/public-images-reference/artifacts/).
An initial connection reset left a partial download; its failed receipt/partial
were retained and a bounded HTTPS resume completed with the exact pinned hash.
A proposed segmented alternative did not execute because the resumed process had
already finished; no second image or unverified input was used.

QEMU 10.2.1, firmware and required libraries were downloaded from the existing
signed Ubuntu package indexes and extracted into a private tool directory. No
host package install/upgrade/removal or package-maintainer script ran. Tool archive
hashes/version and firmware digest are retained in the preparation/boot records.
The [QEMU Arm virt platform](https://www.qemu.org/docs/master/system/arm/virt.html)
is software-emulated; nested hardware virtualization or Mac settings are not needed.

QEMU runs under ordinary `ivy`, empty capability sets and NoNewPrivs, with immutable
host filesystem, hidden real HIDS/credential/home paths and one writable guest
scratch directory. Memory is capped at 2,304 MiB and CPU at 250% for the final two-vCPU
software-emulation profile (initial attempts used 150%); the guest has
1,536 MiB and an 8-GiB sparse disk. Only a random Linux 2 loopback SSH forward is
exposed. Guest/client SSH keys and a fresh cloud-init administrative account are
private fixture inputs, never Mac/host credentials or Git material. The SSH host
key is pinned before first contact; no host-key-check or TLS/sandbox bypass is used.

The initial max-CPU/two-vCPU firmware configuration made no observable boot/SSH
progress. That test emulator alone was stopped and its arguments/logs preserved.
A conservative cortex-a72/one-vCPU/GIC3 UEFI configuration reached the new kernel.
This is an emulation-fixture choice, not a diagnosis of Linux 2's separate default-
43 boot problem or a persistent boot setting change on the development VM.

The initial read-only input disk contained accepted `.41` package bytes and the
exact previously pinned external browser. The corrected `.44` candidate uses its
separately pinned input disk described below. No existing security records, source IDs,
settings, TLS keys, users' files or original VM credentials are imported.

## Planned acceptance and boundaries

`fresh_ubuntu_guest.py` refuses any target without the matching fresh cloud-init
nonce, Ubuntu 26.04/AArch64/Python 3.14 and root execution. It checks the absence of
HIDS state before normal package installation, dependencies, fresh IDs/empty
choices, no automatic activation/enabled units, untouched OS logging/PAM policy,
and external browser preparation. Browser graphics libraries, if missing from the
server image, are explicit fixture/browser prerequisites, recorded separately.

The test explicitly confirms START for the new guest process source, generates an
owned `/bin/true` child, checks fork/exec/exit plus zero-capability reader/backend
identities, then confirms scoped STOP. It never starts SSH/Audit collection,
changes logging settings or evaluates real history. A fresh root HTTPS snapshot
must show process activity, reject unauthorized access and retain absent activity
wall time. The installed ordinary-user isolated headless browser path is exercised
with its exact temporary userns allowance and peer-only NSS leaf trust. A successful
launch is not claimed as a full DOM/accessibility/desktop user trial.

After a real guest reboot, history/IDs/TLS/remembered choices must persist while
sources/viewer stay stopped with no reusable grant, and tmpfiles directories must
be recreated. Guest identities must differ from the original development install.
Finally only the test emulator is stopped; disks, private logs and fixtures are
retained. Original VM package inventory/HIDS data/policy and the approved archive
plus strict in-process live-prefix baseline must be preserved.

The named `scripts/fresh_ubuntu_workflow.py` consumes the explicitly prepared,
root-owned guest workspace and verified immutable source. Exact private preparation
controllers/arguments/checksums remain alongside it; it does not silently create a
Mac VM, accept an arbitrary SSH target or change an installed release.

## Results

Passing/failed phases, exact test-source manifest, review and preservation receipts
are added below after execution. No acceptance is claimed from this plan alone.

## Initial observed environment

The conservative fixture reached **Ubuntu kernel 7.0.0-43-generic**, AArch64,
**Python 3.14.4** and completed cloud-init using its separate NoCloud seed. Its
pre-install checks confirm no HIDS installation/configuration/history was present
and the input package has the accepted `.41` SHA-256. This is evidence that this
43 kernel boots in this separate emulated guest; it neither diagnoses nor repairs
the original Linux 2/UTM default-boot issue. Product installation/live/reboot phases
remain pending until the final receipt below records their actual outcomes.

## Intermediate test corrections — not fresh-runtime acceptance

The first install attempt confirmed normal apt installation, clean package hashes,
no automatic source/viewer start, new independent IDs/empty choices and external
browser preparation (with explicit server-image browser libraries). Its owned-child
case did not pass. Original source snapshot
`hids-src-20261117T071213Z-aa94990845a2`, manifest
`473e8f457413b68f9bf073a28e0b3e7742cb74571a6e4461c98fbe89696d4224`.
The failed root receipt and exported guest report remain under
`/opt/hids-fresh-vm.sbwjzi5w/`; original VM preservation/cleanup passed.

Review of the new harness found that its SQLite checks must run as the actual
backend owner, even with a read-only connection, to avoid incorrectly owned
WAL/SHM creation. That test-only issue was corrected; it was not established as
the cause of the original missing events. Some initial diagnostic text was not
durable before the failed test stopped its emulator. The harness now fsyncs its
reports/terminal logs, syncs the guest, requests guest poweroff and waits boundedly
before stopping its exact emulator. Old exported failed reports and old source
versions are retained; no production history was rewritten or pruned.

A continuation using corrected source
`hids-src-20261117T074855Z-ed0b0c8166b4`, manifest
`98f2e10f43e2a8e68fa6a9d723ea64f801f1e4e8bf490ab7f964e64c66317afe`,
recorded `initialization_unconfirmed`, an already-approved partial startup outcome.
The harness had treated a successful Start command as completed initialization,
then treated an unconfirmed result as immediate failure. It now waits for matching
runtime PID/invocation metadata to report initialization before generating the
owned child. This changes no product deadlines, capability sets, kernel control,
message contract or consent. No passing child-collection claim follows merely
from a Start command or initialization metadata.

The emulator guard separately checks configured memory/CPU/task limits and OOM
counters while preserving the actual peak. Linux explicitly permits temporary
usage above memory.max ([kernel documentation](https://www.kernel.org/doc/html/latest/admin-guide/cgroup-v2.html)).
An observed peak slightly above the configured cap is reported, not hidden/reset,
and is not itself evidence that the cap was absent. Four focused fixture-validator
checks pass, including overshoot recording, OOM rejection and wrong identity/caps.
These are emulator test safeguards, not new product performance budgets.

Restricted Copilot review `hids-copilot-review-c34592c15871479e9d97d130578594bc`,
packet `fb19529d539ab12992900daa643cafedaab8ce657066bb56bab47f8c38ac97a5`,
proposed a normal-Stop ordering defect. Independent inspection found that lease
closure first requests native graceful shutdown and final acknowledgement; the
initial review omitted that closure. Follow-up with the collector/backend sources,
`hids-copilot-review-180741aead03400e8e1549073c57d330`, packet
`795015ab791c520144509db23a94909c975e650bf00d5d542b12b6ecbc400275`,
found no concrete defect and retracted the unconditional normal-stop claim. No
runtime change was made from that advice; forced/incomplete states must remain
visible. Both reviews had zero model tools/file edits and no real records/secrets.

Kernel source research must use the current version: old search hits requiring
CAP_NET_ADMIN in cn_proc_mcast_ctl do not establish the v7.0 implementation's
requirements. The [v7.0 primary source](https://github.com/torvalds/linux/blob/v7.0/drivers/connector/cn_proc.c)
no longer has that old capability check. No privilege escalation, kernel knob or
logging-policy change was attempted or justified from an obsolete source hit.

Current readiness-aware immutable source:
`hids-src-20261117T075557Z-bac4524c1d07`, 561 files, manifest
`849e330325d8a1f331f988c3820e77f6109662eeb40f3167e9c9f8cc97312658`.
Final results remain pending the actual runtime/browser/reboot checks.


## Collection and Stop follow-up in progress

Readiness-aware source `hids-src-20261117T081203Z-e66280ac00d0`, manifest
`fca4dfd0a6ba4fd9369f73285bede51a5a71b69f694a8d56fe8bd99b479db87e`,
observed all three actual owned-child fork/exec/exit kinds with both collector and
backend under their intended zero-capability identities. Its Stop did not pass:
the runtime recorded collector exit 1, backend exit 0, forced false, and retained
an incomplete transport-failed interval. Exited failed systemd units kept the
setup result unconfirmed. This is not claimed as complete delivery or clean Stop.
The exact failed attempt and diagnostics remain in the private workspace.

The emulator CPU quota alone was raised from 150% to 250% for its two vCPUs;
product deadlines, memory limits, permissions and kernel controls are unchanged.
The already-exited test units were acknowledged only after verifying zero PIDs;
failed reports and interval flags were retained. The normal setup Stop then
confirmed closure before another Start was allowed. This is test recovery, not a
product workaround or permission fallback. The retry manifest is
`ad456d16fbca6f3fe636e86a0405099496981982b34cff8a97d041fe98832cc7`,
source `hids-src-20261117T082937Z-38dd52801d72` (561 files).

Focused source-only Copilot review
`hids-copilot-review-28eb8c30b9d74e9dbdd380eb171ef809`, packet
`ca72b27e7487e631fa945483567dfcab5afeaf62d8cb3b013d13d815b7087f24`,
returned no concrete defect, with zero model tools/file changes. Its conclusion
is advisory and does not explain away the observed failure. Five focused local
fixture checks pass, including terminal-output completion. No regression was
established for the earlier PTY control-flow concern; do not claim a reproduced
product defect from that harness correction alone.


## Scoped Stop fix and candidate replacement

The failed-part refusal was reproduced by a focused unit regression, then by
real isolated systemd workers. Stop must establish closure independently from
complete delivery. A first `.42` candidate acknowledged exited failed parts, but
Copilot identified that each child also needs its own invocation witness. `.42`
was not installed on the original VM or accepted as the final build.

The tightened implementation stamps version 3 **root-only control metadata** with
fixed child InvocationIDs recorded at start/initialization. It accepts failed-child
acknowledgement only for the exact terminal failed runtime, matching child
invocation and zero PID under the owner lock. Versions 1/2 remain readable; an
older failed child without the new witness remains unconfirmed. Retained interval
flags, reasons and nonzero exits remain visible; forced Stop remains unconfirmed.
No normalized record, storage, HTTP, collection permission or privilege changed.
[Internal compatibility contract](../implementation/source-control-status.md).

A focused socket-witness regression reproduced a candidate `.43` issue: sockets
do not expose MainPID. Recording now requests only InvocationID; failed socket
acknowledgement still fails closed if the required nonrunning-service proof is
unavailable. `.43` full-guest acceptance was superseded/interrupted, not passed;
its receipt/partial guest and original-host preservation remain retained.

Candidate **`.44`**, 3,299,496 bytes, SHA-256
`a67671a44ef32b20f4e39664ee543289dc8f5e03293bb7aaa7c59af6b3b971f9`,
was built from `hids-src-20261117T085006Z-e860e032a80f` (561 files), manifest
`12841cf7026b86d06c69e184aba5c39d84426624a1b950b01f3871bf9e4a2392`.
Real source-free control fixtures, **388 Python / 60 client / 13 HTTPS** across
15 workflow phases, and isolated fresh installation passed. Builder/controller
receipt is recorded in `/opt/hids-stop-socket-launch.p1875q_w/controller.log`. Full fresh-guest acceptance
still must complete; passing fixture/build checks alone does not close it.

Copilot correctly prompted the exact child witness. Its later check/reset race
concern was assessed against actual root-lock serialization and Restart=no fixed
services: normal HIDS operations are serialized; there is no guarantee against an
independent trusted administrator concurrently changing systemd units, or hostile
root changing trusted metadata. This is an existing control boundary, not a new
permission or a claim that the race is impossible. The final focused review includes
the actual service and CLI sources as well as the fixed coordinator.

The fresh `.44` target is `/opt/hids-fresh-vm.i8mwyhsm`: an independent signed-image
OS/seed that had completed cloud-init but **never had HIDS installed**. Its unused
`.42` input media and old boot record were retained; `.44` uses a new read-only
input ISO and emulator unit. The test still must prove no HIDS state before its
first normal apt install. The original Linux 2 remains installed `.41` unchanged.
Current controller: `/opt/hids-fresh44-test-launch.15p6aoeb/controller.log`.


Final restricted Copilot review
`hids-copilot-review-aa49f1e4edb24d1381df70adf27cebd7`, packet
`10ccf002d9af1a001f3a9af197586ab58d2fe7800c3a27a66d11ffb4da6d5b38`,
found no concrete defect within the explicitly stated serialization/trusted-root
boundary. It used zero model tools/file edits. Isolated `.41` → `.44` upgrade
acceptance passed all 20 checks, retaining host state; private receipt
`/opt/hids-package-acceptance.2o_qdw9_/report.json`. This is separate from the
still-running full guest test. Superseded `.43` guest was gracefully stopped only
after confirming no package workers and zero source PIDs; disks/logs remain.


### Fresh OS background update contention

The first `.44` attempt stopped before installation: Ubuntu's unattended updater
held the dpkg frontend lock. HIDS was absent from dpkg and both `/etc/hids` and
`/var/lib/hids` were absent. Its original receipt/exported reports were moved
intact under `/opt/hids-fresh-vm.i8mwyhsm/lock-attempt-preserved`; the guest's
whole failed pre-install output directory was privately archived. No package
worker or OS lock was killed/removed, and no original VM evidence baseline changed.

The test-only correction waits up to 600 seconds for both POSIX package-manager
locks before taking the fresh OS pre-product policy baseline. Actual apt installs
also request a bounded lock wait. The background updater was observed making
progress through normal package transactions, not assumed hung from a lock.
Latest test source: `hids-src-20261117T090235Z-9ea77cfb6773`, manifest
`e7709ae75cd74088ac8a784f8393729ca47cff335646e2048b4c753a4f1382fc`.
Its product code is identical to `.44`; only fixture/docs changed. Active root
controller log: `/opt/hids-fresh-idle-launch.83ruilcd/controller.log`.
A private Mac candidate copy also matches `.44`'s exact byte count and SHA-256;
no Mac installation or system change was made.


The updater subsequently completed all transactions; both dpkg locks were observed
idle and `dpkg --audit` was clean. A retained mount from the earlier pre-install
attempt then exposed another fixture retry error. The corrected test verifies the
exact label-resolved ISO device, filesystem and ro/nosuid/nodev options before
reusing an existing mount. No input check was bypassed and no product change was
needed. That failed pre-install attempt is retained under the guest's private
mount-retry archive and the controller's `mount-retry-preserved` directory.

Current test source `hids-src-20261117T092046Z-5dca99571b3f`, manifest
`69ec0f1158dd7507dc9d1894474dd0ade0947ed0c9c92d8c22a1c541201b7f48`,
still has `.44`'s reviewed product code. Current controller:
`/opt/hids-fresh-mounted-launch.lcxz0pb6/controller.log`. Normal first HIDS
installation/preflight, no automatic activation, new independent IDs and empty
choices have now passed. Browser/runtime/reboot phases remain pending final proof.


## Final `.47` functional closeout

Final artifact: `hids-development_0.1.0~dev20261117.47_arm64.deb`, **3,299,124 bytes**,
SHA-256 `281949758a506d7a7fe50ec8907e9145541001bcbed1788046c24b709bd03799`.
Build source `hids-src-20261117T131629Z-f092d3e1c6fb`, manifest
`c5d7ac7e9eff6b0cf307089dbf7f547ac678f95ad9391a6801fb301068406346`.
The later lifecycle-test/handoff source is separate; no new installer was needed
for test/docs-only additions. Installed payload proof matches **780 regular files
and one Python symlink**, including modes and regular-file root ownership.

The guest initially installed `.44` normally from a verified read-only input ISO.
Its IDs/empty initial choices and no automatic collection were checked before any
explicit Start. The `.45` upgrade fixed [cold backend readiness](process-cold-start.md),
preserving configuration, identities and prior failed intervals. The `.47` update
added the bounded cold HTTPS probe. The artifact chain is retained in the guest
report; no clean-data reset, original-VM clone or failure-history deletion occurred.
All failed, superseded, package-lock, mount and runtime attempts remain recorded.

Final guest environment: Ubuntu 26.04 AArch64, **kernel 7.0.0-43-generic / Python
3.14.4**. Current-activation owned-child fork/exec/exit were observed; collector and
backend had the intended separate UIDs, empty capability sets and NoNewPrivs.
The store retained **65 lifecycle records across the test intervals**. Stop was
confirmed with every source unit inactive. Its real interval still records
collector exit 1, backend exit 0, forced false and incomplete/failure evidence after
in-flight cancellation. **Closure is not lossless delivery**; the test does not
relabel that interval healthy or infer how many events were lost.

Actual HTTPS denied unauthorized history, redeemed fresh authorization, displayed
stored process activity and kept activity wall time null. The installed ordinary
sandboxed browser launch passed with isolated peer-leaf trust. After an actual
reboot, IDs/config/TLS and byte/logical process history survived, saved choices
remained without restart authority, runtime directories returned, and sources /
viewer stayed stopped. No SSH/Audit source or rule was activated in the guest.

Final emulator profile: ordinary `ivy`, zero capabilities/NoNewPrivs, two software
vCPUs, 250% CPU quota, 32 tasks, **3 GiB emulator cap / 1.5 GiB guest RAM**, and a
bounded one-hour unit. Peak was **2,245,562,368 bytes**, with zero memory.max / OOM /
kill events during the final lifetime. This is emulator containment, not a product
resource benchmark. Earlier 2,304-MiB-cap observations remain retained. Raising the
cap did not fix the native failure; the reproduced startup-order fix did. Prior
unit runtime expiry and pre-final graceful lifetime refresh are also retained.
All test emulators ended stopped; no original Linux 2 reboot or Mac/UTM change ran.

The measured server needed **12.504 seconds** under software emulation, exceeding
the launcher's old five-second wait. The manual readiness window is now 20 seconds,
with immediate success when ready. A separate fixed-origin HTTPS process validates
the existing leaf, follows no redirects and is killed/reaped on timeout or
interruption, including its metadata child. Existing two-second family loaders,
response/data caps, source deadlines, grant/session expiry and scopes are unchanged.
A real ordinary-user stalled probe plus child were terminated/reaped in **20.006
seconds**; neither continued running. The test creates no native subscription or
production service/data access.

Final passing checks and private Linux 2 receipts:

| Check | Result / receipt |
| --- | --- |
| Full regression, source-free Stop/cold readiness, package build | 395 Python, 60 client, 13 HTTPS; `/opt/hids-probe47.4_4kxwmo/report.json` |
| Isolated package install / `.41` → `.47` update | 18 fresh / 20 upgrade; upgrade `/opt/hids-package-acceptance.g3rq17i1/report.json` |
| Fresh-OS install/update flow and actual reboot | 32 guest / 16 outer; `/opt/hids-fresh-vm.i8mwyhsm/guest-report.json` and `acceptance.json` |
| Direct `.47` first installation, live/browser and actual reboot | 29 guest / 15 outer; `/opt/hids-fresh-vm.2ynlw6qx/guest-report.json` and `acceptance.json` |
| Original Linux 2 installed update and real-data HTTPS/browser | 25 installed, 16 browser + 8 controller; `/opt/hids-install47.vjiv47_a/report.json` and stage stdout files |
| Independent payload/data/authority/cleanup/Desktop proof | 15 checks; `/opt/hids-proof47.13pg24uz/report.json` |
| Real probe timeout and descendant cleanup | 5 checks; `/home/ivy/hids-copilot-build.uwa242qg/probe-lifecycle-checks/probe-lifecycle.bv3rjmgu/report.json` |

The original Linux 2 is now `.47`; its six process, 19 Audit, ten SSH records,
two SSH evaluations/one finding, eight older SSH records unevaluated, identities,
keys and empty v2/revision-26 choices remain unchanged. Original 396-file / Audit
policy / accepted archive-plus-live-prefix preservation passed. All collection,
evaluator and viewer units are stopped, without reusable source/rule authority.
The seventeen previous Desktop installers remain alongside verified `.47`; a
private Mac copy matches its checksum, and nothing was installed on the Mac.

Final probe Copilot review:
`hids-copilot-review-eca1c125723b4cb8845c29d04bc55b75`, packet
`954202081dc462e0cbf4db7f206d5faaa17268107a6fd5c5b8b96c0bbae2d079`,
found no concrete defect after the earlier readiness feedback was addressed.
The cold-order and failed-child witness reviews are recorded above/separately.
Every review was selected source only, zero model tools/file edits; actual native
records, VM credentials, keys and user data were not sent to Copilot.

Remaining gates are separate: actual human/screen-reader use, fresh desktop/browser
provisioning beyond this pinned input, representative/long-duration source and
release workloads, and the original Linux 2 default-43/UTM boot problem. This server/headless test does
not repair that VM boot issue or complete all v0.1 requirements. No new collection
meaning, broader permission, logging configuration, automatic deletion or Git
publication was added.


## Independent direct `.47` first-install confirmation

The final artifact above was then installed directly on the separate signed-image
Ubuntu 26.04 arm64 guest `/opt/hids-fresh-vm.2ynlw6qx`, without any candidate
HIDS upgrade. A positive guest-side precheck proved absence of the HIDS package,
application/configuration/data directories and service identities. This guest had
previously completed only OS setup: the older `.43` attempt stopped at the OS
updater lock before HIDS installation. That attempt's logs, fixture and disk
history were preserved; no HIDS state was deleted to manufacture a clean install.
Precheck: `/opt/hids-pristine47-dispatch.ko3jfhj3/report.json`.

All **29 guest and 15 outer checks passed**. The direct run checked exact read-only
input/package bytes, normal first installation and clean package verification,
new independent identities and empty choices, no automatic source or grant,
actual owned-child fork/exec/exit under zero-capability service accounts, scoped
confirmed Stop, unauthorized-history refusal, authorized HTTPS activity and an
ordinary sandboxed browser. An actual guest reboot preserved IDs/config/TLS and
process history, recreated runtime directories and kept choices without restart
authority. Source/viewer units remained stopped, and OS logging/PAM policy stayed
unchanged. Guest environment was kernel **7.0.0-43-generic / Python 3.14.4**.

Receipts: `/opt/hids-fresh-vm.2ynlw6qx/acceptance.json`, its `guest-report.json`,
and `/opt/hids-fresh-accept-run.yf6zhabv/report.json`. The emulator ran unprivileged
with no capabilities/NoNewPrivs, 250% CPU quota, 32 tasks and a 3-GiB memory cap.
Its measured peak reached **3,221,225,472 bytes**, with **21 memory.max events**,
zero OOM/kill events and zero peak overshoot. These counters are retained rather
than relabelled zero pressure. This is software-emulator containment, not product
resource acceptance. The full workflow took about **1,097 seconds** and stopped
its owned emulator afterward.

This run began after the original Linux 2 had already been accepted on `.47`.
The outer guard proved that installation, package inventory, real HIDS state,
accepted fixed archive/live Audit interval and OS policy remained unchanged.
It does not alter the earlier `.44` → `.45` → `.47` receipt or claim that chain was
a pristine final-artifact installation. Both independent paths now have passing
receipts. Original Linux 2 was not rebooted; its separate default-boot issue and
broader human/accessibility/representative-release gates remain open.


Final post-direct-run preservation proof: **16 checks passed** at
`/opt/hids-final47.jm78k8mg/report.json` (launcher
`/opt/hids-final47-launch.pnx57_kq`). It independently rechecked the exact installed
780-file/one-symlink payload, package/artifact pin, original data and accepted Audit
baseline, empty v2/revision-26 choices, absent reusable authority, stopped product
and test-emulator units, all eighteen Desktop installer hashes and the current
`.47` Desktop README. The private Mac installer copy was rechecked by size/hash.
All **163 runtime source files** in the accepted manifest still match the current
checkout; subsequent additions/edits are test/documentation work. Changed Python
syntax (83 files), local Markdown links (47 files) and `git diff --check` passed.
No commits or pushes were made.
