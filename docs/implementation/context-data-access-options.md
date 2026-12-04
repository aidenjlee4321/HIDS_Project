# Context data, search, refresh and retention options

December3,2026. **Expansion contracts**, separately selectable through
the [decision index](next-development-decisions.md). No current source/profile,
scope, query, export, store or permission changes follow from preparation alone. D-SEARCH
was separately owner-approved December3 after its exact permission request; the
other options remain unapproved. Approved R-04/CE-3A behavior
continues; this preparation does not ask for renewed approval of it.

## D-FIELDS: value before more collection

| Subchoice | Smallest candidate / sensitivity | Proposed limit and gate |
| --- | --- | --- |
| F-GID | Sampled real/effective numeric GID from the already bounded status read; adds retained identity information even without extra I/O | Same8KiB status cap, one attempt, no supplementary group list. New explicit field consent/profile/version; prove consistency/unavailable behavior |
| F-CGROUP | Sampled unified cgroup membership text; can expose account, application, workload or project names | Two reads of the fixed `cgroup` entry beneath the held proc descriptor, at most4KiB each; mismatch withholds values, no retry. Whole-value validation; oversized/unsupported hierarchy is unavailable. No ancestor walk, service query or container-name inference |
| F-NAMESPACE | A precisely specified sampled namespace reference/vantage | Separate contract for each fixed namespace entry; at most256 bytes/link, no setns or process scan. An opaque reference is not a stable cross-boot/container identity |
| F-NAMES | Friendly current account labels | Defer: IDs/names can be reused and name services can add network/blocking behavior. Never replace numeric history with a present-day account name |
| F-ARGS / existing R-08 | Explicit future-interval argument bytes may contain passwords/tokens even in innocuous programs | Defer. Candidate ceiling16 arguments/512 aggregate bytes, one attempt, omitted on overflow; separate raw retention/redaction/access decision. Default off, no environment/memory/cwd, no old-event backfill |
| F-FILE | Executable contents/hash/object metadata | Defer: this adds a file-read and namespace/race surface. Never open an arbitrary collected path through a privileged helper or silently follow executable-link text |

