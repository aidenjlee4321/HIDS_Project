# Observation readability verification

December 2–3, 2026, Pacific. [Contract](../implementation/observation-readability.md).

## Baseline reproduction

Source `hids-src-20261203T071630Z-c2705031930c`, manifest
`925aff63f6537c195116e7cdb951c525448fa9d54e59ee3da1766927955dac82`,
contains the new stale-detail paging regression before any runtime UI correction.
It ran against preserved `.83` compiled assets in the isolated test VM.

Controller `/opt/hids-ce3a-receipts/browser-synthetic.n8j4p1_4/report.json` remains
**failed**, with all four preservation/policy/stopped-state checks true. Its
one-scope worker failed at `late_detail_after_paging`: expected no selected-record
panel after Page 2, but the earlier delayed response opened one. Exact worker
receipt `/home/hidslab/hids-ce3a-browser.yd6z34z8/investigation-browser.a8h1zbzy/report.json`.
No HIDS record, credential, source choice or OS logging/PAM setting changed.

The baseline also retained the misleading absent-event text for a valid sample
whose event is present but whose request facts do not match. The final regression
includes that case and a genuinely omitted event, requiring neutral text for both.

## Retained intermediate results

Candidate `.84` passed 885 Python tests, 17 dashboard phases, nine synthetic-browser
phases and isolated fresh18/upgrade20. Its first installed-view worker failed
`visible_keyboard_focus` because it used programmatic focus after pointer actions,
which does not reliably select browser `:focus-visible`. The failed receipt
`/opt/hids-observation-installed.oohlyew2/report.json` remains unchanged. Using
actual Shift+Tab traversal passed at
`/opt/hids-observation-installed.u76pf671/report.json` (ten outer checks and nine
investigation/eight context assertions); this corrects the harness, not the product.

Visual inspection of the private `.84` 375-pixel/200-percent screenshot exposed
another product issue: focusing a long detail panel scrolled its heading and Back
action above the viewport. The new regression from final source below reproduced
that failure against preserved `.84` assets at
`/opt/hids-ce3a-receipts/browser-synthetic.ms8q7eds/report.json`, worker
`/home/hidslab/hids-ce3a-browser.qguuthym/context-browser.lzgym5_7/report.json`.
Only `narrow_detail_heading_and_back_visible` failed; all four outer preservation
checks passed. `.85` keeps the existing focus guard and scrolls permitted detail
focus to the panel start. Its final private screenshot was inspected: both heading
and Back action are visible. Long words wrap at these deliberately enlarged widths.

An initial `.84` apt installation waited behind an existing Ubuntu unattended
upgrade and timed out before unpacking HIDS. No updater was killed and no OS update
policy changed. After Ubuntu completed, ordinary bounded lock-wait installation
passed with the previous HIDS data/keys/choices preserved. The failure remains in
`/opt/hids-ce3a-receipts/accessibility84-68204e571046485081bf6fd19e2d11cf`.
This is environmental update activity, not a HIDS logging/PAM-policy change.
The final `.85` checks used running kernel `7.0.0-43-generic` / `aarch64`.

## Accepted presentation candidate .85

Version **`0.1.0~dev20261203.85`**, **3,232,098 bytes / 827 payload files**,
artifact SHA-256:
`dff41ea2cc28dd640884cf795e4e34ebc139bedd964868495740b96c55c08323`.
Source **`hids-src-20261203T075441Z-c4a973e46ae0`**, 667 source files, manifest:
`7b7b60891825c7a06a83f44336abcd6de682844f6d349c27fe2bf79af0c90acb`.

- **885 Python tests** passed. The required previously built native process sender
  was supplied explicitly, with ordinary test-fixture permissions inside private
  output directories. No test failures were hidden by omitting a dependency.
- **17 combined-dashboard phases** passed, including affected client tests,
  TypeScript checks and dashboard/history/setup builds. Report:
  `/home/ivy/hids-accessibility-build-20261203-p2/ui85/run-20261203T004749Z-3032bbeae302/report.json`.
- **28 native phases explicitly reused**, not rerun: pinned report
  `/home/ivy/hids-reliability-build-20261202-p1/native81/run-20261202T151007Z-e22c38dbbdfc/report.json`.
  The package builder verified required native source/test inputs before reuse.
  All **208** API/engine/collector/packaging inputs (**204** excluding Markdown)
  also match the `.83` source snapshot exactly. No backend, schema, collection,
  privilege, authorization, rule, resource or timing behavior changed.
