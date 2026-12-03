# R-04 implementation and acceptance work

December 1, 2026. **Scoped controlled-guest foundation acceptance is complete**
under the exact owner approval in
[the foundation review](../implementation/process-context-foundation-review.md).
See [the passing native-VM continuation](process-context-native-vm-acceptance.md):
two 42-check context trials and two unassisted final-configuration reboots passed.
Stable `.60` and Linux 2 real stores, saved choices, source units and credentials
remain the protected baseline. No original-workload context activation, broader
feature approval, commit or push follows. The chronological intermediate failures
below remain failed; they do not describe the latest completion status.

## Implemented development pieces

The closed independent Python/C++ contract retains sampled executable-link bytes
as fixed canonical base64 chunks and wide tick/monotonic values as decimal text.
The legacy parsers retain their 256-character string limit. Historical event
association is always unverified; lifecycle records and normalized fields are
unchanged. The native sampler anchors fixed proc entries to a held process
directory, compares endpoint ticks/executable/UID observations and withholds values
on detected changes. Reads remain subject to OS permissions and checks between
operations; no hard syscall cancellation claim is made.

The separate bounded store has current-authority callbacks, admission/commit
checks, crash-safe initialization staging, canonical idempotency and no pruning.
Pending work, rate/queue rejection counters, commit acknowledgements and volatile
control outcomes are separate. The optional root coordinator provisions both
current generation files, fixed root-created Unix endpoints and zero-capability
worker services; context is default-off and consent is not persisted in choices.
The new exclusive `process-context:read` view has bounded frozen list/details and
escaped byte display. Old sessions gain no context fields or route rights.

## Executed receipts so far

- Initial pinned Python store/contract checks passed ten groups on Ubuntu under
  an ordinary user: `/home/ivy/hids-r04-tests.g_a6kzoj`.
- Native/process workflow passed 26 phases on source
  `hids-src-20261201T224346Z-213ebefe1760`, manifest
  `890e9f5a890bc20e9c4d6605d90ce524e7826cae4fd38f716c412ffeaa753451`.
  Receipt: `/home/ivy/hids-r04-workflow.91xe7fxs/results/run-20261201T224438Z-7abccd38184b/report.json`.
  Includes native sampler fixtures, cross-language validation and existing
  lifecycle, receiver, setup and cancellation regressions.
- Combined workflow passed 16 phases on source
  `hids-src-20261201T224853Z-c2e68f8b728c`, manifest
  `90a92f17c24fd5bd2b2688e37fdf9eb2c1b5acc4e9f8a9a0ce4d3187ebb0eb8e`.
  Receipt: `/home/ivy/hids-r04-ui.v9tjl6d_/results/run-20261201T224939Z-9d011ad454d6/report.json`.
  Includes 29 context Python groups (real private streams/SQLite with synthetic
  targets, scope denial, immutable views, faults, revocation, supervision,
  authority and store recovery), prior-family regressions, HTTPS, client checks,
  type checks and three frontend builds. These are not real proc capture tests.

## Failed attempts and restricted reviews

The Mac SQLite leaves staging WAL/SHM after close and correctly refuses strict
publication; authoritative store acceptance runs on the supported Ubuntu runtime.
The initial native sampler test hit a C++ unqualified `sample`/standard-library
name collision; tests now name the intended function explicitly. An intermediate
ordinary-system-Python run lacked the pinned FastAPI dependency, and a legacy
Stop mock exposed missing feature-marker handling; rerunning with the existing
pinned runtime and the correction passed. Prior failed receipts remain under
`/home/ivy/hids-r04-native.daw_xk8w`,
`/home/ivy/hids-r04-workflow.mbsrc8hl` and
`/home/ivy/hids-r04-workflow.isn8_4qh`. No installation was attempted by these runs.

