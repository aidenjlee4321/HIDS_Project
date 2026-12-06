# Observation readability and keyboard navigation

December 2–5, 2026, Pacific. Priority 2 of the
[limitation plan](product-utility-roadmap.md#current-limitation-priorities), after
checkpoint `8a5220a` was committed and pushed to `extra-development` with the
owner's approval. `main` and original Linux 2 `.60` remain unchanged.

This is a presentation/navigation correction within approved R-04/CE-3A access.
It adds no source field, API, scope, rule, live refresh, history query, source
control or new authorization. Existing grants, bounds and privacy decisions stay.

## Correct explanations from existing records

- Both unlinked sample lists and details say **No exact match for the requesting
  event in this snapshot.** A matching event may be omitted, or the included
  event's source/request facts may differ. The UI does not infer which occurred.
  It never joins by a PID or fetches omitted history to create a link.
- Missing event samples say that no matching retained sample is in this view;
  they do not claim whether a lookup ran or why its result is missing.
- Sample outcome labels distinguish a recorded sample from per-field availability.
  The source's `sampled` outcome does not assert a complete executable/user result.
- Existing sample `received_at` is labelled separately from sampling endpoints
  and monotonic duration. UTC dates are displayed to the second; original exact
  timestamps remain available in the technical record. Missing calendar activity
  time remains unavailable. Receipt does not assert activity or commit completion.
- Snapshot load times/counts and truncation remain distinct from live collection
  status. The event-list switch says **Saved events**, not activity chronology.
- Collapsed guides explain these times and the existing close/reopen workflow.
  Reopening chooses the named saved-view action, not a collection action, and
  requires fresh root/sudo authorization. Pagination does not refresh a snapshot.

## Defensive detail handling

Existing sampled-context and investigation detail replies are checked before
nested values reach the interface. Selected/envelope sample IDs, request IDs and
numeric primitives, lossless monotonic/witness values, availability states and
withheld/observed dispositions must agree with the existing display contract.
Malformed replies show the existing unavailable message; they do not supply
invented user values or remove the valid list. A same-session selection can retry.
Standalone error completion returns focus to its row only when focus has not moved
elsewhere. These are defensive client checks, not a replacement for the backend's
full native validator or a new historical-actor claim.
[Scoped validation](../validation/context-detail98.md).

## Keyboard and state handling

Investigation lists have named regions and descriptive page controls. Sample
buttons identify a page and row within that page; they do not invent a global
arrival ordinal or assume every page contains twenty records. Selected list
buttons use an underline and an inset marker as well as `aria-pressed`.

Paging cancels any older pending detail selection before requesting its page.
Already open records stay readable; a delayed detail cannot reopen over a later
page choice. Existing generation guards, logout clearing, nested Back/row focus,
bounded navigation and no-focus-stealing checks remain. A guarded detail focus now
scrolls the panel to its start, so its heading and Back action remain visible at
200-percent text size; returning from investigation detail scrolls to the row.
The scroll happens only when the existing focus guard permits the focus change. No bearer persists in
browser storage or navigation fragments.

The baseline regression against `.83` assets reproduced the stale-detail defect:
after paging to Page 2, the earlier delayed request still opened a selected-record
panel. The corrected build must pass this regression, both absent-event and
present-but-mismatched-event wording, time/refresh help, 200-percent narrow reflow,
keyboard/focus return and late-response logout/denial cases.

Automated browser/semantic/layout checks are scoped evidence. Human and
assistive-technology acceptance remain deferred; no certification is inferred.

[Validation and retained failures](../validation/observation-readability.md).
