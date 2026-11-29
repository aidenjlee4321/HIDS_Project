# Approved bounded SSH source: installed acceptance

Owner R-06 approval: November 15, 2026 (Pacific). The exact
[collection/access contract](../implementation/ssh-source-integration-review.md)
is implemented. This is the first optional SSH-message slice, not authentication
outcome parsing, a detector, continuous health certification or full v0.1 release.
The [earlier readiness packet](ssh-source-readiness.md) remains pre-implementation
history; later live evidence below supersedes its no-payload state.

## Final installed artifact and independent proof

**Installed:** `0.1.0~dev20261116.33`, 3,281,518 bytes. Artifact SHA-256:
`a230135a747758488b2f6b5b94cd90050ff6ec85ce360096ebb90fee75763857`.
VM artifact: `/home/ivy/hids-copilot-build.uwa242qg/development-packages/hids-development_0.1.0~dev20261116.33_arm64.deb`.
Verified private Mac copy: `/private/tmp/hids-first-build/hids-development_0.1.0~dev20261116.33_arm64.deb`;
Ubuntu-only installer, not installed on the Mac.
Immutable source `hids-src-20261116T041622Z-0dd48d7dffc5`, 525 files, manifest
`38449a3189e129a419b0a8bdd34ebeb5782b903776c75fea724cda4227414b56`.

All nine final stages passed in `/opt/hids-ssh-finish.s9_9fgjh/report.json`:

- Fourteen workflow phases: **306 Python / 59 client / 13 HTTPS** assertions,
  types and three frontend builds. Report under the VM build base:
  `ssh-isolated-workflow/run-20261115T171236Z-ef74c5b77c39/report.json`.
- Five browser phases: **24 readability, 16 navigation, 13 setup, 12 search,
  11 SSH checks**; all passed. Report:
  `ssh-isolated-browser/run-20261115T171244Z-090764adc4bb/report.json`.
- Fresh **18** and upgrade **20** checks:
  `/opt/hids-package-acceptance.zvdjw412/report.json`,
  `/opt/hids-package-acceptance.tf7x5p3j/report.json`.
- Live source/API **25** checks:
  `/opt/hids-ssh-acceptance.pbw3lmb_/report.json`. The added check verifies the
  running backend's private filesystem exposes only `/etc/hids/ssh.json` and
  `/var/lib/hids/ssh`; other stores and TLS keys are hidden despite its shared UID.
- Restart/denied-role **13** checks:
  `/opt/hids-ssh-restart.siuuy52b/report.json`.
- Actual installed HTTPS browser **14** checks plus seven controller checks:
  `/opt/hids-status-ui.8_6jynnp/report.json`, child
  `status-ui.7mz9ki4d/report.json` under the VM build base.

Independent final proof **16 checks** passed in
`/opt/hids-ssh-final.6lxe8dkj/report.json`: clean package; all 753 installed code,
asset, unit and documentation files match the staged payload; original 396-file/
policy/source-prefix baseline; old source identity and budgets; empty **v2 revision
24** choices; absent grants; no permanent reader groups; temporary browser profiles
removed; old desktop installers retained. Six process and 19 Audit events, one
finding and 16 unevaluated Audit events remain intact. SSH retains **eight records
and eight activations, zero authorized intervals**. All managed sources/viewer are
stopped. Linux Desktop has `.33`, instructions/checksums and all twelve older
installers; no installer was deleted.

The v1→v2 choice transition preserves every earlier immutable revision and the old
registry hashes. Initial runtime `.31` evidence below is retained, not conflated
with this later final artifact. `.32` was a tested documentation checkpoint; `.33`
adds the service-private backend mounts and repeats the entire acceptance sequence.
No runtime change remains pending. Broader release and parser/rule gates remain.

## Verified runtime checkpoint