Restricted Copilot core review
`hids-copilot-review-07a44ffd5414424fafd9f31994f9b614` found inconsistent outcome
validation and an interleaving duplicate-insert race. Both were corrected in
Python/native validators and the transaction path, with regression coverage.
The larger runtime review
`hids-copilot-review-7a0c0579f7a14ee59f3aab02bf08c346` failed its bounded output
handling; it supplies no accepted review result. Focused control review
`hids-copilot-review-b84a4875e72b4f56aa2679190cf489b3` found an unwritable volatile
diagnostics directory. An intermediate backend-owned subdirectory was insufficient
for the restricted root coordinator; the final fixed-slot correction and its
actual-role proof are recorded below. Focused access review
`hids-copilot-review-fc08155495884f4995778664b2b72d0d` claimed the context envelope
lacks `historical_event_association`; the closed contract and passing synthetic
HTTP detail test explicitly require and return it. Do not apply its suggested
semantic change; verify the actual browser path and follow up with full contract
context. Further native review and final acceptance remain open.

## Gates still open at the initial implementation checkpoint

Verify the final immutable inputs, optional startup/failure/Stop/restart behavior,
actual packaged role/permission/slice boundaries, frozen UI behavior in a sandboxed
browser, isolated fresh install and upgrade, real controlled future-interval
capture in a disposable Ubuntu guest, capacity/FULL/readonly/crash recovery,
resource behavior and unchanged original state. Keep failed results and exact
source/artifact pins. Do not call this implemented acceptance or activate context
against the original Linux 2 workload. These gates were subsequently exercised
within their declared scopes; see the passing native-VM continuation linked above.

## Continued verification and corrections

Candidate `.61` built with 821 regular payload files, SHA
`e4c52b3c941f6a4ebd0306a49cb4590762cfc2f0734c80fa46f7f551d942476a`.
Its isolated fresh installation passed 18 checks. The first upgrade test
incorrectly required the old native binary hash to remain unchanged. The corrected
guard verifies the installed binary's hash while preserving every source ID,
limit, retained record, choice and key; it does not waive any data preservation.
The failed receipt remains `/opt/hids-package-acceptance.ty3azrnl/report.json`.

Candidate `.62` SHA
`041d5bf6798ac028287e9ffa766184459f5860156dee653c4f545a5674deecac` passed
isolated fresh 18 / upgrade 20 checks at
`/opt/hids-package-acceptance.w7z4lotw/report.json` and
`/opt/hids-package-acceptance.8ca2gdoq/report.json`. Its actual fresh guest
installation, lifecycle capture, HTTPS, sandboxed browser, confirmed Stop and
reboot passed 29 guest / 15 outer checks at
`/opt/hids-fresh-vm.34dzj3pc/acceptance.json`. That guest is temporarily retained
for R-04 follow-up, not final cleanup. All original-state checks passed. A long
SSH-wrapper timeout interrupted result delivery, not the saved guest run; the
completed receipt was independently retrieved.

Candidate `.63` SHA
`5b7b95d68bad4a5bcd299af0a0936d3863af303e92dcc13beb3f9012fef49a9f`
was built from `hids-src-20261201T231222Z-9c1e3f305703`, manifest
`2c9a39f28d87af5e6d59066df917919695160e580a76b512df9ed51848a5191a`.
All eight synthetic browser phases passed:
`/opt/hids-r04-browser-full.fvhak3z3/results/run-20261201T232429Z-d721e5e0f6f6/report.json`.
The context phase passed 12 checks including exclusive scope, hostile bytes,
lossless ticks, keyboard/return focus, paging, narrow 200-percent reflow, late
response after logout, unavailable summary/truncation, and server denial.
The first harness with a 128-task test limit timed out; a focused run and the
full suite passed with 512 tasks for Chromium. Product worker limits were not
changed. Both temporary browser policies were removed; failed receipts remain.

Actual SQLite FULL and eight SIGKILL initialization/commit boundaries passed in
33 context Python groups under an ordinary Linux user at
`/home/ivy/hids-r04-faults.2yt7952n/tests.log`. Real read-only and low-free-space
refusals preserved committed bytes on a new private tmpfs:
`/opt/hids-context-storage.0ivhirl2/report.json`. These use synthetic values and
explicit fixture authorization callbacks, not product activation or live grants.

The first live-trial launcher had a quoting error before deployment/activation;
`/opt/hids-r04-live-trial.5zk6it7a/driver.stderr` retains it. A standalone,
manifest-pinned controller replaces that ad hoc launcher. During final inspection
we found that the root coordinator's existing CAP_CHOWN-only restriction cannot
read or clear service-owned 0700 metadata. The correction adds no capability:
root provisions fixed 0660 control slots in root-owned 0750 directories under the
existing role GIDs. The workers cannot create directory entries. Claims lock and
consume an empty root-provisioned slot; no worker truncates/reuses its startup
claim. The coordinator remembers its provisioned inode and removes only that
volatile slot after confirmed worker exit. Diagnostics use a locked bounded
root-owned slot, independent of SQLite success. Security-data permissions stay
0700/0600. No group membership changes.

