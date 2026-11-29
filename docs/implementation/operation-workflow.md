# R-02 first slice: ordinary-user menu over existing root commands

Recorded November 14, 2026 (Pacific). The owner directed implementation of the
[usability roadmap](product-utility-roadmap.md) and continued after the accepted
[R-01 snapshots](status-access-review.md). This slice makes reversible navigation
changes inside the existing D-14a/C-01–04/P-01–04/R-01 boundaries. It adds no new
human access, privileged daemon, HTTP control, collection field or retention policy.
No separate fundamental decision is needed to wrap these already approved actions.

## Fixed navigation and authorization

The root-owned installed `hids.desktop` entry opens `/usr/bin/hids-menu` in an
ordinary user's terminal. The menu refuses root, differing real/effective UIDs,
extra arguments and nonterminal input/output. It never reads or stores passwords,
source records, grants or event data, and performs no action merely by opening.

Only these fixed actions can invoke `/usr/bin/sudo`, without a shell or supplied
command/path/arguments:

1. Existing `hids-dashboard open --recent-process --retained-audit --with-status
   --temporary-browser-userns`: new approved bounded history/status snapshot.
2. Root `hids-sources overview`: readable recognized metadata and limitations.
3. Existing `hids-sources start-process`: separate explicit START confirmation.
4. Existing `hids-sources stop`: separate explicit STOP confirmation, owned only.

Help/quit/invalid input invoke no privileged command. Cancelled/failed operations
return to the menu without an automatic retry. Normal sudo policy and optional
existing authentication tickets apply; HIDS changes no sudo configuration, password
storage, credentials or system authentication. The installer declares sudo as a
dependency. A desktop/terminal and existing prepared external browser are needed
for the graphical entry; no desktop/browser is installed as a side effect.

Opening refreshes a bounded saved-history snapshot and one 30-second status sample.
Close the isolated viewer and choose Open again for a deliberate new root opening.
There is no browser refresh privilege, background polling, unattended source start,
login/reboot action or root browser. Closing the menu/viewer does not stop an
independently authorized collector. The menu explains this distinction.

## Source explanations and refusal before consent

The readable root overview reuses recognized preflight and saved-choice metadata.
It separates selection, start eligibility, assessed process component inactivity,
unassessed Audit reader and delivery. It states unsupported authentication logs and
absent executable/user/argument/calendar-time enrichment. It does not infer event
delivery or expose ownership UUIDs/configuration fingerprints in its prose.

Before asking START, the existing root CLI now explains full source-choice history,
held/unconfirmed ownership, managed components not confirmed inactive and unmet
process prerequisites. It performs no source action or repair to satisfy those
checks. Confirmation still passes through the manager's fresh independent
assessment/fingerprint checks, immutable save, identity/ownership and scoped start.
Stop remains available when source-choice history is full. The old JSON `status`
operation remains compatible.

## What remains outside this slice

At the `.20` checkpoint, the 16-revision store limit was unchanged. The later
[capacity/recovery extension](source-choice-capacity.md) now permits 1,024 records,
preserves all old revisions and adds explicit non-deleting interrupted-file archival
(menu 6 / root archive-pending). See its separate implemented contract/evidence. This menu does not implement a browser
source wizard or new root refresh service. Complete roadmap Phase 2 also requires
its broader accessibility and hands-on user workflow acceptance. Live Phase 1
delivery/gap/capacity telemetry is still separate future work.

See [executed verification and package status](../validation/operator-menu-acceptance.md).
