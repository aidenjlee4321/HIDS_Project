# Compact agent instructions and handoff

December 5, 2026, Pacific. Documentation-only continuation after the approved,
pushed `.95` code checkpoint `28554bb`. This consolidates the normal context entry
points without changing owner approvals, code, data, tests, dependencies, installer,
VMs, logging policy, credentials or publication rights.

## Problem and resulting structure

AGENTS.md had1,149 lines/9,780 words and the current-state handoff1,415 lines/
11,768 words. Chronological build/approval records dominated both startup files,
including historical "current", "pending" and "unapproved" statements superseded
by later decisions. Reading those as current caused unnecessary context loading
and risked repeating completed approval requests.

- [Active agent guide](../../AGENTS.md): standing priorities, permissions, critical
  design/security/evidence rules and links to the appropriate detailed authority.
- [Current state](../current-state.md): actual runtime/build tracks, scoped latest
  tests, full-store/failed-fixture limits, lab guards and the next-work boundary.
- [Authority map](../implementation/agent-authority-map.md): existing accepted
  contracts by area, including D-SEARCH versus the13 unapproved expansion gates.
- [Detailed constraints](../implementation/agent-constraints.md): the original
  architecture/security/schema/discovery/working-constraint text, not a new design.
- [Full old agent guide](../history/agent-guidance-through-2026-12-05.md) and
  [full old handoff](../history/current-state-through-2026-12-05.md): retained
  historical records; consult for a specific decision rather than every session.

The runtime/code checkpoint and package remain `.95`. Later documentation-only
commits do not create a new installer or repeat its tests. The compact handoff
points to actual Git refs for publication status instead of making an old
pre-publication note a reason to request the same approval again.

## Preservation and authority checks

Both original files were compared with Git at
`28554bb8b1a6577b210e288f50ca3cc72780820d`. Original SHA-256 values:

| Original | SHA-256 |
| --- | --- |
| `AGENTS.md` | `da4d6ceed31f7736741290d487c4767a81aec772b8c3dcdd08847a90b11b2a3d` |
| `docs/current-state.md` | `2d29b0dd206e48282b0fdadf526639b403b9029d383344e4281ad51638868af5` |

Their entire text is in the two archives with an explicit historical header.
Only relative Markdown destinations were rebased:120 in agent history and137
in the old handoff. Every moved URL retains its original resolved target/fragment.
Reversing the recorded link substitutions reconstructs each original **byte for
byte**, matching its Git blob and SHA-256. Inline paths/code, prose, dates,
approvals, failures, headings and test counts are retained. The archive headers
explicitly preserve recorded approvals; no earlier decision is revoked by moving it.

The detailed constraints are also reconstructed byte for byte after reversing
link substitutions, matching the original AGENTS section from
`## Established architecture` through its end. The new map is a routing index,
not a replacement for the accepted contracts or owner instructions. Manual review
checked priorities/autonomy, exact Git/Mac permissions, usage pause, source consent,
no logging changes/remediation, roles/auth, schema/time/provenance, private evidence,
scoped testing/reuse, VM/full-store guards, settled approvals, deferred13 gates,
Copilot restrictions, license and human/promotion/publication boundaries.
The existing inbound `AGENTS.md#working-constraints` link remains valid.

## Verification scope and limits

The two normal entry points now total1,741 words/217 lines, down from21,548
words/2,564 lines: **91.92% fewer words**. Loading all four new guide/reference
files in full would total4,913 words, still77.2% below the old two-file total.
These are text-size measurements; the archive itself remains fully available.

291 relative links/anchors across six active documents pass, including the inbound
working-constraints anchor. All561 tracked non-Markdown files match their Git
index blobs; only the eight listed Markdown files change. Final counts, round-trip
checks and source inventory are in private
`context-search-work/context-handoff-20261205/` (`final-audit.json`,
`archive-ledger.json`, `constraints-ledger.json`, `source-inventory.json`). Word counts
measure document text, not provider token usage, cache behavior, elapsed work or
an account-wide savings guarantee. Older history retains its original claims and
unsettled/proposed references; those are not newly accepted implementation gates.

No product tests were rerun and no new product acceptance is claimed. The actual
`.95` tests and preserved failures keep their [original pins](recovery95.md).
The isolated VM was observed stopped; it was not started or modified. Existing
native/data/installer/media artifacts remain untouched. Source-inventory verification
keeps both history archives and the new references inside immutable snapshots.

Main remains `6d1dc52`, last code checkpoint on extra-development `28554bb`.
This documentation checkpoint retains its specific commit/push approval; it grants
no main update, original `.60` promotion, media/download release or other13 gates.
