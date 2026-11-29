# Dashboard navigation, guidance and accessibility acceptance

November 14, 2026 (Pacific). The owner requested continued work under the existing
[product roadmap](../implementation/product-utility-roadmap.md). This presentation
slice preserves P-01–P-04 and R-01; no new access or collection decision was needed.
[Implementation contract](../implementation/dashboard-navigation.md).

## Delivered and installed

Linux 2 now has `0.1.0~dev20261115.22`: section/skip links, visible keyboard focus,
wrapped controls, independent Previous/Next pages and row positions, safe loading/
unavailable states, stale-response protection and an explanatory source/refresh
guide. Browser source control and a source configuration wizard remain absent.
Existing detail summaries/original records/return focus are retained. Navigation
uses the existing frozen GET routes and bounds, not all retained history or search.

Artifact: `hids-development_0.1.0~dev20261115.22_arm64.deb`, **3,087,462 bytes**,
663 payload files, SHA-256
`8279635494370d6ac6f1cff8c838ba260da3b063dd71eb86c04cd1b5fe467e7b`.
Private VM artifact under
`/home/ivy/hids-copilot-build.uwa242qg/development-packages/`; verified Mac copy
under `/private/tmp/hids-first-build/`. No Mac installation/settings changed.
The Linux desktop trial folder has the new installer/guide/checksums and retains
all six prior installers. The installed guide now explains navigation and limits.

## Immutable inputs and regressions

Final source `hids-src-20261115T060310Z-40bf0139fa19`, 484 files, manifest
`3b593b19f1eb578d5dba44d6ae69c88dd4c8bef794151b52779019a04cd70a87`.
Private source root: `/home/ivy/hids-copilot-build.uwa242qg/verified/`.
The packaged runtime comes from this snapshot; later handoff/evidence documents
are newer. Existing native collector and backend production code were unchanged.
Builder reverified the native offline report/source and binary SHA-256
`e5afaa5b01e38fa9d3768f96996ad5ca5c6fcdffae3073d331677147c7c11639`.
No dependency installation or collection was required.

Full named workflow passed all 13 phases: **258 Python tests, 48 client tests,
13 HTTPS assertions**, TypeScript and three frontend builds. Final report:
`/home/ivy/hids-copilot-build.uwa242qg/navigation-package-checks/run-20261115T053109Z-b65d82130ae1/report.json`.
Eight new pager tests cover fixed routes, stale/reset tickets, view/family/envelope,
malformed rendered fields, loops, empty continuation, short byte-sized pages,
128-event/32-finding limits and invalid directions. Counts do not imply native
coverage or new live-source testing.

Synthetic browser acceptance passed **16 navigation checks and 18 readability
checks** using the exact final built assets. Root controller report:
`/opt/hids-navigation-ui.hd9n6do_/report.json`; named browser workflow:
`/home/ivy/hids-copilot-build.uwa242qg/navigation-ui.pa2yw5fw/run-20261115T053145Z-4491f0d305b1/report.json`.
It covers keyboard skip/page/detail/return focus, independent families, continuation
failure preserving current rows, unavailable versus empty, malformed Audit data,
late detail/page/logout races, 375-pixel width with 200% text, legacy scope exclusion,
staleness/no polling and 403 clearing. It uses only intercepted synthetic fixtures;
all other requests abort. Temporary exact-browser namespace permission was removed,
with source/viewer state and configuration/keys/choices/process/M3/M4 preserved.
Synthetic narrow and detail screenshots were visually inspected; this is not a
full WCAG, screen-reader or hands-on owner acceptance claim.

An early intermediate run failed because Node strip mode rejects constructor
parameter properties; the class was corrected before final checks. Further
intermediate snapshots were superseded by the final manifest above.

## Copilot review

Restricted source-only Copilot review identified initial-unavailable presentation,
defensive undefined-result busy cleanup and malformed row rendering; these were
addressed with focused regression cases. Final review job
`hids-copilot-review-7a64ade326f142bc8a86f22d6eb0bf76` found no concrete defect in
the supplied frontend code. Packet SHA-256
`ce36a4a71114b2886c23ca9498b2e57f240455e697432fd170a9a0a062e72170`.
The final packaging snapshot added documentation only after that runtime review.
Copilot used no tools or file edits; no retained payloads, keys or credentials were
included. Review is supporting evidence, not proof of security or accessibility.

## Package and actual installed evidence

- Fresh copy-on-write Ubuntu installation: **18 checks**, report
  `/opt/hids-package-acceptance.od5hfkji/report.json`.
- `.21` to `.22` copy-on-write upgrade: **20 checks**, report
  `/opt/hids-package-acceptance.tboz10kv/report.json`.
  Both preserve host state; these are isolated roots, not newly provisioned VM boots.
- Actual stopped Linux 2 update: **25 checks**, report
  `/opt/hids-status-install.uthmnuhz/report.json`. Configuration/process bytes,
  root-only read-only sample, zero-cap backend, legacy rights exclusion, real
  30-second expiry/restart/revocation and invalid-file behavior passed.
- Actual ordinary Chromium HTTPS: **11 browser checks**, plus root cleanup and
  preservation, `/opt/hids-status-ui.hu6i8ab2/report.json`; child report
  `/home/ivy/hids-copilot-build.uwa242qg/status-ui.hc4b4e33/report.json`.
  Real stored rows rendered, keyboard detail return worked, status became stale
  without polling, and logout removed protected content. Direct-leaf trust and
  Chromium sandbox remained in use. No TLS bypass or real-data screenshot.
  The real dataset fits one page; multi-page behavior is synthetic plus existing
  backend cursor/authorization regressions, not a new real-history collection.
- Independent final proof: `/opt/hids-navigation-final.p02iqj6b/report.json`.
  All **9 checks** passed: original **396-file/policy/source-prefix** baseline,
  clean package verification, code/assets matching the staged build, retained
  old installers, correct desktop artifact, empty v1/revision-8 choices, no process
  grant, stopped source/viewer units and correct installed version.

Six process events/two clean intervals, 19 M4 events, one informational finding and
16 unevaluated events remain unchanged. No source/logging policy, Git commit/push,
automatic deletion or collection occurred. Delivery/gap/capacity remain unconfirmed.

This completes the navigation/guidance slice, not all Phase 1/2 or v0.1. Remaining
work includes source wizard/user-workflow acceptance, broader accessibility trials,
protected snapshot search/filter design R-03 and separately gated new evidence.
