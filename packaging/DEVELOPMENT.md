# First Ubuntu development build

This guide ships with each development package. Check the installed version with
`dpkg-query -W hids-development`; exact build version, source/native hashes and
dependency provenance are in `/usr/share/doc/hids-development/BUILD_INPUTS.json`.
For the latest artifact and scoped acceptance results, consult
`docs/current-state.md` and `docs/validation/` in the source checkout. Those lab
records are deliberately not included in the installed runtime package.

This build supports Ubuntu 26.04 AArch64 with Python 3.14 and systemd. It provides
explicit process lifecycle collection and an optional exact local SSH journal
profile → independently validated separate private SQLite stores → a
root-authorized frozen HTTPS dashboard. It is a development checkpoint, not the
complete v0.1 security product or a claim of continuous monitoring reliability.

The package contains application/runtime code, the tested native collector,
prebuilt frontend and license/input provenance. It contains no VM databases,
source/installation UUIDs, private keys, passwords, grants or vendor browser binary.
IDs are generated during installation; local leaf/key material is generated only
when root explicitly prepares/opens the dashboard. No collection is enabled or
started by installation or reboot. Existing Ubuntu Audit/journal/PAM policy is not
changed. Existing history and source choices are never automatically removed.

## License and dependency notices

Installation refuses conflicting local service definitions, including dangling
unit/drop-in links, shared identities among HIDS service roles, root primary
groups and invalid retained process metadata. It does not repair accounts,
replace unknown overrides or invent a new source identity to bypass a refusal.

Original HIDS contributions use the MIT license, retained in licensed builds at
`/usr/share/doc/hids-development/LICENSE`. Third-party components keep their own
terms: nlohmann/React notices are alongside this guide, and bundled Python
notices remain in each distribution's dist-info directory. Build/version/file
provenance is recorded in BUILD_INPUTS.json. Earlier artifacts are immutable;
a source-license addition does not rewrite an already-built installer.

## Install and prepare the browser on Ubuntu

Use the locally verified artifact named in the acceptance record:

```sh
sudo apt install ./hids-development_VERSION_arm64.deb
sudo hids-browser-prepare --from /path/to/extracted/tested-browser
```

`apt` supplies the declared Ubuntu certificate-tool prerequisite (`libnss3-tools`)
and normal OS runtime dependencies. The external browser is the exact previously
tested `Chrome/158.0.8127.18` input from the pinned Playwright 1.65.1 toolchain.
Obtain/extract that upstream browser separately under its own terms; it is not
redistributed in the HIDS artifact. This does not establish compatibility with
other Chrome/Chromium versions or Ubuntu Snap wrappers.

The browser preparation command checks all 301 input file hashes against
`BROWSER_INPUTS.json`, rejects extra/symlink/changed files, verifies library
availability and creates a root-owned copy at `/opt/hids-browser`. It never
downloads, executes a root browser, changes trust or replaces an existing browser.
A matching prior copy can be reused. Missing input or libraries fail closed.
The exact pinned input can be reused on another supported system; the source
folder's location is not saved and no VM identity is required.

## Select collection explicitly

Run from a local terminal with sudo:

```sh
sudo hids-sources status
sudo hids-sources start-process
```

The second command explains retained fields and asks for `START`. It saves the
process-only choice and initializes only the eligible process adapter through the
existing setup manager. The collector and backend remain separate unprivileged,
zero-capability services; root controls the one-use start grant and activation
lease. Status is metadata only, not payload sampling or proof of complete delivery.
After a restart, remembered choices are not permission to resume collection.

The process source supplies fork/exec/exit, process/thread IDs, available parent
IDs, native CPU/sequence/raw monotonic values and observation/receipt metadata.
It supplies no executable/user/arguments/environment enrichment or reliable wall
activity timestamp. A thread exit must not be interpreted as whole-process exit.
There is no supported process security rule in this build. Fresh installation
therefore provides process Activity, not a new process detector or alert feed.

## Optional sampled process context (R-04 development)

The default process source above keeps its existing fields. The optional R-04
path requires a new root confirmation for each future process interval:

```sh
sudo hids-sources start-process-context
```

