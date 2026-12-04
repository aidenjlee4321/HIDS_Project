# Compatibility and release decision gates

December3,2026. Planning for D-PLATFORM/D-RELEASE in the
[decision index](next-development-decisions.md); **no new platform commitment,
machine, installation, account permission or release/publication is approved**.

## What is actually supported by evidence now

The [pinned lab recipe](../../packaging/OBSERVATION_LAB.md) targets Ubuntu26.04
ARM64/Python3.14/systemd and an exact separately prepared browser. Its two-host
setup is deliberate: original Linux2 runs guarded copy-on-write installation
tests; the separate2CPU/2GiB/HVF capture VM earlier accepted optional .85, now retains .87, and uses its
explicitly approved GIC workaround. That workaround is lab wiring, not a general
product prerequisite or evidence for other hypervisors/native machines.

`.85` readability/installed-view acceptance ran on kernel7.0.0-43; the later
Ubuntu26.04.1/kernel7.0.0-44 trial added a new controlled quiet case and retained
HTTPS/browser checks. [Exact current recipe evidence](../validation/observation-lab-reproducibility.md).
The earlier full reliability matrix and native/reboot reports keep their original
artifact/environment pins; a quiet new-kernel pass is not a matrix rerun.

Stable `.60`, `.85` artifacts, source/runtime/frontend/browser manifests and
controlled fixtures are reusable inputs. The SSH/source credentials, installed
IDs, real retained history, exact UID numbers, VM UUIDs and ephemeral root view
grants must not be copied to another installation. Source/binary pins establish
identity, not portability or a trusted-host attestation. Two namespace installation
roots share a host OS; they are not two independent clean machines.

## Prepared matrix, not executed results

| Axis | Minimum future cases and required result | Existing evidence / approval boundary |
| --- | --- | --- |
| Clean install | Empty HIDS identity/state, correct dependencies, new IDs, disabled units/no collection; ordinary-browser preparation separate | Fresh18 namespace gates exist. An independent new VM/host is separately scoped, not inferred |
| Upgrade/recovery | Prior IDs/keys/rows/choices exact; interrupted publish/backup, FULL/readonly/unknown version and downgrade refusal | Current upgrade20 and historical fault receipts are pinned; new schema/epoch needs its own gates |
| Kernel/architecture | Build native validators/ABI; real fork/exec/thread-exit; current limits; refused unknown source; reboots preserve data without authority | Existing ARM64 kernels above only. x86_64, other releases/hardware or stronger sources require artifacts and approval |
| Identity/permissions | New per-install account numbers, owned vs other-account/dumpability denial, absent proc source and unconfirmed workers | Use approved fixtures/synthetic denials first. No new capability/group, hidepid/LSM/global trust or logging change to force success |
| Browser/runtime | Exact pinned browser/library and Python3.14 environment; clean profile/leaf trust, sandbox/NoNewPrivileges, missing/changed input refusal | No Firefox/Snap/other-browser or Python-version compatibility follows from the current artifact |
| Lifecycle/context load | Disabled optional work, quiet, rapid exit, burst, exec/credential transition, bounded CPU/I/O pressure, expiry/Stop/failure | Preserve measured best-effort gaps. Declare workloads/attempts, report all refusals; no retry-until-green or raised limits |
| Storage/ledgers | Row/file/free-space/pending/revision/archive/session limits independently; no automatic pruning | Already tested scoped refusals; archive/epoch/export budgets are separate decisions |
| Clock and namespaces | Boot/time-vantage mismatch, suspend/clock-step/ABA vectors, raw precision, unavailable estimates | Pure fixtures first. New real namespace/clock/source experiments need their own controlled scope; no host clock/boot changes here |
| Access and UI | Old/foreign token denial, explicit new scopes, bounded frozen membership, cursor/filter isolation, expiry/logout/late replies | Existing scopes remain approved; bounded D-SEARCH separately passed .87. Further refresh/export/rule views remain gated |
| Human accessibility | Two normal longer-route walkthroughs, personal explanation, keyboard/zoom/focus and agreed assistive technology | Prepared script/automated checks are not completion. Human participation is a separate pending gate |

Run only affected tiers for a change, then one integrated package/installed trial.
Reuse unchanged receipts after exact input checks, with original versions/scopes.
For a new architecture/runtime/source field, compile/offline tests alone are not
actual Ubuntu acceptance. Missing implementation requires an approved contract
before building it; the matrix itself supplies neither permission nor a pass.

## A small next-platform request, if wanted

After the personal portfolio review, the smallest useful portability step is one
independent Ubuntu26.04 ARM64 installation using pinned artifacts and fresh fixture
identities, with install/upgrade, actual owned lifecycle/context, fresh HTTPS,
Stop/expiry and preservation/reboot gates. Present the exact machine/VM, networking,
disk/RAM/CPU/private-output cap, image/dependency source, account/credential handling
and teardown first. Do not create it or enlarge the current VM/Mac/storage budget
from this proposal. x86_64 or another distribution is a separate later choice.

## D-RELEASE: distinguish presentation from a product

Subsequent [read-only .87 attribution observations](../validation/dependency-attribution87.md)
record17 retained third-party notice files and exact metadata hashes. The
[original-code MIT decision](project-license-review.md) is owner-approved/applied;
this partial inventory does not close transitive licensing/security/release gates.

The later [.91 journal build check](../validation/journal-build-paths91.md) proves
byte-identical readers from two source folders/output locations with the same
verified collector inputs/compiler on the existing host; the packaged third build
matches. This removes one known path dependency only. It does not close the
whole-package, other-toolchain/header/library or independent-host release gates.

A subsequent [point-in-time public lookup](../validation/dependency-advisory91.md)
matched14 pinned Python/three non-development npm releases, compared three npm
integrity metadata strings and received no matching OSV advisory IDs for that
query set. The separate positive control returned records. It does not establish
cached-file/package authenticity, transitive/OS/browser/native dependency coverage
or absence of vulnerabilities; those broader review/release gates remain open.

The [December4 release-byte comparison](../validation/dependency-provenance91.md)
adds452 Python wheel-byte matches plus30 separately checked installation metadata
files, three verified npm archives/85 cache files/nine reproducible assets, and
two vendored native source/notice matches at an explicit upstream commit. This
does not authenticate every publisher/signature/build tool or close transitive
Rust/OS/interpreter/browser, vulnerability, human or release acceptance gates.


The portfolio review handoff is ready. Its next human/publishing decisions do not
require more feature work. A public installable product would additionally need:

1. An agreed supported-platform/source/rule matrix and failure/upgrade policy,
   documented incident/recovery limits, and maintained dependency provenance.
   Browser licensing/distribution and update strategy need explicit review; the
   current vendor browser is not bundled in HIDS.
2. Reproducible *procedures* and independently exercised installation/recovery,
   not a claim of byte-identical artifacts. Representative workload measurements
   must precede owner-approved release resource/reliability targets; current
   prototype ceilings are not invented product SLOs.
3. Threat/security review of root coordinators, shared backend UID/service mounts,
   journal-group exposure, leaf trust/browser handling, stores/backups/exports,
   dependency changes and input boundaries. Do not claim protection from fully
   compromised root, comprehensive attack detection or automatic prevention.
4. Actual human/assistive acceptance, clear contribution/AI-assistance claims,
   safe media/artifacts and an approved publication destination. Exact Git
   checkpoint approval does not authorize a merge, release asset, external upload
   or installation promotion.

These are acceptance gates, not promises to build every extra feature or a new
time estimate. No detector/identity/argument/refresh feature is necessary to
reassess the already working portfolio project with its owner.
