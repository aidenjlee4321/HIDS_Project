# R-07 manual SSH informational watchpoint acceptance

Later installed `.37`: [storage failure and recoverable initialization follow-up](ssh-watchpoint-recovery.md).
The `.34`/`.36` receipts below remain chronological runtime/packaging evidence.

Owner explicitly approved the [exact contract](../implementation/ssh-watchpoint-review.md)
on November 16, 2026 (Pacific). This record distinguishes approved rule meaning,
synthetic tests, the controlled live observation and remaining release limits.

## Executed runtime checkpoint

Ubuntu 26.04 arm64 Linux 2, fixed VM UUID
`46330e53-4a53-4a94-b9d4-0adefd192ab7`.
Installed/live checkpoint **`0.1.0~dev20261116.34`**, 3,294,548 bytes,
SHA-256 `38c07b8dcbea176ce8b0849e213a7d7953593d06aa47235166cb58ad22e0a332`.
Immutable source `hids-src-20261116T120653Z-609b0c3197cc`, 539 files,
manifest `bac0e87072d9dc40edb91a01d24840c6ef5b814bd89c6dfa79391023455b8fda`.
VM build base: `/home/ivy/hids-copilot-build.uwa242qg`.

- Fourteen workflow phases passed, **333 Python tests, 60 client tests, 13 HTTPS
  assertions**, type checking and three frontend builds. Receipt:
  `watchpoint-third-workflow/run-20261116T012140Z-29660eda18d2/report.json`.
- Six sandboxed browser phases passed: existing readability/navigation/setup/
  search/SSH plus **12 new finding checks**. Receipt:
  `watchpoint-third-browser/run-20261116T012214Z-d21bcf774c43/report.json`.
  New tests cover old-scope absence, the 20/12-page bounded 32-finding view,
  manual meaning/count/truncation, keyboard detail/source link/return focus,
  independent existing sections, narrow 200% text, unavailable data and logout/
  server-denial clearing. These are synthetic browser responses, separately
  distinguished from the actual HTTPS trial below.
- Independent copy-on-write fresh **18** and upgrade **20** checks passed,
  preserving host state. Reports `/opt/hids-package-acceptance.ozdx7fee/report.json`
  and `/opt/hids-package-acceptance.sa611tjq/report.json`; combined receipt
  `/opt/hids-watchpoint-packages.gj0mk158/report.json`.
- **27 live checks** passed in `/opt/hids-ssh-watchpoint.f35hplw4/report.json`.
  The standalone inspected controller had SHA-256
  `e301c276ba5b69acaeffc61bf55d3f49a6fa778d33e4f27fae673d22905eaad0`;
  its root-private launch log is
  `/opt/hids-watchpoint-launch.isi8r3tb/controller.log`. The equivalent maintained
  test is `tests/integration/ssh_watchpoint_ubuntu.py`; the standalone copy pins
  the immutable runtime source path instead of deriving it from its own path.
- **15 real installed HTTPS browser checks plus eight controller checks** passed,
  `/opt/hids-status-ui.e4m_w_sc/report.json`; ordinary child
  `status-ui.j75d941g/report.json`. No TLS bypass or intercepted data. The browser
  exercised the new exact source link, manual explanation and keyboard return,
  existing retained history/search/status, actual 30-second staleness and logout.
  Temporary Linux browser policy was removed and sources/viewer stopped.

## Live outcome and preserved boundaries

Preparation excluded all eight prior source activations and started nothing.
Old/unowned and still-running interval evaluation were refused. One explicit
new SSH activation captured two controlled loopback messages; confirmed Stop
preceded evaluation. The ordinary worker's enforced entry checks verified primary
identity only, all five capability sets zero, NoNewPrivs, source read-only,
derived directory writable, only its source/derived stores visible, hidden HIDS
configuration/TLS and no source sockets. Systemd imposes a 120-second one-shot
limit, no restart and finite memory/tasks.

The new completed binding contains **two evaluations: one matched and one
no_match, one informational finding**. The stored finding retains only fixed
predicate/producer match values, not extracted account/address/port. It refers to
the exact source key/digest. All eight older SSH entries remain unevaluated;
there are now **ten source records/nine activations, zero authorized intervals**.
Evaluation did not change source DB/WAL hashes. Completed authority could not be
reused. Menu 9's old SSH scope was denied findings; fresh config v6/exact
`dashboard:ssh-findings` could read the bounded finding and its exact source.
Logout revoked access. No automatic evaluation or source startup occurs.

Original M3/M4 files, policy/source prefixes and installed hashes were preserved,
as were all six process events, nineteen Audit events, the old Audit finding and
its sixteen unevaluated events. All previous choice revisions remain; a new empty
selection was explicitly confirmed. No OS Audit/journal/PAM/SSH configuration,
permanent reader groups, host clock, Mac system settings or Git commits/pushes
were changed. Root-private evidence includes raw controlled messages; none were
sent to Copilot or exported into reports.

## Independent source review

