# Extra-development integration test pass — December 4, 2026

## Outcome and exact scope

The tested `extra-development` code passes the supported Ubuntu 26.04 ARM64
development regression and isolated acceptance gates below. It is suitable to
merge as the existing portfolio/development baseline, with the capacity and
test-stability limitations recorded here. This is not production-release or
general security clearance. No implementation change was needed for this pass.
Testing itself performed no commit, push, merge or change to `main`. The owner
subsequently approved publishing this three-file documentation checkpoint on
`extra-development`, then fast-forwarding and pushing `main` to it, by answering
“continue” to the exact publication request. Git history and remote refs record
completion of that approved operation; no VM promotion is included.

Tested commit: `5da2c7dcee5add687b1c808d3d1295caaa59b112`.
Comparison main: `d8f4e19b7e4ad9c4fcb6ccea088daa2c59f5d37c`, an ancestor of the
tested commit. The source tree was clean when frozen. This evidence document and
its index/handoff additions are subsequent documentation changes.
Final comparison confirmed all 527 non-Markdown source inputs still match the
tested snapshot. Documentation links and Git whitespace checks passed; the remote
branch heads still matched the commits above. Only three documentation files are
pending locally at the publication-approval checkpoint.

The immutable source snapshot contains 711 files:
`hids-src-20261204T141705Z-ff108ac3aecd`, manifest SHA-256
`46e0daf6db2c382fd1bccad42b8446d6f561ac37c381b0437c8ea2ef95d988d5`.
Source archive SHA-256:
`03ca991318016b3b037e308e1b90d606975114e5682921123b55080a5858d20b`.

Private candidate: `0.1.0~dev20261204.92`, ARM64 Debian package, 3,237,994 bytes,
SHA-256 `8bade9be0f97963acb8fc1a394fcaa4a3cb7afe98a5a2c3b181e373135435380`.
Its actual archive has 827 regular payload files and one symlink. Comparing every
payload entry with the pinned `.91` archive found no additions/removals and only
`usr/share/doc/hids-development/BUILD_INPUTS.json` changed. Production runtime
bytes, notices, modes, owners and link target match `.91`.

## Freshly executed checks

| Area | Result |
| --- | --- |
| Python | 920 unit tests passed, no skips; the process sender was freshly built |
| Process/context native pipeline | All 28 phases passed, including fresh production links, sampler, IPC, receiver and cross-language checks |
| M1 | Named Linux integration script passed |
| M2 | Named offline integration script passed with address/undefined sanitizers, real Linux UAPI/libsystemd and synthetic fixture transport; no live journal subscription |
| M3 Audit | All 13 component/build/transport phases passed: 26 reconstruction groups, 128 libauparse-linked native cases, 11 API failures, 124 allocation cuts, 58 real SIGKILL boundaries, fresh plugin/health/fault binaries and real fixture socket transport |
| Dashboard | All 17 phases passed: 76 client tests, 13 HTTPS session checks, Python regressions, type checking and three asset builds |
| Journal build paths | All eight phases passed, including 35 journal vectors/runtime tests and identical reader bytes across the two source folders |
| Packaging | Candidate built; archive audited; fresh installation passed 19 checks; unchanged `.91`→`.92` upgrade repeat passed 21 checks |
| Actual isolated installation | `.87`→`.92` installed; all prior data, keys, choices and OS logging/PAM configuration preserved; package verified and services stayed stopped |
| Synthetic sandboxed browser | All ten phases and four outer checks passed: readability, navigation, setup, search, SSH, findings, capture evidence, process context, investigation and context search |
| Retained-data installed views | Investigation 10 and context 9 browser checks, plus 10 outer checks, passed |
| Installed context search | Eight browser and 10 outer checks passed, including old-token denial, fresh exclusive scope, complete loaded-sample traversal and filter counts |
| Native live reliability | All ten scenarios passed in five explicitly selected two-case batches, 39 scenario assertions and 17 outer assertions per batch |
| Actual composed view | All 52 installed checks and seven sandboxed browser checks passed on the temporary native fixture stores |
| Reboot | Unassisted reboot returned in 35.285 seconds; 155 retained files matched exactly, package verified, product units inactive, no authorization resumed |
| Preservation | Postboot closeout passed all 12 checks; both original databases passed SQLite quick checks; initial rows/keys/configs/choice bytes/OS policy preserved |
| Original Linux2 | Final preservation passed 25 checks; `.60`, real records/keys, empty v2/revision-26 choices and all 22 installers remain intact |

The native and component Python subsets overlap the 920-test suite; these counts
must not be added as unique tests. The ten reliability scenarios were quiet,
rapid exit, burst, repeated exec, CPU pressure, I/O pressure, reader crash,
expiry, ordinary fresh recovery and fresh context recovery. The final acceptance
used normal packaged services, unchanged deadlines/resources, and no diagnostic
unit overrides.

