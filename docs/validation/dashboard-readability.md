# Dashboard readability — November 14, 2026 (Pacific)

Owner approved readability as the next improvement after the first installable
trial. This adds presentation of existing approved fields only. No new source,
enrichment, timestamps, detection, API scope, database field or privilege is added.

## User-visible changes

- Process rows use ordinary labels: Process created, Thread created, Program
  executed, Process leader exited or Thread exited. A leader/task exit is never
  presented as proof that every thread stopped.
- Selected records show a short explanation and labelled fields before the raw
  record. Process/thread/parent IDs, observation and saved times have separate roles.
  Missing executable/user/calendar activity information is stated explicitly.
- Audit execution details show an escaped program preview, numeric identities,
  reported execution outcome, evaluation outcome and import time. Numeric user IDs
  are not silently resolved into names; import time is not execution chronology.
- Findings show the existing explanation, rule/revision and configured condition.
  Matching a condition is not presented as proof of malicious activity. Existing
  benign explanations remain visible.
- Dates are formatted in UTC to the second. Exact source timestamps remain in
  the original record (and row tooltips); no monotonic-to-wall-clock mapping occurs.
- **Technical record · original fields** is initially collapsed, but retains the
  complete JSON, original precision and previously approved metadata. Selection
  focus, return navigation, latest-request handling and logout clearing remain.
- Activity uses spaced cards and responsive labelled fields. Missing/empty data
  is described as missing/empty, never as a safe-system verdict.

Program preview decoding is bounded. Valid UTF-8 preserves BOMs, escapes control/
bidi formatting characters and backslashes, and renders via React text. Invalid
UTF-8 is escaped bytewise rather than silently replaced. Previews are limited to
256 Unicode code points and explicitly marked when shortened; original base64
bytes remain in the technical record. No untrusted value is inserted as HTML.

## Review and tests

Copilot initial review: `hids-copilot-review-330bc43021e742f39615aaa885e902e5`,
packet `71fe2e7322bfbc2d4e6a409d2c3acb11ebbcdd01ec8ac1c57e76b5cb2ca4be6e`.
It found that `hour12:false` can display midnight as `24:00:00`; independent Intl
execution reproduced it. Formatting now explicitly uses hour cycle `h23`, with a
same-date `00:00:00` regression. No time value is changed by this display fix.

Copilot follow-up found no concrete remaining defect:
`hids-copilot-review-122da38c68bf4cdca089bb51d7cfb6a5`, packet
`80f769e8c1a57b155f953c5e15799f5dc28301c86b7f7c756948af55ef4595e7`.
Both jobs used one auto-selected `gpt-6-luna` request, no tools or model-applied
changes. Only inspected UI source was supplied; no native records or credentials.

Eight new presentation checks cover exit meanings, evaluation outcomes, large
integer strings, missing values, UTC/midnight, malicious-looking text, BOM/bidi/
control escapes, invalid UTF-8 and preview limits. The named client phase now runs
both test files. Final 13-phase workflow passed 198 Python tests, 32 client tests,
13 HTTPS session assertions, TypeScript and three frontend builds without skips:
`/home/ivy/hids-copilot-build.uwa242qg/readability-final-checks/run-20261114T233752Z-54f235591908/report.json`.
The Mac's existing Node 20 cannot execute the TypeScript tests directly; validation
used the already pinned Node 26 Linux environment. No Mac runtime was installed.

Final browser report:
`/home/ivy/hids-copilot-build.uwa242qg/readability-browser-final-checks/ui-button-check.7f4u24f9/report.json`.
All 18 assertions passed: collapsed raw data, task-exit wording, original precision,
visible detail, focus/return, three record-family handlers, safe malicious-looking
program text, evaluation/finding meanings, newest-selection ordering, observation
labels, narrow-window wrapping and logout. The first browser fixture measured
focus after explicitly interacting with the technical disclosure; that measurement
was corrected to check focus when selection first loads. Its failed receipt is
retained under `readability-browser-checks/ui-button-check.95s41lvf/report.json`.

Visual QA inspected synthetic desktop and 375-pixel window screenshots. These
synthetic-only previews were retrieved for inspection; no production screenshot,
record, key or credential was retrieved. Browser traffic was intercepted entirely
with synthetic fixtures, not a claim of new TLS/source integration coverage.
Controller: `/opt/hids-readability-browser.exumij_a`; its test-specific exact-browser
permission was confirmed absent afterward. No global browser trust or CA changed.

## Packaged and installed result

Snapshot: `hids-src-20261115T003657Z-f2d5dc4ece11`, 444 files.
Manifest: `f6c78e091f0febcb7a75c110e3ae329a7416540c545dff3a3fa0b9f0c25b5848`.
Snapshot/version names use UTC, while the heading uses the owner's Pacific date.
Version `0.1.0~dev20261115.17`, Ubuntu 26.04 arm64/Python 3.14.
Size: 3,069,046 bytes. SHA-256:
`ee2d10d2e540f0773d856cc87732502c7a2bfe8a0cc56e1452c6a481a25906a3`.
VM artifact:
`/home/ivy/hids-copilot-build.uwa242qg/development-packages/hids-development_0.1.0~dev20261115.17_arm64.deb`.
Verified Mac temporary copy:
`/private/tmp/hids-first-build/hids-development_0.1.0~dev20261115.17_arm64.deb`.
Native code/dependencies were unchanged and reused after the existing source,
recipe and binary-hash checks.

Independent copy-on-write `.16`→`.17` installation/reinstall/upgrade/downgrade,
HTTPS/revocation/frozen data and 12 existing configuration SIGKILL/retry cases passed:
`/opt/hids-package-acceptance.e67dx6cw/report.json`. These are isolated roots, not
a fresh whole-VM boot. Host state was preserved.

All seven viewer/source units were already inactive, so the normal Linux 2 update
needed no user-trial interruption. Installed receipt:
`/opt/hids-readability-install.dxbuyu_m/report.json`.
All eight assertions passed: install/version, all 72 retained config/history files
byte-identical, original baseline preserved, `dpkg --verify` clean, exact tested
assets installed, all units still inactive and no pending process grant. A private
retained-state archive precedes the install in the same root-only directory.
No source was activated and no historical event was modified.

The desktop `HIDS First Build` folder now includes `.17`, refreshed instructions
and checksums for all three retained installers. Earlier installers were not
removed. Only handoff documentation follows this immutable artifact snapshot.
No Mac system settings/software/credentials, Git commit or push changed. The
first-build publication approval does not cover this follow-up's new Git changes.