Read its privacy notice, then explicitly enter `SAMPLE CONTEXT` and `START`.
Menu **13** invokes the same command. Context consent is never remembered and an
ordinary Start, installation or reboot cannot resume it. This path samples fixed
proc entries for newly admitted fork/exec TGIDs, subject to ordinary OS access.
It can retain executable-link bytes, numeric real/effective UIDs, lookup times
and identity-consistency witnesses in a separate private bounded store. It does
not collect arguments, environment or working directory. Executable bytes may
contain sensitive paths, and numeric UIDs do not establish an account name.

These are observations made during the later lookup. The event that requested
that lookup is provenance only: historical event association is always
**unverified**. Equal endpoint witnesses cannot exclude an intervening change.
Unavailable, denied, changed, old or budget-limited observations do not mean that
nothing happened. The optional queue/store may reject work; ordinary lifecycle
collection and its acknowledgements remain independent.

The reader/backend have no capabilities and share a separate 128-MiB, eight-task,
50-percent CPU slice. Requests are bounded to 32/second and 32 pending; sampling
checks a 20-ms budget between operations, with a 50-ms supervision target. These
are bounded checks, not a hard syscall or commit cancellation guarantee. The
separate store refuses at 10,000 rows or its storage/free-space limits and never
prunes history. Source status reports aggregate volatile outcomes; missing or
uncertain evidence remains Unknown.

Stop with menu **4** or `sudo hids-sources stop`, confirming `STOP`. A confirmed
Stop requires revoked grants, closed endpoints and observed worker exit; an
unconfirmed outcome needs attention. Committed observations remain retained.
After closing any current viewer, menu **14** opens a separately root-authorized
frozen **Sampled process context** view. Equivalently run
`sudo hids-dashboard open --with-process-context --temporary-browser-userns`. Its fresh exclusive scope
adds no rights to existing sessions. It selects at most two activations/128 rows,
uses bounded paging, escapes executable bytes and displays availability and
uncertainty separately. Reopen explicitly for a new snapshot; opening it does
not start collection. Check the source checkout's R-04 acceptance record before
claiming support for a particular artifact.

## Optional process observations workspace (CE-3A)

For context-enabled builds with menu15 (.85 and later), menu **15** opens **Open process
observations workspace**, equivalent to:

```sh
sudo hids-dashboard open --with-process-investigation --temporary-browser-userns
```

After closing any existing viewer, authorize a fresh exclusive frozen view. It
combines bounded lifecycle/sample snapshots (frozen separately), event dossiers,
exact request links and reported-number navigation. It adds no collection or new
rights to older sessions. Reported PIDs may be reused; parent numbers do not
establish verified ancestry. A matching request explains why a later lookup was
requested, not which executable/user produced the earlier event. Unlinked samples
may have an omitted or mismatched request event; missing samples do not explain
whether a lookup ran. Inspect field availability, received/sampling times and
snapshot limits, then log out and close. Reopen with fresh authorization for newer
saved records; there is no live refresh or source control in the browser.

The existing .85 embedded guide predates the menu15 source-guide amendment.
Current instructions do not rewrite that older artifact or authorize promotion
over the original .60. A desktop/terminal and prepared ordinary browser route
are prerequisites; a headless acceptance VM does not gain a desktop from HIDS.

## Optional frozen context search (D-SEARCH)

Menu **16** offers a separately authorized search view, equivalent to:

```sh
sudo hids-dashboard open --with-process-investigation-search --temporary-browser-userns
```

Close an existing viewer before choosing the new session. Its fresh exclusive
permission includes the process-observation workspace and filters over its already
loaded context samples. Menu15 and older credentials keep their existing rights.
Opening this view starts no collection and does not add source fields or inspect
a current PID. The bounded last-two-activation slice includes at most128 events
and128 samples; omitted disk history is outside the search.

Choose **Search included samples**. Exact sampled real/effective numeric UID
filters and the executable availability filter combine with AND on one sample.
A UID must be observed to match, including UID0; an unavailable field never equals
zero. No-match describes that query and slice, not safety or complete monitoring.
Use Apply after editing; the applied labels/counts identify the active filters.
Clear removes filters and selected detail. Previous/Next browse that frozen
selection; inspect a matching sample and use Back, then log out and close.
Reopen with fresh root authorization for a new snapshot. There is no live refresh,
new detector, filesystem lookup, export or source Start/Stop operation here.

## Open HIDS without memorizing commands

On a Linux desktop, search the applications menu for **HIDS**. It opens a terminal
menu under your ordinary account. In an existing terminal, run `hids-menu` instead.
A desktop session/terminal and the prepared external browser are prerequisites;
no desktop environment or browser is installed by the application entry.

