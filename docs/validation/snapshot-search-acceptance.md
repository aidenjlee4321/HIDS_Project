# R-03 bounded snapshot search acceptance

November 15, 2026 (Pacific). The owner explicitly approved “Approve bounded snapshot
search.” [Accepted contract](../implementation/snapshot-search-review.md).
This record distinguishes implementation/results from the earlier design review.

## Delivered behavior and boundaries

Installed development `.26` adds separate menu **8**, fixed fresh root opening with
`--with-search --with-status`. Menu **1** and old credentials retain their existing
meaning. Exact new scopes are `dashboard:search` and `dashboard:inspect-search`;
inspection still separately requires its status option. A later plain opening does
not inherit search. No browser source action, new source/field, disk-history query,
export, SQL/regex/text query, collection, automatic refresh/deletion or trust change.

Three fixed GET routes search only already-validated frozen memory: process,
Audit events and findings. PID/event type/evaluation and parsed UTC ranges apply
before paging across the whole authorized family, with existing 128/128/32 bounds.
Finding PID/evaluation refers to the already-loaded triggering Audit event.
Ordering, capture time, applied filters, matched/snapshot counts and coverage limits
remain explicit. Empty results are distinct from invalid/unavailable and are not
a safety verdict. Numeric PID matches do not merge identity across activations.

Search cursors use a separate MAC domain and bind view/family/session/canonical
filter/offset. Legacy cursors and query limits remain unchanged. New search routes
alone allow 1,024 query bytes. Duplicate/unknown/encoded-name/invalid values refuse;
400 semantic errors preserve authorization/content, 404 means unavailable and 403
clears protected state. At most 20 rows/64 KiB per page; response accounting includes
metadata/cursor. No request-time SQLite or source access is introduced.

The UI keeps edited/applied filters separate and preserves previous results under
their actual filter labels through rejected requests. New Apply/Clear/page requests
supersede older responses; logout/expiry clears search state. UTC entry uses literal
UTC date/time numbers independent of device timezone, with inclusive From and
exclusive Before. Device-local conversion would be incorrect for these controls.
No query or bearer is written to browser history/storage; the ordinary isolated
browser and existing root/private-pipe/direct-leaf TLS path remain in use.

## Final immutable inputs

Source `hids-src-20261115T090258Z-44fe3577bb90`, **500 files**, manifest
`e316b9e4abe927216b20b929060fa983cbb92dd716c0c4d15a7e3b55bc27ffd2`.
Private VM source root `/home/ivy/hids-copilot-build.uwa242qg/verified/`.
Later handoff/evidence documents are newer than this immutable runtime source.
Artifact `hids-development_0.1.0~dev20261115.26_arm64.deb`, **3,097,036 bytes**,
665 payload files, SHA-256
`b6cf79c0d159af601be4345d907ed16a5a5b8b39f030e3e274476a5da2e6e950`.
Private VM artifact under `/home/ivy/hids-copilot-build.uwa242qg/development-packages/`;
verified temporary Mac copy under `/private/tmp/hids-first-build/`.
Native source/report and production binary were reused and reverified, binary
SHA-256 `e5afaa5b01e38fa9d3768f96996ad5ca5c6fcdffae3073d331677147c7c11639`.
No Mac dependency installation/settings change or new VM dependency was needed.

## Synthetic regression and browser evidence

All 13 named workflow phases passed: **283 Python tests, 54 client tests, 13 HTTPS
assertions**, TypeScript and three frontend builds. Final report:
`/home/ivy/hids-copilot-build.uwa242qg/search-package-checks/run-20261115T084604Z-344c710b4c77/report.json`.
New backend cases cover query validation, full 128-row paging, parsed time edges,
canonical filter order, PID matching across two selected activations, trigger-based
finding filters, copy isolation, filter/session/family/view/legacy cursor rejection,
old scopes, query budgets, unavailable-family isolation and logout. New client
cases cover exact scope gates, rejected-filter handling, stale logout, closed routes,
page metadata/envelope/row guards, loops, invalid dates and paging bounds.

