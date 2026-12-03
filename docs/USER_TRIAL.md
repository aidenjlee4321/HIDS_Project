# First build: your Linux 2 trial

The preserved `.60` demonstration build listed in [current state](current-state.md) is installed in Linux2,
and its installer and these instructions are in `~/Desktop/HIDS First Build`.
You do not need to reinstall it to begin. This package is for Ubuntu 26.04 arm64
with Python 3.14; it is not a Mac installer or the complete v0.1 security product.

Current installed checkpoint: **`.60`**. It improves first-screen saved activity
and menu grouping while retaining `.59`'s separately root-authorized menu **12**
SSH capture-evidence sample. That sample expires after30seconds; unknown or stopped
collection remains unconfirmed. [Installed `.60` evidence](validation/portfolio-polish.md)
and [preceding capture-evidence contract](validation/ssh-capture-evidence-acceptance.md).

Original records/keys/empty choices and all22 installers remain preserved; sources
and the viewer are stopped at handoff. Older resource/full-VM receipts keep their
original `.47`/`.48` labels rather than becoming `.60` reruns. Opening waits at most
20seconds for HTTPS readiness.

Optional **`.85` is not installed over `.60`**. Its sampled process context and
investigation workspace live in the separate controlled acceptance VM. Use the
[optional walkthrough](PORTFOLIO_DEMO.md#optional-observation-walkthrough) and
[pinned lab recipe](../packaging/OBSERVATION_LAB.md) for that distinct track.
Menu14/15 examples there apply to `.85`, not to the preserved `.60` installation.
Do not start context or replace the original installation for this trial.

For the first presentation use the [read-only `.60` walkthrough](PORTFOLIO_DEMO.md#demo-walkthrough).
Stored examples are historical controlled tests, not newly generated live events.
Human walkthrough and screen-reader acceptance are still open; automated results
are separate evidence.

## Start with the dashboard

1. Open **Linux 2** and sign in as **ivy**.
2. Search the Linux applications menu for **HIDS** and open it. A terminal menu
   appears. Alternatively, open Terminal and run `hids-menu` as your ordinary user.
3. Choose **1** to open a new saved-activity and source-status snapshot. Enter your
   Linux password if sudo asks. An isolated ordinary-user browser opens.
4. Check Overview, open a process event and read its summary. Expand **Technical
   record · original fields** for the raw data. Open the informational finding
   and use its **Triggering event** button. Log out and confirm details disappear.
5. Use the section links or keyboard skip link to reach a list. Previous/Next
   controls move through the authorized frozen snapshot when more rows exist;
   they do not load newer activity or search all retained history. Enlarge browser
   text as needed. The **How to use sources** link explains terminal actions.
6. Close the isolated browser to return to the menu. Choose **1** again for fresh
   history/status, **2** for readable source requirements or **5** for field limits.
   Choose **0** to close the menu. None of those actions starts collection.
   **6** is recovery for interrupted choice files: it requires stopped sources and
   a separate ARCHIVE confirmation, and preserves file contents.

The equivalent advanced command remains available:

```sh
sudo hids-dashboard open --recent-process --retained-audit --with-status --temporary-browser-userns
```

Before your own collection trial, expect six process records, 19 retained Audit
history records and one informational finding. The first three process records
were retained earlier; three were added by the final owned-child test. The old
16 unevaluated Audit records remain unevaluated. This is frozen history: reopening
loads a new history snapshot. The optional source-status panel is a separate
root-authorized metadata sample: it becomes stale after 30 seconds. Reopen through
the same command to check again; there is no automatic refresh. Process components
are stopped; Audit reader state is not assessed. The optional exact SSH journal
source is supported only after separate selection and START. Delivery/gap/capacity are unconfirmed. Omit
`--with-status` for the original frozen-history-only session.
Observation/receipt times are not a reliable process activity wall clock.

## Understand an event or finding

Open the informational finding. Compare **Required by rule** with **Recorded match
value**, then expand **How to interpret this finding**. The conditions describe one
stored Audit execution; legitimate uses can match, and this view does not identify
user intent or rerun a rule. The triggering-event button opens its saved record.

In an Audit event, expand **Recorded evaluation and field limits**. Older events
can have no selected rule plan or collector-profile metadata; an unavailable value
does not establish a particular permission failure. Login, real and effective
user IDs have different meanings and do not identify a person by themselves.
In a process event, **Historical capture evidence for this interval** shows only
stored flags; it does not assess current monitoring or count lost events.

## Search the snapshot

Close the isolated browser, then choose **8** in the HIDS menu and authorize the
new opening. Menu **1** still opens the original snapshot without search rights.
Use the **Snapshot search** section link. Each family has separate filters and
Apply/Clear controls. Search covers all loaded authorized rows, including later
pages; it does not search all older disk history or collect new records.

Process ID and event-type filters apply to process activity. Audit events have
process ID and evaluation filters; findings use their already-loaded triggering
Audit event for those filters. Enter time fields as literal UTC date/time, with
inclusive From and exclusive Before. These mean observation, import or finding
creation respectively, not execution time. Read applied filters, matching counts,
capture time and limits before interpreting results. A PID can recur across boots
and activations. No matches is not a security verdict.

Try Apply, change a filter, Clear and Previous/Next where available; open a result
and use Back to selected row. Log out and confirm all search content disappears.
A rejected filter preserves the previous results under their original applied
filter label. Fresh root reopening is required for newer records.

## Optional: guided source choices

Close the isolated browser, then choose **7** in the HIDS terminal menu. Read the
source requirements and field limits. Enter eligible source numbers separated by
commas, or `none`; blank/`cancel` returns without changing anything. Nothing is
preselected. Review the local choices and any saved choices being removed.
`START` saves nonempty choices and attempts initialization; `SAVE NONE` saves empty
choices without initializing a source. Cancel at the final prompt to keep the
existing choices. A failed/unconfirmed owned interval needs a confirmed scoped
Stop before new choices can be saved. Stop is menu **4**. History is retained. A confirmed Stop closes the managed
instances; historical incomplete/failure flags can remain if delivery was interrupted.

The wizard reports initialization separately from current delivery. It does not
configure missing Audit logging or supply absent process
executable/user/activity-time fields. Root rechecks requirements and the saved
revision immediately before acting; an intervening change refuses without retry.

## Optional: collect a short new process interval

The existing records are sufficient for the UI trial. In the HIDS menu, **3**
requests a process start and **4** requests a scoped stop. Separate START/STOP
confirmations remain mandatory. Source requirements/capacity problems are shown
before asking START. If using the advanced commands instead:

```sh
sudo hids-sources status
sudo hids-sources start-process
```

Type `START` at the confirmation. Use another terminal for a few ordinary actions,
then stop promptly:

```sh
sudo hids-sources stop
```

Type `STOP`, then reopen the dashboard using the first command above. Closing the
browser alone does not stop a separately authorized collector. Saved choices never
restart collection after reboot. Source-choice history is bounded at 1,024 immutable revisions. Existing choices
remain intact; no source resumes automatically. Interrupted choice files have a
separate limit. If that limit is reached, request a confirmed stop and use menu 6
to archive those files privately without deleting them.

If Stop says `stop_unconfirmed`, stop the trial and tell me the status message;
unknown components are deliberately left untouched. If the browser does not open,
report the terminal message. Do not bypass certificate warnings, disable the
browser sandbox, change Audit rules, or remove existing history to work around it.

## What feedback is useful

- Did opening, browsing, logout and closing behave as you expected?
- Were Activity versus the informational finding understandable?
- Were the time labels, missing fields and frozen-history explanation clear?
- What felt confusing or unnecessarily difficult?

Do not expect executable/user enrichment, a supported process threat detector,
automatic monitoring, continuous live updates, broad security alerts or remediation.
This build proves the narrow collection → private storage → protected snapshot flow.
The existing Audit finding is informational and does not establish malicious activity.

## Installer and recovery information

The folder contains the verified installer named in `README.md` and `SHA256SUMS`, plus retained earlier installers.
To verify it from that folder:

```sh
sha256sum -c SHA256SUMS
```

Linux 2's prior stopped manual application code/units were archived privately at
`/opt/hids-prepackage.4rl2pqv2`; configuration, keys, source identity and old history
were retained. The normal package preflight still refuses unmanaged installations;
this was an explicit lab transition, not an automatic product migration.
Do not restore that archive over a running package or purge application state.

The installed operator guide is `/usr/share/doc/hids-development/README.md`.
Exact build inputs are in `/usr/share/doc/hids-development/BUILD_INPUTS.json`.
Full checkpoint evidence is in `docs/validation/first-build-ready.md` in the source
checkout. Status snapshot evidence is in
`docs/validation/status-snapshot-acceptance.md`.


## Try the approved SSH message slice

Choose **9** for a fresh root-authorized snapshot including already retained SSH
entries. Existing menus **1** and **8** keep their access scope. Open an SSH row to
read its escaped message, emitter IDs and journal timestamps. These are recorded
messages, not parsed authentication outcomes or findings. Empty/unavailable history
is not a claim that the source is healthy or the machine is safe.

To collect more, close the viewer, choose **7**, review **SSH journal messages** and
its privacy/access tradeoff, select it deliberately and give the separate **START**
confirmation. Choose **4** and confirm **STOP** when finished. Saved choices and
reboot do not restart collection. The 100-record cumulative trial store never
prunes automatically; a full store stops this source. Do not delete history to
clear a limit. Messages may contain usernames, addresses and other sensitive text;
the running reader's journal group permits broader underlying journal access than
its exact filter. No permanent membership or OS logging configuration changes.

[Exact scope and acceptance](validation/ssh-source-acceptance.md) distinguish the
installed first slice from remaining parser, detector and full-release work.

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
