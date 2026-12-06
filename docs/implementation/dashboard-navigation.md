# Bounded dashboard navigation and source guidance

This reversible presentation slice reuses P-01–P-04 frozen dashboard access and
R-01 explicit status snapshots. It adds no route, scope, collector field, source
control, logging policy or background polling. The existing terminal menu remains
the authority for source choices and separately confirmed START/STOP actions.

## Navigation contract

Separate process, Audit-event and finding pagers call only the existing list GET
routes with their server-issued cursor. At most 20 rows per page and the existing
128 process/128 Audit/32 finding snapshot limits apply. Byte-sized pages may be
short; navigation cannot assume a fixed number of pages. Client memory retains
only bounded cursor/count/view metadata, with no row cache, prefetch or bearer
persistence. Backward navigation refetches the same frozen view. It is not search
or access to all retained records.

Exact page envelope, view identity, cursor syntax/loops, cumulative limits and
rendered row fields are checked before display. A malformed or failed continuation
keeps the current page readable and reports unavailability. Initial unavailable
history is distinct from an empty list. Manual **Retry this page** repeats the
last attempted first-page path or continuation cursor with the same authorization;
it does not refresh the snapshot. The error identifies any prior visible page.
Standalone sampled-context, SSH-entry and SSH-finding lists offer the same recovery
choice. SSH findings validate frozen view/counter metadata, preserving the server
contract that omitted states inside a valid sparse count object mean zero; a
missing or malformed count object is unavailable. Other families remain usable.
Authentication changes invalidate page/detail requests and clear protected state.
Late responses cannot restore logged-out data or replace a newer detail selection.

Section links, a keyboard skip link and focusable headings support direct access.
Page completion focuses its heading only if the user has not since navigated or
selected something else. Detail return focus remains intact. Shared styles provide
visible focus, wrapped controls and readable disabled states; status and errors
use text, not color alone. No protected value is placed in navigation fragments.

## Guidance and limits

The source guide explains the existing terminal menu, explicit START/STOP,
closing versus stopping, missing process context and deliberate snapshot reopening.
It offers no browser choice form or source-control button. Status still becomes
stale after 30 seconds and refreshes only through fresh root opening. Legacy read
sessions do not fetch inspection metadata. No accessibility certification or full
screen-reader/user acceptance is implied by automated browser checks.

[Original scoped acceptance](../validation/dashboard-navigation.md) and
[current recovery evidence](../validation/saved-view-recovery97.md).
