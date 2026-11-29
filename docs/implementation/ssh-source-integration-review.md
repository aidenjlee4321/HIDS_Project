# R-06: first bounded SSH journal source in the installable build

November 15, 2026 (Pacific). **Owner approved November 15, 2026; first bounded slice implemented and verified.**
[Implemented acceptance](../validation/ssh-source-acceptance.md) records later live results.
At approval, no SSH source was enabled and no new journal payload had been read to prepare this packet.
Existing M2, D-14a, C-01–04, P-01–04, R-01/R-03 approvals remain valid.

## Recommendation and approval boundary

Approve integration and bounded live acceptance of the existing M2 local SSH-journal
profile as an optional, explicitly selected source, plus a fresh root-authorized
SSH snapshot view. Preserve C++ collection, independent Python validation/private
storage, root source control, zero capabilities and current-position starts.

This is a new **product collection/access** decision: M2's earlier owner-reported
manual exercise and approved exact contract are reusable, but they did not authorize
general installable-source integration or exposing SSH fields through the closed
P-02 dashboard. The source can retain usernames/remote addresses appearing in SSH
messages, and other sensitive logged text; there is no secret-free guarantee for
the recorded message. Direct argument/environment capture remains excluded.
Old dashboard credentials must gain no access to that family.

The [controlled context study](../research/process-context-feasibility.md) supports
advancing existing logs instead of shipping weakly bound process-path samples.
R-04 remains deferred, with no ptrace/root/DAC fallback. This sequence is permitted
by the roadmap; it changes neither the working process source nor its consent.

## Exact first source; no general journal reader in the UI

Reuse M2 profile `local-default-system-ssh-v1`, local/default namespace with
`SD_JOURNAL_LOCAL_ONLY | SD_JOURNAL_SYSTEM`. Exact OR branches remain:

- `_COMM=sshd-session` AND `_EXE=/usr/lib/openssh/sshd-session`.
- `_COMM=sshd` AND `_EXE=/usr/sbin/sshd`.

Keep `m2.journal-ssh/0.1.0` protocol 2 and its bounded whitelist: `_COMM`, `_EXE`,
`MESSAGE` (UTF-8, at most 4,096 bytes), nullable `_PID`, `_UID`, `_GID`,
`_SYSTEMD_UNIT`, `PRIORITY`, `_TRANSPORT`, `MESSAGE_ID`, plus its existing source/
activation/cursor/time/observation fields. Existing duplicate/binary/size checks
remain. No `_CMDLINE`, environment, arbitrary field copy, sudo source, other hosts/
namespaces, expanded executable paths or broad unit-only matching is authorized.
The frame cap remains the implemented M2 65,536 bytes and response cap 2,048 bytes;
field minimization remains independently validated at C++ and Python boundaries.

Display these as recorded SSH journal messages with native metadata, not proven
login outcomes, deduplicated authentication attempts or a new security detector.
Message text can include untrusted remote input. Keep message account/IP strings
separate from journal emitter UID/PID/executable. Preserve original bounded fields;
previews and technical JSON must visibly escape controls/bidi and render only text.
No copied source message, cursor or credential may enter review packets or Git.

## Least privilege and its real tradeoff

Use the existing nonlogin `hids-journal` reader and `hids-ingest` backend. Keep
capability sets empty, no root fallback and no permanent account journal membership.
Only the explicitly started source service receives its already specified
`SupplementaryGroups=systemd-journal hids-ipc`. Fixed authenticated Unix IPC/control
and exact peer identities remain mandatory; resolve account IDs from trusted NSS
instead of assuming a numeric UID is portable. No payload-bearing journal handle
opens until root source authorization and lease checks pass.

Important access consequence: a compromised running reader with the journal group
could read **more than the selected SSH entries**. libsystemd filters are data
minimization, not a kernel access boundary. Scope the extra groups to that service,
isolate source code/configuration and storage, use no extra network families or
capabilities, and stop its owned service on explicit Stop. Do not pretend the filter
eliminates this residual risk or silently add a privileged export/helper instead.

