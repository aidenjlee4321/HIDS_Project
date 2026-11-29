# Guided terminal source choices

The existing D-14a consent policy already allows fresh root review, confirmed
choices and scoped initialization. Menu **7** wraps a new fixed `hids-sources choose`
action around that same manager. No new browser scope/route/service, collector
field or authority is introduced. The separate browser draft screen remains a
trial path; ordinary dashboard credentials gain no setup rights.

The ordinary menu invokes a fixed sudo command without shell input. The root
terminal takes a metadata-only preflight and saved choices under the source lock.
Full/unsafe choice storage, held/failed/unconfirmed ownership and managed components not
confirmed inactive refuse before human consent. It then releases the lock while
the user reads limitations and selects fixed numbers (1 process, 2 Audit, 3 journal),
`none`, or cancel. Only currently eligible sources can be chosen. There is no
preselection, arbitrary provider/path/command input or background sampling.

Review names the local choices and removals from saved choices. Nonempty choices
require literal START; empty choices require SAVE NONE. Cancellation at either
prompt writes no revision or grant and performs no source action. After consent,
the existing manager runs under the lock and independently checks the original
saved revision/fingerprint, current eligibility/ownership and storage capacity.
An intervening change refuses; it never silently changes the user's selection.
A failed initialization with an ownership record also requires scoped Stop before
any new confirmation can replace it; this guard applies to every manager caller,
including the older shortcut and browser review path. Successful Stop preserves
history and marks ownership stopped. Failed cleanup stays unconfirmed.
The older process Start and scoped Stop prompts also release the source lock while
waiting for confirmation; Start rechecks its original review through the manager.
Stop remains independent and available through menu 4; the wizard never stops or
repairs a source to make it eligible. Partial initialization uses existing
per-source semantics and reports failures/unconfirmed outcomes without retries.

This provides the guided choice path in the everyday terminal workflow. It does
not integrate the separate browser setup service. Browser/source configuration
and broader hands-on accessibility acceptance remain future work. No logging,
trust-store, reboot, deletion or Git policy changes follow.

[Scoped acceptance evidence](../validation/guided-source-choices.md).