The menu groups viewing, source checks/Stop, and collection/maintenance. Existing
numeric shortcuts and separate confirmations remain unchanged. Viewing actions
request fresh authorization and do not start collection. **12** opens the separate
SSH capture-evidence sample without saved SSH messages.

Choose **1** to open a new saved-activity and source-status snapshot, **2** for a
readable source check, **3** to request process collection or **4** to request a
scoped stop. **5** explains fields/limits; **6** archives interrupted choice files
only after sources stop and explicit ARCHIVE confirmation; **7** guides source choices; **0** closes the menu. Each privileged
action uses the existing fixed sudo command. HIDS does not store passwords or
change sudo policy, and does not grant any extra browser permission by opening
the menu. Source actions retain their separate START/STOP confirmations.

Close the isolated viewer, then choose 1 again to load a new history/status sample.
This is an explicit root reopening, not a live refresh. Menu/viewer closure does
not stop independently authorized collection. No action runs on login or reboot.

The readable check separates choices, start requirements and delivery limitations.
The bounded source-choice history now permits 1,024 immutable revisions; exhausted history,
unconfirmed ownership and unsatisfied process prerequisites are explained before
the START prompt. No old choice is recycled or removed. A full choice history
does not disable scoped Stop. Existing records are never rewritten: revisions
0–16 retain version 1, while explicit confirmations from revision 17 use version 2.
Older readers reject extended records; package downgrades remain refused. Pending
interrupted writes also have a fixed limit, with room checked before confirmation.
No automatic cleanup, history deletion or source initialization follows upgrade.

If interrupted choice files fill their separate 16-file budget, request a confirmed
Stop first. Choose **6**, or run `sudo hids-sources archive-pending`. It requires
stopped managed components and no held ownership, explains the move and requires
`ARCHIVE`. Only validated interrupted files move to a private root archive under
`/etc/hids/setup-interrupted`; published choices remain byte-identical. Contents,
original modes/groups and a manifest are retained. Interrupted archival preserves
files in the original directory or archive; inspect the private manifest before
retrying. There are 16 archive slots and no automatic pruning. If archives are full
or history/modes/ownership are unsafe, stop and arrange a reviewed backup/recovery;
never delete revisions or bypass validation to start. The operation cannot start
collection and does not create new selection/activation authority.

## Open the protected snapshot

```sh
sudo hids-dashboard open --recent-process --temporary-browser-userns
```

Root explicitly selects up to two recent stored process activations. An ordinary
isolated browser opens `https://127.0.0.1:18765`; a fresh HOME/NSS/profile trusts
only this local server leaf. The temporary exact-browser userns permission keeps
Chromium's namespace/seccomp sandbox and is removed after exit. No CA, global
trust-store/profile edit, certificate-warning bypass or root browser is used.
The bootstrap travels through a private pipe, not browser command arguments.

Plain opening requires `dashboard:read`. The separately authorized status mode
below uses a new `dashboard:inspect` session; existing tokens retain their previous
scopes. Bootstrap: one use/60 seconds; sessions: five-minute idle,
30-minute absolute, at most four grants/sessions. Logout/reopening/restart revoke
old authority. Closing the browser removes only its new transient profile and
stops the viewer. It does not stop a separately authorized collector.

Ordinary Ctrl-C/failure cleanup stops the viewer and terminates only that launch's
browser worker/process group. A temporary policy load failure also triggers
removal and a kernel-state check. If removal cannot be confirmed, the launcher
refuses and retains its policy file for administrator inspection. Forced SIGKILL
or a host crash cannot be assumed to run this cleanup.

This is a frozen bounded view: latest 128 process events/128 intervals, 20/page,
explicit capture time/truncation and historical diagnostics. Observation time and
storage arrival are not activity chronology. Reopen explicitly to capture newer
records. The frozen history itself does not assess current monitoring.

### Search the authorized snapshot

Choose **8** in the HIDS menu for a fresh root-authorized history/status snapshot
with search. Ordinary **1** retains its original paging/status meaning and does not
grant search. Advanced opening adds `--with-search`; status still separately needs
`--with-status`. New search scopes do not change older credentials or their rights.

