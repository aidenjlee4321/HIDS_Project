# SSH watchpoint whole-VM reboot acceptance

This follows installed `.37` [storage recovery acceptance](ssh-watchpoint-recovery.md)
without changing production code, rule meanings, default/manual behavior, scopes,
source data, OS logging policy, boot enablement or retention. The owner has standing
authority for reversible Linux 2 VM work, including the controlled restart.

## Test boundary

`tests/integration/ssh_watchpoint_reboot_ubuntu.py` is a fixed-VM, two-phase test.
Preparation records package/configuration/history/choice hashes, original Audit
policy/source prefixes and the kernel boot ID. Every managed source, evaluator
and viewer must be inactive and not enabled to start at boot. No real source is
started and no product rule authorization is minted.

The ordinary backend identity creates two **separate synthetic** disk states:

- A frozen two-entry binding with one committed evaluation/finding and pending
  work. These constructed records are independent of the real ten SSH entries.
- A schema staging file, interrupted using SIGKILL after checkpoint/fsync and
  immediately before publication. There is no public incomplete database.

Private manifest/fixture directories are retained. A root-owned verified code copy
keeps the fixture worker readable without widening permissions on the original
private source checkout. The copy retains its immutable snapshot basename; the
first attempt refused a differently named copy before creating fixture state or
rebooting. That was a harness correction, not a product recovery failure.

The actual reboot is a separate explicit lab action. Verification first requires
a changed kernel boot ID, stopped services and byte-preserved real state **before
opening a data store or manually provisioning runtime directories**. Boot-created
rule-runtime directory permissions are checked; temporary `/run` preparation,
intent and worker configuration must be absent. Previous-boot preparation and
worker decisions are refused, including a decision with a fresh timeout but the
old boot ID. Calling the actual root evaluation entry with no fresh authority
must fail without creating an intent or changing any real result.

Only after those checks does an explicitly invoked ordinary **fixture** worker
recover the synthetic pending binding and unpublished schema. This is a storage
recovery check, not permission to evaluate old real history across boots. Approved
product retries remain same-boot only. Disk data can survive while evaluation
authority expires; they are deliberately distinct.

## Executed evidence

Test snapshot `hids-src-20261116T130924Z-c2dff4cceb39`, 546 files; manifest
`f0236fd8ba9d8e684b636470c16ec4f3b046498bfda9b41000e2484e4dc64f29`.
Prepared private state: `/opt/hids-ssh-reboot.9f1kkcdn`.
Manifest SHA-256 at preparation:
`6f17d213537a6f385806f7f48dceda171b590ff15ee4f53310220704b8f6cabd`.
The `.37` installer remains the artifact from the earlier evidence record; this
new test/documentation snapshot does not replace or silently rebuild it.

Restricted source-only Copilot review
`hids-copilot-review-9805e89238da4f1488d7b9f94ef8f190`, packet
`d28d5883b09417de5aaa5d3d9358ec8866412130027b3e946ac83b1fa73c6236`,
found no concrete defect in current boot-scoped preparation/intent/worker policy.
No tools, model file changes, real records, credentials or keys were supplied.

The guest `systemctl reboot` attempt stopped responding with inactive display
output; UTM still reported the VM started, while SSH and guest-agent access were
unavailable. UTM Restart returned the VM to its normal GRUB boot screen. After the reset still did not provide a usable default boot, the VM was stopped
and started through UTM. Its existing GRUB Advanced options offered kernels
`7.0.0-43-generic` and `7.0.0-42-generic`; the latter was selected for this one boot.
It showed the existing `dm_crypt_0` disk-unlock prompt. The previously supplied VM
credential unlocked it, and the guest reached its normal login screen and SSH.
Input capture was released. No firmware, persistent boot or kernel settings were
changed; neither kernel was removed or installed.
This is a real guest boot after a virtualization-layer reset, not proof that an
unassisted guest reboot completed successfully. A prior SIGKILL checkpoint plus
this sequence does not simulate arbitrary sudden power loss or all disk-cache behavior. Broader destructive-failure, sustained
resource, representative source, human accessibility and fresh-VM release gates
remain separate. Exact completed results follow.

## Completed post-boot results

**18 checks passed**, `/opt/hids-ssh-reboot.9f1kkcdn/report.json`:

- Actual kernel boot ID changed. All managed sources, evaluator and viewer were
  inactive immediately after boot, before manual cleanup or a data-store open.
- Real source/configuration/key/history hashes, original Audit policy and source
  prefixes, and empty immutable choices matched the durable pre-boot manifest.
- `/run/hids/ssh-rule` was created by normal boot provisioning with the expected
  root/backend-group ownership and mode 750. Prior preparation/intent/worker
  files and source grants were absent.
- The actual validators refused old-boot preparation and an old-boot worker
  decision even with a refreshed timeout. The actual root evaluation entry
  refused absent fresh preparation without creating authority or changing results.
- Both separate synthetic disk states matched their pre-boot hashes before any
  recovery. The ordinary worker retained the committed finding, explicitly
  finished the pending two-entry binding without duplication, and recovered the
  unpublished initialized schema. Integrity checks passed. This did not evaluate
  any real historical SSH or Audit entry and did not restore product authority.
- Real data remained byte-exact after those refusal/fixture-recovery checks, and
  all managed components remained stopped.

The real authenticated HTTPS dashboard then passed **15 browser checks plus eight
controller checks**, `/opt/hids-status-ui.n11d5626/report.json`, ordinary child
`/home/ivy/hids-copilot-build.uwa242qg/status-ui.5p698yq0/report.json`. Existing
process/Audit/SSH history, searching, the exact informational finding source link,
keyboard return, status staleness and logout remained usable. It ended stopped;
the temporary browser profile was removed. Root reopening deliberately refreshed
only its approved dashboard/status metadata and retained prior configuration
archives; it was not source activation or evaluation.

Independent final **11-check proof** passed:
`/opt/hids-ssh-reboot.9f1kkcdn/final-proof.json`. Installed `.37` and its artifact
are unchanged: SHA-256
`3d91701554d845184e8c0ca0a7aafa1e3d496b868222a0f09f940fc9e3cb1c48`,
777 regular payload files plus one Python symlink match the staged package.
Original 396-file/policy/source-prefix baseline, prior keys/source configuration,
choices and real store bytes are preserved. Real data remains ten SSH entries,
nine activations, two prior evaluations/one SSH finding; the eight older SSH
entries remain unevaluated. Six process/nineteen Audit entries and old Audit
finding/evaluation state are unchanged. Saved selection remains empty v2/revision
26. All managed sources/evaluator/viewer are stopped; old runtime rule authority
is absent. All fifteen Desktop installers still match their checksums. A short
VM-specific reboot note was added to Desktop README after retaining its old bytes
as root-private `desktop-readme-before.md` beside the test manifest. No installer
was rebuilt, no history deleted, and no commit/push or Mac setting/install changed.

## Remaining VM boot limitation

The successful observed boot uses **`7.0.0-42-generic`**. Both 42 and 43 image/module
packages are installed/configured; the package audit reported no incomplete
configuration, and both initramfs archives could be listed. That inspection did
not establish the cause of the default 43 entry's unusable console. Do not claim
a proven kernel regression, a missing graphics module, an unattended reboot pass,
or repaired default boot. The one-time fallback and existing disk unlock were
needed for this run; the persistent default was left unchanged. No encryption,
authentication or logging protection was disabled. Linux 2 is operational again
for SSH work and owner login, but that default-boot usability issue remains a
separate VM prerequisite for unattended restart.