The actual restricted-role metadata proof passed three checks, including a root
coordinator with **no DAC capability**, at
`/opt/hids-context-metadata.v4hyn11s/report.json`. Copilot's focused correction
review `hids-copilot-review-6229d0f20be64947907f71f6a2eb7d4c` found no concrete
defect. The native sampler-only review
`hids-copilot-review-8ff86ca25ff548568bb29c217c3bff3a` also found none. Its earlier
larger native review timed out (exit 143), not an accepted result. Contract-aware
follow-up `hids-copilot-review-352560fb2c43419982e676682c9ceea1` withdrew the
false missing-association finding and identified silent summary failure; the
client now explicitly marks unknown truncation, which passed browser acceptance.
The suggestion to add another observation deadline after the five-second
post-KILL window was not adopted: an unconfirmed result at the approved bound
is deliberate; the ten-second TERM/KILL observation contract is preserved.

Candidate `.64`, SHA
`2b23feec36e21ab2570cad25ce8b0b54b4b39c620e23c6138e63da63a746a805`,
built with the corrected metadata layout and passed isolated fresh 18 / upgrade
20 checks at `/opt/hids-package-acceptance.qrg8ovu2/report.json` and
`/opt/hids-package-acceptance.anwu2he1/report.json`. The disposable guest upgrade
completed after its first controller's 180-second delivery timeout. Independent
inspection found the exact installed package, clean package verification/audit,
unchanged pinned baseline files and all source/view units inactive. The failed
controller receipt remains `/opt/hids-context-controller.ulbi3nl_/report.json`.
The reusable upgrade controller now allows the existing 600-second installer
budget and preserves its before-hashes before starting installation.

The first actual context trial failed safely with
`supervision_target_exceeded`: one request admitted, none committed, one failed;
the optional path stopped with confirmed closure and ordinary source cleanup
succeeded. The retained guest receipt is
`/opt/hids-context-guest.ajkmdo30/report.json`, with outer controller receipt
`/opt/hids-context-controller.ipx5pwue/report.json`. This is not positive capture
acceptance. Candidate `.65` adds native `-O2` compilation and initializes the
shared timestamp validator before the reader connects, avoiding cold setup in
timed work. Neither the 20-ms between-operation sampling budget nor the 50-ms
supervision target is extended. Actual sampling, failure/restart checks, final
resources and cleanup remain open. No original-workload context activation or
Git publication occurred.

## Startup and timing follow-up

Candidates `.65` and `.66` passed their scoped native/API/client and isolated
installation gates but did not pass actual context capture. The quiet `.66`
retry retained `/opt/hids-context-guest.i8kju7gf/report.json`: seven requests
admitted, zero committed, explicit supervision failure and confirmed optional
Stop. All failed results remain failures. Its first attempt was correctly refused
because the previous owned interval still needed Stop; that cleanup returned
confirmed Stop before the retry. Ubuntu's post-install `needrestart` kernel scan
also delayed the installer after the package was already configured. The lab
controller now uses that installed hook's supported per-command
`NEEDRESTART_SUSPEND=1`; no OS configuration, kernel or logging policy is changed.

Native producer IPC with synthetic events passed four checks at
`/opt/hids-context-emitter.190t3xdb/report.json`. A separate synthetic timing
comparison at `/opt/hids-r04-timing67.igjq59x8` and guest
`/opt/hids-context-timing.m_s3zd50` measured substantial emulation overhead:
native authority median 0.025 ms on Linux 2 versus 2.030 ms in the nested guest;
whole fake-I/O sample calls 0.348 versus 23.460 ms. Eight of ten unthrottled guest
fake-I/O samples fit the sampling window. Python fresh-authority medians were
0.123 versus 6.623 ms. These are synthetic diagnostic measurements, not product
resource acceptance or actual proc observations.

