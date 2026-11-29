# Display accessibility follow-up

This follow-up reproduces defects on `.38` and verifies approved presentation
corrections first packaged in `.40` and delivered in installed `.41`.
The historical candidate receipt below is followed by final installed acceptance.
No collection, evaluation, source field, API scope, rule meaning or dependency is
added. The UI corrections are packaged only after the normal verification gates.

## Scenarios and interpretation

The named six-phase `dashboard_accessibility_workflow.py` now includes the
following extra SSH finding scenarios, alongside existing keyboard, delayed-focus,
logout, denied-scope, unavailable-data and enlarged-layout checks:

- A 320-CSS-pixel viewport, 200% root text size, and user-style line height 1.5,
  letter spacing .12em, word spacing .16em and paragraph spacing 2em. Expand both
  the triggering source message and technical record; check horizontal reflow.
- Visible finding buttons and disclosure summaries have bounding dimensions of
  at least 24 CSS pixels in that layout. This is a local target-size check, not a
  whole-product target-size certification or an exemption assessment.
- Chromium forced-colors emulation with a visibly distinct keyboard focus outline;
  keyboard return to the originating finding and reopening its detail still work.

Use synthetic source messages only. Browser artifacts remain private on Linux 2.
Forced-colors emulation exercises the browser's system-color remapping; it does
not replace an actual OS high-contrast user trial. Root font enlargement is not a
claim of browser zoom or every assistive-technology combination. Automated layout
and keyboard checks do not establish screen-reader announcement quality, complete
WCAG conformance, or user acceptance. Those broader gates remain open.

## Reproduced defects and corrections

The unchanged installed `.38` assets failed the strengthened fixture at
`/home/ivy/hids-copilot-build.uwa242qg/display-baseline-assets/ssh-findings-browser.l163ka2g/report.json`.
Source `hids-src-20261117T022943Z-114bee21d801`, manifest
`22efe316a4d08d314cd612740b8c721cba24c6960ebc2b5d37b0905a842de923`.
The layout measured document scroll width 336 at a 320-pixel viewport; the detail
and record labels overflowed their own boxes. Source-button keyboard focus also
left its initiating control. High-contrast keyboard focus and the local 24-pixel
target-size check passed on the unchanged runtime.

The correction wraps buttons within their containers and permits long record
labels/disclosure summaries to wrap. No clipping or hiding of original text is
introduced. A source request keeps its button focusable with `aria-disabled` and
an explicit busy guard; activating it again while busy sends no second request.
Only opening a different finding runs detail-entry focus. Updating the source
intent alone does not refocus the surrounding panel. Existing delayed-response
focus guards and stale/denied/logout protections remain exercised.

Restricted Copilot review `hids-copilot-review-a8b6f13bfa284441bf33de6bfb0d6b79`,
packet `38fc1f1a5084848fc0d036d32c6fed62d54c48f42a80e01e7ed3a4ec0a8ed998`,
identified the source-focus issue; the unchanged-runtime browser reproduced it.
Its separate ~32-pixel section-link observation does not establish failure of the
24-pixel target criterion exercised here; it was not treated as a mandatory
44-pixel redesign. No real records, credentials, keys or model tools were supplied.

The initial forced-color check incorrectly switched to programmatic focus after
a pointer click; it did not establish keyboard focus modality. The corrected test
first uses a keyboard action and then checks the focused control. It passed on
unchanged `.38`; no forced-color runtime fix was claimed. The original exploratory
receipt is retained at `/opt/hids-display-audit.syka3a_i/report.json` (failed); the authoritative
unchanged-runtime reproduction is the browser receipt above. A temporary archive
filename mismatch was corrected before that reproduction; no product state changed.

## Earlier `.40` candidate receipt — not installed

A second Copilot review, `hids-copilot-review-aabb56e78254468182729953179f46e7`,
packet `e3e2d087c1cac001848cd1f8ea91a18860418b1f8c49571067209b19c15f095b`,
identified that Back during a pending source request left `busy` true after the
request serial changed. A held-response regression also exposed immediate return
focus attempting to focus the still-disabled row before React committed its new
state. Back now clears busy/error and records the exact target/interaction intent;
a post-commit effect returns focus only when the row is enabled, connected and
focus/intent have not moved elsewhere. The late source response stays ignored.

Final restricted review `hids-copilot-review-74d8a9d39673423e8a75e9b8647f6c46`,
packet `2c0a8db707d11f19119e7e90006375876e9834c8ac3f3b3f9df95940c9937bad`,
found no concrete defect in the post-commit cancellation/focus correction. All
reviews reported zero model tools/file edits. Intermediate passing source review
`hids-copilot-review-e3ab424adcee42d6aa80a2454f7f57fd` preceded that extra browser-
observed focus correction and is not the final implementation receipt.

Immutable candidate source `hids-src-20261117T023734Z-8b15fde99a09`, 552 files,
manifest `b4b1e42de11b1ba8358422433b984bd7e90d47b2e7d0d8c31eca98513f05c0b0`.
Final build-only controller `/opt/hids-display-candidate.4ikxhmac/report.json`
passed exact backend/rule comparison, **349 Python / 60 client / 13 HTTPS**,
types/three builds, all six browser phases and packaging. Native inputs remain
unchanged; the verified process binary was reused and journal binary rebuilt.

