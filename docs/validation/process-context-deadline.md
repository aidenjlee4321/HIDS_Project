# R-04 complete-reply deadline hardening

December 2, 2026. This is a reversible correctness follow-up within the approved
R-04/CE-3A boundaries. No extra collection, field, permission, worker privilege,
request retry, schema, rule or timing/resource allowance is introduced. Stable
Linux 2 `.60` remains excluded from context activation or package replacement.

**Current candidate: `.80`.** The initial `.78` storage-handoff check was too
strict and is not accepted. The corrected implementation checks complete reader
frame receipt, retains that timestamp for native timing validation, and preserves
the existing behavior for slow backend validation/COMMIT. The chronological
failures and correction follow; installed `.80` warm/post-reboot functional acceptance and final preservation/
shutdown passed, as recorded at the end.

## Initial hypothesis and regression (superseded interpretation)

The `.77` backend checked its 50-ms supervision target before receiving a reply.
It could then spend time framing, authorizing, decoding and validating that reply
without checking the target again before storage. A reply readable within the
target could therefore be handed to storage after the target elapsed.

A deterministic Linux AF_UNIX/SQLite regression advances an injected monotonic
clock during reply decoding or validation. Both late cases failed on unchanged
runtime at `/home/ivy/hids-deadline-repro.xpbhf_xh/`: an ACK arrived instead of the
then-expected refusal. The later trace showed that this expectation was wrong
for an already timely reader reply. The exact-target case and six preexisting IPC cases passed.
Reproduction source `hids-src-20261202T113715Z-324d908a84c1`, manifest
`a9e06eae6cbd43caf8ca73130469aa32ef76efdab489d0c5461b2bbf1723f690`.
No OS clock, host process, workload data or sampling limit was changed.

`Pending.finish` now receives the same dispatch deadline from `serve` and checks
it after authorization/provenance/validation, immediately before `store.put`.
An overrun is the existing `supervision_target_exceeded` failure, with no stored
row or ACK. The exact boundary remains admissible. A timely storage handoff may
still complete a slow COMMIT and acknowledge it after confirmation; this is no
hard syscall/COMMIT cancellation guarantee. The 20-ms native window, 50-ms target,
250-ms age and CPU/memory/task/queue/rate limits are unchanged.

The fix closes a late-acceptance gap. It does **not** explain or eliminate the
previous warm-run scheduling timeout, nor make continuous sampling reliable.
Both context views now explain that optional sampling can stop at its time or
resource limits and that missing samples do not establish absence of activity.
No live status access or positive health claim is added.

## Review and verification so far

All **41** focused context tests passed at
`/home/ivy/hids-deadline-fixed.ruhcgjwi/`. The subsequent source includes a fourth
new regression: revocation immediately after COMMIT preserves the row but closes
the connection without an ACK under expired authority. The modified IPC fixture
also explicitly closes its test-only read connections.

Restricted Copilot review `4dbb7eeb786b46a9a02978d61f9128f3`, packet
`02b0e36c394f02cdf38878c721ce5d7389107511506199bff863973d08bdb995`,
suggested removing the existing post-commit authority check. That was not applied:
the approved contract rejects publication after revocation while preserving an
already running COMMIT. Follow-up `2d12e5bbfe1f41c8a65529aed43cef8b`, packet
`bb9f9438000338b246323ba4ec609b839a0de65eebb9e34674fb4d4c4796b5c3`,
confirmed that tradeoff and found no concrete regression. Only selected source
went to the tool-disabled reviewer; no security rows, grants or credentials.

Candidate **`.78`**, `0.1.0~dev20261202.78`, built successfully: 3,230,880 bytes,
827 payload files, SHA-256
`884d656fe03f76006f93b67d50c486bd3d20d07c77bc1835d82cffce3a8483b1`.
Source `hids-src-20261202T114055Z-2c95a9241665`, manifest
`fba59e999f24000d758a757a484e71132eddf789b3f3874b4c1f930b871c409e`.
All **880 Python tests** and **17 dashboard workflow phases** passed at
`/home/ivy/hids-ce3a-build.t8_zqfi7/`, workflow
`ui/run-20261202T114136Z-40e53b529296/report.json`. Native artifacts are reused
only after exact required-input equality and their pinned passing report are
verified by the builder; no collector/native code changed in this follow-up.

