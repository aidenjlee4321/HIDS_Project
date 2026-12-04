# Installer conflict refusal .90

December 3, 2026, Pacific. After approved checkpoint `e74377d` was pushed and
remotely verified on `extra-development`, a bounded review of existing installer
and dashboard authorization source found installer refusal gaps. These fixes
enforce existing privilege separation and preservation requirements; they add no
source, rule, scope, collection, automatic repair or platform support.

## Reproduced findings and fixes

- Existing `hids-journal` could share the backend or process reader's UID. The
  late configure check covered only backend versus process reader. Preflight now
  rejects all pairwise UID collisions among the three configured service roles,
  before account or filesystem provisioning.
- A non-root service UID with primary GID0 passed the prior role check. Each
  existing role now also requires a nonzero primary GID. Existing nonlogin-shell
  and no-extra-permanent-groups checks remain.
- Dangling unit/drop-in symlinks in `/etc/systemd/system` or `/run/systemd/system`
  appeared absent to `exists()`. Both unit and `.d` paths now also reject symlinks,
  including the context slice. Unknown overrides are not replaced or repaired.
- Invalid retained process metadata was checked after provisioning mutations.
  The same retained-config validation now runs during preflight, with a second
  check before use. The helper uses only the standard library, so standalone
  preinst needs no not-yet-unpacked application imports. Canonical UUID-v4,
  fixed paths, existing field membership and retained limits are preserved.
  This is not newly comprehensive budget/schema validation or automatic recovery.

These are accepted-input and ordering defects reproduced with synthetic metadata,
not an observed VM compromise or demonstrated ordinary-user privilege escalation.
No unsafe account/override state was installed on either retained host.

Corrected unit harness against unchanged .89 reproduced16 failing subcases:
three UID pairs, three GID0 roles, eight dangling override locations and two
invalid configurations. All13 current installer unit tests pass, including six
new test methods and valid/missing-role controls. Tests assert no provisioning
commands/writes after the early configuration refusal. Initial regression-harness
errors and their correction remain private alongside the original failures.

## Restricted second review

Initial Copilot job `hids-copilot-review-06222d02e035438689f31f6b83e28dad`, packet
`dd4266465769018caecde659226b45565ca10b53cfe4d1395e4d7299503e541f`,
used `gpt-6-luna`, one request. It independently identified UID aliases, dangling
overrides and late configuration validation. GID0 was independently reproduced.
Follow-up `hids-copilot-review-81b2cc1af008418cb1f7f1b268d58776`, packet
`b85e1670961feaba8ab2b08d9858f7adde77856aa51a24e30f30c8bf0fca236c`,
used `mai-code-2-flash`, one request, and found no concrete defect in the fixes.
Both used the existing isolated no-tools/no-edits source policy. No credentials,
records or excluded scripts/tests were sent. This is a focused review, not full
application or dependency security clearance; no new dashboard defect was found
in the inspected interfaces.

## Private candidate and independent archive checks

Version **0.1.0~dev20261203.90**, **3,238,004 bytes**, SHA256
`71a43b8af348042439e48739c4716d0d04f820acfcc7b70f30818882e8850282`.
Source `hids-src-20261204T064225Z-bcf0f92c6326`,702 files, manifest
`bf7d004ea42da3e91d6583a4173c75c7e6df9817d5091830baff0a40ebebda1e`;
source archive `769c5d28b71fb52790289136efac78d2504d1666f27a410e0a59658e83c87220`.
Private VM build root: `/home/ivy/hids-context-search-build-20261203`.

Actual archives compared against [.89](licensed-installer89.md): same827 regular
payload files/one symlink, no added/removed paths, unchanged approved MIT LICENSE
and all17 third-party notices. Exactly eight payload paths differ: the installer
helper in three code roots, its entries in two code manifests, journal reader,
BUILD_INPUTS and the updated operator guide. Every new code-manifest entry matches
actual archived bytes; each manifest changes only the installer-helper hash.
Preinst embeds the exact fixed helper. Other control changes are version-only;
postinst/prerm and frontend assets match .89. Process/context binaries are unchanged.

