# R-01b SSH capture-evidence implementation and acceptance

**Status: scoped acceptance passed; `.59` installed on November 28, 2026.**
See the final acceptance section for the exact split test topology and limits. The owner approved the
[exact SSH-only diagnostic producer and fresh view contract](../implementation/ssh-capture-evidence-review.md)
by answering “yes. continue”. The later portfolio priority defers additional
features; it does not waive this extension's security or live acceptance gates.

## Implemented boundary

The backend keeps activation/invocation-local delivery, interruption and source
capacity observations. Delivery requires a successful new stored-event result
after commit, not a duplicate, rejection, connection, READY or progress revision.
Capacity comes from the exact failing operation and matching activation; evaluator
capacity is excluded. There is no history scan or historical latch recovery.

A backend-owned, non-PID1-activated Unix socket admits root only and is polled after
normal control/data processing. It has a separate one-client/frame/lifetime budget.
Root checks live source/activation/generation, boot, coordinator/backend process
and invocation identities, actual peer credentials, a fresh challenge, metadata
before/after, and the fixed 500-ms exchange / four-second sample-window budgets.
A missing or uncertain sample is unavailable/unconfirmed, never false health.

The new `dashboard:ssh-evidence` session intentionally includes existing bounded
main process/Audit history, old status and one new exact metadata endpoint. It does
not include SSH text, findings, search, collection controls, or broader disk history.
Old credentials retain their rights. Menu 12 requires explicit root authorization;
there is no background refresh. A 30-second sample expiry suppresses positive
claims without making saved history inaccessible. Wording is **since this activation
began**, not a recent-event or complete-capture claim.

The private projected file is root-owned/backend-read-only. Only the new mode
creates its fixed volatile read-only dashboard mount, removed on Stop. No new event
schema, stored payload field, service identity/capability, OS logging policy,
source meaning, rule meaning or original-history evaluation is introduced.

## Candidate and automated receipts

Validated `.59` artifact (now installed on original Linux 2):

- Version `0.1.0~dev20261123.59`, 3,308,928 bytes.
- SHA-256 `5f8f4754bc10a45e9baa5c624aab4de72a6c301c612822abe853d91d0547b8c1`.
- Immutable source `hids-src-20261124T051205Z-9a280cab5666`, manifest
  `5cf839c3f2564c6ecfceeaa675f9fbad901cfe2c031dd17cb4e33f19b03f52b1`.
- Build controller `/opt/hids-evidence59.144togt4/report.json`: all seven stages
  passed, including private IPC, regression workflow, seven browser phases,
  packaging and isolated fresh/`.49` upgrade installation.
- Regression receipt `/home/ivy/hids-copilot-build.uwa242qg/evidence59-workflow/run-20261124T051330Z-1525f3b5fe52/report.json`.
- The `.59` private IPC receipt `/opt/hids-evidence-ipc.y2hvyo92/report.json`
  records 28 passed checks,
  including forced partial writes and interrupted reload/absent-drop-in retry.
- Root stage `/home/ivy/hids-copilot-build.uwa242qg/development-packages/deb-build.m_l4ck32/root`.

Earlier `.54`–`.57` automated receipts remain distinct. Their passing build gates
did not establish successful end-to-end live acceptance.

These build gates alone do not replace actual source → authorized HTTPS → ordinary
sandboxed browser acceptance or final original-VM preservation checks; those later
gates passed as recorded below. Later
portfolio/handoff documentation is separate from the immutable artifact source.
Older worker resource receipts remain pinned to `.48`; full-VM direct first-install
and reboot receipts remain `.47`. Neither is relabelled as a benchmark for this extension.

## Failures preserved and corrections

The first `.50` guest harness stopped on an initial manager `initialization_unconfirmed`
result before the reader started. Its cleanup timing prevents attributing every
observed service failure to cold startup. The correction explicitly waits for
backend READY before spending the existing activation RPC budget; a separate actual
Type=notify fixture inserts 3.2 seconds of cold startup. Existing RPC/native/manager
budgets remain unchanged; backend start readiness is bounded at five seconds.
The manager may still honestly report initialization as unconfirmed while exact
coordinator readiness completes later. Identity proof, not that high-level label,
governs diagnostic acceptance.

The `.51` parent harness timed out on its first slow-boot SSH probe before dispatching
the live test. Per-probe timeouts are now retried within the existing bounded overall
readiness wait. That failed receipt is not a failed `.51` product test or a passed
live test.