Restricted source-only Copilot review
`hids-copilot-review-30100f493d324ab7b33ac774cdce8329`, packet
`a5692c40690b6c7c49e320d3de45b499001c5df9a5d2192cf17314f47f7dfe22`,
reported no concrete defect. Follow-up
`hids-copilot-review-40c983442c46453692238ae37c074ecd`, packet
`d136a9c619336064bb951bc96b5bf181d5c1d446d2e694807e2ca29f32a1a38c`,
suggested DDL might be a string; independent inspection confirms
`engine.database.m2_store.DDL` is a **four-entry tuple**, so that conditional
finding is inapplicable. No model tools, edits, source records or credentials were
delegated. Provider review is supporting evidence, not acceptance by itself.

## Final packaging and remaining limits

Final `.36` work adds the maintained live test, real process-kill/readonly recovery
tests, closed worker-authority tests, instructions and refusal of unexpected derived-directory files. Final
artifact hashes and deployment proof follow.
These changes do not add new rule meanings or broaden any credential.

**Final installed `.36`:** 3,295,472 bytes; SHA-256
`b11b5b7c1b3e9a81cb54f7d6734b11ca6f0df21bc632029ab3914fbdb17d95f0`.
Immutable source `hids-src-20261116T122453Z-455a7717e507`, 541 files, manifest
`bf166e3e9e29a7ef2e3842a1ba7334ca1864b106043bad6ddcaba0ab10558511`.
Final source snapshot predates this final receipt/handoff update; newer checkout
documentation is not part of that immutable installer. VM artifact is under the
build base `development-packages/`; a private, mode-600 Mac copy with the same
digest is `/private/tmp/hids-first-build/hids-development_0.1.0~dev20261116.36_arm64.deb`.

All eight stages passed: `/opt/hids-watchpoint-finish.6aph6z4f/report.json`.
Final workflow: **339 Python / 60 client / 13 HTTPS**, fourteen phases,
`watchpoint-release2-workflow/run-20261116T014119Z-68e8df9be123/report.json`.
Six browser phases: `watchpoint-release2-browser/run-20261116T014126Z-96b7d7261040/report.json`.
Fresh 18 / upgrade 20: `/opt/hids-package-acceptance.odtw224k/report.json`,
`/opt/hids-package-acceptance.stbsnawg/report.json`. Actual installed status 25:
`/opt/hids-status-install.13c0bqzt/report.json`. Real HTTPS browser 15 plus eight
controller checks: `/opt/hids-status-ui.ksppxjgu/report.json`, ordinary child
`status-ui.zr688o9q/report.json`. The final worker-authority tests refuse expired,
cross-boot, extra-key and typed-forgery decisions before source/derived access.
Three real process kills (after row insertion, before commit, after commit)
preserved atomicity and retry produced exactly one finding. Read-only initial
opening was refused; low-space initial admission left no orphan DB and retry
completed. No new source activation was needed for final packaging.

Independent final **14-check proof**: `/opt/hids-watchpoint-proof.wfuhpaf2/report.json`.
It verifies clean package/version, all **777 regular payload files plus one Python
symlink**, original **396-file/policy/source-prefix baseline**, preserved eight
older SSH rows, exact two future evaluations/one finding, ten source records/
nine activations/zero authority, empty **v2 revision 26**, expired worker decision,
no preparation/source grant, no permanent reader groups or temporary browser
policies, and all managed sources/evaluator/viewer stopped. The builder metric
781 counts 777 regular payload files plus four Debian metadata files; its one
symlink is verified separately. All thirteen older Desktop installers remain;
the `.36` installer, instructions and complete checksums now make fourteen.
No commit/push or Mac system changes occurred.

A final selected-source Copilot review,
`hids-copilot-review-0b67ed4add074a58adca12255e4a35b4`, packet
`5756d26dce142cc6506ae7c4d199be93ba9802b5340ab1d74991f5b2ebbc46cb`,
suggested making finding IDs binding-specific if an identical source event could
appear in two activation bindings. Independent review rejected that premise for
this pipeline: M2 has a global event-ID/source-cursor uniqueness constraint and
refuses changed canonical replay; the frozen worker reads that exact source.
Bindings are additionally unique per source/activation. A conflicting mutated
source must fail closed rather than create a second finding. The review had zero
model tools/file edits; no security records or credentials were sent.

Synthetic predicate coverage includes canonical IPv4/port/account edges,
malformed/IPv6/Unicode/bidi/control cases and unsupported producers. Transaction
faults test rollback and lost commit acknowledgment; loader tests pending state,
source mismatch/omission, inconsistent completed/orphan state, oversized values,
unknown schemas, initial capacity refusal without an orphan DB, contention and cursor/session boundaries. Scope tests
exercise all five old scopes, expiration and independent unavailable families.

The live data is a controlled sample, not representative authentication traffic,
a false-positive estimate or an adversarial field trial. The exact old `sshd`
producer is **unable** for this rule; only the observed `sshd-session` template is
matched. Other authentication outcomes and message shapes are not inferred.
Broader resource/full-filesystem failure campaigns, reboot/power-loss evaluation
recovery, human accessibility acceptance and fresh-VM release acceptance remain
open. The approved policy deliberately rejects cross-boot authority; no automatic
replay, deletion, remediation or continuous detector is claimed. Full v0.1 and the
broader roadmap are not complete.
