# Frozen-page recovery and search faults — .95

December 5, 2026, Pacific. Scoped continuation after published `.94` checkpoint
`217419b`: test existing request/retry/session behavior and fix a reproduced UI
dead end. No new API, permission, collected field, rule, source action, automatic
retry, snapshot refresh, storage limit or retention contract.

## Reproduced problem and correction

With `.94` assets and intercepted fictional data, a404 unavailable first-page
response left the lifecycle list showing **Waiting for records…**, with Previous/
Next disabled and no retry. Baseline worker receipt remains failed at
`initial_page_retry`; the private assertion trace records that exact navigation
state. Root reproduction proof `/opt/hids-ce3a-receipts/recovery95-baseline.4_q25_ta/report.json`
records reproduction and unchanged product files/stopped services/removed browser
policy. This is a simulated page failure, not a native collection failure.

`.95` shows **Page unavailable** and **Retry this page**. Retry repeats the last
attempted first-page path or bounded continuation cursor in the same frozen view
and session. It does not choose a newer snapshot or request omitted history.
Old rows are cleared during page loading/failure, and paging stays disabled until
that page succeeds. Existing generation cancellation and conditional focus guards
remain.401/403 denial still locks the session; this adds no automatic recovery
or new authority.

## Candidate and source

| Input | Pin |
| --- | --- |
| Base | `extra-development`, `217419becb536540b82b7c3cb8abe4e0522de989` |
| Private ARM64 package | `0.1.0~dev20261205.95`,3,237,524 bytes |
| Package SHA-256 | `d62ba820176261db31ff555416475c61e87968d2177bc6481a5d0ba2d553d863` |
| Source | `hids-src-20261206T001246Z-21b2e663bfde`,719 files |
| Manifest SHA-256 | `642fa18fba20024a4b531b8bff17856f2504f5e86cc511a5497b3080d9665a24` |
| Archive SHA-256 | `09a0b03ae27e897569d62a2fb527ca443d6d95fa01c6f76ff4742a7740d34194` |

The source identifier uses UTC; the report/package work date is December5 Pacific.
Actual archive inventory:827 regular files/one symlink. Against `.94`, only the
dashboard JavaScript asset is replaced and its dashboard HTML/BUILD_INPUTS change.
All other payload bytes, modes, owners/groups and link targets match, including
collection/backend code, native binaries, notices and other frontend assets. All530
non-Markdown inputs still match the tested snapshot; subsequent edits are Markdown.
447 relative links/anchors across10 active documents pass.

## Completed checks

| Check | Current result |
| --- | --- |
| Full Ubuntu Python discovery | Passed939 tests |
| Client suite | Passed80 tests, no skips/failures;3 new grouped fault/late-denial/expiry regressions |
| Dashboard workflow | Passed17 phases, including types, HTTPS and three builds |
| Native28 | Explicitly reused `.93` evidence after all65 required native inputs match; not freshly rerun |
| Namespace fresh / `.94→.95` upgrade | Passed19 /21 checks |
| Actual isolated upgrade | Passed3 outer checks: exact prior data/keys/choices/policy, inactive services, verified payload |
| Synthetic browser scope | Passed10 phases/4 outer checks |
| Investigation browser | Passed21 checks, including new initial/continuation retry, cleared stale rows and keyboard focus return |
| Context-search browser | Passed18 checks, including five recoverable fault responses and both authorization denials |
| Actual installed search | Passed8 browser/10 outer checks: HTTPS, old-scope denial, bounded filters/paging/detail/focus/logout/reflow |
| Capacity refusal | Passed11 outer checks around an expected refused trial, with no workload/source authority or service invocation change |
| Guest preservation | Passed12 checks;184 preexisting regular files exact except expected dashboard view configuration changes |
| Original Linux2 preservation | Passed25 checks; original `.60`, records, keys, empty choices and all22 installers intact |

The new search cases inject400,404,500, malformed JSON and an invalid result
count. Each shows an unavailable/error state without a zero-result claim; existing
Apply recovers with the same authorization.401 and403 clear the protected search
interface. New client cases also exercise a late403 after a newer authorization,
and expiry while success/unavailable replies are pending. These are intercepted
synthetic/controlled-clock tests, not a live network fault experiment. Existing
scope, timestamp/uncertainty and logout policies are unchanged.

No fresh native collection, M3 fault ladder, ten-scenario reliability matrix or
reboot experiment occurred. The `.94` fixture-dependent retained-event walkthrough
remains failed/unavailable and was not rerun: this UI correction does not supply
its omitted controlled sample. No collection, widened selection, store substitution
or pruning was used. Current process store remains7784 events/4096 pages and
context1266 samples/685 pages; both quick checks and preexisting bytes pass.

## Preserved evidence and boundaries

The scoped `.95` batch summary passes its three declared phases: synthetic browser,
actual installed search and refusal. It does not relabel the earlier failed
retained-view result. No new media were generated; the inspected `.94` figures
and offline fictional presentation keep their own pins and private files.
Human/assistive testing and a prepared newer-build human GUI remain pending.
Local code inspection and named tests verify this increment; no fresh private
source was sent to Copilot. Prior reviews retain their original source pins.

Private workspace `context-search-work/recovery95-20261205/` retains `pins.json`,
`plan.json`, `baseline-result.json`, `baseline-failure-tail.txt`,
`build-evidence.json`, `namespace-evidence.json`, `guest-evidence.json`,
`guest-closeout-result.json`, `original-closeout.json`, `source-reconciliation.json`,
`documentation-links.json` and `host-isolation.json`. Full receipts remain:

- Build: `/home/ivy/hids-context-search-build-20261203/recovery95/evidence.json`.
- Namespace fresh: `/opt/hids-package-acceptance.u1_e5u2c/report.json`;
  upgrade: `/opt/hids-package-acceptance.3dqwyw4j/report.json`.
- Synthetic: `/opt/hids-ce3a-receipts/browser-synthetic.hc6yn8tb/report.json`.
- Actual search: `/opt/hids-context-search-installed.kpm36pwx/report.json`.
- Batch: `/opt/hids-ce3a-receipts/recovery95-browser.204mmv5l/summary.json`.
- Guest final: `/opt/hids-ce3a-receipts/recovery95-closeout.lfn9srji/report.json`.
- Original final: `/opt/hids-final60.h4p4cc8i/report.json`.

The isolated VM was shut down cleanly; existing2CPU/2048MiB/HVF settings, IRQ
workaround and no display/directory/clipboard/USB sharing remain intact. Private
lab/work outputs total8.659GiB within12GiB. No Mac
system settings/software/credentials changed and no retained work was deleted.
Original25 includes references to historical live/load/browser receipts; those
experiments were not rerun. Main remains `6d1dc52`, published extra-development
`217419b`; only this later combined checkpoint needs its own commit/push approval.
Original promotion, media/download publication and all13 expansion gates remain
separate.