## Current metadata evidence; no payload acceptance inferred

Read-only Linux 2 checks found `hids-journal` UID 997/GID 973, no permanent journal
group membership, and no installed `hids-journal.service`. Both trusted SSH paths
exist as root-owned non-writable regular files; libsystemd headers are present.
Two bounded system-journal file metadata samples were root:systemd-journal 0640;
the role with no extra groups failed metadata-only `test -r`. No journal content
was opened and no membership or logging policy changed. Numeric IDs are VM facts,
not distribution defaults or proof of intended-service delivery.

Reuse the [M2 specification](m2-journald-spec.md) and
[historical owner-reported acceptance](../validation/m2-runtime-acceptance/ubuntu-runtime-acceptance.md),
with their explicitly limited provenance. Current actual libsystemd/producer access,
reader lifecycle and negative controls still require new acceptance.
[Readiness evidence and Copilot dispositions](../validation/ssh-source-readiness.md)
record the new metadata checks and successful offline reuse run separately from
that future live acceptance.

## Consent, lifecycle and retention

Installation, metadata assessment, dashboard opening and saved choices start
nothing. Add the recognized `journal_auth` implementation to the source manager
only after gates pass. Fresh root confirmation names SSH fields/privacy and requires
explicit START; Stop affects only matching owned HIDS activations/services, never
journald or SSH. Confirmed stop remains required before active-selection edits.
No logging/PAM/SSH/Audit configuration, kernel policy, host clock or account group
membership is changed. Failed initialization is per-source and must retain cleanup
ownership; no automatic source restart, takeover or permission repair.

Initial live acceptance reuses the old bounded M2 **100 cumulative accepted/rejected
records and 4,096 main SQLite pages** in a separate new private trial store; old M2
archives and all M3/M4/process history remain untouched. These are trial budgets,
not a claim that 100 records is a useful unattended product limit. Bound lifecycle/
gap rows and enforce measured total DB/WAL/SHM/metadata admission (engineering
ceiling 64 MiB and 256 MiB free-space reserve), not merely main-page count. Prove
contention/full/read-only/quota failure behavior before raising a product default.
No automatic pruning or overwriting; a full store stops this source with a clear
reason while other independently working sources/history remain usable.

New activation establishes the current-tail boundary without historical backfill.
Only an anchored still-authorized interval can resume its committed cursor under
M2 recovery rules. Revocation/reboot/runtime restart requires fresh authorization;
new authorization cannot silently backfill the unconsented stopped interval.
Missing/vacuumed/ambiguous cursors remain an explicit gap, never a nearest-position
or silent re-tail success. Retained values/IDs are immutable; no future migration
fabricates fields or reinterprets old events.

## Fresh read authority and unchanged existing sessions

Add one exact scope `dashboard:ssh`, covering existing approved frozen history,
status/search and the new bounded SSH snapshot only on an explicit root opening
with `--with-ssh --with-status --with-search`. All three flags are required for this
first fixed combined mode; no arbitrary scope/capability string is accepted. A
separate clearly named menu action requests it. Existing menu 1/8 and read/inspect/
search/inspect-search/history/setup/pilot credentials retain their current rights.
No SSH rows or fields are added to old list/detail/summary responses.

Use the same ordinary isolated Chromium/direct-leaf HTTPS/private-pipe bootstrap,
volatile grants/sessions, idle/absolute expiry, revocation, no-store defenses and
root-only control. No persistent login, CA, external listener or new browser source
control. A service restart invalidates old sessions.

At explicit opening, validate/load at most 128 selected SSH entries/two selected
activations into memory, close all database handles, and keep the existing 8 MiB
aggregate view cap. If SSH loading fails or its additional budget would exceed the aggregate cap,
leave SSH unavailable and preserve the already-usable existing families. The
first live store holds at most 100 entries; the larger view cap is not wider storage
or activation consent. Do not change current process/Audit selection limits.