The `.52` live source started, then the root sampler rejected systemd socket metadata:
socket units have an InvocationID but no MainPID. The corrected `.53` parser checks
the exact unit-specific shape while keeping positive service PIDs and before/after
invocation binding. Two regressions cover the native shape and missing identities.
Failed receipt `/opt/hids-evidence52-live-run.19p8l4av/report.json` is retained.

On November 23, `.53` passed actual isolated SSH startup, zero-capability reader/backend,
controlled loopback negative authentication, new committed-event evidence bound to
the live backend, and old-scope denial. It then failed while opening the separately
authorized new view: the fixed systemd daemon reload exceeded five seconds.
Three isolated, stopped-source reload measurements were 7.535, 7.146 and 7.070
seconds, all successful. The correction uses the launcher’s existing 15-second
systemctl lifecycle budget for this reload; it does not extend the 500-ms exchange,
four-second sample window, five-second sampling helper, or any source/session
authorization lifetime. Final live acceptance remains open. Receipt
`/opt/hids-evidence53-live-run.bichcvpc/report.json`; guest report
`/opt/hids-evidence-live.ltgv7_hu/private/report.json`. Parent scoped cleanup, owned
emulator shutdown, original `.49` state/package preservation and stopped product
services all passed. Do not promote `.53` or call this a successful end-to-end run.

## Restricted Copilot review

Reviews use inspected source-only packets, no tools/edits, no credentials, native
records or private source logs. The broad initial packet hit the fixed output cap;
it was not accepted as completed review. Subsequent narrower reviews retained the
same restrictions.

Backend review `934861049e6b4791825112a93aa3ef96` suggested recording capacity for a
failed new activation; this was rejected because the approved latch is for the
already matching active activation, not a new last-failure feature. Root/API review
`f38350cb6f2f45c08bb570beaf586e41` suggested denying existing main history; this was
rejected as contrary to the specifically approved new scope. Clarifying follow-up
`ec64b17e2a0e4998acfef51cf80d614d` found no concrete defect under the actual scope.

Frontend review `40139aaec53147fca9b79d9b1f7c6390` led to a component-local
Authorized/generation/scope guard in addition to the parent's existing guard.
Review `0ae90faa0c5742319aa42f74d6657f05` led to explicit rejected/undefined-fetch
handling, so an unavailable sample does not leave an authorized view loading forever.

The first final-review packet was rejected by the local validator before any model
review because file hashes were missing. Corrected final job
`hids-copilot-review-3d61221ab7114dcda17f939fcab767a5`, normalized packet
`329b4fa9828bc9a4af5dcbe621533bc3f85059b0b1ea2724db2b1723ab5df4f9`,
identified an unchecked partial `os.write` in the mount writer. Candidate `.54`
loops until the full fixed text is written and rejects zero progress before reload.
An actual root-private fixture forces three-byte writes and verifies complete content
and normal owned mount removal. The review reported zero file changes; advice was
independently checked and applied locally.

## Remaining promotion and portfolio gates

- Resolve the actual new-view failure and pass live source/TLS/sandboxed-browser/Stop.
- Pass original-VM installation, existing-view regression and new stopped-source
  authorization/file/mount/real expiry acceptance, preserving all original data.
- Verify installed payload, original IDs/keys/empty choices/accepted Audit archive,
  no reusable authority, stopped product/test units, installer handoff and checksum.
- Rehearse the [portfolio demonstration](../PORTFOLIO_DEMO.md), inspect safe screenshots,
  and reconcile current-state/operator documentation before publication approval.

Human/screen-reader testing, representative workloads, broader detection, process
context and calendar activity time, original VM desktop/default-reboot reliability,
and production release readiness remain outside this bounded acceptance.

## Timing diagnosis and phase independence

The `.55` direct negative probe timed out and incorrectly failed the live harness
before it exercised the public capture fallback. The harness now calls the actual
public capture for the empty/unavailable case, while separately requiring a genuine
committed-event proof and positive protected view. A later `.55` retry and `.57`
opened the new scope but did not confirm positive HTTPS evidence. These remain
failed, preserved receipts.

