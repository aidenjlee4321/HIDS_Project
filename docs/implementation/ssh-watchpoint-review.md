# R-07: one informational SSH-message watchpoint

**Owner approved November 16, 2026 (Pacific); implemented and bounded acceptance passed.**
The approval covers this exact rule/value, manual evaluation and fresh read scope.
Installed `.36` passed final packaging, browser and preservation acceptance; `.34`
records the initial controlled live interval. The bounded rule meaning is unchanged.
[Executed evidence and limits](../validation/ssh-watchpoint-acceptance.md).
Existing approvals remain valid.

## Recommendation

Add one default-off, explicitly selected watchpoint:

- Name: **SSH reported an invalid account name**.
- ID/revision: `linux.ssh.invalid-account-message`, revision `1`.
- Severity: **informational** only.
- Input: one independently validated, committed SSH entry from the existing M2
  contract and observed `sshd-session` producer pair.
- Meaning: the source emitted its specific invalid-user message. No assertion of
  a failed password check, confirmed account nonexistence, attack, human identity,
  unique authentication attempt or compromised system.

Fixed explanation: “SSH emitted an Invalid user message for this connection.
Typos, stale configuration or account-lookup problems may explain it. This does
not establish a password check or malicious intent.” No confidence score,
correlation, count threshold, automatic response, remediation or SSH policy change.

Approved closed definition: [production rule data](../../rules/ssh/invalid-account.json);
the [historical proposal](../../rules/proposals/ssh-invalid-account.json) is retained byte-identically.
Canonical ASCII JSON SHA-256: `21164f680e35cedb25f703f32abf6d0a85679d7941b61043fa90363ae53cc91d`. The existing Audit rule loader
rejects this definition; nothing discovers or loads proposal files.

## Evidence and its limits

Read-only inspection of the eight already-authorized retained trial records found
four controlled invalid-account messages and four controlled connection-closed
messages. All eight have `_COMM=sshd-session` and
`_EXE=/usr/lib/openssh/sshd-session`. Installed package metadata reports OpenSSH
`1:10.2p1-2ubuntu3.8`. No new source activation, journal read, login attempt or raw
message export occurred. Private aggregate/preservation receipt:
`/opt/hids-ssh-rule-readiness.sexhfae5/report.json`.

These are repeated controlled cases, not representative Internet traffic, a
false-positive estimate or evidence for failed-password/successful-login parsing.
The old `sshd` source pair is supported by collection but unproven for this rule;
it must be unable, rather than silently treated as equivalent.

