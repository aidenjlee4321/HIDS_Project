# SSH evaluator deadline at transaction boundaries

Restricted Copilot review during the installed `.47` resource follow-up identified
an expiry edge case. Independent deterministic reproduction exercised the real
worker control flow with a deliberately delayed empty-store fixture: the freeze
completed at the exact deadline, yet the worker returned success and marked the
binding completed. The pre-existing per-event check never runs on an empty
snapshot. A final event can also cross expiry after its entry check.

The fix enforces the existing invocation deadline through a worker-specific store
authorization callback: before opening/initializing derived state, at transaction
admission, and immediately before COMMIT for freeze, event/result and completion.
Initialization also checks before its schema commit and public rename. The empty
snapshot path therefore receives the same checks as nonempty evaluation. No new
rule semantics, event collection, access scope, schema, retention or longer
runtime is introduced. The existing systemd 120-second bound stays in force.

An expired transaction rolls back its uncommitted changes. Earlier committed
results remain unchanged and a binding remains pending if completion is refused.
Only a fresh explicit root retry can resume the same frozen binding; no old
invocation acquires new authority. Interrupted unpublished initialization keeps
its existing safe recovery behavior and preserves unknown content.

The guarantee is checked admission and no new COMMIT beginning after an observed
expired deadline. It cannot make the clock check atomic with an OS/database
commit, cancel an already-started commit at an exact physical instant, or erase
previously committed results. Hard service runtime bounds remain a separate
containment mechanism.

Seven targeted regressions cover expired admission, expiry before freeze commit,
final-event atomic rollback, empty completion rollback, preservation/fresh retry,
unpublished initialization recovery, and the real empty-worker control path.
The `.48` candidate passed **402 Python / 60 client / 13 HTTPS** checks, including
all seven new cases and 73 SSH checks in total. Isolated fresh installation and
`.47` → `.48` upgrade also passed. Build receipt:
`/opt/hids-deadline48.0sk9d125/report.json`; workflow:
`/home/ivy/hids-copilot-build.uwa242qg/deadline48-workflow/run-20261117T171307Z-e994b82d8133/report.json`.

Artifact: `hids-development_0.1.0~dev20261117.48_arm64.deb`, **3,299,424 bytes**,
SHA-256 `3a04462a91b14bc025f4d0365a051997ece4f80972efe5699adb21ad4ef902f2`.
Build source `hids-src-20261117T192250Z-9dfe1896e917`, 566 files, manifest
`f6c19e20c5ab4aa7412e23d3bd6fb5283e1398614111cc1f9ed6c1f73115a526`.
Later documentation is separate from this immutable installer source.

Restricted follow-up Copilot review
`hids-copilot-review-3440e56f2f6f45c28fede7e2df591b0c`, normalized packet
`285249ea97a19a9e27a483a97d50f933b7eab1db332f7a9e19688d3916559272`,
returned “No concrete defect found.” Only selected worker/store source was sent,
with zero model tools/file edits and no actual records, keys or credentials.
Independent reproduction, transaction tests and installed checks provide the
acceptance evidence; the reviewer response is not a substitute for them.

All installed stages passed: **25 status checks, 16 real browser checks plus
8 controller checks**, twenty short synthetic worker runs, 29 preservation
regressions and **100 controlled-load worker runs over 300.594 seconds**.
Installed receipt: `/opt/hids-install48.5nlspi0b/report.json`; detailed resource
receipt: `/opt/hids-ssh-resources.u8vhwen6/report.json`.
[Measured profiles and limits](ssh-watchpoint-current-build-resources.md).

Independent **19-check** final proof passed:
`/opt/hids-final48.ofnom6ua/report.json`. Exact installed 780 regular files and one
Python symlink, original 396-file/policy guard, accepted fixed archive/live Audit
baseline, original six process/19 Audit/ten SSH records, two SSH evaluations/one
finding, eight older SSH records unevaluated, identities/keys and empty v2/revision-26
choices remain preserved. Sources, evaluator, viewer and all generated test units
are stopped; no reusable source/rule authority remains.

Handoff `/opt/hids-handoff48.49ri0z1r/report.json` verifies all nineteen Desktop
installers, preserving the eighteen older versions and previous README/checksum
list privately. Current Desktop README and the private Mac artifact copy match
`.48`. The handoff writes were made as ordinary `ivy`; privileged code did not
write through ordinary-user Desktop paths. No commit/push, history deletion,
Mac system/UTM setting, original VM reboot or logging-policy change occurred.

The existing `.47` direct fresh-OS native/browser/reboot gate is retained as
historical evidence. This narrow derived-worker change was tested through
isolated installation/upgrade and installed worker/browser flows; no new `.48`
full-VM or representative/hours-long-release claim is made. Later test/docs edits
remain separate from the accepted immutable artifact.
