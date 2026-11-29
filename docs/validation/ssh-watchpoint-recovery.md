# SSH watchpoint storage failure and initialization recovery

This follow-up stays within approved R-07 rule meaning, manual authority, privacy
and storage limits. No new source activation, parser meaning, HTTP scope, OS
configuration, retention deletion, unattended retry or Git publication is added.
The preceding installed baseline is `.36`. **Installed `.37`** fixes first-use
initialization recovery and passed the final evidence below.

## Isolated evidence

The maintained experiment is `tests/integration/ssh_watchpoint_filesystem_ubuntu.py`.
It verifies fixed Linux 2 identity and stopped managed units, takes both the lab
and product operation locks, and uses a **512 MiB private ext4 image** in a private
mount namespace. A host free-space reserve of image size plus 2 GiB is required.
Only its own regular filler on a distinct filesystem can be allocated/truncated.
No host production filesystem is filled or remounted. Image, logs and reports are
retained. Mounts and loop device associations must be released before success.

The ordinary `hids-ingest` worker has no supplementary groups, all five capability
sets zero and NoNewPrivs. Production `/etc/hids`, `/var/lib/hids` and `/run/hids`
are hidden in its namespace. Its input is three constructed normalized fixtures,
not collected messages, and is mounted read-only. An independent fixture store
on a different filesystem remains usable during destination pressure.

The passing development receipt `/var/tmp/hids-ssh-filesystem.fgyx3alm/report.json`
(source `hids-src-20261116T125019Z-77f119b3ca8d`, manifest
`5e96423db28cad4bdf6dde64703b50005ac70ebac990a9a86db4fc71e1589742`) proves:

- Initial schema commit at **zero available bytes** raises actual `SQLITE_FULL`
  (code 13), leaves no public incomplete database, and recovers the retained
  unpublished schema when space is restored.
- Actual **259 MiB available** refuses admission without changing results. The
  independent fixture store can still write.
- Filling after admission, and separately after evaluation/finding insertion but
  before commit, produces `SQLITE_FULL` at zero available bytes. Both rows roll
  back; the frozen binding remains retryable. Exactly three evaluations/findings
  exist after explicit retry, including replay.
- A genuinely read-only mounted destination refuses the writer without changing
  database bytes or file names. Remounting only the private image writable allows
  retry. Synthetic source bytes remain exact throughout.
- All real configuration, process, SSH, SSH-findings and rule-runtime files match
  the initial hashes. The original 396-file/policy/source-prefix baseline is
  preserved; managed sources/evaluator/viewer remain stopped.

The earlier `.36` transaction campaign also passed at
`/var/tmp/hids-ssh-filesystem.j9l5z5aj/report.json`; it did not test first-use commit
failure. Initial harness attempt `m9njug6b` refused because its root-owned copied
code sits below sticky `/var/tmp`, which the production trusted-rule loader
correctly rejects. The fixture worker now validates the same content-pinned rule
definition directly; production loader policy is unchanged. Its report verified
cleanup, preserved real data and stopped units. A subsequent named-wrapper import
failure under isolated Python was fixed with an explicit script import path.

## Runtime correction

Copilot source-only review identified a real first-initialization failure window:
`.36` could leave a public database with an incomplete schema after ENOSPC during
initial commit. Proactive admission alone cannot cover space lost after admission.

The new initializer serializes cooperative initializers using a directory lock,
then creates/reopens fixed **`store.sqlite.initializing`** plus SQLite sidecars.
Only an empty SQLite schema with version/application ID zero, or the exact pinned
schema with zero rows, may resume. Unknown bytes, schemas or staged result data
are retained and refused. A valid initialized schema is checkpointed, closed,
fsynced and renamed into place; parent-directory sync completes publication.
All public and staged DB/WAL/SHM bytes count toward the existing **16 MiB** limit,
with the same **256 MiB reserve plus 4 MiB write allowance**. No budget is raised.
No application history file is automatically deleted. Normal existing databases
are never silently reinitialized. Unpublished files coexist with no public DB;
publication refuses preexisting main or orphan public SQLite sidecars.

Five initializer exception points and five real SIGKILL points cover schema
creation, before/after commit and before/after publication. Retry yields a complete
schema without adopting result data or overwriting a public database. Other tests
cover unknown staging bytes, staged result rows, competing initialization and
orphan sidecars present initially or appearing before publication.

A new 30-case **constructed** message corpus exercises approved positive account/
address/port boundaries, ordinary/closed/password/success-shaped nonmatches,
unsupported shapes/producers, controls/bidi and invalid-envelope NUL. NUL is an
**error / invalid_source_entry**, rather than an unable-to-parse valid entry.
Fixtures assert exact state/reason, immutable input and only fixed match values.
These cases are not representative real traffic, additional OpenSSH versions,
locales, credential-outcome detection or evidence of malicious intent.

## Review and repeatable tiers

Source-only Copilot review `hids-copilot-review-36bc1794e5b649c987a41d2e18282ae1`,
packet `a9ea4dbbe3a1948d05d84313608fd96d4ba94f654c478e616ad8a7db4e40ae2e`,
identified the initialization issue. Its separate suggestion to add a readonly
Store was inapplicable: `api/ssh_findings_view.py` already implements the distinct
bounded read-only loader, while writable Store startup should refuse read-only
mounts. Follow-up `hids-copilot-review-c3880aab0ea2455099875a6089db9770`, packet
`491a62865fe7d97ad08604b74bf7aec5241498a2d43348240757242ead1b103f`,
identified orphan public WAL/SHM reuse; refusal checks and preservation tests were
added. Review used no model tools or file changes. No source records, credentials
or private databases were sent.