The retained native test VM was started within its existing approval; its prior
`.77` closeout data/keys/choice file hashes matched exactly, and all source/viewer
units were inactive. Baseline `/opt/hids-ce3a-receipts/baseline77-for78.json`.
`.78` browser/install gates and installed IPC/live verification remain in progress.
The installed IPC controller is separately pinned as
`88247b5160a9e1ea654e7bb83a176fe455aa986ecf691205a90ab994363b3776`;
it uses the exact installed receiver under an ordinary zero-capability account,
synthetic private sockets/stores and before/after preservation checks.


The `.78` isolated package gates passed **fresh18** at
`/opt/hids-package-acceptance.klmunbno/report.json` and **`.60`→`.78` upgrade20**
at `/opt/hids-package-acceptance.ov7lgs4j/report.json`, preserving Linux 2's state.
The native test VM's nine synthetic browser phases all passed at
`/opt/hids-ce3a-receipts/browser-synthetic.knxn3z1t/report.json`, including the
new sampling-limit explanation, exact request links, unverified identity,
keyboard/return focus, 200-percent narrow reflow, old-scope refusal and delayed
logout clearing. Temporary browser policy removal, HIDS data/key/choice and
logging/PAM preservation, and final inactive sources/viewer guards all passed.
The actual VM upgrade and installed IPC/live acceptance are recorded next.


The `.77`→`.78` actual test-VM upgrade preserved all prior HIDS file hashes at
`/opt/hids-ce3a-receipts/upgrade78.json`. The exact installed receiver passed all
**ten** ordinary-user/zero-capability IPC regressions at
`/opt/hids-installed-deadline.1vydua68/report.json`: late decode/validation refusal,
exact-boundary acceptance, slow confirmed COMMIT, post-COMMIT revocation retention,
stuck reader, duplicate request, precommit failure, reader priority and revocation.
Data/keys/choices and inactive-source/viewer guards passed.

The subsequent live trial at `/opt/hids-investigation-guest.r1l4dr_g/report.json`
remains **failed**: after 12 successful checks it did not observe the positive
owned sample, and diagnostics reported `supervision_target_exceeded`. Fixture
exit and final core/optional inactivity passed; no timing or resource limit was
changed. This repeats the existing scheduling sensitivity rather than validating
its removal. One quiet post-reboot trial is being checked separately. The new
storage-handoff guard has independently passed against the installed artifact;
these are different claims and the failed live attempt is not relabelled.


The quiet post-reboot live attempt also remains **failed** at
`/opt/hids-investigation-guest.3ks6cimc/report.json`: supervision failed after seven
admissions/five confirmed releases, before the controlled positive fixture. The
preceding reboot returned unassisted in 31.057 seconds with all HIDS file hashes
unchanged. Reboot/quiet startup alone is therefore not a resolution on `.78`.

A separate diagnostic trial temporarily selects a lab-only backend clock wrapper
inside the same packaged service identity, namespaces, grants, 128-MiB/eight-task/
50-percent slice and all original timing limits. The bounded trace contains only
function/line, relative monotonic and thread-CPU clock readings, and the exception
location/type; no request, sample, PID, executable path or credential is emitted.
The wrapper is `tests/integration/context_timing_backend.py`, SHA-256
`cef8f438828d81c34242d679c403ae21584c9c24472c316152e30e4d7c034e1e`.
The owned volatile unit override is separately hash-pinned and will be removed
before any uninstrumented acceptance. An instrumented run is diagnosis, not a
replacement passing receipt for either failed ordinary run.


## Timing diagnosis and corrected boundary