Build `0.1.0~dev20261116.31`, Ubuntu 26.04 AArch64, private artifact:
`/home/ivy/hids-copilot-build.uwa242qg/development-packages/hids-development_0.1.0~dev20261116.31_arm64.deb`.
SHA-256 `a1289dccb944a59c8f9c3eb595b15000c3ca417adde14169b8f984aa015a97f4`;
3,280,580 bytes, 757 audited stage files (753 installed payload files and four
Debian control files). Immutable source
`hids-src-20261116T035047Z-dd5a0cc933cd`, 524 files, manifest
`5105629d4e9e399d0769f993033c0dc04c561c1fd903e98f2b925a01fb51ba7d`.
The final artifact below includes updated packaged instructions and stronger backend
filesystem isolation; newer handoff documentation does not rewrite this checkpoint.

The reader resolves/pins NSS UID/GID instead of assuming UID 997. Its native
libsystemd reads and normalization retain the existing exact SSH producer pairs
and M2 closed field/protocol contract. Independent Python validation writes only
`/var/lib/hids/ssh/store.sqlite`; old M2 archives, process and Audit stores are not
adopted. Root one-use activation and owned cleanup control three separate services.
Only the reader service receives journal/IPC groups; capabilities remain empty and
no permanent membership, logging/PAM/SSH/Audit policy or host clock changes occur.

New root config v5 and exact `dashboard:ssh` scope require all three explicit
flags, exposed as separate menu 9. Old tokens and menus 1/8 gain no SSH rights.
Read-only fixed list/detail routes use opaque keys, frozen selected memory,
session/family/view-bound cursors and existing size limits. SQLite handles close
before serving. The temporary raw loader allows 8 MiB for duplicate canonical/
envelope text; validated SSH projection stays 4 MiB and aggregate views 8 MiB.
Excess/unavailable SSH does not displace working existing families.

## Executed gates and provenance

Final sequence: `/opt/hids-ssh-finish.h02wfk7r/report.json`, all nine stages passed.

| Gate | Result and private evidence |
|---|---|
| Full synthetic workflow | 14 phases; 306 Python tests, 59 client tests, 13 HTTPS assertions, types and three builds. `ssh-ready-workflow/run-20261115T164734Z-0d3044c16d65/report.json` under the VM build base. |
| Browser fixtures | Five phases passed: existing readability, navigation, setup, search and new SSH. New SSH checks exercise escaped hostile controls/bidi/HTML, combined existing-search reconciliation, paging/return focus, narrow 200% text, unavailable state and logout/denial. Reports under `ssh-ready-browser` in the VM build base. |
| Fresh / upgrade | 18 / 20 checks passed in private PID/mount/network namespaces with copy-on-write roots. `/opt/hids-package-acceptance.gmw5wzd7/report.json`, `/opt/hids-package-acceptance.lk42fawf/report.json`. Host baseline preserved. |
| Actual intended-role source + HTTP | 24 checks passed. `/opt/hids-ssh-acceptance.ztcu4oy1/report.json`: real selected journal delivery after controlled loopback negative SSH authentication, actual zero-capability reader/service-only groups, owned Stop, no-grant restart refusal, old-scope denial, fresh list/detail and old-family independence. |
| Actual denied roles + backend restart | 13 checks passed. `/opt/hids-ssh-restart.9vzxlj_2/report.json`: missing reader groups refused, ordinary control client denied, actual reader peer PID matched, restarted backend durably revoked authority, runtime/parts stopped, matching failed invocation cleanup confirmed, empty choices restored. |
| Actual installed HTTPS Chromium | 14 browser checks plus seven root/preservation checks. `/opt/hids-status-ui.d7b0r7tt/report.json`, child `status-ui.7sck52e6/report.json` under the VM build base. Includes real SSH detail, existing search/finding/history, keyboard/narrow layout, stale timer, no background refresh and logout. |

VM build base is `/home/ivy/hids-copilot-build.uwa242qg`.
Native process evidence is deliberately reused, not counted as newly executed:
`ssh-fourth-native/run-20261115T111823Z-ab4d178ea8c7/report.json`, 17 passing phases.
The builder verifies every collector input byte against that pinned source before
reusing its process binary; the SSH binary is strictly compiled from the new source.
Existing M2 offline dependency/native/Python/lifecycle work passed three phases,
zero skips in `ssh-fourth-m2/validation-20261115T111823Z-5a87ab46d3cf/validation.json`.
Rotation/exact-cursor/gap and protocol boundary cases are offline native fixtures;
no host journal rotation, vacuum or logging modification was used as a test.