Add fixed GET `/v0/ssh` summary, `/v0/ssh/events` cursor-only list and
`/v0/ssh/events/{key}` detail with a 64-hex opaque key derived from the validated M2
identity. Do not put raw cursor, message, account or address into a URL. Pages remain
20 items/64 KiB with complete byte accounting and session/view/family-bound cursors;
details stay at 32 KiB. Prove worst-case valid M2 fields fit the full detail
envelope; do not silently drop or truncate stored fields to satisfy that cap. Declare truncation/capture/selection/time roles. No request-
time SQLite/source read, cross-source correlation or search of all journal history.
SSH text/field filtering is deferred until representative field evidence supports
its own closed query contract; existing R-03 process/Audit/finding search stays.

Journal realtime/monotonic are journal timestamps in lossless microsecond strings,
not asserted authentication activity time. Receipt/observation/import times remain
separate. Empty/quiet is not a clean bill of health or proof of delivery failure.
No auth rule, brute-force detector, correlation, remediation or retrospective M4
evaluation is introduced. A source selection does not activate a rule.

## Required work and acceptance before claiming a delivered source

Implement synthetic gates first; reuse/repair approved M2 components instead of
assuming the old archived build is deployable. Version changed root configuration/
ownership/view structures narrowly and fail closed on unknown versions; preserve
all source IDs, old choices/archives/keys and event bytes. Never silently adopt an
unknown manual installation or start it to discover usability.

Then prove intended role/groups/no capabilities, exact trusted producer matches,
no pre-activation handle, root/peer denial, runtime restart/revocation/owned cleanup,
current-tail/append/empty/replay/rotation/gap paths, field/size/binary/duplicate guards,
capacity and DB/WAL admission, partial-source isolation and no OS policy changes.
Use generated controlled SSH activity only within explicit scope; do not weaken
selectors to make a case pass. Treat the old global journal-group access consequence
as residual risk, not something a passing test erases.

Verify fresh SSH-scoped API/browser access, old-token denial for every new route,
malformed/foreign cursors, safe hostile-message display, narrowing/zoom/keyboard,
expiry/logout/stale responses, package/fresh/upgrade preservation and independent
stopped-state verification. Keep raw source fixtures/results private on the VM;
create sanitized structural fixtures only after reviewing them. Copilot receives
selected source only. Commits/pushes remain separately owner-approved.

Acceptance can fail or expose missing pieces; build/fix within this approved scope
and continue. If the actual source/identity/privacy assumption requires broadening,
stop for that new decision instead of a permission fallback. Full v0.1/unattended
release criteria are not waived by this first optional source slice.


## Implemented managed paths and remaining scope

The installed coordinator is `hids-ssh-runtime.service`; it supervises
`hids-journal.service` and `hids-ssh-backend.service/.socket`. Stable root settings
are `/etc/hids/ssh.json`; the reader receives a root-owned copy at
`/run/hids/ssh/source.json` to avoid broadening its access to private `/etc/hids`.
The backend mounts only its own configuration/store into private read-only parent
namespaces; other HIDS stores and TLS keys stay hidden despite the shared account.
The root-only control socket is `/run/hids/ssh/control.sock`; authenticated data
IPC is `/run/hids/ssh-ingest/events.sock`. Native UID/GID arguments are explicitly
pinned from trusted NSS. No numeric UID default is used for the managed channel.

Activation/gap metadata budgets are 32/256 rows; existing M2 event schema/protocol
are reused in the separate managed store. Temporary loader rows allow 8 MiB for
canonical-plus-envelope text, but validated SSH data stays 4 MiB and combined views
8 MiB. Only the new SSH scope can access the new routes. Historical/current meanings
remain separate; broader parsing, rule interpretation and unattended retention are
not accepted by this first collection/display implementation.