The `.78` clock trace failed at `Pending.finish`'s new storage-handoff check,
not while waiting for the reader. In its final request, dispatch was at relative
1,019,939,449 ns, the post-select clock at 1,020,784,073 ns, and the validated
handoff at 1,110,874,441 ns. Backend processing therefore added about 90 ms wall
and 10 ms thread CPU after prompt readability. A one-CPU-only diagnostic still
failed at the same location (about 185 ms wall/20 ms thread CPU); it was not a
fix. These are instrumented diagnostic measurements, not latency benchmarks or
proof of a unique scheduler cause.

The [kernel bandwidth documentation](https://docs.kernel.org/scheduler/sched-bwc.html)
explains quota throttling, and [systemd's resource-control reference](https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html)
describes restricting a unit's allowed CPUs. Those supported a lab hypothesis,
not a reason to increase quotas or alter global scheduling. The exact owned trace
override was removed; the temporary CPU restriction and its generated volatile
property file were removed, followed by reload and verification. Package files
remained exact. All diagnostic failures are retained separately.

I initially applied the reader-response target to later backend validation.
That was an implementation mistake: an already timely reader reply should not
be rejected merely because independent backend validation or a timely-started
COMMIT finishes later. `.78` and its conditional tests are not accepted as the
final correction; the 50-ms reader target and the prohibition on pretending to
cancel COMMIT remain unchanged.

The corrected receiver checks the existing deadline **when each complete frame
is yielded**, before authorization/decoding/validation. It retains that complete-
receipt monotonic timestamp, and requires the sample's native end time not to be
after it. A stall between select and recv/frame completion cannot admit a late
reply. Partial frames never extend the target. Deep validation and storage keep
their fresh grant, byte/shape/provenance and commit checks. No sampled values are
reassigned to historical actors.

The initial updated test wrapper accidentally consumed the framing generator,
so two cases timed out waiting for dispatch. Both the wrapper and runtime now
respect per-frame yielding; no eager list of frames was added. All **44** focused
context tests passed at `/home/ivy/hids-receipt-fixed.mv1vuk9e/`. The twelve IPC
cases now include late-frame refusal, exact-frame-boundary acceptance, slow timely
decoding/validation acceptance, and rejection of a sample that claims to end after
its full reply arrived. Slow confirmed COMMIT and post-COMMIT revocation/retention
remain distinct passing cases.

Restricted reviews `e5fb1622cf144b2796488fe0cbf1d19f` (packet
`f128b4965806e6ffc736bcb1be687adc644405e385fc7d27efde3da427b4674b`)
and final generator-aware `2488ac6a46664eedbf3c330b1ee34716` (packet
`424f54be7e86d65f3df4f819f2ba0544c904c60463e512b191b78f1f63fad068`)
found no concrete defect. The latter included the actual shared Framer source;
advisory review did not replace the regression tests.

Candidate **`.79`**, `0.1.0~dev20261202.79`, 3,230,238 bytes / 827 payload files,
SHA-256 `c43c718e294413266f1427802a6efab17a06e323d087d5398782b74c1e4ff505`.
Source `hids-src-20261202T120419Z-e64a4495fee9`, manifest
`3d90255c66d0f8669d927231a8dda2126a9b713bf168b520a248dfde095dd3b0`.
All **882 Python tests** and **17 dashboard workflow phases** passed at
`/home/ivy/hids-ce3a-build.vq10085h/`, workflow
`ui/run-20261202T120501Z-4d5eff08deb5/report.json`.

All three compiled frontends, frontend source and API source are byte-identical
to `.78`. Its nine-phase synthetic browser receipt is reused explicitly after
that comparison, not rerun or relabelled with another manifest. Reuse receipts:
`/home/ivy/hids-ce3a-build.vq10085h/browser-reuse79.json` and guest
`/opt/hids-ce3a-receipts/browser-reuse79.json`.
Isolated `.79` fresh18/upgrade20 passed at
`/opt/hids-package-acceptance.rhx5f3_c/report.json` and
`/opt/hids-package-acceptance.bhgk4ih4/report.json`; Linux 2 remained preserved.

The actual live harness now waits for a new source-matching backend diagnostic
showing an empty queue before creating the future controlled fixture, rather
than relying on a blind delay. This creates no extra status-query processes,
changes no product behavior and is not a complete-delivery/health witness. Its
separately pinned worker is
`4a6fc724f905c840a875be08bc7dd7dfc7d340b979e1568eac1ee4335dc9f89d`;
the installed twelve-case IPC controller is
`e606e489e02452fc7ad0e94de8c868cda81686e3e7ff167f0f2184f91e0c8af4`.
The standalone harness refinement followed the artifact snapshot; runtime inputs
remain identical. Ordinary actual acceptance uses the packaged backend, no trace
entry point, no CPU-affinity restriction, and unchanged original hardware/limits.


The first `.79` upgrade was refused before unpacking because the trace experiment
had left its empty local backend drop-in directory. The unchanged installer
correctly treats such directories as override conflicts. Read-only preflight
located the refusal; only the two empty directories created by that diagnostic
operation were removed, followed by reload and preflight. No installer guard was
weakened, unknown override removed, original VM modified or failed receipt erased.
The failed attempt remains `install79.stdout`/`install79.stderr`; successful retry
and exact retention are recorded separately.


The `.78`→`.79` upgrade then passed with every prior HIDS file byte-exact, and
all **twelve installed IPC regressions** passed without skips at
`/opt/hids-installed-deadline.whnqh_yj/report.json`. Actual `.79` live acceptance
remains open: `/opt/hids-investigation-guest.qi92vivp/report.json` failed before
the new quiet-queue gate with `supervision_target_exceeded`. Its final sources
and fixture were stopped. This is a distinct remaining live scheduling/load
problem; deterministic deadline correctness is not a substitute for that gate.

A bounded lab-only follow-up tests a tighter admission ceiling: eight requests
per second/burst four, below the approved 32/32 ceiling, with all native20-ms/
reader50-ms/age250-ms and memory/task/CPU bounds unchanged. The production package
still has its original admission ceiling. The wrapper adds a stricter filter
before the unchanged admission path, with fresh authority and duplicate checks;
no request or sample data enter the trace. Wrapper SHA-256
`273fbdffcddd3beaeb431b70d2cda5f79fd2db623478ec029f92425226456a47`.
This is an admission-pressure hypothesis, not a claimed fix or product acceptance.


The tighter-admission diagnostic also failed before quiescence at
`/opt/hids-investigation-guest.i6n6qkeg/report.json`. Its trace now failed at the
post-select supervision check: about **95 ms wall** elapsed while waiting, with
about **0.16 ms backend thread CPU** between the recorded pre/post-wait points.
This is distinct from `.78`'s excessive validation gate. Lower admission did not
resolve the remaining reader-response failure, and was not shipped.

One further bounded scheduling experiment restores original admission and uses
a **2-ms quota period**, while retaining exactly 50% CPU (`cpu.max=1000 2000`),
128 MiB/eight tasks, native20-ms/reader50-ms/age250-ms and the original two-CPU/
2-GiB VM. This changes only the app slice's refill granularity, not global kernel
settings or its CPU allowance. The controlled harness explicitly verifies the
experimental period; its worker SHA-256 is
`c6e239b3fcdf19691ef4fa43aa2737f6fedd0511da239517e74fbac5ef336148`.
Trace instrumentation remains diagnostic only, and its owned override will be
removed before any uninstrumented package acceptance. The original 10-ms period
remains the packaged `.79` default until evidence supports a separate correction.


The 2-ms scheduling-period diagnostic passed **52 live checks** and **seven actual
HTTPS browser assertions** at `/opt/hids-investigation-guest.ce0yvzf7/report.json`.
Actual `cpu.max` was `1000 2000`; 50% CPU / 128 MiB / eight tasks, original
admission32/32 and native20-ms/reader50-ms/age250-ms bounds stayed intact. Observed
slice peak was 15,159,296 bytes, with no memory maximum/OOM events. Normal-Stop
counts were 39 admitted / 37 confirmed releases / one failed; this is still not
lossless or failure-free capture, and stop-time revocation can prevent a release
ACK after a durable commit.

That instrumented result supports packaging the finer refill period, not a claim
that every scheduling delay is solved. The prototype entry point, admission
marker/filter, single-CPU restriction and period override were removed. The
original packaged `.79` 10-ms period and exact package were verified after cleanup.
The proposed `.80` changes only the packaged optional slice's refill period from
10 to 2 ms, with its 50% allowance unchanged; no global kernel, UTM, CPU-count,
Mac setting or data/privilege expansion follows. The R-04 packet explicitly allows
tightening implementation ceilings. Both live harnesses accept an explicit old
10-ms period for old artifacts and default to the new packaged 2-ms period.
Uninstrumented warm/post-reboot trials are required before final acceptance.


Candidate **`.80`**, `0.1.0~dev20261202.80`, built successfully: 3,229,770 bytes /
827 payload files, SHA-256
`03261e5429f4d924af180336840ccec986dd8c9a1d9a05d2ff555c5134cdf783`.
Source `hids-src-20261202T122943Z-76ff6eec246d`, manifest
`b64041522bc13eca87ff1d24f1457eec39184e8c8b56b5d1780add9b38f9dbec`.
All **882 Python tests** and **17 dashboard phases** passed at
`/home/ivy/hids-ce3a-build.2f1a0i4s/`, workflow
`ui/run-20261202T123022Z-1c812783c52c/report.json`. All three compiled frontends,
frontend and API source again matched the tested `.78` bytes; its nine-phase
browser evidence is reused explicitly at `browser-reuse80.json` on that build
root and `/opt/hids-ce3a-receipts/browser-reuse80.json` in the guest.

Isolated `.80` fresh18/upgrade20 passed at
`/opt/hids-package-acceptance.fnwpp0ag/report.json` and
`/opt/hids-package-acceptance.uiux4l_e/report.json`; original Linux 2 state was
preserved. Only the optional slice period changes from `.79`; native input
identity and the existing passing compiled/native report were independently
checked by the builder.

Resource review `098f7ce8737b4bfcae63999b05b18a21` (packet
`d625b159195db20031660a41d310dfc9520c7de40f52b9ef0c347b82717dce1f`)
questioned the existing 10,000-ID completed bound without the bounded Store.
No eviction or retention expansion was added. Follow-up with Store source,
`ed3315bb64fc407db69ae67bbac74856` (packet
`67649be160665a46e32a68fa0ca765509463adad7f896a475b1919d9e19363ee`),
found no reachable defect: Store forbids a 10,001st row before COMMIT, old IDs
are refused before admission, and the 10,000th release is permitted. The reviewed
unit hash is `41a2695d871cb9d63337a11c325e53b88fd01124d616549e4d933dbcd54e6a5c`.
This is a bounded single-writer/no-deletion contract, not an unbounded dedup cache.


The `.79`→`.80` actual upgrade preserved all prior HIDS files, and all twelve
installed IPC cases passed at `/opt/hids-installed-deadline.o1370sjv/report.json`.
The first uninstrumented `.80` run reached positive owned sampling, full source
fork/exec/exit and composed HTTPS/access/mount checks without a supervision fault.
Its overall result remains **failed** at
`/opt/hids-investigation-guest.cn25017w/report.json`: the actual-browser worker
failed while looking for the owned event. It had checked a disabled Next button
before the asynchronous page was loaded. The harness now waits for Page 1 and
for each requested page number before inspecting its rows/navigation, and records
a failure line without printing record contents. This is a harness-only change;
no product/runtime/UI code changed. Both ordinary warm and post-reboot complete
runs remain required.

The separately pinned final browser worker is
`bbd3407f1be0748435ef7cb6604fd9c1595ba2d993f943ba8ae42b5a5f797f9e`;
its live controller is
`0f6ac526fbe7392ed2bc275eb4d867f503d3572dd27697c70db5349c41de9975`.
The product remains the same `.80` artifact and fixed-source runtime inputs.


The ordinary `.80` warm full trial passed **52 checks plus seven actual-browser
assertions** at `/opt/hids-investigation-guest.ls6ks09p/report.json`. It used the
unmodified packaged backend and packaged 2-ms period, no lab trace, admission
filter, affinity restriction or resource override. Positive owned sampling,
unchanged fork/exec/exit, exact request links, fresh/old scope separation,
session-bound handles, actual read-only/masking, partial context, restart/logout,
keyboard/return focus, enlarged-text reflow, prior data/key/choice preservation
and final stopped-state checks all passed. The preserved first `.80` receipt
remains failed; its source sequence passed but its original browser harness did
not. The separately pinned paging fix changes only test synchronization.

Warm observed peak was 12,615,680 bytes, no maximum/OOM events, actual quota
`1000 2000`. Stop diagnostics were 39 admitted / 38 confirmed releases / one
failed; those counters do not establish every admission's disposition or absence
of a capture gap. The post-reboot repeat and final retained-VM shutdown remain
separate checks, not inferred from this success.


The post-reboot ordinary `.80` trial also passed **52 checks and seven actual-
browser assertions** at `/opt/hids-investigation-guest.948yzht_/report.json`.
The preceding unassisted reboot returned in **33.486 seconds**, with every retained
HIDS file hash unchanged and no collection authority. The second complete run
again used only the packaged receiver/unit and original admission, with no trace,
CPU-affinity, admission filter or runtime resource override. Final quota was
`1000 2000`, peak 13,205,504 bytes, and no memory maximum/OOM events.

Second-run Stop diagnostics: 47 admitted / 46 confirmed releases / one failed,
plus one producer queue rejection; no producer rate or backend queue/rate rejection.
This remains best-effort incomplete capture, not a lossless guarantee. The two
ordinary full passes support the bounded scheduling/receipt correction under
this controlled Ubuntu ARM64 configuration; they do not establish sustained or
whole-host production reliability. Prior failed attempts remain failed and no
source/native schema, privacy, privilege or root-approval boundary was expanded.


## Final preserved checkpoint

Final private controller receipt:
`/Users/aidenlee/Documents/ChatGPT/HIDS Project/lab-vms/ce3a/acceptance80.json`.
All **ten** controller checks passed. Following the second full trial, another
unassisted reboot returned in **30.400 seconds**, preserving every retained HIDS
file hash (excluding transient SHM), exact package/IDs/keys/choices, inactive
source/viewer units and no reusable authority. Packaged period2-ms / unrestricted
CPU placement and absence of diagnostic resource/backend overrides were checked.
The VM powered off normally and remains retained; UTM shows Linux 2 started and
HIDS Context Acceptance stopped. Two CPUs, 2,048 MiB, HVF, the previously approved
GIC workaround and no shared folders/clipboard/USB/display remain unchanged.

Private allocated lab output was **5,256,290,304 bytes** (about 4.90 GiB), within
the approved 12 GiB. No retained VM or user file was deleted. The exact `.80`
installer is retained privately at
`/Users/aidenlee/Documents/ChatGPT/HIDS Project/lab-vms/ce3a/hids-development_0.1.0~dev20261202.80_arm64.deb`.

Original Linux 2 preservation passed **all 25 checks** at
`/opt/hids-final60.ycll3uhp/report.json`. Its `.60` package, original records,
IDs/keys, empty v2 revision-26 choices, accepted Audit guards and all 22 Desktop
installers remain intact; sources/viewer stay stopped. It was not rebooted or
stopped, and no original-workload context activation or package promotion occurred.
No Git commit/push, Mac global setting/software change, token reset or purchase
was made. The work remains uncommitted on `extra-development`.

The accepted change is the complete-frame receipt/timing validation and the
finer **same-allowance** CPU refill period, with clearer fixed sampling-limit
wording. `.78`'s over-strict handoff gate, its tests' original interpretation,
single-CPU/tighter-admission hypotheses, failed ordinary trials and browser-test
race remain documented rather than relabelled passed. Success is bounded to this
controlled supported Ubuntu ARM64 build; sustained/general workload reliability,
human/assistive-technology testing and CE-3B identity/graph semantics remain open.
Future timing work should start from a distinct measurable hypothesis, using these
pinned receipts rather than repeating the full acceptance ladder without a change.