Journal reader SHA256 `65077fcc88cacdb664721161267f08a0933fe593759089c5e0669830019428e5`.
As in .89, `.text` is identical; substituting the one exact source-directory
string and build-ID section makes the entire old/new ELF equal. This retains the
known build-path dependency, not a byte-reproducibility claim. Provenance changes
only package version, source manifest and journal hash. Private `inspection90.json`
and `native-diff90.json` record the checks. The first archive verifier omitted the
two expected manifest updates and refused; that result is retained, then each
changed entry was checked explicitly. The artifact did not change to bypass it.
The private Mac artifact copy independently matches the VM hash.

## Tests actually run and harness correction

- **920 Python tests** and **17 dashboard phases**, including76 client tests,
  13 synthetic HTTPS assertions, type checks and three frontend builds, passed.
  Full Python log `python90.stderr`; dashboard receipt
  `ui90/run-20261204T064326Z-d4e9acb2d996/report.json`, in the private build root.
  The Python log retains a SQLite ResourceWarning; it is not relabelled a clean
  warning-free run. Installer tests perform no database access.
- **Native28 explicitly reused** after builder-required input equality against
  `/home/ivy/hids-reliability-build-20261202-p1/native81/run-20261202T151007Z-e22c38dbbdfc/report.json`.
  Journal reader was freshly compiled with the existing warning/error flags.
- First isolated fresh19 passed, but the upgrade harness asked predecessor .89
  to enforce the new refusals before upgrading it. Controller
  `/opt/hids-repro-install.x6fq2brg/summary.json` retains that failure, with host
  preservation true; failed child `/opt/hids-package-acceptance.9xmob_ec/report.json`.
  The conflict checks now run after the candidate is installed/upgraded.
- The corrected acceptance-only source is
  `hids-src-20261204T064704Z-e8ce4cee5ca5`, manifest
  `662792deac7045e094c7d7b7740a2e0ffb7590382016bc7f62ccf95f51c2467f`,
  archive `ba6e7d644cee5b9dc92eea2bda4fb1cf82fd773a6e6b5b1d4d765226c98fe1fd`.
  Exact two-way comparison found only `tests/integration/development_package_ubuntu.py`
  changed from the artifact source. Product/build/unit-test inputs are unchanged;
  the candidate and prior Python/dashboard/native receipts were reused explicitly.
- **Fresh19 / .89-to-.90 upgrade21** passed under corrected controller
  `/opt/hids-repro-install.9w6ovxsg/summary.json`; receipts
  `/opt/hids-package-acceptance.gud504gi/report.json` and
  `/opt/hids-package-acceptance.ieu581_9/report.json`. Each runs16 conflict cases
  with actual private-root NSS files, links and retained config, and confirms their
  byte preservation. Only this metadata subtest stubs `stopped()` because the
  disposable chroot has no systemd manager; positive preflight before/after fixtures
  must pass. Surrounding dpkg fresh/upgrade/reinstall/crash/downgrade/HTTPS tests
  are unstubbed. These are namespace/component gates, not independent VM or native
  capture/human-browser acceptance.
- **Original final25** passed at `/opt/hids-final60.b2ddi4wm/report.json`:
  exact installed .60, real state/keys, empty v2/revision26 choices, all22 Desktop
  installers, stopped product/test units and absent reusable authority preserved.
  The checker's old browser/load/full-VM receipts remain explicitly historical.

Original .60 and the stopped, retained .87 VM were not upgraded. No new source
activation, policy/trust/credential/Mac-global change, publication or deletion.
Private lab/work outputs are about7.824GiB within12GiB. Existing .60/.85/.87 media
labels and all13 remaining feature gates are preserved. This exact checkpoint
requires its own commit/push approval; e74377d is already approved/pushed/verified.

Final local comparison matched all524 non-Markdown inputs to the corrected
acceptance source in both directions and the guide to the artifact source.
Changed-document links and whitespace checks passed. Weekly usage was32% used
(68% remaining), below the owner's pause threshold of18% remaining. No account
setting changed. The nine-file proposed checkpoint excludes all installers,
private logs, review packets, native records and credentials.