- Workflow: `/home/ivy/hids-copilot-build.uwa242qg/display-ready-workflow/run-20261117T020847Z-40a2bad8718a/report.json`.
- Browser: `/home/ivy/hids-copilot-build.uwa242qg/display-ready-browser/run-20261117T020855Z-e7c0ebb8a09c/report.json`.
- Findings: its child `ssh-findings-browser.ls70rfqm/report.json`, **26 checks**.
  Spaced/enlarged viewport document width is now exactly 320 at viewport 320,
  with no measured overflowing elements. Forced-colors focus and keyboard source
  round trips, repeat-activation refusal and pending-source cancellation all pass.

Candidate `hids-development_0.1.0~dev20261117.40_arm64.deb`, **3,298,590 bytes**,
SHA-256 `d1beaeea7a781dc3e2dd8dd3bf269d50e47c2fe4a20733a315d2247448ae5ee8`,
build-base `development-packages/`, stage `deb-build.2sgje7ih/root`.
Private temporary Mac copy `/private/tmp/hids-development_0.1.0~dev20261117.40_arm64.deb`
is a candidate, not the Desktop trial handoff. Post-build handoff documentation
is newer than this immutable snapshot.

**Not installed:** fresh/upgrade/actual installed acceptance remains blocked by
the [historical Audit-prefix preservation failure](audit-retention-preservation-blocker.md).
The earlier `.39` candidate passed its synthetic checks but failed the preservation
preflight before fresh installation, then was superseded by the cancellation fix.
Do not publish either candidate as accepted. Installed `.38` and its sixteen
Desktop installers remain untouched. No commits/pushes, Mac system settings,
logging-policy changes, automatic collection or real-history evaluation occurred.
Independent HIDS state/cleanup checks passed as documented in the blocker record.



## Final installed `.41` receipt — November 16 local / November 17 UTC

The owner explicitly approved the [new test-evidence baseline](audit-retention-preservation-blocker.md).
The fixed accepted archive plus strict per-process live-prefix verification now
runs independently of the old historical missing-prefix failure, which remains
recorded and was confirmed still failing. No logging setting was changed.

Immutable final source `hids-src-20261117T025158Z-e478aa32ebf5`, **555 files**,
manifest `7a1ca1e552d2e82e9a14e55c6476726d1a5b154c98e4b46371ea1fe84fca874f`.
Final controller `/opt/hids-watchpoint-finish.sjxf8ldk/report.json` passed every
stage and identifies the exact approved archive pin in its preservation policy.

| Gate | Final result / VM receipt |
|---|---|
| Named synthetic scope | **378 Python / 60 client / 13 HTTPS**, 15 phases including 29 preservation regressions, types and three frontend builds; build-base `baseline-final-workflow/run-20261117T022428Z-857f35bfda2d/report.json` |
| Synthetic browser | All six phases, including 26 finding checks; build-base `baseline-final-browser/run-20261117T022436Z-3035325ffacd/report.json` |
| Fresh isolated install | 18 checks, `/opt/hids-package-acceptance.3zuyfaqt/report.json` |
| `.38` → `.41` upgrade | 20 checks, `/opt/hids-package-acceptance.49czbk5z/report.json` |
| Actual installed update/status | 25 checks, `/opt/hids-status-install.4l04f48n/report.json` |
| Actual HTTPS browser | 16 browser plus 8 controller checks, `/opt/hids-status-ui.ku_uceie/report.json` |
| Independent final proof | 17 checks, `/opt/hids-watchpoint-proof.t_oojkrg/report.json` |

Build base is `/home/ivy/hids-copilot-build.uwa242qg`.
Artifact `development-packages/hids-development_0.1.0~dev20261117.41_arm64.deb`,
**3,298,530 bytes**, SHA-256
`20a31bde8cc7855914d3ffe4997c96f4ca76d6d874224e5bfc84e30110bee83e`.
Stage `development-packages/deb-build.jvzonodk/root` matches all **777 regular
installed payload files and one symlink**; package verification is clean.
Builder count 781 includes four Debian metadata files instead of the symlink.
Private verified mode-600 Mac copy:
`/private/tmp/hids-first-build/hids-development_0.1.0~dev20261117.41_arm64.deb`.
No Mac software/settings change occurred.

The final proof verifies every frontend input is byte-identical to the final
Copilot-reviewed `.40` source and the strict original live-prefix checker is
unchanged. The new lab-only archive helper is outside the restricted source-
review packet allowlist; its 29 named regressions and actual root baseline/
installation runs provide its verification. No tests/docs were disguised as
allowed runtime source for a model review. Backend/rules/native inputs retain
their earlier verified scope; no collector or detector change is included.

Original 396 HIDS/policy-file hashes/rules and all real retained data are preserved.
Eight older SSH records remain byte-equivalent and unevaluated; totals remain ten
SSH records/nine activations/zero authorized, two evaluations and one informational
finding. Saved choices remain empty v2/revision 26. Sources, evaluator and viewer
are stopped, with no reusable source/rule authority, permanent reader groups or
temporary browser policy. The Desktop handoff now contains `.41` and all sixteen
older installers (seventeen total); prior notes are archived privately.
The historical raw-prefix loss is not relabelled a successful preservation check.

No commits/pushes or automatic collection/evaluation/deletion occurred. Broader
human/screen-reader accessibility, representative source coverage, fresh full-VM
release, default/unattended VM boot and sustained/competing-load gates remain open.
Final handoff documentation is newer than this immutable installed source snapshot.