Metadata-only profiling of the stopped guest showed that the configured nonce did
not match its retained sample. A production-budget helper was killed at five seconds;
a second run timed out at about 4.56 seconds before reaching evidence. The first
full unit batch took about 2.42–2.46 seconds and the filesystem preflight about
1.11–1.36 seconds, leaving insufficient time for the rest of the assessment and
additional producer. Trace receipt: `/opt/hids-portfolio57-diagnostic.ya9clp62/profile.log`.
No event payload, source activation or evaluation was used for that diagnosis.

The opt-in mode now attempts SSH evidence first under the same root operation lock,
using actual fresh before/after source-unit identities. Both metadata producers
share the original four-second window and five-second owned-helper watchdog.
The broader status phase uses bounded fixed-unit batches and the unchanged filesystem
assessment; ordinary status mode remains on its original path. A valid independent
sample can survive broader metadata failure, while absent/failed samples cannot
reuse an old nonce. The briefly implemented cached-before shortcut was removed;
the core proof always obtains its own actual before and after unit readings.

Batching review `hids-copilot-review-0d4c04bd74a143339b1b491f52ebb3b7`, packet
`8322b2b5e7f96abe3991d5ab7124ce534f5610aed7ec50bcc96cf2a51eaac600`,
identified the reload-retry gap. The fixed root-only, zero-byte pending marker is
created and synced before owned drop-in removal, retained after failed reload, and
removed only after successful reload. A missing drop-in with that marker triggers
recovery; a view that never used this mode remains a no-op. Unknown overrides or
unsafe markers are preserved/refused.

Final correction review `hids-copilot-review-84509db5212e45958a0885aad6f06281`, packet
`3fa36d39ab6ee0962468d6d2c1f6ab4dfeb3cfb3a2d1b4edd6f7ee46a3b547f3`,
suggested read-only-descriptor fsync could break Linux retries. This was not applied:
the actual Ubuntu recovery fixture passed that exact path, and an independent
read-only regular-file fsync succeeded. Private proof file:
`/opt/hids-portfolio58-launch.a27fqt4s/readonly-fsync-proof`. This is Linux-target
behavior, not a claim of portability to every Unix platform.

## Emulator interruption — not a product pass

The `.58` parent received no final JSON after its guest connection closed.
Its emulator journal records `code=dumped, status=6/ABRT`, with about 1.3 GiB peak
memory and 6m 2.775s CPU over 10m 56.728s wall time. LimitCORE remained zero; no guest
memory dump was requested. Parent receipt `/opt/hids-evidence58-live-run.hi0trw_4/report.json`
records failed/unconfirmed guest cleanup, stopped emulator and preserved original
`.49` state/package. Do not claim the in-guest test completed or that all guest
cleanup was observed before that abort.

With the emulator stopped, `qemu-img check` reported no image errors; no repair was
requested. The safe fallback changes only the owned lab emulator from multi-thread
to single-thread TCG, retaining two virtual CPUs, 1,536 MiB guest RAM, the 3-GiB host
cap and other limits. Private stderr is enabled to diagnose any repeat. This does
not change the original VM, HIDS privileges, source policy or diagnostic deadlines.
Package recovery subsequently completed as recorded below; final live acceptance remains in progress.

## Isolated package recovery after the emulator abort

The safer single-threaded emulator remained running, but the normal reinstall
refused its preflight. Read-only diagnosis established that all three static
`DEVELOPMENT_PACKAGE` markers had two links after the interrupted unpack, although
their bytes exactly matched the verified package marker. This refusal is the
intended hardlink guard; it was not weakened.

The lab recovery extracted only those three fixed marker payloads from the exact
`.58` artifact, verified its package checksum and each marker's ownership/mode/
bytes, and required every product unit stopped. It moved each old marker into a
private archive and created an exact single-link replacement. No marker contents
were guessed and no source identity, key, history or choice file was reconstructed.
Guest receipt `/opt/hids-package-marker-recovery.0_qnqpdo/report.json` reports all
three archived paths and byte-preserved source/configuration/key state; marker
SHA-256 is `d03640313100ef816a481a86d1b1fca216cacb2b32dc53a5e7b5d2303d2db009`.
Parent log `/opt/hids-portfolio58-recovery.s2s_89iq/repair.log` retains the result.

