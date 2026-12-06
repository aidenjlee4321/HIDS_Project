# Existing saved-view recovery and metadata checks — .97

December 5, 2026, Pacific. Reversible continuation after published documentation
checkpoint `48846d9` and runtime `.95` `28554bb` on `extra-development`. No new
route, scope, collection, field, rule, automatic retry, snapshot refresh, storage
limit or retention policy. Main remains `6d1dc52`; this code checkpoint needs its
own commit/push approval.

## Reproduced behavior and correction

Against installed `.95` assets, fictional intercepted responses reproduced a
first-page recovery dead end in standalone sampled-context, SSH-entry and
SSH-finding views, and the legacy process/Audit/finding dashboard. Unavailable or
malformed pages offered no working retry. A separate malformed SSH finding page
with its entire count object missing rendered zero matched evaluations alongside
20 finding rows. These are synthetic response failures, not native-source failures.
Five workers reproduce the relevant failed stage; the root receipt verifies
unchanged data, keys, choices, OS policy and installed payload, stopped services
and removed temporary browser policy.

The shared **Retry this page** notice repeats the last attempted frozen first-page
path or cursor in the same authorization. An initial failure says no page loaded;
a failed continuation keeps and identifies the last valid page, as required by the
existing navigation contract. Record/detail errors stay separate. Existing denial,
expiry, generation cancellation, logout and guarded focus behavior remain. The
CE-3A lifecycle list keeps its separate `.95` clear-on-failure behavior.

SSH finding pages now validate their exact envelope, frozen view identity,
bounded unique row identifiers, cursor and stable counters before display. The
existing server count object is sparse: a missing per-state key inside a valid
object means zero. A missing/null/malformed whole object or finding rows with a
reported zero match count is unavailable. No evaluation meaning or backend result
is changed. Six grouped client regressions cover those boundaries.

## Artifact and source pins

| Input | Pin |
| --- | --- |
| Base commit | `48846d9bb4186d4635fe0bfc91f06ea71be3601b` |
| Private ARM64 package | `0.1.0~dev20261205.97`,3,237,958 bytes |
| Package SHA-256 | `da4996916db7df36a7e3d224940b70736015958966ce416bb3a8a0936f9d94e3` |
| Source | `hids-src-20261206T035849Z-af466ebd4d50`,728 files |
| Manifest SHA-256 | `b616b3540bf3ccd2f6ac1ab4b3b4ddae225954aa302915c476536eef83432108` |
| Archive SHA-256 | `330b602d3fd69307705d6dad9d3e6befe53f3d5602e6892a302c2c51ace806c8` |

The source name uses UTC. Inventory is827 regular files/one symlink. Relative to
published `.95`, only the dashboard JavaScript asset, dashboard HTML and build
metadata differ. Collection/backend/native payload, other frontend assets, notices,
modes, owners/groups and link targets remain exact. All533 non-Markdown source
inputs match the tested final snapshot; subsequent handoff/evidence edits are
Markdown only. All375 relative links/anchors across12 active documents pass.

## Verification

| Tier | Result |
| --- | --- |
| Ubuntu Python discovery |939 passed, no skips |
| Client suite |86 passed, including six new finding-envelope/count groups |
| Dashboard workflow |17 passed phases, including types, HTTPS and three builds |
| Native |28 explicitly reused from `.93` after all65 required inputs match; no fresh native collection |
| Namespace fresh / published `.95`→`.97` upgrade |19 /21 passed |
| Actual isolated `.96`→`.97` upgrade |3 passed: exact preexisting data/keys/choices/policy, inactive services, verified payload |
| Synthetic browser |All10 phases/four outer checks passed |
| Affected browser workers |Navigation22, sampled context18, SSH entries15, SSH findings31 checks passed |
| Existing workspace/search workers |Investigation21 and context-search18 checks passed |
| Actual installed HTTPS search |8 browser /10 outer checks passed |
| Full-store refusal |11 passed outer checks around an expected refused trial; no workload or source authority |
| Guest final preservation |12 passed;188 prior regular files exact, expected dashboard view configuration excluded |
| Original Linux2 |25 passed; original `.60`, records, keys, empty choices and22 installers intact |

