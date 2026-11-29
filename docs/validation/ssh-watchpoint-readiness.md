# R-07 watchpoint readiness: proposal evidence only

Installed `.33` is unchanged. No evaluator, derived database, rule activation,
new HTTP scope, live source collection or authentication activity was added.
The [decision packet](../implementation/ssh-watchpoint-review.md) and
[proposed fixed rule](../../rules/proposals/ssh-invalid-account.json) were explicitly owner-approved November 16, 2026; implementation is in progress. Prior R-06 approval remains valid.

## Read-only retained evidence

Private VM receipt: `/opt/hids-ssh-rule-readiness.sexhfae5/report.json`.
An ordinary `hids-ingest` read-only SQLite connection inspected at most 100
already-authorized dispositions with bounded envelope size and independent M2
validation. The research classifier recognized only the exact previously generated
controlled fixture messages; other text would have been counted without export.

- Eight retained records: four controlled invalid-account messages and four
  controlled connection-closed messages.
- All eight from the observed `sshd-session` / `/usr/lib/openssh/sshd-session` pair.
- Installed OpenSSH package metadata: `1:10.2p1-2ubuntu3.8`, a current VM observation,
  not proof of historical package identity or cross-distribution coverage.
- Source main bytes unchanged, original policy/source baseline preserved and all
  managed sources/viewer still stopped. No raw message, username, address, cursor
  or credential was exported to the repository/reviewer packet.

Only these two controlled message shapes are evidenced. Failed passwords,
successful logins, IPv6, long/Unicode accounts and other producer pairs are not
validated rule coverage. The four repeated trials are not a false-positive or
real-traffic benchmark. Informational findings require benign interpretations.

Primary semantic cross-checks are linked in the packet: OpenSSH's pinned 10.2p1
`auth.c` emits this message at account lookup, separately from authentication
outcome logging; getpwnam can return NULL for missing entries or lookup errors.
This supports a source-message watchpoint, not a confirmed nonexistent account,
failed password, unique attempt or maliciousness claim.

## Existing implementation boundaries inspected

`engine/detection/m4_rules.py` pins the existing Audit rule hash and fields;
`m4_service.py` and `m4_rule_store.py` freeze an explicit per-binding rule plan.
Their input and history schema are Audit-specific, so inserting SSH entries into
that store would change old semantics. The proposal instead preserves it and uses
independent derived state for the new meaning.

`api/ssh_view.py` validates selected M2 envelope/canonical identity, exposes opaque
source keys and closes SQL handles before serving. The current SSH scope permits
record presentation only. New derived finding fields/routes therefore require a
fresh exact scope; old sessions must not gain those rights.

The proposed JSON was parsed and canonical SHA-256 recorded as
`21164f680e35cedb25f703f32abf6d0a85679d7941b61043fa90363ae53cc91d`.
A read-only call to the existing Audit rule validator refused this proposal as
expected. This is a boundary sanity check, not an implemented SSH evaluator or
passing semantic/installation acceptance. No new application tests are claimed.

## Review

Restricted source/design-only Copilot job
`hids-copilot-review-8f6a0c518999429880d76d6f61b80324`, packet SHA-256
`a7f2dabd9bb921b9342540975e2a005afb14f63fca881ba0f2312566810dfb4a`.
Zero tool use/file changes; no real records, keys or credentials. The review found
one inconsistent missing-source-link requirement. The packet now explicitly omits
findings lacking a selected source row and reports a bounded omission count;
source digest conflicts or unavailable source family make findings unavailable.
Unselected history is neither counted nor disclosed. This resolves the design
conflict without adding a wider source scope. No runtime acceptance is claimed.

The revised design is ready for the owner rule/value/access decision. Copilot
review does not grant that authority or replace later synthetic/live verification.

Final read-only verification after the proposal: installed `.33` package clean;
managed sources/viewer stopped; both source grants absent; empty v2/revision-24
choices; original 396-file baseline verified. No derived SSH finding store or
volatile rule preparation exists. Only repository proposal/handoff documents and
the inactive proposed JSON were changed. No tests, installation or live collection
are presented as completed rule implementation. No commits/pushes occurred.
