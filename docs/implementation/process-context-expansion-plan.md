# Process context expansion plan

December 1, 2026. **Planning only**, on `extra-development`, based on portfolio
checkpoint `d8f4e19` and installed `.60`. No production context collection,
schema migration, access expansion or new detector is approved by this plan.

**Destination: a process investigation workspace.** A reviewer should be able to
open a process and understand what HIDS observed it doing, which executable and
identities were sampled, what launched it when that relationship is supported,
which service/workload it may belong to, and exactly where evidence is missing.
The result should support investigation across many records, rather than merely
adding two fields to an event detail panel.

Build toward that destination in independently useful increments. Preserve native
lifecycle records as source evidence and distinguish later samples from event-time
facts. Keep the stable portfolio build usable while the development branch explores
richer collection, navigation and reproducibility. The owner requested this broader
plan; its new data and relationship semantics remain proposals until approved.

## Expanded delivery milestones

These labels describe context-development checkpoints, not replacements for M3/M4
or a claim that the complete v0.1/v0.2 product has been approved or delivered.

| Milestone | Visible result | Evidence needed before acceptance |
| --- | --- | --- |
| CE-1 — Evidence and design | A capability matrix and a concrete collection/access contract for a rich context foundation | Repeatable access, race, identity and resource experiments; meaningful results for ordinary cross-account processes, including honest denials |
| CE-2 — Context foundation | Executable observations, numeric credentials, sample identity and per-field availability in a protected view | Native/Python contract, storage, consent, compatibility and fault tests from the implementation sequence below |
| CE-3 — Process investigation | A process page with a bounded observed timeline, repeated-exec distinctions and evidence-backed parent/child navigation | Separately approved association and relationship model; reuse/thread/exit/partial-history tests; no PID-only joins |
| CE-4 — Execution environment | Optional service/workload, namespace and richer executable provenance panels | Separate field/access approvals; actual intended-role access evidence; bounded resolution and hostile-path tests |
| CE-5 — Investigation tools | Context-aware filters, readable comparisons and an optional privacy-gated argument view | New search/view contract; exact and incomplete-match semantics; independent R-08 consent and secret-handling tests for arguments |
| CE-6 — Portable showcase | Reproducible installer and controlled scenario pack that demonstrates both rich context and degraded access | Clean Ubuntu acceptance, measured overhead, recovery/preservation checks and a reviewed demonstration |

CE-1/2 are the foundation. Plan CE-3's identity needs before freezing CE-2's contract,
so the first version does not bake in a PID-only identity. CE-4 prototypes can run
alongside CE-3 research. CE-5 depends on accepted field and relationship semantics.
CE-6 packages each stable slice, with a final combined acceptance at the end.

## Existing evidence and constraints

The [controlled November 15 study](../research/process-context-feasibility.md)
ran two fixture cases twice. The intended zero-capability role could read its
owned child's executable link, UID line and start ticks. For a controlled
other-UID process, the executable link was denied while UID/start information was
readable. Exec changed the path without changing the process start ticks. These
are fixture results, not a system-wide availability guarantee or event-time binding.