## Capacity finding and isolated fixture handling

The retained test process database reached **4,096 pages × 4,096 bytes = 16 MiB**,
at **7,784 events**, with no free pages. The existing 10,000-row limit and 64 MiB
directory/WAL allowance are separate limits; neither promises 10,000 events fit
inside the page limit. This is the existing `process_store.MAX_PAGES` bound.
No cap was raised, no history was pruned and no retention feature was implemented.

The initial retained-store batches failed lifecycle assertions. A serial repeat
passed quiet/rapid-exit, then could add no further rows at the page ceiling.
Those failures remain failed. The runner's row-only planning reserve does not
detect the independent page limit; it is insufficient as a general retained-store
headroom check. Do not keep retrying collection against this full lab store.
An earlier diagnostic quiet trial used temporary error-type-only backend wrappers;
it is diagnostic evidence, not packaged-unit acceptance. Both overrides were
removed and their original unit definitions restored before final acceptance.

For the remaining acceptance, a private test wrapper moved both complete stopped
test-store directories into protected storage, verified their bytes and metadata,
and provisioned separate temporary store directories with the original ownership
and modes. It initialized the new databases through an actual authorized native
Start/Stop interval, then ran the unchanged acceptance scripts. This was a manual
reversible lab fixture, not a product archive/rotation contract or a reset of the
retained-history matrix. An initial empty-directory attempt correctly refused
because the retained-history runners require initialized databases; its failed
receipt and empty fixtures are preserved.

After the successful ten scenarios and composed trial, the wrapper stopped every
source/viewer, retained all new fixture data separately, and restored **both
original directories with exact file bytes, inodes, owners and modes**. The final
retained stores contain 7,784 process events and 1,266 context samples. All initial
7,239 process events and 1,167 samples are still present. The restored process
store remains full; it must not be advertised as ready for another capture trial.
Changing limits, introducing product pruning/archives, or promoting the original
`.60` remains a separate decision. Read-only retained-history views still passed.

## Retained failures and review limits

One namespace run failed while first installing predecessor `.91`, before the
`.92` upgrade: the test could not find `hids-ingest`. Host preservation passed.
A diagnostic repeat with only added installation-output logging passed all 21
upgrade checks; a repeat of the **unchanged pinned runner** also passed all 21.
The original failure is retained, its cause is not established, and no claim that
intermittent installer/harness behavior is fixed follows. Fresh `.92` acceptance
and actual isolated `.87`→`.92` installation separately passed.

Copilot reviewed validated source-only packets under the existing no-tools policy.
It received no native records, private test logs, databases, credentials or keys.
One larger API/frontend request produced no completed answer and was rejected by
the controller; smaller focused reviews completed. Its initial stale-view concern
was unreachable because the parent remounts on authorization generation. Its
optional-consent concern did not prevent core startup and was conservative under
the existing unconfirmed-Stop contract. A follow-up supplied the actual parent
and coordinator code and found no concrete merge blocker. These are bounded model
reviews, not an audit of every changed file or independent test execution.

Private-controller/tool corrections are retained separately: detached launch
verification, fixture compilation on Linux2 because the isolated guest has no
compiler, and use of Linux packaging tools because the Mac Python archive reader
lacked the compression format. No software was installed and no Mac settings,
credentials, VM hardware or security limits changed.

## Evidence locations and remaining boundaries

Private workspace: `context-search-work/main-readiness-20261204/`, containing
`pins.json`, `build-evidence.json`, `guest-evidence.json`,
`namespace-evidence.json`, `reboot.json`, `postboot-closeout.json`,
`original-final.json`, the candidate and private controllers. Full logs and native
fixture data remain private on the respective VMs; they do not enter Git.

Linux2 build results:
`/home/ivy/hids-context-search-build-20261203/main-readiness92/`.
Original final proof: `/opt/hids-final60.ahctadvt/report.json`.
Isolated final fixture/restoration proof:
`/opt/hids-ce3a-receipts/main-readiness92-fresh-fixture.y9yxzucu/fixture-report.json`.
Postboot proof:
`/opt/hids-ce3a-receipts/main-readiness92-closeout.5aigd3jp/report.json`.

The isolated acceptance VM was orderly powered off and retained. Allocated private
lab/work output was 8,521,400,320 bytes (7.936 GiB), below its 12 GiB ceiling.
The original Linux2 installation was not upgraded or activated for context.

This pass reran M3's component/native/crash/transport scope, not the historical
root live-Audit/rule-install/quota campaign; its source and installed original
evidence were preserved. No new live SSH detector/source contract, human screen
reader acceptance, longer soak, other distribution/architecture, global retention
policy or production security/release gate is closed by this result. The 13
remaining [decision proposals](../implementation/next-development-decisions.md)
remain unapproved. The specific documentation publication and fast-forward of
`main` described above are now owner-approved; later Git changes retain their
separate approval requirement.