The subsequent **normal** `.58` reinstall succeeded in 29.3 seconds and
`dpkg --verify hids-development` returned no changed payload files. The one
interrupted installed Ubuntu package `python3-pyasn1` was completed through normal
`dpkg --configure python3-pyasn1`; a fresh `dpkg --audit` was empty. No unrelated
package database was reset or restored, and the original Linux 2 installation
remains `.49` pending final live acceptance. These are isolated lab recovery
results, not an automatic product recovery feature or a passing end-to-end test.

## Freshness diagnosis and `.59` candidate

The preserved `.58` observed run
`/opt/hids-evidence58o-live-run.43stswde/report.json` failed its positive HTTPS
check. Three explicitly reopened root sessions returned HTTP 200 and correctly
bound sample/session nonces and boot identities, but the samples were already
33.946, 35.740 and 34.302 seconds old. The first private sample reported delivery;
the public endpoint correctly suppressed that claim after its 30-second lifetime.
This established a lifecycle-ordering problem, not permission to extend freshness.

Candidate `.59` performs the optional mount configuration and daemon reload
before starting the root snapshot. The backend remains stopped until normal
startup; no session, collection authority or data is exposed by that earlier
configuration. Sample collection, diagnostic budgets, authorization boundaries and
the 30-second lifetime are unchanged. All seven automated build-controller stages
passed. Actual source-to-HTTPS-to-browser acceptance remains required.

On November 28, temporary Mac connection files had expired. The SSH public key
was checked again directly on Linux 2's console before recreating private temporary
connection files. The original installation was confirmed as `.49`. A bounded
`.58` to `.59` test of the preserved isolated guest started with receipt
`/opt/hids-evidence59-live-run.tmf71vt_/report.json`; its in-progress status is not
a passing result. Original records and failed receipts remain preserved.

The focused `.59` ordering review completed on November 28:
`hids-copilot-review-d7e8159410b445b2befb8832f7734eaf`, normalized packet
`bb2901616e88aec1cf5d842fa7fe4e8b8a2890c7127cb836c8bf8cfba8b5c7b1`.
It found no concrete defect. The reviewer received only `dashboard_launch.py` and
`ssh_capture_evidence.py`, with no native records, credentials, model tools or
edit authority; it reported no changed files. This review does not substitute
for the still-required live acceptance. The `.59` regression receipt reports
433 Python tests, with all named client, HTTPS, type-check and frontend build
phases passing; browser/install stages are separately recorded by the build controller.

## November 28 live result and usage stop

The `.59` isolated run `/opt/hids-evidence59-live-run.tmf71vt_/report.json`
**failed**; guest receipt `/opt/hids-evidence-live.2p7o2nch/private/report.json`.
Normal `.58` to `.59` upgrade, explicit source start, zero-capability roles, actual
new retained SSH entry/live-backend binding, old-scope denial and new scope passed.
The first HTTPS sample was correctly bound and nonstale at 25.749 seconds, but
its delivery flag was unconfirmed. A later explicit reopen exceeded the existing
20-second HTTPS readiness budget; its cleanup reload also exceeded 15 seconds.
The parent subsequently confirmed scoped guest cleanup, stopped the emulator,
and verified original data/package preservation and stopped original sources/viewer.
The completed controller was stopped. No browser-positive acceptance is claimed.

Weekly account usage reached **18% used** during this in-flight run. The agent
incorrectly treated that as the stopping boundary; the owner subsequently clarified
that the checkpoint is **18% remaining (82% used)**, with continuation allowed
after notification, and resumed work. Only monitoring/cleanup and this handoff followed; no promotion,
commit or push occurred. Original Linux 2 remains `.49`. Prepared guarded scripts
`/opt/hids-portfolio59-accept._k5yr6ar/{install59,handoff59,final59}.py` were not run.
On resumption, distinguish the remaining bounded diagnostic availability and
cold guest readiness issues; do not extend freshness or diagnostic deadlines to
produce a pass. The single-threaded emulator remains a slow test-environment
fallback after the preserved multi-threaded emulator abort.

## Split installation and functional environment — resumed November 28

The owner corrected the usage checkpoint and instructed continuation. A new
bounded functional run uses the already-installed `.59` package in the preserved
isolated guest, with multi-threaded TCG restored only for this no-install run.
The original emulator abort occurred during package unpack; that failed receipt
and the safer single-threaded normal-upgrade result remain retained. The new
functional run does not claim that emulator stability is established.