The receiver previously admitted producer batches while a timed reader request
was waiting, spending that request's allowance on unrelated work. It now sends
pending dispatch/ACK frames promptly, prioritizes the reader, defers producer
reads and diagnostics fsync during active work, and waits on readiness rather
than repeatedly polling authority every 10 ms. The native idle wait is 50 ms;
ready input/output wakes it immediately. All grant checks, the 20-ms sampling
window, 50-ms supervision target, queue/rate caps and 50-percent CPU cap remain.
The slice's scheduling period is 10 ms to reduce long throttle stalls. Actual
guest `cpu.max` was verified as `5000 10000`, not merely the requested property.
Native context UUID validation uses exact fixed-width checks; 1,440 additional
source-identifier position mutations check agreement with the unchanged Python
grammar. Legacy lifecycle/pilot validators stay unchanged.

Candidate `.68` failed a regression because expiry of the supervision wait hid
the more precise revoked-authority reason. A fresh authority check on that failure
path restored the existing refusal classification. Candidate `.69` passed the
regressions, native producer proof and isolated fresh18/upgrade20 checks at
`/opt/hids-context-emitter.92qqrkkl/report.json`,
`/opt/hids-package-acceptance.clj2znfq/report.json` and
`/opt/hids-package-acceptance.wvxlmolg/report.json`. Its real guest result remains
failed at `/opt/hids-context-guest.s7s7p1dn/report.json`.

The later trace identified a separate startup defect: the lifecycle backend's
existing **ten-second collector-connection allowance** began before optional
workers were initialized. Under emulation it expired, and its still-listening
socket reactivated a different backend invocation. The exact-identity Stop guard
correctly refused that unrecorded invocation. Its observed exited unit identities
were preserved privately before lab-only cleanup; the product guard was not
relaxed. Optional setup now finishes before the lifecycle backend/socket start;
existing READY, connection, ACK and idle limits are unchanged. The regression
executes optional success, optional setup failure and Stop-during-setup through
the coordinator, verifying that no core allowance is consumed early or core
worker started after Stop. Socket metadata also now represents an absent
`MainPID` as zero only for the fixed socket unit, preserving its invocation ID;
service metadata missing that property still refuses.

Candidate `.71` SHA
`086d9a9baa5edfe9f163926726af863386d7938262c5bd20b58cc178c9f17e25`
passed native/dashboard workflows and isolated fresh18/upgrade20 checks at
`/opt/hids-package-acceptance.04jnqe4t/report.json` and
`/opt/hids-package-acceptance.t3lxosht/report.json`. Its test worker waits for the
matching lifecycle runtime before creating the future child. Actual lifecycle
initialization and confirmed final cleanup passed, but context still exceeded
supervision: `/opt/hids-context-guest.9ox497ra/report.json`. Reboot acceptance was
not reached and must not be claimed. The owned emulator was orderly powered off
and restarted after confirmed source/view closure to renew its bounded lab
lifetime; its prior serial log and all disks/keys/failed receipts were retained.

The current performance correction specializes native root-grant validation to
the sole root writer's existing canonical JSON encoding. Each call still checks
the root-owned, non-writable parent chain afresh, reopens both fixed current
paths, validates regular/single-link/root-owned/0444/bounded files, parses fresh
strict uint64 expiry values, compares complete expected canonical fields and
checks equal future expiry plus the current boot. It caches no grant, descriptor
or validity. Nonnormal encoding fails closed. Generic configuration parsing and
the Python validator remain unchanged. Nineteen native negative/revocation cases
are being exercised before actual capture. Restricted Copilot review
`hids-copilot-review-3684281c029d499282509489cfc47fa1` found no concrete defect in
this correction. No data, permission or resource ceiling was expanded.

Copilot timing review `hids-copilot-review-510239f35c9f400aaaf913a4176d49b5`
claimed slow COMMIT would trigger the next sampling timeout. Context-aware review
`hids-copilot-review-b3308dd9bec34e71b4015d08a35dd87d` withdrew it: the timer is
cleared immediately after confirmed COMMIT and before the next loop. A real-stream
70-ms slow-commit regression verifies that stored ACK follows the confirmed row;
no hard commit cancellation is claimed. A separate producer-admission regression
proves new producer work cannot starve the in-flight reader before its first
commit. The original Linux 2 remains installed `.60`, stopped and preserved.

## Latest verification and environment decision

