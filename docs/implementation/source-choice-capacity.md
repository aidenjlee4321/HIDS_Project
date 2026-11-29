# R-02: bounded, history-preserving source-choice capacity

November 14, 2026 (Pacific). The owner directed continued work after the `.20`
operator menu. This extends an engineering trial limit within the existing
immutable-file architecture; it changes no source consent, human access,
collection fields, retention/deletion policy or automatic restart behavior.

## Contract

- Preserve every existing selection file, byte-for-byte, with its existing name,
  owner/group, mode and registry hash. Installation and read-only assessment do
  not rewrite/migrate records or the ownership journal.
- Permit at most **1,024** contiguous immutable revisions. Keep the existing
  four-digit filenames, 4 KiB per-file maximum and root:backend 0750 directory /
  root-owned 0440 published records. No database or new service is introduced.
- Version 1 remains valid only for revisions 0–16. An explicit confirmation of
  revision 17 or later publishes **version 2**, up to 1,024. The setup ownership
  journal uses the corresponding version/range; its contents remain non-restart
  authority. Older readers reject the new records rather than misreading them.
- The setup snapshot's outer format/routes/scopes and draft fields remain the
  same; its confirmed record carries its own validated version. No old token
  gains privileges. The manager retains fresh assessment, expected revision,
  held-ownership and source-eligibility checks before any initialization.
- Read at most 1,040 directory entries incrementally (1,024 revisions plus at most
  16 interrupted temporaries), with at most 4 KiB per file. Maximum read bytes are
  4,259,840, excluding bounded directory metadata. Unexpected entries, holes,
  oversized files and unsafe identities/modes/links fail closed.
- Reserve pending capacity **before** creating a new temporary file. At 16 existing
  pending files, new confirmation is unavailable; no old temporary is removed.
  A valid full history/pending set remains readable, allowing scoped Stop.
  Explicit `archive-pending` (menu 6) requires root, stopped managed components,
  no held ownership and ARCHIVE confirmation. It moves validated temporaries into
  a same-filesystem private archive, retains inode/bytes/mode/group and a synced
  manifest, then verifies the unchanged published prefix. At most 16 archive jobs
  are admitted; no archive or old temporary is automatically pruned. Interrupted
  archival leaves each file in its original directory or the private archive.
- An interrupted pending file may be root-owned 0600 with the creator's root group
  before fchown, 0600 with the backend group, or 0440 with the backend group after
  fchmod. Only these safe stages are accepted. Contents never become a choice or
  grant; such files consume pending slots and are never automatically promoted.
- Publication remains file fsync → final mode/fsync → rename → directory fsync →
  readback. Caught failure cleans only that call's newly unpublished temporary;
  process-kill leftovers remain non-authoritative. No initialization follows an
  unconfirmed save; retry requires a new explicit root action.
- The root CLI displays the new bound and refuses revision or pending exhaustion
  before asking START. Stop does not need space for a new revision. No automatic
  pruning, revision recycling, archive compaction or quota bypass is added.
- Ownership publication uses one reserved mutable scratch slot, root-private
  `owned-stage-v1.pending`, under the existing root lock. A retry validates its
  identity/type/mode/link/size before truncating that scratch slot and writing a
  complete freshly validated value; old contents are never promoted or trusted.
  Complete file fsync/replace/directory fsync remains required. This replaces
  unbounded per-write random stages; no old random temporary is deleted. The
  ownership journal was already mutable and volatile; immutable choice history
  stays separate. Unsafe scratch files fail before modification. No new background
  cleanup or retained-event policy is introduced. A dangling ownership-journal
  symlink is unavailable, never an empty/no-owner state; only true absence yields
  the initial empty journal.

Status publication also uses one reserved bounded scratch slot under root_lock,
with safe interrupted root/backend modes, nofollow/nonblock/identity/size/link
validation, and file/rename/directory synchronization. It does not accumulate new
random stages, promote old contents or reset sample age. Existing legacy random
status stages are left untouched. The saved sample and stage are each at most
16 KiB; no status scope, producer field or freshness rule is expanded.

## Tradeoffs and compatibility

1,024 is a bounded practical development capacity, not unlimited operation or a
release threshold. A worst-case padded history needs about 4 MiB of file contents
plus normal filesystem metadata. Full reads remain linear and are measured on
Linux 2 before installation. Slow/unsafe assessment fails unavailable; it cannot
justify starting a source or presenting stale status as fresh.

The transition is append-only and lazy: existing revision 8 stays revision 8 after
upgrade. Continuing through revision 16 still writes version 1; only separately
confirmed later choices use version 2. Once such a record exists, older software
cannot safely manage that store; the existing package downgrade refusal remains
in place. Recovery must preserve history, never delete newer files to force an
old reader to work. Future capacity/storage changes need their own bounded design.

Root fixture acceptance must cover legacy-byte preservation, 16→17, full padded
history, pending limits, actual SIGKILL/retry boundaries, ownership v2 and scoped
Stop, old-reader rejection, draft/status compatibility, timing and unchanged
production state. Copilot and normal regression/package/installed gates apply.
See [executed evidence](../validation/source-choice-capacity.md).