The harness's explicit `--verify-installed-package` option checks the supplied
artifact checksum, exact installed version and clean `dpkg --verify` result; it
does not execute or claim another upgrade. The default path still performs a
normal installation. Test source SHA-256 is
`e52fa9926675e40e26bbc49939afd0e4b4752566ca49e7a18261f5e00643ceee`,
separate from the immutable `.59` runtime source. All original source, peer,
authorization, freshness and browser assertions remain required. Memory/CPU caps,
loopback-only access and scoped cleanup remain unchanged.

Run `/opt/hids-evidence59-functional-run._28pwhce/report.json` is in progress.
Promotion is guarded on both a fully passing functional result and the separate
`.59` normal-upgrade check from the earlier receipt. No original upgrade has yet
been attempted.

The first functional-only receipt ended failed but established actual positive
HTTPS evidence: the correctly bound sample reported delivery at age 16.509 seconds,
with old-scope denial, no additional SSH/search rights and a read-only file mount.
A redundant stop/reopen immediately before the browser then exceeded HTTPS
readiness. Parent scoped cleanup, stopped emulator and original preservation passed.

The browser harness now prepares its fixed policy/script before sampling and uses
the same fresh authorized view for HTTPS and the ordinary browser; every positive
DOM and 30-second freshness condition remains required. Its source SHA-256 is
`e5a9924671800c92bd67a8c1358ee618888b38bb79eab6dc623e154fcb7ee427`.
Retry `/opt/hids-evidence59-browser-run.mq_x1459/report.json` is in progress.
The `.59` runtime remains unchanged. A separate attempt to submit this test file
for Copilot review was refused before model invocation because the existing
reviewer's source-path allowlist excludes `tests/`; the allowlist was preserved.
The passing focused `.59` runtime review above remains valid, and no passing
Copilot harness review is claimed.

## Final `.59` acceptance — November 28, 2026

The resource-adjusted nested-browser run
`/opt/hids-evidence59-resourced-run.az8bskt_/report.json` failed. Its sanitized DOM
diagnostic established that the browser was authorized, the panel existed and all
access-limit checks held, but the panel correctly reported stale evidence. The
positive HTTPS sample was 17.545 seconds old before cold Chromium startup. More
guest memory did not make this a passing cold-browser timing result. That run also
retained a failed source-cleanup check; parent cleanup and emulator stop subsequently
completed. All such failures remain retained and are not superseded as passes.

The accepted functional test instead used **isolated guest source/API plus native
Linux 2 ordinary sandboxed browser**, through a temporary host-key-pinned SSH
forward bound only to `127.0.0.1:18765`. The browser still checked the actual guest
server's direct-leaf TLS certificate, used a fresh private HOME/NSS/profile and
received the one-use bootstrap over private pipes. No certificate bypass, CA,
public listening interface or remote product feature was added. This is a labelled
lab topology; it does not establish cold nested-browser usability within 30 seconds.
The guest had two virtual CPUs/3 GiB RAM with a 5-GiB emulator cap and 300% CPU
ceiling; the native browser controller also had explicit memory/task/time limits.
These are test-environment limits, not product resource benchmarks.

Live receipt `/opt/hids-evidence-outer-browser.mbtlyqtf/private/report.json` passed
**23 guest / 10 outer checks**: exact installed package, explicit SSH interval,
zero-capability reader/backend, actual committed-entry evidence, old-scope denial,
positive nonstale HTTPS, no SSH payload/search/control rights, read-only projection,
actual native-browser positive panel, scoped Stop, no stopped-source latch reuse,
empty guest choices, preserved prior history/logging policy and clean package.
The temporary tunnel/browser policy and emulator were stopped; original Linux 2
data, package and empty choices were preserved. Source/script/controller changes
are test-only; immutable `.59` runtime inputs were not changed.

The restricted topology/browser-helper review completed as
`hids-copilot-review-f00cdd52ce694b25bd5bf20d0cd2fea4`, packet
`3c0514dfa5ad67be71586cb194612e3072af9b15742112f9483725a752ad7a2b`.
It noted that tab creation alone cannot prove loaded content/TLS. Independent
inspection confirmed the harness attaches to that newly created exact-origin tab
in a fresh profile and waits for actual Authorized/positive-panel/no-controls/
no-SSH/no-search DOM assertions; it does not treat tab creation as success. The
unchanged helper rejects TLS-bypass/sandbox-disabling flags and installs only the
provided local leaf into its transient trust database. The passing runtime review
above remains separate; no review of excluded test-file source is claimed.

