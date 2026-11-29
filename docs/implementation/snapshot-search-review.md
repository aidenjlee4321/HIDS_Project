# R-03: search the authorized frozen snapshot

Recorded November 15, 2026 (Pacific). **Accepted by the owner November 15, 2026: “Approve bounded snapshot search.”**
This approval covers the closed search surface below; implementation/acceptance are separate evidence.
Existing D-12a/b/c, D-14a, C-01–04, P-01–04 and R-01 remain approved.

## Recommendation and actual decision

Approve bounded server-side filtering of the already authorized frozen process,
Audit-event and finding snapshots, with a fresh explicitly root-issued search
session. Keep disk-history access and all existing credential meanings unchanged.
The reversible field/query/cursor details below are implementation choices; the
owner decision is the new authenticated search surface and deliberate launch.

The existing P-02 contract permits opaque cursor paging only. Current
`dashboard_app.listing` rejects other queries; `SessionClient.fetchProtected`
likewise permits only existing fixed paths/cursors. Neither a general continue nor
a roadmap proposal is treated here as permission to change old credentials.
No new collection, personal-data field, source control, logging/trust policy,
retention/deletion, automatic refresh, Mac system change or Git publication follows.

## Fresh authorization; old scopes remain closed

Add explicit root `--with-search`. Keep the normal opening without it unchanged.
New closed scopes are `dashboard:search` (existing frozen history plus search) and
`dashboard:inspect-search` (existing frozen history, approved status sample and
search). Status still separately requires `--with-status`. The client explicitly accepts those two scopes in dashboard mode and uses a
separate search operation with only the three exact paths below. Existing
`fetchProtected`/legacy route rules stay closed; search capability is not inferred
from authorization alone. Status access is likewise derived from the exact scope.
No permission is inferred from a string prefix or possession of another token. Every handler checks
its exact allowed scope set. Old read/inspect/history/setup/pilot credentials gain
no search rights; legacy app modes reject the new scopes.

The explicit search flag must be set for each fresh opening; a prior search
configuration must not silently enable search on a later plain open.

The ordinary HIDS menu will expose a clearly named separate search opening, using
fixed sudo arguments with `--with-search`; current menu 1 retains its old meaning.
This is fresh root/sudo authorization with the existing isolated ordinary Chromium,
direct-leaf TLS, private-pipe bootstrap, expiry/capacity, in-memory bearer and
logout/restart revocation. No persistent login or new privileged service.

## Closed routes and fields

Only authenticated GET search routes are added:

| Route | Filterable approved fields | Time role |
|---|---|---|
| `/v0/search/process` | `pid`, `action` = fork/exec/exit | `from` / `before` apply to observation UTC |
| `/v0/search/audit-events` | `pid`, `evaluation` = unevaluated/pending/matched/no_match/unable/error | Import UTC |
| `/v0/search/findings` | `pid` and `evaluation` of the already-loaded triggering event | Finding-created UTC |

Omission means all values; supplied filters combine with AND. The UI explicitly
labels finding filters as triggering-event fields. Family selection provides the
source distinction: these routes do not merge process and Audit identities.
A PID match across selected activations/boots is a numeric match, not a durable
process identity. No executable-text/free-text, regex, SQL, UID/name, command/path,
user-selected source/activation, field-set or export query is added in this slice.
Those can be considered separately after this bounded version works.

PID is canonical positive ASCII decimal without leading zeros, at most 2^31−1 for
process and 2^32−1 for Audit/triggering Audit. Time values use valid canonical UTC
`YYYY-MM-DDTHH:MM:SS.ffffffZ`: `from` is inclusive and `before` exclusive; both
present require from < before. Activity calendar time is not available for process
records and is never invented. Import/observation/finding creation are never
presented as execution chronology or converted into an implied activity timeline.
Compare parsed validated UTC instants; do not rely on lexical order when source
representations could use different fractional precision.

At most 1,024 raw query bytes and six unique allowed parameters including `cursor`.
Reject duplicates, unknown/inapplicable fields, empty values, malformed percent
encoding, invalid UTF-8, control characters, out-of-range values and reversed times.
Parameter names are literal ASCII allowlisted names; values decode once. Normalize
valid values into a stable canonical filter independent of parameter order.
No request can provide a file/database path, SQL expression or sort expression.
Existing transport/header/body defenses remain ahead of routing/authentication.
Extend the outer boundary with a per-path query allowance: new search paths get
1,024 bytes only in search-enabled dashboard mode; old list paths retain their
519-byte cursor-only allowance and all other paths still reject query strings.
The shared boundary must not globally widen the old allowance. Semantic invalid
queries refuse after authentication and do not invalidate the credential
or interfere with other available history families. Use a fixed 400 invalid-search
response for semantic query failures, distinct from 404 unavailable family and
403 authentication/authorization denial. The new client search operation handles
400 without locking the session; genuine denial/expiry still clears protected
state. No raw exception/query text is echoed into errors or logged.