- Isolated **fresh18 / `.84`→`.85` upgrade20** passed, with host state preserved:
  `/opt/hids-package-acceptance.349lnbhd/report.json` and
  `/opt/hids-package-acceptance.lx9la933/report.json` on original Linux 2.
  These are isolated installation roots; its installed `.60` was not replaced.
- All **nine synthetic-browser phases** and **four preservation/cleanup checks**
  passed at `/opt/hids-ce3a-receipts/browser-synthetic.s9ow8xyc/report.json`.
  Context passed 14 assertions and investigation 19, including hostile values,
  distinct labels/time roles, absent and mismatched links, unknown missing-sample
  causes, unavailable families without false zero counts, bounded pagination,
  cancellation of older detail, no focus theft, 375/320-pixel enlarged layouts,
  heading/Back visibility, denial and late-response logout clearing.
- Actual installed **investigation10 / context9 browser assertions**, plus
  **ten outer checks**, passed at
  `/opt/hids-observation-installed.6d49h6hc/report.json`.
  The ordinary zero-capability sandboxed browser used real HTTPS, direct leaf
  trust in its private profile and fresh root-issued view grants supplied only
  over stdin. It found the previously retained, controlled executable sample
  through the bounded frozen view; no live PID lookup, collection or fixture ran.
  It exercised keyboard guides, nested/row Back focus, timestamps, selected detail
  at both enlarged widths, visible focus, sampled visible-text contrast ≥4.5,
  keyboard logout, protected DOM removal and focus return. Existing data/keys/
  source choices, prior view archives and logging/PAM policy remained intact;
  temporary browser policy was removed and sources/viewer stayed stopped.

Final installed browser worker SHA-256:
`84314e63b51d24c4cdf6309df88a6b863edacb66316fc090f6436701bf459f52`.

Restricted Copilot source reviews found no concrete defect: broader presentation
job `89b95aca3ca040d1914dff23e4f3549c` (packet
`6ec74ba86d58524fdb298a4e8fc1925242d10029915204ca051ee8a305778458`), then
focused guarded-scroll job `38cbc8feae6f443d8f37ba54192b84fb` (packet
`4735e2f9ca957f41f36b8923dc9bff4678736b9ad59d2b97f4af2fbade132647`).
No model tools, security records, credentials or publication authority were delegated.
Independent browser results establish acceptance; model review does not replace it.

## Preservation and closeout

Final guest receipt
`/opt/hids-ce3a-receipts/accessibility85-final-e0110f204b6845c58d8f44581dbb9f77/report.json`
passed seven checks: actual views/preservation, exact installed package, all source/
viewer units inactive, absent context authority/sockets, no process START grant,
no one-use context markers and no optional process-view mount. No source was
activated for priority 2. Original Linux 2 independently passed all **25** checks
at `/opt/hids-final60.h_mutdaf/report.json`: `.60`, real records/keys, empty
v2/revision26 choices and all **22 Desktop installers** remain exact.

The separate acceptance VM was orderly powered off, confirmed **stopped** and
retained; original Linux 2 stayed **started**. Approved two CPUs/2 GiB/HVF/
`kernel-irqchip=off`, loopback SSH and no display, shares, clipboard or USB remain.
Private lab output occupies **6,243,319,808 bytes** (about **5.81 GiB**) within the
12-GiB ceiling at closeout. Artifacts, screenshots, raw logs, grants and credentials
stay private; no experimental package was promoted over `.60`.

Canonical runtime/build inputs were checked against the tested snapshot; later
changes are evidence and handoff documentation. Earlier `.83` native/live/reboot
receipts remain pinned to their original inputs and are not relabelled as new
`.85` collection/reboot trials. This step adds no live refresh, history expansion,
activity-time inference, identity graph or data/rule/access decision.

Priority 2's automated scope is complete. Human, screen-reader, general workload
and production accessibility acceptance remain unclaimed. The exact next Git
checkpoint must be owner-approved and pushed on `extra-development` before priority
3 starts. `main`, Mac global settings and the original installation are unchanged.

## Subsequent checkpoint publication

The owner approved the exact 19-file checkpoint. Commit
`d3122315d74eeb7356cde55f547d2ae56ef162d9` was pushed to `extra-development`
and its remote tip verified before priority3 began. `main` stayed
`d8f4e19b7e4ad9c4fcb6ccea088daa2c59f5d37c`. Earlier checkpoint-pending wording
describes acceptance before that subsequent approval and publication.