This section records the intermediate state before the additional VM approval.
The later [native-VM continuation](process-context-native-vm-acceptance.md) closes
the actual controlled-context gate without relabelling these earlier failures.

December 1 Pacific; immutable run identifiers below use UTC and therefore include
December 2. No deadline, sampling attempt, privilege, field or access scope was
expanded to make a trial pass.

The canonical native authority correction passed 19 negative/revocation cases.
Candidates `.72` and `.73` still failed actual sampling supervision at
`/opt/hids-context-controller._kojg8nj/report.json` and
`/opt/hids-context-controller.1qab3u_u/report.json`. Confirmed final closure and
original-state preservation passed; dependent positive-sample gates did not run.
Candidate `.74` passed its build workflows but was not another actual capture
attempt. All failed receipts remain retained.

Further bounded corrections preserved the approved grammar and fresh authority:

- Native stat/UID parsing uses string-view tokens instead of streams, with the
  previous stream parser retained as a synthetic differential oracle. All 319
  sampler/parser checks passed. The closed native request/result validators no
  longer parse their own just-validated serialization again; incoming wire data
  still uses the bounded duplicate-aware parser.
- Python authority validates lexical canonical paths and freshly checks every
  root-owned, non-writable ancestor, then opens the fixed leaf with NOFOLLOW,
  NONBLOCK and CLOEXEC. This removes a duplicate path-resolution traversal, not
  a permission/revocation check. Two new security tests exercise unsafe ancestors,
  noncanonical paths and repeated fresh checks.
- A root-staged, hash-pinned native fixture runs under zero-capability
  `hids-process` before collection. Only after consent does it fork one future
  child, held stable on its private pipe. A successful fork sample is required
  before exec/exit. This removes the large Python helper exec from the timed
  workload; it does not backfill, retry or fabricate a product request.

Restricted Copilot reviews found no concrete defect in the canonical native
authority (`3684281c029d499282509489cfc47fa1`), parser correction
(`5350ad68db404581b722c61f4925b1b1`) or Python fresh-path checker
(`96f0e7ca6e6e4dd09398ca7b6c21e55e`). Their permitted packets contained selected
source only, with tools and edits disabled. The test-only native fixture remains
outside the review packet allowlist and was checked by compilation and controlled
execution instead.

The startup review `493e4f74c8744743abadd8e189f9aa97` suggested reporting optional
closure after a failed intent-consumption operation. That suggestion was not
adopted: unreadable or mismatched context metadata cannot prove prior workers and
authority closed. The conservative Unknown/unconfirmed guard remains; ordinary
optional startup failure has separate tested teardown and core-continuation paths.

### Exact latest artifact and passing scoped gates

Candidate **`0.1.0~dev20261201.75`**, SHA-256
`ccadc87940e69f7ba7aa87dcecea31f880a2c0b9b2d8f03786c0ba198841f35a`,
built from `hids-src-20261202T051932Z-bea7e33b5434`, manifest
`8b89e0fb31ca0a737f8ab82277542b240f292da064bcfabb516d776523c747a2`.
It has 824 regular payload files and is 3,221,058 bytes. It is a private candidate,
not the installed original-VM build.

- Native workflow: 28 phases passed, including 38 context Python groups, 319
  synthetic sampler checks and 1,883 cross-language cases (806 accepted / 1,077
  rejected). Receipt:
  `/home/ivy/hids-r04-candidate.jyjbm82g/native/run-20261202T052027Z-b01b0c2c0b97/report.json`.
- Dashboard workflow: all 16 phases passed, including prior-family/authorization
  regressions, HTTPS, client/type checks and three frontend builds. Receipt:
  `/home/ivy/hids-r04-candidate.jyjbm82g/ui/run-20261202T052027Z-885937775c5e/report.json`.
  The earlier eight-phase synthetic browser receipt remains pinned to its own
  source; the 62 relevant UI/API/browser inputs were compared unchanged. This is
  not a new actual sampled-data browser pass.
- Native producer IPC and 19 authority negative cases:
  `/opt/hids-context-emitter.73d0kqup/report.json`. Fake-I/O authority/sample
  timing medians were 8.584 microseconds / 127.210 microseconds on Linux 2;
  these synthetic measurements are not actual procfs or product latency claims.
