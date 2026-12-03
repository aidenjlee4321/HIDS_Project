# Candidate context watchpoints

December3,2026. **Unapproved meanings and persistence/access proposals**, not
enabled rules or production definitions. See [decision index](next-development-decisions.md).
No file under `rules/`, rule loader, evaluator, store or API is changed. Existing
Audit and SSH rule approvals are unaffected; context currently drives no detector.

## Separate meanings, one sample at a time

| Gate | Candidate informational name | Exact candidate predicate | What it does not establish |
| --- | --- | --- | --- |
| D-RULE-SUFFIX | Sampled executable-link text has a deleted suffix | In one validated committed context sample, executable state is observed and its decoded original bytes end exactly with ASCII ` (deleted)` | File deletion, replacement, evasion, maliciousness, or the earlier event's executable/actor |
| D-RULE-UID | Sampled real and effective numeric UIDs differ | In one validated committed sample, both fields are observed strict uint32 values and real UID != effective UID | Privilege escalation, root gain, human identity, capabilities, intent, or the earlier event's credentials |

Common prerequisites are a supported closed source/profile/version, canonical
validated bytes/digest/scope, `sampled` outcome and consistent endpoint witness;
required fields must be observed and strictly typed. Other valid unavailable/
changed/budget outcomes are unable; invalid records are errors. Endpoint
consistency still cannot exclude an intervening ABA change. Catalog entries are
minimal hypothetical givens, not complete product envelopes.

These are independently selectable. Recommendation: finish personal portfolio
review first; if a new rule is wanted, prototype **one** exact condition under a
new explicit decision. Do not combine samples/events or turn a sampled value into
an authoritative lifecycle field to reuse an existing evaluator.

The proc executable interface documents a deleted suffix and permission-sensitive
availability. A program pathname can itself contain suffix-like text, and current
HIDS has no independent deletion witness. Therefore the candidate reports bytes,
not verified filesystem state. [proc_pid_exe](https://man7.org/linux/man-pages/man5/proc_pid_exe.5.html).
Numeric real/effective IDs have distinct roles; inequality is a condition, not
an attack interpretation. [getresuid](https://man7.org/linux/man-pages/man2/getresuid.2.html).
The [owned/denied/credential experiments](../validation/process-context-identity-pressure.md)
and [current context contract](process-context-foundation-review.md) limit both
predicates to later observations with unverified historical association.

## Proposed result vocabulary and benign cases

- **matched:** the exact observable condition holds; one informational finding
  references the immutable sample/digest and definition revision. No severity or
  confidence escalation, attack label, ATT&CK coverage claim or response action.
- **no_match:** required fields are observed/valid and this exact condition is
  false. No safety verdict and no substitution of missing UID with zero.
- **unable:** a valid source record lacks required observed fields, is a budget/
  changed/skipped outcome, or uses an unsupported source version. Preserve why.
- **error:** invalid stored bytes/digest/scope, implementation/storage failure or
  inconsistent binding. No finding; do not convert it to no_match.

Ordinary executable cleanup/upgrades, literal suffix-like filenames, set-ID tools
and deliberate credential changes can satisfy these conditions legitimately.
Neither predicate distinguishes benign from malicious intent. For suffix matching,
do not inspect file contents, follow the path, query current filesystem state,
case-fold, strip characters, search escaped display text or use a freeform regex.
For UID comparison, do not resolve names or compare fields from different samples.

Review [declarative cases](../research/next-decision-fixtures.json): observed match
and benign match, exact/nonmatching suffixes, unavailable required values,
changed/expired work, strict type errors and both UID change directions. These
are desired outcomes for an unimplemented evaluator, not new acceptance results.

## Proposed first execution contract, requiring approval

Keep the already accepted source consent separate from rule consent. A future
explicit root **PREPARE** selects one exact predicate/revision/hash for a *new*
context interval, expires within30minutes on the same boot and excludes existing
activations. It starts nothing. Normal `SAMPLE CONTEXT` + `START` still authorize
only collection. After confirmed Stop, a separate **EVALUATE** names the newly
prepared activation; active, stale, wrong-source/generation or old-history
selection refuses. No automatic discovery/evaluation or reboot authority.

Post-Stop evaluation uses its **new evaluation authority** and the immutable
recorded source scope. It must not recreate or require a live collection grant:
original acquisition/publication checks stay intact, while confirmed Stop has
revoked that authority. Revalidate stored envelopes/digests/versions and the
separate evaluation plan; never sample the OS or restart a reader to evaluate.

Proposed trial: one context activation, at most **100 source dispositions /
120seconds**, one attempt per immutable row, no lookup/resampling. Root issuer,
worker identity, definition snapshot and source/destination ownership must be
checked independently. Retry requires fresh explicit authority for the same
frozen pending plan; duplicate rows cannot create duplicate findings. Zero
eligible rows is not proof of working detection. These bounds are proposals,
not authority borrowed from the existing SSH watchpoint.

The current Audit/SSH rule engines do **not** thereby accept context envelopes.
Before implementation choose and approve a versioned context-evaluation/derived-
store contract, capacity accounting and fresh finding-view scope. Preserve
immutable source rows and older evaluations. Prefer finding references and fixed
predicate IDs over another retained copy of a sensitive executable path; exposing
derived meanings still requires fresh authorization. Do not silently extend
old rule schemas/tokens or write findings into the context source store.

A concrete proposed ceiling for a separate derived store is10000 evaluation rows
and64MiB including all WAL/sidecars/staging/backup files, with256MiB free reserve
and no pruning; owner must approve that **additional** retained-data budget and
schema before any write. Existing source limits stay. No actual store path,
SQL migration, wire version or permission is finalized by this document.

## Acceptance before delivery

Independent native/Python validation stays in place; Python evaluates only
already committed validated data. Prove exact predicate/type/byte cases,
single-row semantics, new-vs-excluded interval consent, default-off zero work,
revocation/expiry at admission and pre-COMMIT, same-ID conflict/error handling,
deduplication and crash retry, FULL/readonly/capacity refusal, downgrade/version
refusal and preserved old rows/keys/choices. Committed results survive Stop;
physical cancellation of an in-progress commit is not promised.

Fresh view tests must distinguish the sample from its requesting event, retain
the unverified association, link exact immutable source data, explain unable/error,
clear on logout/expiry and deny old/foreign scopes. No new rule meaning is
accepted merely because a model review or a positive fixture passes. Existing
[SSH rule discipline](ssh-watchpoint-review.md) is precedent for explicit consent
and evidence handling, not authorization for either new candidate.