The new 23-test SSH set includes a worst valid complete detail under 32 KiB,
immutable/cross-session cursors, old-scope denial, family-budget isolation,
restart revocation, metadata limits that still permit Stop, real SQLite full/read-only/
writer-contention failures, and 100 large valid retained records still readable.
A record-cap refusal retains all previous records. Free-space admission and bounded
DB/WAL/SHM usage are checked; this is a trial ceiling, not quota-proof unattended
operation or an exhaustive kernel fault campaign.

## Review, failures and fixes retained

Copilot source-only jobs used no tools, edits, real records, keys or credentials:

- `aaceb39670bb4a88941b445b8b3f96e8`, packet
  `96c10120c7eb924fe3dedc959fc437e23a710e7fbdc14a1405d044e2f3c5757b`:
  confirmed cleanup could skip later units after one Stop error. Independent stop
  attempts and an injected-failure regression fixed it.
- `8813f96ea8fb4c4eb7c907c329167187`, packet
  `c4c88c938910c03b572246d5dd514e09478cc418bcff457c5f19ba3aebccb8ff`:
  investigated optional-package interpretation (this is one complete package with
  optional activation). Incomplete payload now refuses provisioning. Added defensive
  rejected-promise handling; real SessionClient normally handles network rejection.
- `0dc7392b3a12458796142175cc632ae7`, packet
  `6ad84e86c34171e4c9f6f2831965ce283a576a0a063d8914d8bd498c835e89d2`:
  no concrete defect in reviewed lifecycle/capacity/native identity code.
- `68b10aafbe2447a6984b42634926e9b7`, packet
  `3b2a6119b9ef3cf9d994af026329fde30367921169b23c4434721e268193eb6c`:
  added a defensive missing-result loading/error guard while retaining generation
  checks. Missing results normally accompany session lock/unmount; the extra guard
  also handles an unexpected same-session missing result safely.

Independent browser testing caught a backward cursor-loop guard rejecting a valid
return page, and a shared React sibling key duplicating search controls after a
parent update. Both were corrected and covered by combined browser tests. Early
browser launches lacked the already-required temporary VM browser profile; retries
kept Chromium sandboxing enabled and removed that profile afterward.

A deliberate backend restart initially left a stopped reader's failed-unit marker,
blocking confirmed Stop. Failure evidence is retained at
`/opt/hids-ssh-restart.1gzhni4n/report.json`; its exact stopped invocation was
recovered without source restart, with a private `controlled-recovery.json` receipt.
The implementation now durably publishes exit evidence before clearing only stopped
owned failure markers. Publication failure leaves markers intact. The later actual
restart test passed without manual recovery. Earlier `.28`–`.30` candidate artifacts
and failed reports remain private intermediate evidence, not shipped acceptance.

## Limits and final state

This slice stores journal messages and native emitter metadata. It does not prove
login outcomes, identify a responsible person, correlate attempts, create SSH rules
or supply process executable/user enrichment. Journal and observation clock values
remain recorded source/system timestamps; no clock-accuracy or activity-time
calibration follows from receipt IDs or these tests. A compromised running reader
retains broader journal access than its normal filter; that approved residual risk
is not erased by a passing test.

The product trial budgets remain 100 cumulative dispositions, 4,096 main pages,
32 activations and 256 gap/interruption rows. No automatic pruning or budget increase.
Root activation after restart remains mandatory; status delivery/gap/capacity still
are not positively certified by the first R-01 producer. Quiet is not healthy or safe.
Broader human usability, unattended retention, source coverage, rule/parser evidence,
performance and full v0.1 acceptance remain open. R-04 process enrichment remains
deferred. No commits/pushes or Mac system changes were authorized by this slice.
