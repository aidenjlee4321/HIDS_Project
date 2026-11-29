# Finding navigation and delayed-response keyboard focus

This is an accessibility correction within approved dashboard/R-07 display rights.
No source field, collection, rule meaning, storage format, session scope, backend
route or dependency is added. `.37` is the prior installed checkpoint; the `.38`
UI update is installed, verified and packaged in the final receipt below.

## Reproduced problem and correction

The installed `.37` findings pager could focus its section heading when a delayed
response arrived even after a keyboard user had focused another control. The same
pattern existed for record details, and Copilot identified it in the shared main
process/Audit/findings pager. Clicking another action changes interaction intent,
but moving keyboard focus alone does not; intent checks by themselves were not
sufficient. A browser regression held the actual finding-page response, focused
Log out without clicking it, then released the response. It failed at the expected
`late_page_keyboard_focus` stage against the unchanged installed `.37` assets:

`/home/ivy/hids-copilot-build.uwa242qg/focus-before-browser/ssh-findings-browser.ss0eitoq/report.json`.

Baseline test snapshot `hids-src-20261117T010308Z-b84c7bdc7d80`, 550 files, manifest
`6a5ba6c4c9b87477454c6b601107e5369e20e0162b349ac4fce9c202a62343b6`.
No real records were used. Temporary browser policy/profile cleanup ran normally.

The correction requires focus still belong to the initiating navigation/control
(or the body after a loading control loses focus), and interaction intent remain
current, before moving focus to the response's heading/detail. Main pagination
captures the exact labelled navigation element and also requires it still be
connected. It covers both success and error page returns. Ordinary immediate
paging, opening a record/source link and returning to its originating row retain
their existing focus behavior.

The already-authorized SSH findings view also gains:

- A **SSH findings** section shortcut, only for the existing fresh finding scope.
- Visible finding positions within the displayed snapshot, such as Finding 1 and
  Finding 21; no count or information from unselected history is exposed.
- Evaluation time associated with its row for assistive reading, visible page
  ranges and a declared busy state. The time remains manual evaluation time,
  not an invented authentication/activity timestamp.

Old menus/tokens gain no rights or finding controls. Existing source messages,
escaped untrusted text, informational meaning, snapshot bounds and manual terminal
prepare/collect/stop/evaluate workflow are unchanged. No automatic refresh occurs.

## Verification

The expanded `ssh_findings_browser.py` includes delayed finding-page, finding-
detail, SSH-source-detail, main-detail and main-page responses, each preserving a
newer keyboard-focused Log out control. The shared main pager case uses a two-page
process fixture. It additionally checks shortcut focus, row position/time context,
normal page/detail/source/return behavior, existing section reconciliation,
200% narrow reflow, unavailable data, logout and server denial.

The first correction passed fourteen synthetic phases and all six browser phases
before the shared main-pager follow-up. Reports under the VM build base:
`focus-after-workflow/run-20261117T003531Z-90e76a70d78b/report.json` and
`focus-after-browser/run-20261117T003644Z-0d0a52685b67/report.json`.
Final verification below includes that additional main-pager regression and the
installed HTTPS shortcut/context check.

Restricted source-only Copilot review
`hids-copilot-review-ec51cca2d1574b12b66ce5b64eb2f5e4`, packet
`4af8e90dac0c401630df3902ca04722b8ae569096d31b7abff740633cbcc2f8f`,
identified the shared-pager issue. It was independently confirmed from the same
intent-only effect and corrected with the navigation ownership guard. Follow-up
review disposition and final receipts are retained below. No real records, keys,
credentials, implementation rights or model tools were delegated.

The backend/native implementations do not change; reuse their verified evidence
and dependency inputs. Relevant Python/client/type/build, all browser phases,
fresh/upgrade and installed HTTPS/preservation gates still run before handoff.
Passing automated keyboard/reflow tests do not close broader human accessibility,
assistive-technology, full-release, representative source or default-boot VM gates.

## Final installed receipt — November 16 local / November 17 UTC

Follow-up restricted Copilot review
`hids-copilot-review-a9e0714e73304db99f453f640fb01dbf`, packet
`a49ca505121525c8e0f2ba5b8ed449076cbe3f183a95c86f8385e77e7d48a707`,
found no concrete pagination-focus regression. Both reviews had zero tool use or
file edits; findings were independently assessed.

Immutable source `hids-src-20261117T011500Z-414c91cfa9eb`, 551 files, manifest
`c9c239178e3f8e1bbc83c221ceb9d69661f193e69a99f1eceb9f79cb230785ba`.
The controller verified exact backend/rule input sets and bytes against installed
`.37`; verified native build inputs were reused, and the journal binary rebuilt
with strict flags. Storage/resource/reboot experiments were not repeated for this
UI-only change; their prior receipts retain their explicit limits.

All final stages passed in `/opt/hids-watchpoint-finish.b2exqsfm/report.json`:

| Gate | Result / VM receipt |
|---|---|
| Named workflow | 14 phases; 349 Python, 60 client, 13 HTTPS checks, types and three builds; `focus-final-workflow/run-20261117T004600Z-38174bacdfd5/report.json` under `/home/ivy/hids-copilot-build.uwa242qg` |
| Browser workflow | All six phases; 19 finding checks including five delayed-focus cases; `focus-final-browser/run-20261117T004607Z-6dda2616017d/report.json` under the same build base |
| Fresh isolated installation | 18 checks, `/opt/hids-package-acceptance.lfj857t1/report.json` |
| Version upgrade | 20 checks, `/opt/hids-package-acceptance.5m11rfmg/report.json` |
| Actual installed status/update | 25 checks, `/opt/hids-status-install.lq9liepy/report.json` |
| Actual HTTPS browser | 16 browser plus 8 controller checks, `/opt/hids-status-ui.5h42xnjz/report.json` |
| Independent final proof | 14 checks, `/opt/hids-watchpoint-proof._s17fb0x/report.json` |

Artifact `hids-development_0.1.0~dev20261117.38_arm64.deb`, **3,297,762 bytes**,
SHA-256 `0926bd84e1c4b3f6fbc47345f0cf12ea784b31d94a283e8e8ecd0f0544065849`.
VM artifact under the build base's `development-packages/`; installed stage
`development-packages/deb-build.dup7u_6r/root` matches all 777 regular installed
payload files and one symlink. Builder metric 781 includes four Debian metadata
files rather than the symlink. Package verification is clean.

The verified installer is also in Linux 2's Desktop `HIDS First Build` folder,
with all fifteen earlier installers preserved (sixteen total). Previous handoff
notes were archived privately before replacement. A mode-600 verified temporary
Mac copy is at `/private/tmp/hids-first-build/hids-development_0.1.0~dev20261117.38_arm64.deb`;
no Mac software/settings were changed. The VM reboot-prerequisite note remains.

Independent proof preserves original 396-file/policy/source-prefix baseline,
six process/nineteen Audit records and the original rule state; all eight older
SSH records remain byte-equivalent and unevaluated. SSH totals remain ten records,
nine activations, zero authority, two evaluations and one informational finding.
Saved choices remain empty v2/revision 26. Managed sources, evaluator and viewer
are stopped; no source grant/preparation/intent/worker remains, no permanent
reader groups or temporary browser profiles remain. No commit or push occurred.

This final handoff documentation is newer than the immutable build snapshot;
packaged runtime inputs are pinned above. No claim of full accessibility,
representative-source coverage, unattended/default boot or full v0.1 completion
follows this bounded acceptance.