The three search forms inspect the whole loaded authorized family before paging,
not just the visible 20 rows and not all older disk history. Apply explicit process
ID/event-type/evaluation/time filters; Clear searches all rows within that same
snapshot. Time inputs are literal UTC numbers independent of device timezone:
process observation, Audit import or finding creation, with an inclusive start and
exclusive end. They are not execution chronology. Finding process/evaluation
filters refer to its already-loaded triggering Audit event. Matching a PID across
boots or activations does not establish one process identity.

Applied filters, matching-versus-snapshot counts, capture time and coverage limits
stay visible. A rejected filter leaves previous results labelled with their actual
filters. Zero matches is distinct from unavailable and is not a safety verdict.
Old results cannot overwrite a newer Apply/Clear; logout/expiry clears all search
state. Search adds no collection, SQLite reads at query time, source control, live
refresh, export or wider selected history. Newer evidence requires explicit reopen.

### Understand a stored record

Open an event or finding to read its existing stored fields. Finding conditions
show **Required by rule** separately from **Recorded match value**. An absent match
value stays Not recorded; opening the view does not rerun a rule. Expand **How to
interpret this finding** for benign-use possibilities and the single-event limits.
A match is informational and does not establish intent or malicious behavior.

Audit details distinguish the recorded evaluation state/reason, numeric login/real/
effective identities and collector-profile availability. Unknown causes stay
unknown; older unevaluated records are not retroactively evaluated. Process details
explain absent parents where the notification actually omits them. Expand
**Historical capture evidence for this interval** for stored flags; those flags
are not current health or a count of missing events. Original records remain
available in the collapsed technical section.

### Navigate saved activity

The dashboard has section links, a keyboard skip link, visible focus and separate
Previous/Next controls for process activity, Audit history and findings. Each
control loads only the next authorized page of the same frozen snapshot; it does
not search older retained data or refresh collection. Lists show page and row
positions. A failed next page leaves the current page readable. Reopening starts
with a new authorized snapshot. Record details retain their Back to activity link.

Use browser text enlargement as needed; sections and controls wrap at narrow
widths. The source guide explains the existing terminal actions and refresh limits.
Close the isolated browser to return to the terminal menu before requesting a
source action. There are no browser source controls or automatic source changes.

### Guided source choices in the menu

Choose **7** for guided source requirements, local choices and root confirmation.
It does not preselect a source. Enter eligible source numbers separated by commas,
or `none`; blank/`cancel` returns without changing choices. Review the selection,
then type `START` to save and attempt selected initialization, or `SAVE NONE` to
save empty choices without initializing anything. Ineligible sources are refused.
Changing active/failed/unconfirmed owned choices requires a confirmed Stop first.

Human input does not hold the source-operation lock. Before mutation, the existing
manager rechecks saved revision, source requirements and ownership; a changed state
refuses instead of silently adapting the choice. Initialization is not proven
current event delivery. Per-source failures remain visible, without automatic
retry or rollback of a separately initialized source. Empty choices never delete
retained history. Opening/menu cancellation/reboot still starts nothing.

### Separate setup review screen

The existing separately root-authorized setup screen uses `setup:draft`, not a
dashboard token. It distinguishes saved choices, local checkbox edits and root
confirmation. A late review response for older checkbox choices is discarded.
Changing boxes hides the reference locally; it does not revoke a copy already
taken elsewhere. Preparing a replacement or logging out invalidates the old server
draft; references also expire within 60 seconds. The root CLI independently checks
requirements before saving or starting. This screen is not part of the HIDS menu's
normal dashboard opening, and no browser source start/stop action is added.

### Optional read-only source status

Add `--with-status` to the explicit root opening command to request one new
source-metadata snapshot. The new inspection session can read fixed source
selection, eligibility and assessed component state, separately from saved history.
Plain opening never samples status or expands old credentials. No source starts,
logging changes, event sampling or background root daemon follow this option.

Status becomes stale after 30 seconds and refreshes only through another explicit
root opening. Page reload and service restart do not make old samples fresh.
Unavailable status does not prevent saved history access. The first producer
cannot confirm current event delivery, gaps or capacity, and does not assess the
separate Audit reader. Unknown is not a failure or a claim of complete coverage.

Frozen-view configuration updates preserve a synced byte-exact prior copy and
atomically publish the complete new config. An interrupted update leaves the old
or new selection/certificate binding in place; retry requires explicit root launch.