## Search scope, ordering and pagination

Filter the full already-loaded validated memory view, before pagination. No SQLite
connection, metadata reassessment, enrichment or source access occurs at query time.
Bounds remain 128 process events, 128 Audit events, 32 findings, two selected
process activations/two M4 bindings, existing aggregate/view/detail/response limits.
Search cannot increase those caps or select an additional activation/binding.

Keep existing deterministic family ordering: process storage arrival descending;
Audit import time then event ID, both descending; findings creation time then
finding ID, both descending. These directions match the current view code. There is no arbitrary
sort or PID-based identity grouping. Return at most 20 items and 64 KiB per page;
byte-limited pages may be shorter. A scan examines at most the fixed family cap,
with no unbounded cache or retained per-query server state.

Use a distinct versioned search-page envelope, `hids.snapshot-search/1`, with fixed
family, view ID, canonical applied filters, matched count, authorized snapshot
count, existing ordering/capture metadata, approved summary projections, next
cursor and declared bounds. Findings still link only to their already-selected
triggering record. No extra raw/native field is exposed by a list response.

Search cursors authenticate version + view + family + next result offset + canonical
filter digest, and are bound to the current session with a keyed MAC. An old cursor
cannot cross filter, session, family or reopened view. Legacy list cursors remain
unchanged and cannot be used as search cursors. Validate the exact canonical shape,
MAC, index and bounds before reading the result page. No token/query is put in
browser history, local/session storage, a file, clipboard or a shareable search URL.

Response-size accounting includes cursor/envelope/metadata; a valid source record
cannot be silently dropped to fit. Explicitly handle an item that cannot fit and
preserve other sections. Matching IDs/counts are computed over exactly the same
frozen family and canonical filter as the page. No “all disk records searched”
claim: show selected scope, captured time, bounded count, process truncation when
actually reported, and unknown completeness where the existing history provides
no truncation witness. Zero matches is distinct from unavailable/invalid and is
not a statement that the machine is safe.

## Browser behavior

Separate editable filters from the applied filter. Apply searches the whole
snapshot, not the visible 20-row page. Apply/Clear resets that family's paging and
pending detail selection without changing other families or snapshot/session.
Changing fields does not secretly query; every request is deliberate. Show applied
filters and matched-versus-snapshot counts, even with zero results.

Newer requests supersede older filter/page/detail responses. An unavailable search
keeps valid existing content labelled with its actual applied filter; old results
must never appear labelled with a new pending filter. Maintain keyboard heading/
return focus without stealing focus after a newer action. Logout/expiry removes
filters, results, counts, cursors and pending detail state; late responses cannot
restore them. No background polling, security-data prefetch or client row cache.
The ordinary old-scope dashboard retains normal paging and does not query search.

## Evidence and acceptance before delivery

Code inspected: `api/dashboard_app.py`, `process_view.py`, `history_view.py`,
`pilot_app.py`, `pilot_sessions.py`, `frontend/src/session_client.ts`,
`snapshot_pages.ts` and `dashboard.tsx`. P-02 is documented in
[first-build access review](first-build-dashboard-review.md); existing paging
acceptance is [here](../validation/dashboard-navigation.md).

The current installed checkpoint remains `.25`; this design adds no runtime code.
Independent source-only Copilot design review and current VM metadata verification
are recorded in [review evidence](../validation/snapshot-search-review.md).

Implementation acceptance must prove: whole-snapshot match after the first page;
AND/time-boundary/PID-reuse behavior; deterministic complete paging including short
pages; filter/session/family/view/legacy cursor isolation and tampering; invalid,
duplicate/encoded/oversized queries; old/foreign-scope denial; unavailable-family
isolation; root flag/scope combinations; empty results versus failures; stale
Apply/Clear/page/detail/logout races; keyboard/200% text/narrow layout; package and
installed HTTPS tests with preserved old data/IDs/choices/keys/logging policy.
Use synthetic multi-page datasets and real retained records without new collection.
No search UI or new endpoint is delivered merely by this proposal or by a model test.

## Tradeoffs and deferred choices

Whole-snapshot search is bounded, reproducible and fits the current architecture;
it can miss older stored evidence outside the authorized caps. Fresh search scope
and separate opening add one deliberate action but keep old credentials unchanged.
Typed filters are less flexible than text search and avoid ambiguous escaped-byte
matching. Finding filters refer to its stored triggering event, not newly sampled
process context. Broader disk search, text matching, exports, live refresh and new
collection need their own evidence/decisions. A CA remains unnecessary for the
already tested browser path. No broader architecture reversal is proposed.
