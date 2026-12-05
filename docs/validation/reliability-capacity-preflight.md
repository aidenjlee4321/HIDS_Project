# Reliability runner: independent page-capacity refusal

December 4, 2026. This is a test-harness safety correction after the
[`.92` integration pass](extra-development-merge-readiness92.md), on
`extra-development` after published checkpoint
`6d1dc52a0a74a5ba363f0d915dc895956fc4cc8c`. `main` stays at that checkpoint.
No new installer, production source, schema, rule, access, collection limit,
retention behavior or OS policy is introduced.

## Defect and correction

The old reliability runner admitted a selected workload using only a row-count
planning reserve. The retained process store had 7,784 events, below its 10,000-row
limit, but its 4,096 pages of 4,096 bytes had exhausted the independent 16 MiB page
budget. A one-scenario row reserve would have passed even though the database
could no longer grow. The earlier failures stay recorded in the `.92` evidence.

The runner now reads `page_size`, `page_count` and `freelist_count` using a
read-only SQLite connection. It uses each existing store module's page/row limits
and computes `available_pages = page_limit - page_count + freelist_count`.
Before creating even a refusal-test I/O fixture or calling source authorization,
both stores must satisfy the existing row reserve and have positive page headroom.
The root-private result includes these aggregate counters; no new record fields
or dashboard/API surface are added. Unexpected page sizes or counters refuse.

This is deliberately a conservative refusal of an already exhausted page budget,
not a predictor that an entire workload will fit. Positive headroom does not
replace the production row, page, directory/WAL, free-space, timing or resource
limits. The runner does not set persistent capacity pragmas, prune history,
reset a store, raise a cap, or change the old casebook/artifact pins.

## Executed validation

- Six focused regressions passed locally. A real SQLite file is filled to the
  4,096-page ceiling while its row count still satisfies the old reserve; the new
  guard rejects it without changing file bytes. Other cases cover either store's
  independent refusal, exact row-reserve boundary, existing freelist pages,
  read-only byte/mode/inventory preservation, missing-file noncreation and
  unexpected page-size refusal.
- The supported Ubuntu run passed **926 Python tests**, no skips, on the final
  pinned source. The six new regressions are included, not an additional unique
  test count. The full-file fixture populates most pages in one transaction and
  then commits boundary inserts, avoiding thousands of redundant fsyncs while
  still reaching SQLite's actual limit. Earlier unoptimized receipts remain.
- An identity-pinned installed `.92` experiment selected `quiet` on the existing
  full test store. The inner runner correctly returned a terminal failed/refused
  receipt at `store_capacity_headroom`, before a scenario, I/O fixture or terminal
  source command. Its row reserve alone would have passed. The outer safety proof
  passed **11 checks**: all 178 protected data/key/config/choice/policy files
  matched, service invocation metadata stayed exact, no authority appeared,
  sources/viewer remained inactive, and the installed package verified.
- The isolated VM was orderly powered off and retained. No temporary store
  substitution or collection was needed for this follow-up. Original Linux2's
  final preservation passed **25 checks**, retaining `.60`, real state, keys,
  empty choices and all 22 installers.

This change touches the test runner, its regressions and documentation only.
The production/native/frontend/installer code remains the tested `main` code;
the unchanged verified `.92` native sender was reused for Python receiver tests.
Native builds, browser/install acceptance and live source trials were not repeated
or relabelled as fresh results for this harness-only change.

## Pins and receipts

Final snapshot: `hids-src-20261205T004313Z-be62ed8dce26`, 713 files, manifest SHA-256
`d2c49c76da5f1d21f5687556440108fd32330b57ba69686af446f67b66a70f66`.
Archive SHA-256:
`e5bfa03d4256881d577e66771ac27df359e27a15413b6c9f5a75367991588907`.
The snapshot names use UTC; the local work date is December 4.

Final Ubuntu receipt:
`/home/ivy/hids-context-search-build-20261203/capacity-preflight-final-checks/report.json`.
Installed refusal proof:
`/opt/hids-ce3a-receipts/capacity-preflight-proof.ltg4f7tb/report.json`.
The inner expected-refusal receipt is
`/opt/hids-context-reliability.4gqpun9r/report.json`.
It reports 7,784 process events, 4,096 pages and zero available pages; the context
store has 1,266 samples and 3,411 available pages. No retained values were sent
to an external reviewer. Original preservation:
`/opt/hids-final60.u7wt97or/report.json`.

Private workspace: `context-search-work/capacity-preflight-20261204/`, including
both immutable snapshots, `final-pins.json`, `python-report.json`,
`refusal-proof.json`, `original-final.json` and private controllers.
The installed refusal experiment used the earlier snapshot
`d34a487c367b0d4b1f216eac2f6214a193b08d13c1077db44e78ea2b777dfc64`;
the runner itself is byte-identical in the final snapshot. Only the new regression
fixture's transaction batching changed before the final 926-test run.

## Review and publication status

Independent source inspection and the checks above are complete. Automatic
approval review initially rejected sending the exact selected-source payload to
Copilot because earlier general permission did not specify its contents and
destination. The owner subsequently answered “continue” to the exact three-file
request. On December 5, after verifying the packet digest and each current file's
bytes, that approved packet was submitted through the existing restricted VM
reviewer. No alternative route or broader payload was used.

The prepared 35,789-byte packet contains only `packaging/OBSERVATION_LAB.md` and
the unchanged `engine/database/process_store.py` and
`engine/database/context_store.py`; tests remain excluded under the reviewer
policy. It requests a contract/guide review, not direct review of the excluded
test implementation. Packet SHA-256:
`b7f2c2473be4e25a42d3d29b3b1bbdd4830e0021cc3e977f2f1513a12823b6a7`.
No test records, private logs, databases, credentials or keys are in the packet;
model tools remained disabled. Completed job:
`hids-copilot-review-cf65d5d00ffd41a5a89f5b6c7d8ed8e2`, auto-selected
`gpt-6-luna`, one premium request, no reported file changes. The controller
accepted the completed response. Copilot found no concrete defect: freelist
pages are reusable, both stores must pass independently, and the guide correctly
distinguishes a page budget from the directory/WAL allowance and a workload-fit
prediction. Independent inspection agrees. This is a bounded contract/guide
review, not direct model review of the excluded tests or a security audit.

On December 5 all 528 non-Markdown inputs still matched the passing final snapshot;
only documentation changed after the recorded tests. The owner subsequently
answered “continue” to the exact request to commit and push this six-file
checkpoint to HIDS_Project on `extra-development`; that publication is approved.
Git history and remote refs record its completion. The prior main promotion to
`6d1dc52` is complete and no further main update is included. All 13 feature/release
decisions remain separate.

Post-review original preservation on December 5 again passed all 25 checks:
`/opt/hids-final60.vmkorw4j/report.json`. This is a fresh preservation check, not a
rerun of the original build's historical live/browser acceptance. The isolated
acceptance VM remains stopped and retained.