An existing approved M4 store can be included with `--retained-audit`. This only
shows the existing bounded Audit history/informational finding projection; it
creates no M4 history, imports/evaluations, Audit plugin/rules or new detector.
The old 16 unevaluated events stay unevaluated. A missing/failed family leaves the
other family and authorization usable. Fresh installations have no M4 history.

Explicit source stop:

```sh
sudo hids-sources stop
```

Type `STOP` to stop only setup-owned HIDS activations. `hids-dashboard stop` stops
only the viewer. No automatic deletion: source retention stops at its bounded
capacity rather than erasing older evidence. Saved selection history is finite
and never silently recycled.

Stop also revokes a matching unused start authorization after an interrupted
start. Active termination requires the recorded runtime to match the live service
invocation. If Stop reports `stop_unconfirmed`, inspect status before retrying;
unknown active components are left untouched. A failed or unknown component does
not become a confirmed stop just because an unused authorization was revoked.

## Upgrade, evidence and limits

Stop the viewer and owned collection before installing a new package. Active or
unmanaged/conflicting installations are refused. The installer preserves source
IDs, installation IDs, histories, private keys, saved choices and prior config
revisions. Downgrades are refused. Removal must not erase data/keys/accounts;
there is no broad purge helper. Existing manual Linux 2 installations are not
silently converted by this package.

Collector-hash updates retain a durable byte-exact configuration backup and
atomically replace the active file, preserving source identity and limits on
retry. If an older interruption left the active config missing with retained
history or pending metadata, configuration is refused. Preserve those files for
explicit administrator recovery; do not erase them or generate a new identity
to get past the refusal.

The first acceptance uses an independent copy-on-write Ubuntu root with private
PID/mount/network namespaces, shared read-only Ubuntu base and fresh HIDS state
and roles. That tests packaged dependencies/metadata/HTTPS/restart/upgrade paths;
it is not a full newly provisioned VM boot. Exact production systemd restrictions
and ordinary-browser behavior have separate Linux 2 acceptance. Wider hardware,
other distributions/architectures, browser builds, source coverage, detections,
resource release thresholds and unattended/release operation remain open.

Build/test commands and immutable report hashes belong in the source checkout's
`docs/validation/` records, including `combined-dashboard-acceptance.md` and its
linked follow-ups.
No commit, push, deployment to another real host or Mac system change follows
from building these artifacts.


## Optional SSH messages: explicit source and read authority

Use menu **7** to review source requirements and deliberately select **SSH journal
messages**, then give its separate **START** confirmation. Menu **4** requests a
confirmed stop of this setup's owned collection. Installation, saved choices,
dashboard opening and reboot do not start or restart the reader. Existing Ubuntu
SSH/journal/PAM/Audit configuration is untouched; missing source requirements
remain blocked instead of adding logging or privileges automatically.

Menu **9** opens a fresh root-authorized snapshot including retained SSH entries,
existing history, status and search. Its fixed CLI equivalent adds all three flags
`--with-ssh --with-status --with-search`. Menus **1** and **8**, and every older
credential, gain no SSH access. SSH list paging covers at most 128 selected entries
from two activations; the shared view remains bounded at 8 MiB. No request searches
live journals or opens SQLite. Close and reopen for a newer snapshot.

This first source has a **100 cumulative accepted/rejected record trial limit**,
4,096 main SQLite pages, 32 activation rows and 256 gap/interruption rows. Storage
admission reserves room under 64 MiB and a 256 MiB free-space floor. Capacity stops
this source and retains its history; it is not an unattended retention policy and
does not automatically prune or raise its limit. The separate private store is
`/var/lib/hids/ssh/store.sqlite`; previous M2 archives and process/Audit stores are
not adopted or migrated. Keep those private files out of Git and review packets.

Native collection matches only the two approved `_COMM`/`_EXE` SSH producer pairs.
It retains bounded message text, selected emitter metadata and source timestamps;
it does not directly collect command arguments, environment or arbitrary journal
fields. Message text can contain usernames, addresses, secrets and untrusted input.
Visible escapes identify controls and directional characters. Emitter UID/PID
belongs to the logging process; it does not identify the person mentioned in text.
Journal microseconds describe journal timestamps, not proven authentication
activity time. Entries are not parsed authentication outcomes or security findings.