Run the manifest-verified named tier on an immutable source snapshot:

```sh
python3 -B scripts/ssh_watchpoint_workflow.py offline \
  --expected-manifest MANIFEST_SHA256 --output PRIVATE_OUTPUT
sudo python3 -I -B scripts/ssh_watchpoint_workflow.py filesystem \
  --expected-manifest MANIFEST_SHA256 --output ROOT_PRIVATE_OUTPUT
```

The filesystem tier is fixed to the approved VM. It retains its bounded test image;
it never mounts a user's chosen device or deletes old evidence. No frontend/native
collector inputs changed, so existing verified dependencies/native reports are
reused for packaging. Final candidate packaging/installation evidence follows.

The later [actual boot follow-up](ssh-watchpoint-reboot.md) verifies persistence
and authority expiry after a real boot with a VM-specific fallback. Remaining
gates include arbitrary power loss, unattended/default boot, wider
filesystems/quota variants, sustained workloads, representative sanitized source
samples, hands-on accessibility and fresh-VM release acceptance. This work does
not close those gates or establish continuous-monitoring reliability.

## Final installed receipt

Installed **`0.1.0~dev20261116.37`**, 3,296,586 bytes, SHA-256
`3d91701554d845184e8c0ca0a7aafa1e3d496b868222a0f09f940fc9e3cb1c48`.
VM artifact under `/home/ivy/hids-copilot-build.uwa242qg/development-packages/`;
matching private mode-600 Mac copy:
`/private/tmp/hids-first-build/hids-development_0.1.0~dev20261116.37_arm64.deb`.
Immutable source `hids-src-20261116T125353Z-077850ed73a9`, **545 files**, manifest
`e8190d5624584dc023a3885951a8692cff78cd4e5881fbca4a56aafd2547c1e7`.
This final receipt and current-state handoff postdate the immutable installer;
its packaged guide already describes the staged-recovery behavior.

All nine stages passed in `/opt/hids-watchpoint-finish.oqogfrf5/report.json`:

- Full fourteen-phase workflow: **347 Python / 60 client / 13 HTTPS**, types and
  three frontend builds; `ssh-recovery-final-workflow/run-20261116T021313Z-1526a839c68b/report.json`
  under the VM build base. The **64 SSH tests** include the 30-case corpus and
  initialization exception, crash, contention and orphan-sidecar tests.
- Six browser phases, including existing readability/navigation/setup/search/SSH
  and linked findings: `ssh-recovery-final-browser/run-20261116T021320Z-0c9612459d59/report.json`.
- Named real-filesystem tier:
  `/opt/hids-ssh-recovery-final-filesystem/run-20261116T021336Z-621524d62c79/report.json`.
  Its production-preservation and mount/loop cleanup checks passed; actual private
  image receipt: `/var/tmp/hids-ssh-filesystem.odk9vcew/report.json`.
- Copy-on-write fresh **18** and upgrade **20**:
  `/opt/hids-package-acceptance.2i5w8spf/report.json`,
  `/opt/hids-package-acceptance.e03gceww/report.json`.
- Actual installed status/expiry/restart/preservation **25**:
  `/opt/hids-status-install.k9cr743y/report.json`.
- Actual authenticated HTTPS browser **15** plus eight controller checks:
  `/opt/hids-status-ui.vnnw5xdm/report.json`; ordinary child
  `status-ui.p6i50264/report.json` under the VM build base.

Final Copilot source-only follow-up
`hids-copilot-review-6412b072bf3042b1b25d0aa8781d684d`, packet
`53cfe79b20b8f2ce788b3df220e4b99801cfc7dda3fe4b2f7e54dc137e4aeae9`,
suggested blocking on a competing initializer. The current immediate refusal is
intentional: the existing manual policy preserves pending work for an explicit
retry, the worker is bounded, and the root operation lock/one-shot unit already
serialize normal entry. The contention test proves no new file is created on
refusal. Unbounded waiting or automatic retries would weaken that behavior.
No new concrete defect remains from that review; all model tool/edit counts were
zero. Earlier concrete findings above were fixed and independently exercised.

Independent final **14-check proof** passed:
`/opt/hids-watchpoint-proof.2vmaxa_p/report.json`. Installed **777 regular files
plus one Python symlink** match the staged payload; the builder metric 781 also
includes four Debian metadata files and excludes the symlink. Original 396-file/
policy/source-prefix baseline, six process events, nineteen Audit events and old
rule/evaluation state remain exact. All ten SSH records/nine activations remain,
zero authorized intervals; eight older entries are unevaluated and the two prior
future-interval evaluations/one finding are unchanged. Saved choices stay empty
**v2 revision 26**. No source grant or rule preparation exists; the old worker
configuration is expired. All managed sources, evaluator and viewer are stopped.
No permanent reader groups or temporary browser profiles remain. Desktop now has
`.37`, instructions/checksums and **all fourteen older installers** (fifteen total).
No commit/push, OS logging change, Mac installation/settings change, source
collection or history deletion occurred in this follow-up.