[C-01 through C-04](process-live-pipeline-review.md) approve the existing lifecycle
pipeline and explicitly exclude context enrichment. The current native/Python
validators accept only `process.lifecycle/0.1.0`; the frozen process view validates
that same contract. Adding keys directly would break the accepted interface.
[R-04](product-utility-roadmap.md#phase-4--add-best-effort-process-context-safely)
remains deferred pending evidence and a collection/privacy/versioning amendment.

Retain C++ source collection and independent Python validation/private SQLite
writes. No independent Python `/proc` reader, new capability, root fallback,
supplementary group, proc mount change, OS logging change, process scan or automatic
collection. Research fixtures are separate from authorizing real process retention.

## First increment and exclusions

| Information | Proposed first treatment |
| --- | --- |
| Executable path | Best-effort sampled link text, with sampling provenance and access/race limitations; derive a display basename only from an available path |
| Real and effective UID | Numeric sampled identities, separately labelled; no inferred login user or lookup of current names for historical events |
| Process start witness | Internal sampling evidence: boot/namespace scope, PID/TID semantics, raw start ticks and tick frequency, plus available handle/liveness checks; not a promised durable entity ID |
| Parent | Keep already emitted native parent IDs and their existing event meanings; richer parent sampling is a later decision |
| Time | Keep source native time, collector observation and backend receipt distinct; add sample start/end provenance without inventing calendar activity time |

For CE-2, exclude command arguments, environment, cwd, executable contents/hashes,
username resolution, ancestry caches, process trees and new rules. Later milestones
below deliberately reconsider some of those exclusions through their own decisions;
they are not additions to CE-2 by implication. Confidence labels and automatic
remediation remain outside the entire plan. Paths may expose usernames, home
directories or project names;
this is a retained sensitive-data expansion even without arguments.

Sampling a living process does not establish who triggered an earlier event or
which executable was present then. A same-start-ticks witness does not exclude
another exec or credential change. A handle opened after a delayed event does not
eliminate reuse before the open. No sampled value becomes a detection input in
this increment, and no sampled value is copied into authoritative event fields.

## Work sequence and completion gates

### 1. Extend the controlled evidence study

Reuse `collector/research/process_context_probe.cpp` and its pinned Ubuntu
controller. Start with offline fixtures, then a separately bounded Linux 2 lab
using only controller-created processes under the intended service restrictions.
Keep reports private and output fixed outcomes/timings rather than raw paths or
UIDs. Do not enumerate or inspect unrelated processes or activate product sources.

Cover owned and other-UID fixtures, rapid exit, repeated exec within one lifetime,
controlled credential/dumpability transitions, leader/nonleader behavior and parent
exit. Use a fake proc reader/deterministic identity fixtures for reuse, malformed
input and permission variants before considering any real reuse experiment. Never
change host PID limits or clocks to force a result.

Record kernel/toolchain/sandbox, denied fields, sampling duration, CPU/memory/FD
cost and lifecycle pressure with context enabled versus disabled in the isolated
harness. Revalidate the old controller's preservation checks against the current
accepted Audit baseline; do not reuse a stale guard or reset a failed baseline.

**Gate:** a field-by-field access and failure matrix, reproducible race examples,
measured overhead, and preserved original data/keys/choices/policy. State how much
ordinary cross-account information is actually obtainable. If executable context
is mostly denied, continue useful credential/availability and controlled-workload
research rather than treating one unavailable field as the end of the expansion.
If useful event association needs a different source or privilege architecture,
prepare a separate evidence-backed options review for the owner. Do not silently
add privileges, weaken isolation or ship a misleading event/path association.

### 2. Prepare one concrete R-04 decision packet

Use the measurements to specify exact files/fields, eligible event kinds, sampling
identity versus event association, and the UI wording for each. Recommend explicit
opt-in for future intervals, off by default, under the existing collector role.
Explain its likely low availability for short-lived or other-account processes.

Specify fixed byte/read/attempt/FD/queue limits, a sampling deadline and overload
behavior before runtime implementation. The earlier probe's 4 KiB stat/link and
8 KiB status bounds are starting candidates, not production performance evidence.
Keep native callbacks free of reads, allocations, blocking work and database calls.
Optional sampling must not obstruct Stop or silently lose lifecycle events.
If bounded work cannot be isolated within the existing design, return that actual
architecture choice for review rather than quietly adding a privileged helper.

Propose a narrowly versioned optional context representation with independent
native/Python validation. Decide whether it travels in a new envelope or separate
message and how storage/view versions interoperate. Prefer preserving the existing
lifecycle evidence byte-for-byte. Define sample identity, association limitations,
per-field availability/reasons, time roles, byte-safe encoding and rejection rules.
Resolve acknowledgment, deduplication and atomicity before coding: retries must
never re-sample an event or change an already accepted payload.

Cover retention/capacity, partial initialization, upgrade interruption, downgrade
refusal and compatibility with old rows. No backfill of old records, fabricated
context or automatic history deletion. Specify a freshly authorized view of the
new fields; old tokens/views gain no access. Neither context display nor a missing
sample may change existing source/rule meanings or create findings.

**Owner decision:** approve this exact collection/privacy, consent, wire/storage
and view contract, or retain the lab-only result. A request to plan is not that
approval. Bundle these decisions after the evidence, rather than asking about
routine implementation details individually.

### 3. Implement and test the native boundary

After approval, add bounded reads outside the native callback using the specified
target identity and namespace semantics. Avoid process-wide scans, parent walks,
unbounded caches and access retries. Handle an unavailable or replaced target as
an explicit outcome, never by reading a convenient later PID and claiming a match.

Represent field states independently: observed, denied, exited, identity changed,
association unverified, unsupported and budget exhausted, with exact names settled
in the contract. Partial observations need not erase other independently valid
fields; ambiguous identity must not expose values as belonging to the event.
All successful samples still retain the “later observation” limitation.

**Gate:** strict native build and deterministic parser/race/boundary tests; special
path bytes, deleted-executable text, truncation, task names with parentheses,
allocation/read/FD failures, stopped/expired authority, cancellation and pressure.
Compare disabled mode with the frozen lifecycle baseline. Never claim a timer
alone guarantees cancellation of a blocking OS read; demonstrate isolation/bounds.

### 4. Carry context through validation and storage

Implement the approved closed contract on both sides, then Python-owned storage
and version handling. Reject unknown/duplicate keys, wrong types, oversized values,
forged sample status, identity/scope mismatches and same-ID/different-content replay.
Keep binary/path encoding lossless under its explicit budget and browser escaping.

**Gate:** native-to-Python positive/negative contract fixtures; exact retry
idempotency; absent/partial context; storage FULL/readonly, interrupted migration
and crash recovery; capacity refusal; old rows/IDs/digests preserved; no background
backfill. Malformed context, expected unavailability and lifecycle integrity errors
must follow their separately specified failure behavior.

### 5. Present the observations clearly

Start in record details, not a new detector or a dashboard redesign. A successful
view could read “Executable observed during sampling: /usr/bin/sleep” alongside
“This later observation does not establish the executable at event time.” Show
sampled numeric UIDs, per-field reasons and timing/association provenance nearby.
Hide technical witnesses behind the existing detail disclosure.

For an uncertain event association, do not put a path/user in the event title or
imply it belongs to that event. The decision packet must choose either an explicitly
separate sample view or withholding values; no silent PID join. Legacy records say
context was not collected. Denied reads are not suspiciousness indicators.

**Gate:** authorized versus old-scope refusal, frozen-view budgets, mixed old/new
rows, keyboard/narrow/enlarged-text use, safe hostile-text rendering, logout/expiry
and no new collection from viewing. Search/filter expansion and parent navigation
belong to CE-3/5 and require their separately reviewed contracts.

### 6. Accept a separate development build

Use the existing immutable-source workflow and restricted Copilot review at the
contract and final implementation boundaries. Give Copilot only selected source
and sanitized fixtures, no native records, credentials, editing tools or authority.
Resolve findings independently. Run affected native/contract/store/UI tiers first;
run the broader package regression once the candidate is stable.

Verify isolated fresh install and `.60` upgrade, then an explicitly opted-in
controlled future interval. Check actual unavailable states as well as successful
samples, overload and source isolation. Preserve the stable installer and all
historical receipts. Stop all test/product sources and verify original retained
bytes, keys, choices, logging policy and lack of reusable authority afterward.

**Gate:** measured context usefulness and overhead, pinned artifact/manifest,
honest demo, passing install/access/recovery/preservation checks and updated docs.
Publish or commit only with the owner's specific approval. If acceptance fails,
keep the failed receipt and stable artifact; do not promise a package downgrade
across a new database layout or erase new state to make rollback work.

## Richer investigation milestones

### CE-3 — Process pages and observed relationships

Design a bounded process page that combines the lifecycle records already in an
authorized snapshot with approved context samples. Show fork, exec and exit as
distinct observations, including multiple execs within one supported process
incarnation. Preserve native timestamps, observation/receipt times and storage
order; a visual timeline must not invent calendar activity time or total ordering.

Offer parent/child navigation only when the proposed identity model supports the
edge. Store the edge's provenance, applicable interval and limitations. An emitted
parent PID is useful evidence, but is not by itself a durable link to whichever
record currently has that number. Missing parents and partial capture remain
visible. Do not scan ancestors to fill gaps or manufacture an apparently complete
tree. Prefer a readable timeline and explicit relationship list before a graph.

**Decision before implementation:** process identity lifetime, bounded association
state/cache, new derived relationships and their retention/access. These extend
the current no-relationship-cache contract and need their own review. A process
graph or cross-event interpretation must not be smuggled into normalization;
the existing v0.1/v0.2 boundary remains in force until the owner changes it.

**Gate:** rapid PID reuse simulations, exec chains, thread/leader differences,
parent exit/reparenting, dropped or late observations, reboot/namespace boundaries,
snapshot truncation and no false association. The page must remain usable with
only lifecycle records. No sequence detector or attack-chain verdict is included.

December 2: [CE-3A concrete decision packet](process-investigation-review.md)
recommends an event-centered first slice, exact request-provenance links and
explicitly number-based navigation, with no inferred process identity or parent
entity edge. The owner subsequently approved its exact new exclusive composed
read scope and controlled implementation/tests by answering continue to that
request. [Implementation evidence](../validation/process-investigation-implementation.md)
records completed bounded CE-3A acceptance. The subsequent
[`.80` receipt/scheduling correction](../validation/process-context-deadline.md)
passed two ordinary full live trials and preserved all limits/data. Restricted
Copilot review found no concrete design defect. CE-3B's identity/graph work stays separate and unapproved.

### CE-4 — Credentials, workload and executable provenance

Research these independently; useful fields can ship without waiting for every
candidate. Select only fields with demonstrated value and bounded access.

| Candidate | Investigation value | Review boundary |
| --- | --- | --- |
| Additional numeric credentials, group IDs and capability observations | Explain the sampled identity/security context beyond a single UID | Exact credential semantics, sensitivity, read consistency and collection consent; no inference of historical privilege or maliciousness |
| Namespace and cgroup identifiers | Explain the scope in which process IDs and workload observations make sense | Identify namespace vantage and sampled membership; do not infer a container product/name or stable identity from an opaque path |
| Service/workload association | Help distinguish a controlled service fixture from an interactive child | Research a bounded native resolution method and permissions first; no arbitrary service queries or Python OS collection |
| Executable file identity and metadata | Distinguish a path label from an observed filesystem object | New file-read surface, race-safe object handling and namespace semantics; do not open arbitrary collected paths through a privileged reader |
| Optional executable digest and package attribution | Give a reviewer provenance for the exact object inspected | Separate byte/time/I/O budgets and consent for file contents; tie the digest to inspected bytes, never automatically to a past exec or a trusted/safe verdict |
| Friendly account labels | Improve readability beside numeric identities | Timestamp the lookup, protect names and disclose later account changes; never replace the captured numeric identity |

A deleted path, failed lookup or absent package association is a factual state,
not a finding. Sampling must not follow untrusted paths into unrelated files,
block on special files, walk directories or read application secrets. A digest
does not prove that the inspected object was the image used at a past event.
No external reputation service, package installation or network lookup is proposed.

**Gate:** controlled service versus interactive fixtures; differing account and
namespace cases; permission-denied and unsupported outcomes; replacement/deletion
races; hostile names, symlinks and special-file refusal; cancellation and cold/warm
I/O pressure. Record actual field availability and cost. Each new reader or field
set needs an exact consent/access contract and intended-role isolation checks.

### CE-5 — Search, comparisons and optional arguments

Extend investigation over the already-authorized bounded frozen view: proposed
filters include observed executable, numeric UID, event kind, context availability
and approved service/workload association. Distinguish native event facts from
sampled attributes in filter labels. “No match” must identify uncollected,
unavailable or truncated context rather than claiming the host had no such activity.
Review new indexes, result/response limits and exact authorization before coding.

Provide side-by-side event/sample comparison: show what was observed differently
and when, without inferring a malicious change. Keep keyboard navigation, focus
return, narrow layouts and concise plain-language summaries central to this work.
Do not introduce scores or hide technical provenance behind an unexplained label.

Propose optional command arguments through the existing **R-08** decision, default
off and independently selected. Define maximum bytes/arguments, lifetime, raw versus
display representation, redaction policy, protected storage, opt-out and fresh view
rights. Redaction is not a guarantee that secrets are removed. A display-only mask
does not protect retained raw values. Use synthetic secret canaries in tests;
never supply captured arguments to Copilot or ordinary test logs.

Environment variables, full process memory, cwd collection and automatic remediation
remain excluded. No old record is enriched by querying a currently living PID.
Arguments do not become event-time facts merely because they appear next to an exec.
If R-08 is declined, ship search/comparisons without it.

**Gate:** mixed-version history, missing/partial context, hostile text, exact
filter semantics, bounded indexing/query costs, expired/old credential refusal,
privacy opt-out and no source activation from searches. No automatic evaluation
of old history and no new detector follows from these browsing tools.

### CE-6 — Reproducible scenarios and combined acceptance

Create a small controlled scenario pack: a long-lived owned process, a rapid-exit
process, repeated exec, a service-created child and a controlled other-account
process. Show successful context and meaningful denials side by side. Include
fixture namespace/credential variants only in the isolated lab where approved;
never change the personal VM's security settings to improve the demonstration.

Produce a capability report that lists each advertised field, observed availability,
sampling/association limits and the tested environment. Keep this distinct from
a security coverage percentage. Record workload sizes and actual latency, CPU,
memory, disk and capture-pressure results with and without context. Set numerical
acceptance budgets from the measurements and approve material tradeoffs before
claiming the richer build is lightweight.

Run a clean Ubuntu installation and stable-build upgrade, mixed old/new history,
Stop/expiry/crash recovery and final preservation checks. Package each accepted
slice with exact source/artifact provenance. Publish sanitized scenario data and
screens only with approval. Finish with a short guided investigation that explains
the program, observed identity, supported relationships and missing evidence.

**Milestone outcome:** another developer can reproduce both the useful context
and its limitations without copying Linux 2's private stores, credentials or IDs.
Human presentation and assistive-technology acceptance remain separately recorded.

## Decision and delivery strategy

Bundle routine details into a reviewable decision at each material boundary:
R-04 foundation; CE-3 identity/relationships; CE-4 additional readers/provenance;
CE-5 search and the independent R-08 privacy choice. Reuse approved foundations
rather than asking again for settled permissions. Commits/pushes and Mac system
changes still follow the standing rules. This is a broader roadmap, not one
blanket approval request for every later field.

**First development target:** CE-1 and a concrete CE-2/3 design packet. Include the
future process-page requirements now, but implement and accept the foundation
before the richer joins/readers. An access failure narrows an individual feature;
it should not block independent identity, UI, fixture or portability work. Any
proposal for a privileged broker, alternative event source or stronger event-time
binding must explicitly compare its additional trust/data cost and obtain approval.

## Immediate next task

The first [harness and guarded VM research increment](../validation/process-context-expansion-research.md)
now has a [passing continuation](../validation/process-context-identity-pressure.md)
covering nonleader exec, credential/parent transitions, synthetic delayed/reused-PID
examples, IO faults, cancellation and separate-queue pressure. The concrete
[R-04 foundation decision](process-context-foundation-review.md) was approved on
December 1. Its bounded foundation is implemented and
[accepted in the separately approved native VM](../validation/process-context-native-vm-acceptance.md).
The [chronological record](../validation/process-context-foundation.md) preserves
the earlier failed nested-guest trials alongside scoped synthetic/install gates.
The experiments do not establish a real event-binding algorithm or production
pressure budget. The [additional test-VM experiment](process-context-test-environment-review.md)
was explicitly approved and completed; it did not expand the collection profile.
CE-3–6 retain their own later evidence and approval gates. The portfolio finishing
checklist remains independent; context expansion is optional development. The
broader CE-3–6 milestones above are planned work, not implementation acceptance.

## Sources and verification

Repository authority: the controlled study, C-01–04 contract and R-04 roadmap linked
above, plus `engine/ingestion/process_contract.py` and `api/process_view.py` inspected
on December 1. The later fixture trial is recorded separately in the validation
link above; it does not validate the proposed production field/view contract.

Primary interface references checked December 1:
[executable link access and lifetime limits](https://man7.org/linux/man-pages/man5/proc_pid_exe.5.html),
[pidfd task handles and exit behavior](https://man7.org/linux/man-pages/man2/pidfd_open.2.html),
and [proc stat fields](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html).
For CE-4, also reviewed the kernel's [proc interface documentation](https://www.kernel.org/doc/html/latest/filesystems/proc.html)
and systemd's [process/service association interfaces](https://www.freedesktop.org/software/systemd/man/latest/sd_pid_get_unit.html).
These are research candidates, not a decision to add a library or a claim that the
VM's installed versions and service identity can use every documented interface.
These describe Linux interfaces; the plan's binding policy and acceptance gates
are HIDS proposals, not claims of new empirical results. Final field mappings must
be reviewed against the pinned ECS 9.5.0 definitions before selecting wire names.