The SSH backend sees only its own configuration and store in its private mount
namespace; other HIDS stores and TLS keys are hidden despite the shared backend
account. The running nonlogin reader has no capabilities and receives journal/IPC groups
only for that service. No permanent account membership is added. A compromised
reader could nevertheless read more journal content than the SSH filter selects;
the filter minimizes normal output and is not a kernel access boundary. Root's
one-use authorization, exact peer checks, restart revocation and owned Stop remain
required. A backend restart cannot inherit collection authority. Cleanup records
exit evidence before clearing stopped owned failure markers; no process restarts
or history deletion follow cleanup.

## Optional manual SSH informational watchpoint

This default-off watchpoint reports **SSH reported an invalid account name**. It
matches only the documented `sshd-session` producer and exact supported IPv4/ASCII
message shape. It does not prove a password check, malicious activity, account
nonexistence or a responsible person. Unsupported shapes/producers are **unable**,
not a clean result; ordinary messages can be **no match**. These are not safety
verdicts. Source clocks remain distinct from proven activity time.

1. Close the viewer and stop managed collection. Choose **10**, then **1**, and
   separately confirm **PREPARE**. This excludes every old activation and expires
   after 30 minutes on this boot. It starts neither collection nor evaluation.
2. Use **7** and its separate **START** confirmation for a new selected SSH interval.
   Choose **4** and confirm **STOP** when finished.
3. Choose **10**, then **2**, and separately confirm **EVALUATE**. The current owned,
   newly prepared stopped interval alone is frozen and evaluated. A pending failure
   can be explicitly retried on the same boot with the same frozen selection.
   Completed authority cannot be reused. Old history is never selected implicitly.
4. Choose **11** to authorize a fresh snapshot containing SSH findings. Choose a
   finding, then **Triggering SSH entry** for the exact saved message. Menu **9** and
   all older credentials keep their original rights. The browser cannot prepare,
   start, stop or evaluate a source. Closing/reopening is needed for a fresh view.

Evaluation runs as an ordinary, zero-capability, primary-group-only worker with
read-only SSH input, no journal/socket access and its own writable derived store.
Nothing runs automatically at installation, boot or source Stop. Existing source
records, process/Audit data and OS logging policy are preserved.

The separate derived store admits at most 100 evaluations/100 findings, 32 interval
bindings, one rule revision and 512 main pages, with a 16 MiB DB/WAL/SHM/metadata
budget and 256 MiB free-space reserve. Capacity/permission/contention failures keep
existing results and pending work; no automatic deletion or limit increase. The
source's existing lifetime cap remains 100 records/32 activations. A fresh view
shows at most 32 linked findings from the same two selected SSH activations, in
pages of 20. Missing selected source entries are explicitly omitted; conflicting
source digests make findings unavailable while other saved history remains usable.

No displayed finding does not mean no relevant activity: check manual evaluation
counts, incomplete intervals, unavailable information, omissions and truncation.

First-use SSH finding storage uses an unpublished `store.sqlite.initializing`
file and its SQLite sidecars. After a storage interruption, an explicit retry can
resume a recognized empty initialization; publication happens only after the
complete empty schema is checkpointed and synced. Unknown staging content, any
staged result data and orphan public SQLite sidecars are preserved and refused.
All these files count toward the same 16 MiB budget. Do not delete them or existing
history to clear an error; keep them for root-authorized diagnosis.

The separately authorized SSH finding view has its own **SSH findings** section
shortcut. Rows show their position within the displayed snapshot, and screen
readers can announce the associated manual evaluation time. Page navigation shows
the displayed range. A delayed page or detail response preserves a newer keyboard
focus elsewhere; normal opening and Back-to-row navigation still move focus to the
selected record or original row. These changes add no collection or access rights.


### When Ubuntu is already updating packages

A message that another package process holds the dpkg frontend lock means the OS
package manager is busy. Let that operation finish, then retry installation. Do
not remove its lock files or interrupt an active package write to install HIDS.
The fresh-OS lab waits boundedly for the package-manager locks before capturing
its pre-product policy baseline; that fixture wait does not stop OS updates or
change the installed product's access or source behavior.


### Cold HTTPS startup and historical capture flags

An explicit dashboard opening allows up to 20 seconds for HTTPS readiness and
returns as soon as the server is ready. A refusal stops the viewer; it does not
start collection or enlarge data/session limits. The fixed local TLS probe is
separately bounded and cannot follow redirects.

Confirmed source Stop means the owned processes are closed. It does not erase
historical incomplete/failure flags or fill a gap when a delivery was interrupted.
Read interval evidence separately from the current stopped state.
