# R-04 controlled native-VM acceptance

December 1, 2026 (Pacific). **The approved context foundation passed its bounded
controlled-guest acceptance.** This closes the failed nested-emulator gate in
[the chronological implementation record](process-context-foundation.md); those
failed receipts remain failed. It does not authorize original Linux 2 context
activation, wider fields/privileges, graph/rule semantics, installation over its
stable `.60`, or Git publication.

The owner answered yes to the exact
[separate test-VM request](../implementation/process-context-test-environment-review.md).
That approval covered this VM, its private fixture credentials/files and testing;
no additional Mac software, global settings or existing credentials were changed.

## Exact candidate and environment

- Candidate `0.1.0~dev20261201.75`, ARM64, 3,221,058 bytes; SHA-256
  `ccadc87940e69f7ba7aa87dcecea31f880a2c0b9b2d8f03786c0ba198841f35a`.
- Artifact source `hids-src-20261202T051932Z-bea7e33b5434`, manifest
  `8b89e0fb31ca0a737f8ab82277542b240f292da064bcfabb516d776523c747a2`.
- Test source `hids-src-20261202T053823Z-82deb53fa6f7`, manifest
  `1cbdff5a8fced00b56bd3995e9903663f3d0eb5228fe4a35e2a3f5956da32b25`.
  Compared with the artifact source, only manifest bookkeeping and the older M1
  test's umask cleanup differ; all runtime/build inputs are identical.
- Cached Ubuntu image SHA-256
  `cf3b8472b84e7de37cdc2d2e9a9bf82b3edf0ab97113a1422eff048f26688e2f`,
  verified before transfer and again on the Mac. Its new standalone QCOW2 disk
  was checked as 8 GiB virtual size with no backing file. It has no original VM
  data, identities or credentials.
- Separate **HIDS Context Acceptance** UTM VM, two virtual CPUs / 2,048 MiB RAM,
  Ubuntu kernel `7.0.0-43-generic`. Actual launch arguments verified `-accel hvf`,
  `-cpu host` and two CPUs. The final VM also uses the compatibility setting
  `kernel-irqchip=off`, explained below; CPU execution remains hardware accelerated.
- No display, USB passthrough, shared folders or clipboard integration. The only
  SSH forward binds Mac loopback. Each SSH operation checks the fresh pinned host
  key, exact DMI fixture identity and root-private seed marker, refusing Linux 2's
  identity. No key-scan/trust fallback or original credential reuse was used.

No product budget was enlarged: 20-ms between-operation sampling window, 50-ms
supervision target, 250-ms age, one attempt, 32 pending / 32 requests per second,
128-MiB / eight-task / 50-percent optional slice, and the approved IPC/store/view
bounds all remain. This does not claim hard syscall or COMMIT cancellation.

## Observed passes

The first native context trial passed **42 checks** at guest
`/opt/hids-context-guest.6v5dm1yt/report.json`. After the per-VM reboot workaround,
the complete trial passed **42 checks again** at guest
`/opt/hids-context-guest.s318aiz5/report.json`. The latter is the final configuration.

The existing source-controlled worker is
`tests/integration/context_ubuntu_guest.py`, with its hash-pinned native fixture
`tests/integration/context_owned_fixture.cpp`. It exercised:

- Default-off behavior, explicit separate context and Start confirmations, fresh
  scope, actual zero-capability reader/backend and native parent, and the real
  cgroup CPU/memory/task settings.
- One future controlled child after matching lifecycle initialization, positive
  sampled executable/numeric UIDs, exact request provenance and unverified
  historical association. Exec follows the committed fork observation; lifecycle
  fork/exec/exit delivery remains intact.
- Durable retention, confirmed Stop closing workers/grants/endpoints, revoked
  one-use markers and values retained after Stop.
- Old-token denial, a fresh exclusive context scope, actual frozen HTTPS
  list/detail, unverified observation semantics, logout revocation and mount /
  authority cleanup. The separately pinned synthetic sandboxed-browser suite
  exercises the context UI; this trial does not claim a human browser review.
- Actual filesystem isolation in all three directions: legacy process and SSH
  backends cannot open the context store; the context backend cannot open the
  unrelated lifecycle store.
- Fresh generation, intentional reader crash, optional-path disablement without
  automatic restart, continued owned-child lifecycle delivery, no revived lookup,
  confirmed core Stop, then ordinary Start without reused context consent.
- Unchanged guest logging/PAM policy, exact package files, fixture exit and all
  core/optional workers inactive at completion.

Final observed slice peak was **12,152,832 bytes**, with no memory maximum/OOM
events. Actual CPU quota was `5000 10000`. The terminal diagnostic record had 38
admitted / 38 committed / zero duplicate or rate/queue rejection outcomes and one
failed diagnostic already present at the first normal Stop, before the deliberate
reader-fault part of the test. Do not attribute it to that later injected crash or
describe the interval as failure-free/lossless. Revoking authority before worker
termination can enter the backend's refusal path; that alone does not prove an
uncommitted sample was lost. This is a bounded controlled observation, not a
sustained benchmark or lossless whole-host claim.