- Isolated fresh installation **18** checks and `.60` upgrade **20** checks:
  `/opt/hids-package-acceptance.voyk70ao/report.json` and
  `/opt/hids-package-acceptance.bajxom60/report.json`.
- Full ordinary-user Python regression: **861 passed** at
  `/home/ivy/hids-r04-final-regression.b4a06hny/report.json`. Source
  `hids-src-20261202T053823Z-82deb53fa6f7`, manifest
  `1cbdff5a8fced00b56bd3995e9903663f3d0eb5228fe4a35e2a3f5956da32b25`.
  Exact comparison found only snapshot metadata and `test_m1_python.py` changed
  versus `.75`; runtime/build inputs are identical. The older M1 test set a
  process-wide umask without restoring it, breaking the later archival test's
  expected fixture permissions. It now registers cleanup immediately after
  changing the mask, including if setup fails. No archive/runtime policy changed.
  Earlier broad runs at `/home/ivy/hids-r04-final-regression.6fmwy5vs/report.json`
  and `/home/ivy/hids-r04-final-regression.nwbz2vqq/report.json` remain failed:
  the first also lacked the required native sender fixture environment. The final
  run uses the compiled pinned sender and the expected initial test umask.
  Python emitted database ResourceWarnings in mocked tests; these were not test
  failures, and no warning-free or long-duration resource claim is made.

### Actual trial remains failed

Outer receipt: `/opt/hids-context-controller.rr5sri9d/report.json`.
Guest receipt (on the retained guest disk):
`/opt/hids-context-guest.zee_asch/report.json`.

The trial verified default-off behavior, both explicit confirmations, fresh
optional activation, zero-capability roles/native parent, 128-MiB/eight-task
slice limits, actual `cpu.max` of `5000 10000`, and matching lifecycle initialization
before creating the future child. The first request was admitted but exceeded
the unchanged 50-ms supervision target: **one admitted, zero committed, one failed**.
The required positive sampled executable was absent. Optional Stop was confirmed;
the fixture exited and final core/optional units were inactive. Actual positive
sample, subsequent fault/core-continuation, actual context HTTPS and context
reboot acceptance are still open. Earlier synthetic/browser/lifecycle passes do
not substitute for them.

The nested guest uses software emulation with no `/dev/kvm` in either guest. The
synthetic comparison above demonstrates overhead, but does not establish the
sole cause of this real failure. More identical retries are not a completion
strategy. The proposed next experiment is a fresh hardware-accelerated Ubuntu VM
in UTM, with the same package, timing/resource limits and acceptance assertions.
[Concrete scope and Mac approval request](../implementation/process-context-test-environment-review.md).
No additional VM was created. Original Linux 2 context activation remains excluded.

### Cleanup, emulator interruption and original preservation

One owned emulator invocation aborted earlier with SIGABRT; the cause is unknown.
Its metadata/serial evidence is retained at
`/opt/hids-fresh-vm.34dzj3pc/emulator-abort-evidence.json`. A private temporary
diagnostic override raised the **emulator harness** task ceiling from 32 to 96
and captured stderr; no product slice was relaxed. A thread-limit explanation
remains a hypothesis. The later invocation completed orderly guest poweroff,
with no diagnostic stderr bytes; this does not prove the abort's cause resolved.

Final lab cleanup passed six checks:
`/opt/hids-r04-closeout.et5glebe/report.json`. Guest source/view units and context
authority were closed before poweroff; the emulator has no PID and is inactive.
Its own diagnostic runtime override was removed and systemd reloaded. The initial
cleanup assertion saw systemd's `RemainAfterExit` active/exited state after QEMU
had already exited successfully; explicitly stopping that owned unit released
the runtime definition. Disks, private logs, keys and failed receipts are retained.
Earlier temporary browser policies had already been removed.

Independent original preservation passed **25 checks** again at
`/opt/hids-final60.aqsv59u3/report.json`: installed `.60` and its exact 789 regular
files/one symlink, original data/IDs/keys, six process / 19 Audit / ten SSH records,
nine SSH activations/no authority, two evaluations/one finding, empty v2 revision-26
choices and all 22 Desktop installers remain intact. Managed sources/evaluator/
viewer and every owned emulator are stopped; no new-view mount or reusable
authority remains. The accepted Audit archive pin and fresh live prefixes passed.
No original VM reboot, Mac setting/software change, commit or push occurred.
