# R-03 pre-implementation search review

November 15, 2026 (Pacific). **Historical design review; owner subsequently approved R-03 on November 15.**
[Concrete proposed contract](../implementation/snapshot-search-review.md).
No production search route/scope/filter/model/UI, package or installation was
created by this historical design-review step. `.25` was installed then; subsequent
[`.26` runtime acceptance](snapshot-search-acceptance.md) records the delivered implementation. Broader Phase 2 hands-on acceptance
is still open; advancing a search decision does not mark that phase complete.

## Retrieved evidence and recommendation

Current repository code confirms P-02's cursor-only list contract:
`api/dashboard_app.py` independently authorizes existing routes and accepts only
`cursor`; `api/pilot_app.py` permits queries only on its supplied allowlist, with
519 bytes; `frontend/src/session_client.ts` separately closes scopes/routes.
`api/process_view.py` and `api/history_view.py` hold already validated bounded
memory snapshots with canonical keyed session/view/family cursors. Their lists
currently page at 20 items/64 KiB. Process ordering is descending storage arrival;
Audit ordering is descending import time/event ID; finding ordering is descending
creation time/finding ID. Caps remain 128 process/128 Audit/32 findings, two selected
process activations/two M4 bindings. These are code observations, not assumptions
that the full retained disk history fits in the snapshot.

The existing roadmap recommends whole-authorized-snapshot search and explicitly
reserves genuine new access/collection/product decisions. The actual requested
owner amendment is fresh search authority under two new closed scopes and three
fixed GET routes. Proposed numeric/enum/time filters search the whole loaded
family before paging and never expand its selected scopes, read SQLite at request
time, collect a new field or control a source. Existing credentials and normal
menu 1 remain unchanged; a separate explicit root search opening is proposed.

## Independent Copilot design review

Restricted source-only review job
`hids-copilot-review-56fa4f4ad2c64f3799829ed01a91057b`, packet SHA-256
`dc7479a67df387fc68bb0250a67351129a7f6df4eb9cd5681e31ab6ab6808456`,
completed with no tools/file edits and no retained data, keys or credentials.
It reviewed a draft design against selected existing API/view/client source.
Three implementation requirements were identified and incorporated in the final
proposal:

1. Search paths need an explicit boundary allowance with their own 1,024-byte cap;
   existing list paths must retain 519 bytes and unrelated paths reject queries.
2. The client needs exact new-scope authorization and an exact search-only operation;
   existing route/mode rules cannot silently become generic paths.
3. Invalid query needs fixed 400 behavior distinct from unavailable family 404 and
   auth denial 403; a rejected filter must not lock or mislabel valid history.

The final proposal also specifies fresh-opening flag behavior, parsed UTC instant
comparison, canonical filter-bound cursors, counts/size accounting, finding-trigger
semantics and stale Apply/Clear/logout behavior. This was a design review, not an
executed search test or a claim of deployed compatibility. No follow-up runtime
review result is invented for the later wording corrections.

## Current VM verification

A read-only root check on the pinned Linux 2 UUID
`46330e53-4a53-4a94-b9d4-0adefd192ab7` passed six metadata/preservation checks:
installed `0.1.0~dev20261115.25`, clean package verification, all managed source/
viewer units inactive, the original 396-file/policy/source-prefix baseline intact,
empty version-1/revision-8 choices and no process start grant. Results were returned
as fixed booleans/counts, not configuration contents or retained payloads. No
collection, tests, source state, configuration, trust, Git or Mac settings changed.
The Copilot controller wrote only its normal private VM review evidence.

The previous actual package/menu/browser/retained-state acceptance remains
[the .25 evidence](guided-source-choices.md); no old checks were relabelled as
search acceptance. The implementation acceptance matrix is in the proposed
contract and must pass after owner approval before a search build is delivered.
