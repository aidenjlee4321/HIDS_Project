# Historical Audit-prefix preservation gate — November 16 local / November 17 UTC

## Owner decision accepted

The owner explicitly answered **Approve new test baseline** to the question about
documenting the loss and using privately preserved current logs for future
installation checks. This supersedes the earlier pending-decision notice; do not
ask again. It changes lab evidence requirements only, not OS logging or product
collection. The original failed result remains a failure, never a recovered pass.
Installed `.41` now passed fresh/upgrade/installed HTTPS and independent final
preservation under this approved policy. `.39`/`.40` remain historical uninstalled
candidates; their intermediate failures are retained.

## Observations

The `.39` fresh-install test failed before creating its isolated acceptance work
because `dashboard_pilot_ubuntu.preserved()` called the existing strict
`source_preservation.verify_prefixes()`. Exact receipt:
`/opt/hids-watchpoint-finish.vvo5xk_o/fresh.stderr`; its controller report records
workflow/browser/package passed, fresh failed, and no upgrade/install/browser run.

The historical baseline remains untouched:
`/root/hids-m3-native-workload.m6s9o0ye/report.json`. Three prefixes still match
exact inode/prefix hashes. The fourth is the original 8,389,050-byte
`audit.log.3`, inode 1182568, SHA-256
`9e30b3201cbb683a8dff7b76b8f936d5c88a279a267b567efba2ce04fb2ce99e`.
That inode number now belongs to a much smaller current `audit.log`; it cannot
satisfy the original size/hash. Inode-number reuse does not establish identity.
The other originals moved to `.2`, `.3` and `.4` and still hash correctly.

The unchanged `auditd.conf` specifies 8-MiB logs, five retained logs and ROTATE.
The observed rollover is consistent with that host retention policy; no deletion
syscall/performer was traced. The historical original prefix passed during the
previous `.38` final proof. No test modified Audit logging policy. Free space was
about 34 GiB, so this is not evidence of a full filesystem.

Read-only inspection covered the original workload directory, protected archive
locations and candidate Audit/source/before/backup/prefix/retained/snapshot files
between the required size and 64 MiB under `/root`, `/opt`, `/var/tmp` and
`/home/ivy`. No byte-matching original copy was found. Existing state archives are
far smaller and preserve HIDS records, not the missing raw Audit file. This was a
bounded evidence search, not a claim of forensic disk recovery.

## Protected surviving evidence and independent state checks

Root-private diagnostic `/opt/hids-audit-retention.dj1o4gi6/report.json` and
`current-log-prefixes/` retain five current file prefixes, **17,330,365 bytes**
total, each bounded and hashed while read from an anchored descriptor. Directory
mode 0700 and files mode 0600; no raw content was sent to Copilot or copied to Mac.
The archive was initially diagnostic only. The later explicit owner approval
adopts its pinned manifest for future lab checks, as specified below.
The original historical report and strict guard remain unchanged.

Eight independent checks passed: all original 396 HIDS/policy-file hashes match;
Audit rules remain unchanged; installed `.38` package verification is clean; all
managed source/evaluator/viewer units are inactive; no source/rule runtime
authority exists; choices remain empty v2/revision 26; real SSH totals remain ten
records, nine activations/zero authorized, one matched/one non-match evaluation,
one informational finding; and temporary browser profiles are absent. All stored
files in the pre-reboot manifest match except `dashboard.json` and
`dashboard-status.json`, which were intentionally replaced by the previously
accepted `.38` update/status acceptance. No HIDS history mismatch was found.
These checks do not turn the missing original raw-prefix gate into a pass.

## Approved baseline and verification mechanism

New root-private `/opt/hids-audit-retention.dj1o4gi6/accepted-baseline.json`,
SHA-256 `a4b72dbe5cb77d97afb3637262a3d17e8f7a652727c8b6c9e1c7b770fa78cd9a`,
records the explicit approval, historical failed receipt and original manifest,
and exact five archive names/lengths/digests. It was created once with exclusive
creation; the original report was not overwritten. The 17,330,365 archived bytes
are the previously preserved current prefixes, not newly reconstructed old data.

`tests/integration/lab_source_baseline.py` is lab-only and writes nothing. Every
call verifies the pinned manifest and all accepted archive lengths/hashes, private
ownership/modes, normal files, single links, safe names and bounded sizes. It also
captures the then-live Audit prefixes once per test process, checks them at that
start, and checks those **same** inode/prefix hashes on every later call. It never
refreshes that in-process baseline after failure and never uses archive fallback
to excuse a live mutation or disappearance during the test. Host append and rename
are permitted only while exact inode and original prefix bytes remain available.
Between separate test runs, the accepted archive remains fixed while a new live
interval begins; no claim of uninterrupted in-place retention is made.

`dashboard_pilot_ubuntu.preserved()` calls this explicitly approved helper. Its
original 396-file, policy/rules and service checks retain their meaning. The old
`source_preservation.verify_prefixes()` algorithm is unchanged and remains the
strict live-interval checker; historical copies and old source snapshots are not
modified. The new named `source_preservation_regression` phase is required by the
build gate. Its 29 synthetic checks include old rotation/append/mutation tests,
archive corruption, wrong pin, extra bytes, unsafe permissions/links/path escapes,
invalid limits and lost/mutated live prefixes. No actual raw records enter tests.

No collector/parser/rule scope, retention setting, automatic deletion, source
activation, Git publication or Mac system change follows this approval. Acceptance
receipts must identify this new policy rather than reasserting all four historical
raw-prefix checks. Final `.41` installation results are recorded in
[display accessibility evidence](dashboard-display-accessibility.md).

## Final disposition

Resolved by explicit owner approval and implemented without altering old evidence.
The final `.41` controller `/opt/hids-watchpoint-finish.sjxf8ldk/report.json` passed;
independent 17-check proof `/opt/hids-watchpoint-proof.t_oojkrg/report.json` verifies
the approved archive/live policy, original strict checker unchanged, and old
historical prefix still failing rather than silently relabelled. See the linked
accessibility receipt for exact package/source/test counts. Future live-interval
or accepted-archive mutation must still stop its test; this approval does not
permit automatic replacement of a failing baseline.
