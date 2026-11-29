# Phase 1 status foundation — November 14, 2026 (Pacific)

Owner directed work to begin on the roadmap and requested Copilot review. The
status inventory, pure model, accessible synthetic panel and focused workflow are
implemented and tested. This does **not** complete Phase 1 or deploy source status.
The installed `.17` application and its permissions remain unchanged.
[Concrete access/freshness decision R-01](../implementation/status-access-review.md).

## Existing evidence and limits

Read-only existing-root metadata inventory:
`/opt/hids-status-inventory.y874j3kj/report.json` (0.117 seconds for this sample).
At that check: choices empty at revision 8, no owned interval entries, managed
process components inactive, process preflight eligible, Audit preflight blocked
under the current assessor, authentication adapter undeployed/unsupported, and
runtime delivery not assessed. The assessor's `hids_plugin=absent` label means its
recognized usable-plugin condition was not satisfied; it does not establish that
a plugin file was deleted. No logging configuration was changed or “repaired.”

This is a historical inventory sample, not a live status assertion. The existing
process runtime publishes starting/initialized-unproven/terminal metadata and
PID/invocation witnesses; its public projection still says monitoring not assessed.
READY does not prove event receipt. Current delivery/gap/capacity telemetry is not
available from these root facts alone. No event DB or source socket was opened by
the inventory, and the existing root/source consent boundary was preserved.

## Draft code and scope

- `api/status_preview.py`: pure fixed-source evidence projection. No filesystem,
  network, collection, control, HTTP route or permission registration.
- `frontend/src/source_status.ts` and `source_status_panel.tsx`: fixture-only status
  presentation with checked-at/sample-age distinction and explicit stale/unknown.
- Synthetic inputs cover stopped/selected/starting/stopping, unconfirmed delivery,
  hypothetical matched delivery, gaps/capacity, unknown and unsupported sources.
  Positive synthetic cases are not evidence of a working telemetry producer.
- Inputs with absent selection, unconfirmed ownership or non-active components
  cannot retain observed-delivery or current capture signals. Old inactive
  interval outcomes cannot become current status. No gap report is not completeness.
- A proposed 30-second freshness maximum suppresses current claims on expiry,
  negative/nonfinite age or invalid-clock simulation. This remains a draft
  engineering limit and supplied fixture age, not a production clock verifier.
- Catalog/capability text describes possible fields without inspecting source
  payloads. Start eligibility, saved choice and runtime evidence remain separate.

The component is not imported by any production dashboard entry. Existing tokens
have no new rights. Scope/file/network validation and a concrete source-specific
producer must pass the R-01 decision/integration gates before actual exposure.

## Copilot review and correction

Initial source-only review:
`hids-copilot-review-3698e092aaba477f8e0d3c231f27f2b5`, packet
`29d07c2d41d102638ee9d00bef96b27262258c59536075437cabf8338cb8a9da`.
Copilot found an all-unsupported sample incorrectly fell through to the aggregate
“stopped” label. Both Python and client presenters now explicitly say unsupported/
“No supported sources,” with model, client and browser regressions.

Follow-up found no concrete remaining defect:
`hids-copilot-review-ae074619af2d49148e455f77c2c1cd49`, packet
`2251078c59876860a5e8b64d89e1354b2e63e6f7ebfcfce1ffa054ce432374a4`.
Each review used one `gpt-6-luna` request, no model tools or model-applied changes.
Only inspected source was supplied; real metadata samples/records and credentials
were not sent to Copilot.

## Focused executable verification

Final snapshot: `hids-src-20261115T013243Z-ba6ad1fd8483`, 455 files.
Manifest: `f539efc75173987254bf1609e756f38836b67452d72d696316dbd2697ab01552`.
The snapshot ID uses UTC; the document date uses Pacific time.
Named workflow: `scripts/status_preview_workflow.py`, scope
`status_preview_synthetic`. Final six-phase report:
`/home/ivy/hids-copilot-build.uwa242qg/status-preview-final-checks/run-20261115T003945Z-2aeedfe00b84/report.json`.

All passed without skips: 14 model checks, nine existing HTTP authorization checks,
five client checks, TypeScript, fixture build and 13 browser assertions. HTTP
regression explicitly confirms no status/health route and no `status:read` scope
exists. The normal combined workflow is extended to include the new tests on
future full runs; it was not represented as rerun in this isolated prototype task.

Browser receipt:
`/home/ivy/hids-copilot-build.uwa242qg/status-preview-final-checks/run-20261115T003945Z-2aeedfe00b84/browser/status-preview.9pbih04_/report.json`.
Assertions cover stopped/selected/delivery distinctions, completeness wording,
stale/invalid-age suppression, gaps/capacity/unknown, transitions, unsupported,
keyboard control, narrow layout and absence of collection/password controls.
Every browser request is intercepted with synthetic assets or aborted. No listener,
root grant, real HIDS endpoint or event data is used. Desktop/narrow screenshots
were visually inspected; only these synthetic previews were retrieved to Mac.

Root test controller: `/opt/hids-status-preview.ozmw7_z3`.
Any test-specific exact-browser userns permission was confirmed removed afterward.
No global browser trust, CA or kernel userns setting changed.

## Independent preservation and remaining decision

Final proof: `/opt/hids-status-preview-final.55v0m5kq/report.json`.
All nine checks passed: original 396-file/policy/source-prefix baseline matched;
installed version and `dpkg --verify` unchanged; prototype not installed; choices
unchanged; process source units inactive; no pending grant; focused workflow and
browser passed. No new package, source activation, history deletion, root daemon,
Mac system change, commit or push occurred.

Next: owner chooses R-01's proposed fresh root-authorized metadata snapshot slice
or the larger live-status design. After approval, implement the actual producer,
private transport, permission boundary and stale/failure handling, obtain Copilot
review and run bounded real authorization acceptance before installing an update.
No currently missing telemetry may be replaced with a guessed “collecting” claim.
This evidence and decision/handoff documentation follow the immutable test snapshot.