Normal upgrade was separately verified in the preserved single-threaded `.59`
receipt `/opt/hids-evidence59-live-run.tmf71vt_/report.json`; that overall failed
receipt is still failed. The passing split functional run verifies the exact
existing installation and does not claim another install or first installation.
Automated fresh/upgrade installation receipts are
`/opt/hids-package-acceptance.6nyfocbm/report.json` (**18**) and
`/opt/hids-package-acceptance.e0sikkzr/report.json` (**20**).

Original Linux 2 then passed the guarded update and installed gates:

- `/opt/hids-install59.czo6wvyc/report.json`: all three stages passed.
- `/opt/hids-status-install.k77zlt5a/report.json`: **25** installation/status checks.
- `/opt/hids-status-ui.i1bxvw46/report.json`: **18 browser + 8 controller** checks,
  including search, SSH/finding navigation, field limits, keyboard use, expiry and logout.
- `/opt/hids-evidence-installed.bmttegnx/report.json`: **15** new-scope/rights,
  read-only file/mount, no source activation, real 30-second expiry and preservation checks.
- `/opt/hids-handoff59.21nq5rgg/report.json`: verified installer/current instructions
  plus all twenty older installers preserved on the Desktop. Private Mac copy matches.
- `/opt/hids-final59.qysvw5ht/report.json`: **23 independent final checks**,
  exact 789 regular payload files/one symlink, original six process/19 Audit/ten SSH
  records, nine SSH activations with no authority, two SSH evaluations/one finding,
  IDs/keys and empty v2/revision-26 choices. No owned test emulator or product/viewer/
  evaluator remains active, no reusable source/rule authority and no loaded new-view mount.

The approved Audit archive remains SHA-256
`a4b72dbe5cb77d97afb3637262a3d17e8f7a652727c8b6c9e1c7b770fa78cd9a`;
missing historical raw bytes are not claimed recovered. Resource/sustained worker
receipts remain `.48`; full-VM direct first-install/process/browser/reboot remains
`.47`. No human/screen-reader, production, representative-load or `.59` reboot
acceptance follows from this closeout. No commit/push or Mac system change occurred.

Final repository review compared all **217** snapshot inputs under `api`,
`collector`, `engine`, `frontend`, `packaging`, `shared` and `rules` against the
canonical checkout: no changed/missing/extra inputs, excluding snapshot-ignored
`.gitkeep` placeholders. Later changes are test controllers and portfolio/handoff
documentation. Reviewed entry-point links, changed test syntax and `git diff
--check` passed. A limited scan of tracked/nonignored source found no VM-password,
common GitHub-token or private-key-body matches; this is not an exhaustive secret audit.
All documented current receipt paths exist and no product/test unit was running.
There are **195 pending files** (46 modified, 149 new), including accumulated
earlier approved work. Git commit/push still requires the owner's specific approval.

## Owner-requested final pass before local commit — November 28

The owner instructed one additional test pass, then a local commit. Push was not
authorized. First attempt `/opt/hids-final-pass59.rfklcuq1/report.json` failed in
the installed browser controller's final live Audit-prefix guard. The underlying
browser checks passed; the guard rejected a file-identity/link/size condition.
Host policy remained 8-MiB/five-file ROTATE. Rotation or a pathname race is
consistent with the failure, but the completed process did not retain enough
metadata to distinguish them. The failed result is preserved and is not a pass.

The fixed accepted archive still verified against its original SHA. A new explicit
test interval used the same strict, unmodified live-prefix guard: no in-run
rebaseline, archive fallback, logging-policy change or recovered-byte claim.
Full retry `/opt/hids-final-pass59-retry.hpr04hqs/report.json` passed all six stages:
private IPC28; 433 Python/65 client/13 HTTPS regressions and frontend builds; seven
synthetic browser phases; installed browser18+8; installed SSH-evidence15 including
real expiry; and independent preservation23. Regression receipt:
`/home/ivy/hids-copilot-build.uwa242qg/final59-workflow-2455b156501545c6bf00f66df595e977/run-20261129T005152Z-690631f6c521/report.json`.
Latest independent proof `/opt/hids-final59.tbnkz39y/report.json` passed all23
checks. All product/test services are stopped, and the completed verification
controller was stopped. Only documentation whitespace/approval records changed
after the runtime tests; `.59` package and runtime inputs are unchanged.