Four synthetic browser phases passed: **12 search**, 18 readability, 16 navigation
and 13 setup checks. Root report `/opt/hids-navigation-ui.vv7yme2y/report.json`;
named report
`/home/ivy/hids-copilot-build.uwa242qg/navigation-ui.inhxmelb/run-20261115T084610Z-b1b8b2e88048/report.json`.
Search browser uses the actual pure frozen-view search implementation over synthetic
45-event fixtures. It finds the distinct oldest PID beyond the first visible page,
checks page 2/3/back, result/detail return focus, zero results versus rejected filters,
late Apply versus newer filters, independent families, non-UTC browser literal-UTC
boundaries, 375-pixel width/200% text reflow, logout pending-response erasure and
server denial. No request occurs before Apply, and old scopes have no search UI.
Temporary exact-browser namespace policy was removed; configuration/keys/choices/
process/M3/M4 baseline and stopped units passed. Unrelated requests abort.
Synthetic form capture was inspected; native date controls can scroll/clip their
text at narrow enlarged widths. Automated reflow/focus checks do not establish a
full accessibility or screen-reader acceptance claim. Broader hands-on trials remain.

Intermediate attempts are retained but superseded: Mac lacked test-only FastAPI,
so the existing Linux environment was used without installing Mac software; an
extensionless TypeScript import failed under Node and was corrected; initial browser
assertions ambiguously selected both the loading and result status regions, then
were made specific to the result count. Those harness failures were not counted as
passes or evidence that production history failed.

## Copilot review

Restricted source-only review identified a UTC-control ambiguity and client calendar
validation mismatch. Literal UTC entry is now explicit and tested with an
America/Los_Angeles browser. Client date validation rejects rollover/impossible dates
and year zero, matching strict server parsing while retaining six fractional digits.

Targeted final review job `hids-copilot-review-87dfd620dd5c4a57a006cfe38f8351d1`,
packet SHA-256 `8a941c2feb07a9f86971b5df9a46a87d9d5064f56c6287415dbf9a417ebe8223`,
found no concrete defect in that correction. Earlier whole-change reviews:
`hids-copilot-review-530879ab919e442281b666d540200e32` and
`hids-copilot-review-5d63354e8c254ae386488119f110b73d`.
The targeted review is not described as an independent review of every later
wording/visual-capture change. All jobs had no tools/edits and no records, credentials
or keys. Passing review/tests do not establish a security certification.

## Package and installed acceptance

- Fresh copy-on-write Ubuntu installation: **18 checks**,
  `/opt/hids-package-acceptance.dgvd6dlo/report.json`.
- `.25` to `.26` copy-on-write upgrade: **20 checks**,
  `/opt/hids-package-acceptance.2tluw38c/report.json`.
  Both preserve host state; neither is a new full-VM boot trial.
- Actual stopped update/status/permission regression: **25 checks**,
  `/opt/hids-status-install.9qteb67h/report.json`.
- Actual installed search API: **26 checks**,
  `/opt/hids-search-install.96k47nw5/report.json`. All four flag/scope combinations,
  separate status/search rights, real retained counts, zero results, invalid-query
  isolation, legacy cursor-only lists, logout and plain-reopen permission reset
  passed. Process/choice bytes and original M3/M4/logging baseline passed.
- Actual ordinary sandboxed Chromium over protected direct-leaf HTTPS: **12 browser
  checks**, `/opt/hids-status-ui.4c5bs41m/report.json`; child report
  `/home/ivy/hids-copilot-build.uwa242qg/status-ui.vge417x6/report.json`.
  Process/Audit/finding search over the real 6/19/1 records, no-match/Clear, keyboard
  detail return, narrow layout, actual status expiry/no polling and logout passed.
  Root cleanup separately confirms search was requested/exercised, temporary policy
  absent, stopped units and record/logging preservation. No real-data screenshots.

The real dataset fits one page. Multi-page/after-first-page cases are synthetic plus
backend cursor tests; no collection was repeated merely to populate search tests.
Independent final proof `/opt/hids-search-final.els8rjtn/report.json` passed all
**12 checks**, including **8 isolated search tests against installed packaged API
modules** in the installed runtime. It rechecked clean package verification,
installed code/all three asset families against the stage, the original 396-file/
policy/source-prefix baseline, empty version-1/revision-8 choices, no process grant,
stopped source/viewer units and production bytes before/after fixture tests.

Six process events/two clean intervals, 19 M4 events, one informational finding and
16 unevaluated events remain intact. The Linux desktop trial folder has `.26`, the
menu-8 guide/checksums and all nine older installers (ten total). The temporary Mac
copy digest was independently verified. No commit/push, collection, retained-history
deletion, Mac software installation/settings edit or OS logging-policy change.

The R-03 typed authorized-snapshot search slice is delivered. Full Phase 1/2/3 and
v0.1 are not claimed complete: live delivery/gap/capacity telemetry, broader hands-on
accessibility/user workflow acceptance, remaining interpretation improvements,
text/wider-history search and separately approved new evidence remain future work.