The new VM also passed the normal first-install/lifecycle/HTTPS/sandboxed-browser
checks. An assisted cold-start follow-up passed 29 applicable data/configuration /
stopped-state checks after the initial reboot problem. That assisted restart was
explicitly **not** accepted as an unassisted reboot. The final workaround then
passed **two consecutive unassisted guest reboots**, returning in 18.768 and
18.765 seconds, with exact retained `/etc/hids` and `/var/lib/hids` file hashes
(excluding transient SQLite SHM), package/IDs/keys/choices preserved, all managed
units inactive and no context grants, endpoints or next-start intent.

The ordinary-user **861 Python**, **319 native sampler** and **1,883 cross-language**
cases, HTTPS/client/build workflows, isolated fresh18/upgrade20, real storage
refusal/FULL/crash and earlier eight-phase synthetic browser receipts remain
pinned in the chronological record. They are separate scopes, not all native-VM
checks or additional real workload tests. Runtime corrections were reviewed with
the restricted selected-source, tool-disabled Copilot workflow; no new runtime
correction was needed in this native-VM continuation.

## Reboot failure, diagnosis and correction

The first ordinary reboot reset the new VM but did not return over pinned SSH
within 180 seconds. Its QEMU log recorded `guest-reset`; the failed result is
retained as `failed-fresh-reboot.json` with a private QEMU log copy. Product units
were confirmed stopped before that request. A cold restart of only this lab VM
recovered access and verified all retained product state unchanged. No original
VM reboot or UEFI-variable reset was performed.

UTM's [Ubuntu/multicore reboot report #8009](https://github.com/utmapp/UTM/issues/8009)
matches the installed 5.0.8 build and symptoms, and documents the per-VM
`kernel-irqchip=off` workaround. The
[upstream fork correction](https://github.com/utmapp/qemu/pull/10) addresses virtual
interrupt-controller state across reset. This supported testing a compatibility
setting; it did not establish that every similar failure has that cause.

After orderly poweroff, only the new bundle's `QEMU.MachinePropertyOverride`
changed. Its old configuration was retained; the supported UTM reload operation
loaded the new setting. Actual launch arguments confirmed both that setting and
HVF. The new VM's data/keys/choices matched before another complete context trial
and the two unassisted reboots. UTM itself, Mac global settings, the original
VM configuration and guest logging/kernel policy were not changed. The failed
earlier result is not relabelled passed.

## Private receipts, cleanup and original preservation

Private Mac lab root:
`/Users/aidenlee/Documents/ChatGPT/HIDS Project/lab-vms/`.
Key receipts there are `prepare.json`, `hardware-final.json`,
`context-before-irq-workaround.json`, `context-final.json`, `acceptance.json`,
`failed-fresh-reboot.json`, `fresh-after-assisted-boot.json`, `privacy.json` and
the retained configuration/console/controller logs. No native rows, session tokens
or fixture key material are included in this repository document.

The final controller passed all **six** checks, including the final 42-check
trial, both unassisted reboots, orderly final poweroff, preserved VM restrictions
and the storage ceiling. The new VM is stopped and retained at the approved
bundle path; Linux 2 remains running with its HIDS sources/viewer stopped.
Private test files total approximately **4.50 GiB**, below the approved 12-GiB
ceiling. No retained VM or user file was deleted.

The lab folder is outside the canonical HIDS repository. A read-only check found
an enclosing home-directory Git repository, so an ignore-all rule was added inside
the newly created private lab folder. No lab file was tracked; fixture keys and
the disk were verified ignored. Directory/key permissions were checked as 0700 /
0600. No Git index, commit, branch, remote or push was changed by these safeguards.

Original preservation passed **25 checks** before and after this experiment:
`/opt/hids-final60.ejmiqttf/report.json` and
`/opt/hids-final60.ivn05v4i/report.json`. Installed `.60` retains its exact 789
regular files / one symlink; original six process / 19 Audit / ten SSH records,
nine SSH activations, two evaluations / one finding, zero authority, original
IDs/keys, empty v2 revision-26 choices and all 22 Desktop installers remain intact.
The accepted Audit archive/live-prefix guards passed. Original UTM hardware and
network fields were re-read unchanged, and Linux 2 was not rebooted or stopped.

## Scope closed and next boundary

The approved R-04 foundation is now accepted for this controlled Ubuntu ARM64
development build. Installed demonstration build `.60` remains the original
baseline. Work is uncommitted on `extra-development`; no publication follows.
Representative cross-account workloads, long-duration/release acceptance, human
or assistive-technology testing and broader distribution remain separate gates.
CE-3 timeline/relationship semantics and any composed access scope need their own
review; this result adds no event-time executable/user attribution or entity ID.
