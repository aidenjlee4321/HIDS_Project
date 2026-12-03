# R-04 test environment decision

December 1, 2026 (Pacific). **Owner approved this exact proposal** by answering
yes to the separate UTM VM request. The approved experiment is complete; see
[actual checks, intermediate failure and final cleanup](../validation/process-context-native-vm-acceptance.md).

## Recommendation and reason

Create one separate, hardware-accelerated ARM64 Ubuntu test VM in the existing
UTM installation on the Mac, using the already verified cached Ubuntu image.
Keep the approved R-04 data, privileges, deadlines and resource ceilings unchanged.
Do not activate context against the original Linux 2 workload or replace its `.60`
installation.

The latest candidate `.75` passed native/dashboard workflows and isolated fresh
installation/upgrade checks, but the software-emulated nested guest failed the
actual positive-sample gate: one admitted request, zero committed results,
`supervision_target_exceeded`, followed by confirmed optional/core closure.
[Exact receipts and earlier attempts](../validation/process-context-foundation.md).
Preparing a native parent before collection, holding the new child stable,
prioritizing timed IPC and reducing repeated validation work did not resolve the
failure. There is no `/dev/kvm` in the current outer or inner guest. This makes
emulation overhead a plausible contributor, **not an established sole cause or
proof that this implementation will pass on faster hardware**.

Read-only Mac checks found hardware virtualization support and approximately
127 GiB free on the project volume. At proposal time UTM listed only Linux 2 and
no additional VM had been created. The owner's subsequent approval covered the
specific Mac-side creation and test scope below. The new VM is now powered off
and retained; Linux 2 and installed `.60` remain preserved.

## Exact requested scope

- Create/register a new UTM VM named **HIDS Context Acceptance**, with its bundle
  under `/Users/aidenlee/Documents/ChatGPT/HIDS Project/lab-vms/` (outside the Git
  repository). Use two virtual CPUs, at most 2 GiB RAM and an 8 GiB virtual disk.
  Refuse setup if hardware acceleration is unavailable; do not substitute another
  software-emulated run or change the sampling ceilings.
- Reuse the cached Ubuntu ARM64 image only after verifying SHA-256
  `cf3b8472b84e7de37cdc2d2e9a9bf82b3edf0ab97113a1422eff048f26688e2f`.
  Allow private fixture disks, seed/input media, logs and temporary SSH fixture
  keys for this VM, with a 12 GiB total output ceiling checked during setup/run.
  Refuse further writes at the test ceiling; do not delete unrelated files to
  create space. No new Mac software installation is proposed.
- Use a fresh fixture identity and pinned SSH host key. Keep fixture credentials
  private with the lab files; do not modify the owner's existing SSH/keychain or
  Git credentials. Disable shared folders, clipboard, USB passthrough and desktop
  input capture. Use the existing supported NAT network, with no LAN-facing
  product listener. Check the installed UTM configuration before first boot.
- Install only the pinned development artifact inside the fresh guest. Run the
  existing dual-consent, zero-capability native-child capture, role/resource,
  optional-reader failure, core-continuation, frozen HTTPS view, fresh-consent
  restart and guest-only reboot/preservation gates. Change fixture identity/access
  wiring as necessary; do not waive or relabel a failed gate.
- Preserve Linux 2's installed `.60`, real stores, choices, keys, logging policy
  and all 22 Desktop installers. Pin that baseline before work and independently
  verify it afterward. Do not reboot or stop the original VM for this experiment.
- Power off the new VM after the experiment, remove only its own temporary grants
  and connections, retain receipts and the VM bundle, and request approval before
  deleting the retained VM. Do not commit or push.

The implementation and controlled disposable-guest collection contract is already
approved. This request concerns creating/running the additional VM and its private
fixture credentials on the Mac; it grants no new product collection, fields,
privileges, access, rules or release acceptance. If a native trial also exceeds
the existing limits, diagnose that result before proposing a budget/design change.

## Other choices

An original-Linux-2 native trial would require separate permission to activate new
context against that workload and a concrete isolation/preservation review. It is
not implicitly authorized by this proposal. Increasing the 20 ms sampling window,
50 ms supervision target or optional 50-percent CPU ceiling would change the
accepted initial profile; no such change is proposed or implemented. Repeating
the same failing emulated trial is not additional acceptance evidence.