These are **independent choices**, not a bundle. Recommend no new fields for the
portfolio milestone; if later utility is demonstrated, F-GID is the smallest
retention change. Kernel `status` documentation distinguishes real/effective/
saved/filesystem IDs; retaining two more numbers is still a data decision.
[proc_pid_status](https://man7.org/linux/man-pages/man5/proc_pid_status.5.html).
Cgroup membership can migrate, so a sampled membership is not workload history.
[Kernel cgroup-v2 documentation](https://docs.kernel.org/admin-guide/cgroup-v2.html).

All candidate additions keep the same unprivileged native reader, independent
Python validation, fixed-path/anchored reads, one attempt and existing20ms/50ms,
queue/rate/age,128MiB/eight-task/50%-CPU and source-store limits unless a separate
decision changes them. New data cannot be stuffed into unknown keys of the
current closed context contract: choose a new versioned profile/storage/view
compatibility plan, preserve old rows/digests and refuse unsupported readers.
The proposed byte caps are ceilings to test, not proof that work fits the budget.

Actual intended-role access, hostile/oversized bytes, races and disclosure cost
must be measured before implementation acceptance. No new capability/group/root
fallback, proc mount change, external lookup, automatic collection or larger
aggregate budget follows. Name-service configuration can select remote sources, so a friendly-name lookup
is not assumed to be a local, bounded dictionary read. [nsswitch.conf](https://man7.org/linux/man-pages/man5/nsswitch.conf.5.html).
Arguments need a concrete secret-handling decision;
heuristic display redaction cannot promise that retained raw bytes are secret-free.

## D-SEARCH: fresh, bounded sample filters

**Owner-approved December3,2026** by the continuation after the exact
implementation/new-access request. [Implementation contract](context-search-review.md).
Implementation acceptance remains separate from this approval.

The existing [R-03 search](snapshot-search-review.md) operates on already frozen
process/Audit families; `api/snapshot_search.py` has no context family. CE-3A's
current token does not gain search merely because it can page through samples.

Smallest useful candidate: a **fresh root-issued exclusive investigation-search
session**, with explicit rights to the existing investigation lists/details and
new sample filters. Proposed scope name `process-investigation:search` is a review
label, not an implemented permission. No older token changes. Every new route
must independently check the new scope and retain Host/Origin/CSRF, expiry/logout
and ordinary-browser protections.

Start with exact uint32 real/effective UID equality and the existing closed
executable-field availability states, **sample family only**, combined with AND.
UID filtering requires that field be observed; denied/missing never equals0.
State filters may deliberately find a denied field without calling it suspicious.
Do not introduce free text, regular expressions, path decoding, arguments, joins,
arbitrary PIDs/files, SQL or older disk history. Exact executable-byte filtering
and additional time filters require their own unambiguous encoding/time contract.

Keep the existing selected last-two-activation scope and128 samples/128 events,
20 rows/page,64KiB responses,4MiB input/serialized view bounds and shared two-second
freeze budget. Candidate query at most1024 bytes/six parameters including cursor;
unknown/duplicate/noncanonical filters refuse. Index/matching counts are charged
to the same bounded view, not an exempt cache. Search all authorized loaded rows,
including later pages; counts and results share the canonical applied filter.

Session/view/filter/family-bound MAC cursors, complete short-page traversal,
deterministic ordering, unavailable-vs-zero semantics and distinct editable/applied
filters follow the existing search discipline. A newer Apply/Clear/page/detail
action supersedes old responses. Logout/expiry removes every result, count,
cursor/filter and pending response; no token/filter persistence in browser storage,
history, clipboard or shareable URL. No matching sample is not an actor or safety
verdict. Acceptance must include the declarative query cases and real retained
read-only HTTPS/keyboard/layout/preservation checks after approval.

## D-REFRESH: new data means new authority

Recommended current path is the already approved close/reopen workflow; no new
decision is needed to use it. A future in-app refresh must not quietly turn an
old frozen token into permission for new activations/rows. It is an access-policy
choice, even if it does not start collection.

Preferred expansion *if requested*: a deliberate outside-browser root action
issues a new bounded view/session, with fresh selection and explicit old-session
revocation after successful handoff. A failed handoff preserves the old view
under its old loaded-at/filter labels; never mix old cursors/details with a new
view. Existing grant/session caps remain; no silent eviction, background polling,
unattended root broker or arbitrary command endpoint. Families still freeze
separately, not atomically. Closing or refreshing a viewer does not Stop or Start
independently authorized collection. An automatic no-root refresh is a different,
broader proposal and is not recommended for this milestone.

Acceptance: cross-generation late replies, failed prepare/redemption, concurrent
logout, expired grant, session-cap refusal, unchanged old token rights, new root
authorization, accurate scope/truncation/time roles and no collection side effect.

## D-EXPORT: no implicit escape from protected retention

Defer unless requested. Small candidate: one freshly root-authorized JSON export
of **only the currently authorized frozen slice**, at most4MiB, with original byte
encoding, versions, provenance, unavailable states and unverified association.
No CSV/HTML, arbitrary path/URL, live PID resolution, disk-history scan or upload.

Proposed new fixed root-private export area: mode0700 directory, exclusive
NOFOLLOW/nlink-one mode0600 files, no payload-derived filenames, fsync/complete
publication checks. At most8 exports/32MiB including temporary files plus256MiB
free reserve; refuse unknown/full state, preserve partial failures and never
prune automatically. These are **new additional retention/storage permissions**
requiring approval; current source/view budgets do not fund them implicitly.
Source values may expose identity or project information even when access is
root-only. Any move to a human-readable folder or external sharing has its own
reviewed destination/access decision. Exporting is not evidence authentication.

Acceptance: exact snapshot membership/counts/versions, lossless hostile bytes,
no hidden fields, old/foreign-scope denial, expiry, full disk/partial-write/crash,
symlink/hardlink/path traversal/overwrite refusal and no source/history mutation.

## D-ARCHIVE and D-CHOICE-EPOCH: distinguish finite budgets

Current context retention refuses at10000 rows/64MiB including sidecars and requires
free reserve; saved selection revisions have their own1024-revision bound and
pending/archive limits. Keeping data intact is approved behavior, not a leak that
should be fixed by deleting history. The [matrix headroom refusal](../validation/process-context-reliability.md)
is useful negative evidence and remains failed.

**D-ARCHIVE proposal:** first choose a root-only, explicitly stopped-store,
SQLite-consistent archive with manifest/versions/digests/integrity readback.
Candidate extra archive pool64MiB, one in-progress archive,256MiB free reserve;
account all staging/WAL/backups and refuse rather than erase. A backup by itself
does **not** free active capacity. Reopening at capacity needs a separately
approved versioned store-segment switch that retains old bytes/identities and
defines deduplication, crash publication and old-reader refusal. Archived data
does not enter an old view or disk search automatically; archive viewing needs
fresh exact selection/rights. Do not rename/delete a live database or reset its
row count to make a test pass.

**D-CHOICE-EPOCH proposal:** if immutable revisions fill, consider a new versioned
configuration epoch with an explicit stopped-state migration, durable preserved
old ledger/backup and install/source identities unchanged. An epoch-qualified
revision is a possible design, not a finalized schema. Old readers/writers must
refuse it. It grants no START/reboot authority and does not reinterpret earlier
choices. Store archival does not solve this separate limit; do not reuse old
revision numbers or issue a new installation UUID to hide exhaustion.

Both decisions require a concrete migration/admission/recovery contract before
implementation: unknown schema/capacity refusal before writes, interrupted states
preserved and diagnosable, exact prior records/keys/digests, fresh authority, no
automatic cleanup/deletion and finite total storage within approved lab limits.