New browser cases cover unavailable/malformed first and continuation pages, same
path/cursor and authorization on retry, retained-page labeling, keyboard return,
newer-focus protection, delayed replies after logout, and320px/200% reflow. SSH
finding cases add missing/contradictory count objects and a changed frozen view.
No fresh M3 fault ladder, reliability matrix, reboot or live capture ran. The `.94`
retained-event walkthrough remains failed/unavailable and was not rerun or
relabelled. Stores remain7784 process events/4096 pages and1266 context samples/
685 pages; no reset, pruning, store substitution or raised limit supplied a pass.

## Retained failures and presentation limits

The initial baseline controller failed after one worker because it assumed a
`result` key where those workers report `passed`; its failed receipt and cleanup
checks remain. Corrected baseline v2 reproduced all five cases. Candidate `.96`
passed nine of ten browser phases plus actual search and refusal. Navigation's
new recovery cases passed, but older assertions assumed an absolute request count,
previous wording and disappearance of unavailable page controls. Those assertions
now check relative refetch requests, the labeled retained page and initial retry;
private assertion traces are retained for future failures. `.97` differs from
`.96` only in that test file before packaging. Both earlier failed attempts remain.

Three supplementary fictional `.97` notice-only captures were inspected at
320px/200% text. Error text, the identified prior page and wrapped Retry/Previous/
Next controls remain legible. The capture-only workers change screenshot framing
from the test viewport to its navigation element; fixtures/assertions stay the
same. The original viewport captures remain private and unchanged.
The prepared six `.94` fictional portfolio figures/story remain separately pinned;
new private diagnostics do not publish or replace them. Automated rendering is
not human/assistive acceptance. The isolated VM has no display and is not a
prepared human GUI. No new private source was sent to Copilot; independent local
inspection and the named tests verify this batch. Prior model reviews keep their
own input pins.

## Evidence and closure

Private workspace `context-search-work/saved-views97-20261205/` retains pins,
build/namespace/guest evidence, source reconciliation, documentation-link checks,
visual diagnostics and final preservation/host-isolation results. Earlier baseline
and candidate receipts remain under `saved-views96-20261205/` and on the VM.

- Baseline v2: `/opt/hids-ce3a-receipts/saved-views96-baseline.hd3dp3x8/report.json`.
- Build: `/home/ivy/hids-context-search-build-20261203/saved-views97/evidence.json`.
- Namespace fresh: `/opt/hids-package-acceptance.pta31ais/report.json`;
  upgrade: `/opt/hids-package-acceptance.1s18exb2/report.json`.
- Synthetic: `/opt/hids-ce3a-receipts/browser-synthetic.9yqodfr9/report.json`.
- Actual search: `/opt/hids-context-search-installed.3mnai7nk/report.json`.
- Refusal: `/opt/hids-ce3a-receipts/saved-views97-capacity-proof.16kz38iw/report.json`.
- Batch: `/opt/hids-ce3a-receipts/saved-views97-browser.u0c0b1cl/summary.json`.
- Guest final: `/opt/hids-ce3a-receipts/saved-views97-closeout.rpxi7ei1/report.json`.
- Original final: `/opt/hids-final60.9ho_yij7/report.json`.

The isolated VM was shut down cleanly and UTM reports stopped. Its existing
2CPU/2048MiB/HVF/IRQ workaround and no display/share/clipboard/USB settings are
unchanged. Private lab/work outputs total8.752GiB within12GiB.
Original promotion, main, new media/download publication and all13 expansion gates
remain separate. No Mac system settings, installations, credentials or SSH
configuration changed, and no retained work was deleted.
