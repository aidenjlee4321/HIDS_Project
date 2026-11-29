# Source-choice review usability and draft races

This slice improves the existing D-14a `setup:draft` screen without expanding any
route, scope, source or consent policy. Normal `dashboard:read`/`dashboard:inspect`
openings still cannot stage source drafts. The separate setup launcher/service
remains an explicit root lab path; this is not a new menu-integrated wizard.

Saved choices, local edits, suggestions at revision zero and prepared root reviews
are labelled separately. An ineligible saved source remains saved and is explicitly
omitted from the local draft; no selection is silently written. Readiness is not
current collection or delivery. Labels describe each checkbox and its requirements;
fieldset, visible focus, wrapped reference text and enlarged-text layouts support
keyboard use. Root confirmation remains independent and fresh.

Only one request can be pending in the screen. Every choice/authentication change
invalidates the display ticket. A late result cannot present the old choices as a
new review or restore logged-out data. The reference is volatile and conservatively
expires relative to request start, with explicit text on expiry. Local edits hide
it but cannot revoke an already copied reference; a replacement or logout does so
on the server. Closing is not a collection stop. Logout removes protected state.

On the server, draft insertion and root review recheck live session/scope/expiry
under the same lock used for logout/revocation. Draft pruning and use no longer
have an expiry-check gap. This tightens the existing lifecycle contract without
adding authority. The bounded session/draft limits and source manager are unchanged.

[Acceptance evidence](../validation/setup-review-usability.md).