The [OpenSSH 10.2p1 source](https://raw.githubusercontent.com/openssh/openssh-portable/V_10_2_P1/auth.c)
places this message in `getpwnamallow()` when account lookup returns NULL; the
separate authentication logger handles credential outcomes. The
[getpwnam documentation](https://man7.org/linux/man-pages/man3/getpwnam.3.html)
also distinguishes a missing entry from lookup errors. These explain why the
finding reports source wording rather than asserting a failed credential check or
verified system account state. Ubuntu packaging can differ from upstream; the
local controlled messages support this narrow grammar, not arbitrary versions.
Current package/binary identity is not substituted for an event-time version.

## Closed first predicate

Require the unchanged `m2.journal-ssh/0.1.0` protocol-2 envelope, independently
validated source/activation/cursor identity and the exact observed producer pair.
The entire MESSAGE must fit the fixed English template:

`Invalid user <account> from <IPv4> port <port>`

Account is 1–32 ASCII letters, digits, underscore, dot, at-sign or hyphen. Address
must be a canonical dotted-decimal IPv4 address; port is canonical decimal 1–65535.
Match the whole string, without stripping, case folding, substring matching,
normalizing controls, resolving names or querying account/address state. Control/
bidi characters, extra newlines/suffixes and unsupported variants cannot match.
This is a fixed predicate identifier in a content-pinned rule, not a configurable
regex engine, expression language or code plugin.

Do not persist extracted account/address/port fields in this slice. The original
message is already retained under R-06 and remains accessible only through the
proper source view. Derived matched values contain the fixed predicate ID and
producer pair; the finding links its exact immutable source record. No extra OS
field collection, native normalization or source-schema change is needed. Python
implements the detection predicate on an already validated stored field; C++
continues to perform all journal collection/native normalization.

| Case | Proposed result |
|---|---|
| Supported producer and exact valid template | matched; one informational finding |
| Supported producer, ordinary message without the Invalid user prefix | no_match for this condition only; no safety/health verdict |
| Prefix present but unsupported/malformed grammar, long/Unicode account or IPv6 | unable; unsupported_message_shape |
| Valid other collection producer pair | unable; unsupported_rule_producer |
| Native rejection disposition / unavailable required message | unable; source_entry_rejected / required_field_unavailable |
| Invalid stored envelope, mismatched identity/hash or implementation failure | error; no finding; do not relabel as no_match |

Connection-closed records remain ordinary activity. They do not create a second
finding for the same connection through this rule. Replayed identical source
identity yields the original evaluation/finding, not another alert. One message
is not a count of authentication attempts or distinct people.

## Default-off manual first workflow; no retrospective sweep

Keep the first slice deliberately bounded and manually triggered:

1. A new root terminal action explicitly prepares this exact rule id/revision/hash
   for a future SSH activation. It records the existing activation IDs as excluded,
   the source ID, boot identity and a 30-minute monotonic preparation expiry. This
   metadata read uses only the existing private store. It starts nothing and does
   not enable background evaluation. Preparation is volatile, not reboot authority.
2. Collect and confirm Stop through the existing source workflow. Saved source
   choices, collector grants, consent and stopped-instance checks stay unchanged.
3. A separate root **EVALUATE** confirmation names the rule and this setup's exact
   current, newly created, confirmed-stopped SSH activation. Require source,
   activation, generation and runtime-ownership agreement; reject an activation
   in the preparation's excluded set, an expired/cross-boot preparation, unknown
   ownership, active source or changed rule definition. No arbitrary paths/SQL or
   selection of older activations is accepted by the first UI.
4. Consume one-use evaluation authority and freeze that activation's rule plan.
   Run one bounded ordinary-backend worker, at most 100 source dispositions and
   120 seconds. It reads a stable committed source snapshot read-only and writes
   only the new derived store. It neither reads journals nor starts a collector.
5. Retries require fresh explicit root confirmation of the same frozen pending
   binding. A crash cannot grant later activations or change the selected rule.
   No worker restarts automatically or resumes across boot on old preparation.

The eight pre-proposal SSH records and all previous Audit/M4/process records remain
unevaluated by this new rule. Changing rule meaning requires a new revision and a
new preparation/new activation. Disabled or merely installed code does no import
or evaluation. No continuous detector or browser rule controls are included.
The extra manual steps are a first bounded slice, not a claim of unattended UX.

## Independent derived state and preserved collection

Use a separate private `/var/lib/hids/ssh-findings` store. Do not migrate or write
M2 source schema/data, existing M4 tables, previous findings or the old 16 unevaluated
Audit events. Keep the existing Audit rule pinned and unchanged. No source ACK,
collection progress or source capacity depends on the derived evaluator succeeding.

Use exact rule reference/hash, source event key plus canonical source digest,
selected source/activation/generation binding and immutable evaluation/finding IDs.
Persist matched/no_match/unable/error separately from pending work. Atomically
commit a derived evaluation and its optional finding; replay is idempotent. No
row deletion, silent overwrite or reinterpretation of old results. A changed
frozen rule/source digest refuses. Partial/failed work stays pending or error.

First derived budgets: 100 evaluations, at most one finding per source entry,
32 activation bindings, one rule revision, 512 main pages; 16 MiB total derived
DB/WAL/SHM/metadata (including unpublished initialization) admission with a 256 MiB free-space reserve. Refuse on full,
read-only, contention or uncertain commit and retain old results. Do not raise the
existing source's 100-record/32-activation/256-gap limits or auto-prune either store.
No migration is needed for this new empty derived store; unknown schemas refuse.

The one-shot worker uses `hids-ingest`, zero capabilities, no supplementary reader/
journal/IPC groups and no source sockets. Its private namespace exposes only the
selected SSH store read-only, the exact root rule/decision metadata read-only and
its own writable derived directory. Hide other stores, TLS keys and home data.
Root only authorizes/supervises; ordinary Python owns derived SQLite. Keep fixed
paths, closed metadata and finite crash/space/time limits before actual trials.

## Fresh finding-view authority

Do not append evaluation fields to existing SSH messages or expose SSH findings to
old Audit finding routes. Existing `dashboard:ssh`, all earlier scopes and menu 9
retain their exact rights. Add a separate exact **`dashboard:ssh-findings`** scope,
config v6, requiring the current three flags plus `--with-ssh-findings` on an explicit
root opening. A clearly named terminal action opens it; no persistent login, CA,
network listener, browser source control or arbitrary scope strings.

It includes the already-approved history/status/search/SSH read rights and only
new fixed GET `/v0/ssh/findings` and `/v0/ssh/findings/{64hexkey}`. Lists accept only
session/family/view-bound cursor paging, 20 entries/64 KiB; detail 32 KiB. At root
opening load at most 32 findings from two explicitly selected SSH activations,
with declared truncation. Include only findings whose exact source record/digest
is present in the already-authorized SSH snapshot. Omit selected findings whose
source row is absent and report a bounded `omitted_missing_source` count; do not
display an orphan finding or a dead link. A found source with a conflicting digest
is an integrity failure, not an omission: make the finding family unavailable. If
the SSH source family itself is unavailable, keep the new finding family unavailable
too. These omissions are within the explicit selected activations only; unselected
history is neither counted nor disclosed.
Do not put raw message/account/address/cursor into URLs, nor embed duplicate source
messages in finding detail. Keep all frozen families within the existing 8 MiB
aggregate cap; excess/failure drops only the new finding family. No request-time
SQLite/journal access, full-history search or cross-source correlation.

Show rule meaning, fixed explanation, rule reference, evaluation/creation time
and a link to the triggering SSH entry. Clearly label manual evaluation and
historical snapshot status. Existing unknown activity-time semantics remain.

## Required acceptance after approval

Synthetic cases first: positive and ordinary/closed-message negatives; malformed,
missing, unsupported producer/IPv6/Unicode/control/bidi/oversize variants; valid
ports/addresses/account boundaries; typed and identity tampering; legitimate
mistyped/stale configuration examples; exact frozen-plan/replay/crash behavior;
no preparation/no evaluation; expired/cross-boot/old-activation refusal; derived
full/read-only/contention/partial failure; source bytes and source service unchanged.

Then a new explicit bounded source activation using controlled loopback invalid
account activity, confirmed Stop, explicit rule evaluation and one finding linked
to its exact new stored event. Preserve all eight older SSH records and all existing
M3/M4/process state. Verify ordinary zero-capability/read-only-source worker,
private mounts, no source activation by evaluation/view, fresh-scope API/browser
access and denial for every old scope, hostile text, keyboard/narrow layout,
expiry/logout/stale responses, package/fresh/upgrade and final stopped state.
Copilot receives selected source/design only, never source records or secrets.
No commit/push or Mac system action follows approval.

The owner decision is the exact informational rule meaning/defaults, this bounded
manual evaluation policy and new finding-read scope. It preserves R-06 collection
and the standing no-remediation/no-correlation/no-automatic-deletion boundaries.

The [storage recovery follow-up](../validation/ssh-watchpoint-recovery.md) implements
bounded unpublished initialization and preserves unknown staged files. It changes
no rule meaning, manual authority, source/access scope or storage limit.
