# Reproducing the bounded observation demonstration

December 3, 2026. This is the **Ubuntu 26.04 ARM64 lab** recipe for optional `.85`,
not a portable release, production installer or authorization to monitor another
machine. Original Linux 2 stays on `.60`; its records, keys, saved choices and
22 installers are excluded from the controlled fixture demonstration.

## What is reproducible

The [scenario pack](observation-scenarios.json) names three disposable-guest cases:
synthetic UI/unknown states, one quiet controlled future interval and frozen retained
views. It separately records the existing fresh-install/upgrade namespace driver
and its **original Linux 2 host guard**. These exercise
existing fields, consent, bounds and access. No scenario creates a process entity,
infers activity wall time, evaluates a new detector or starts collection on boot.

`observation_lab.py` prepares a **private casebook of exact input hashes and argv
arrays** and verifies it again before use. It never connects to a VM, executes a
case, installs a package, starts a source, changes permissions on existing files
or uses Git. It requires guest `/usr/bin/dpkg-deb` to read the pinned package's
embedded build metadata within a 20-second/64-MiB/4096-member inspection bound; no member is
extracted to the filesystem and no maintainer script runs. The supplied provenance
must equal that embedded copy. A generated/verified casebook is not a test pass. A coherent modified
plan is not an authenticated artifact: retain the independently supplied SHA-256
pins and trust the reviewed tool and staged source, not a downloaded plan alone.

## Prerequisites and boundaries

- Use only the approved **HIDS Context Acceptance** guest for generated cases, UUID
  `d09c0455-4680-43b2-8ce3-89606ad4673c`, and matching root-owned
  `/etc/hids-lab-fixture-id`. Refuse original Linux 2 UUID
  `46330e53-4a53-4a94-b9d4-0adefd192ab7` and any mismatch. Different hardware,
  platform or real workload needs its own decision/evidence; changing a UUID is
  not a portability test. Keep two CPUs/2 GiB/HVF/approved `kernel-irqchip=off`,
  eight-GiB disk, loopback SSH, no shares/clipboard/display/USB and the 12-GiB
  private Mac-output ceiling. Reuse its private pinned SSH credentials; no SSH
  configuration, keychain changes or Mac software installation is part of this recipe.
  The separate fresh-install/upgrade driver intentionally runs only on original
  Linux2, with package writes isolated inside its existing copy-on-write namespace.
  Do not weaken either UUID guard or run these installation gates in the capture guest.
- Root is needed for the existing isolated installation/controlled-source/view
  drivers. Their browser and fixture children remain ordinary zero-capability
  users. Review and hash-pin source before root stages independent regular copies
  under `/opt/hids-ce3a-lab`; root-owned ancestors/files must have no group/world
  write access. Keep the exact source snapshot basename and verify its complete
  inventory using `scripts/dev.py` before importing/executing it. Do not execute a
  writable shared checkout as root.
- Guest system prerequisites: Python **3.14**, systemd, dpkg/apt, util-linux
  (`unshare`, `setpriv`, `mount`), iproute2, sudo, passwd, OpenSSL, libnss3-tools,
  AppArmor tools, proc connector availability and cgroup v2. A controlled positive
  sample requires ordinary procfs access to the owned test process. Missing
  dependencies fail the relevant gate; this tool does not install them or waive it.
- Installed package must be `.85` with clean `dpkg --verify hids-development`.
  All core, optional and viewer units must be inactive before a case. Never replace
  `.60` on original Linux 2. Package dependency declarations and exact vendored
  runtime hashes/versions are in `/usr/share/doc/hids-development/BUILD_INPUTS.json`;
  the pinned `api/requirements-pilot.txt`, frontend lock and browser manifest are
  additional inputs. This pins dependencies; it does not promise byte-identical
  rebuilds or freeze the entire Ubuntu OS. Record the running kernel/OS/tools.
- The existing ordinary sandboxed Chromium and private Playwright Python tree
  must already be prepared in the acceptance guest. Browser bytes/modes are pinned
  by `packaging/browser-inputs.json`; do not substitute a root browser, disable its
  sandbox/TLS checks, trust a new system-wide CA, or copy production browser profiles.
  Fresh grants/public leaf trust go over private stdin into isolated temporary
  profiles; credentials never enter a casebook.
- Compile only the reviewed `collector/research/context_reliability_fixture.cpp`
  with the existing Ubuntu C++20 compiler; pin the resulting binary digest. Root
  stages it as `/opt/hids-reliability-owned-<32 lowercase hex digits>`, regular,
  independent, root-owned mode0755. The actual driver checks that path/hash/mode
  and drops all capabilities for fixture children. Its private eight-MiB I/O file
  is fixture output, not a HIDS store. Retain existing fixture binaries/receipts.

The capture guest does not need a compiler installed. On the existing ordinary
Linux2 build account, verify the source snapshot, then use the existing compiler:

```sh
/usr/bin/c++ -std=c++20 -O2 -Wall -Wextra -Wpedantic -Werror \
  "$LAB_SOURCE/collector/research/context_reliability_fixture.cpp" \
  -o "$NEW_PRIVATE_BUILD/fixture"
sha256sum "$LAB_SOURCE/collector/research/context_reliability_fixture.cpp" \
  "$NEW_PRIVATE_BUILD/fixture"
```

`NEW_PRIVATE_BUILD` must be a fresh private directory outside the snapshot, and
the output must not already exist. Record the compiler version and both hashes.
Transfer only this verified fixture through the existing pinned connection and
root-stage a new independent guest copy at the approved `/opt` fixture path;
never copy original HIDS data/keys/choices. Check its bytes/ownership/mode before
collection. This is a two-host builder/lab procedure, not a guest compiler install.

## Pin the artifact and source

Accepted `.85` artifact SHA-256:
`dff41ea2cc28dd640884cf795e4e34ebc139bedd964868495740b96c55c08323`.
Its artifact-source snapshot is `hids-src-20261203T075441Z-c4a973e46ae0`, manifest
`7b7b60891825c7a06a83f44336abcd6de682844f6d349c27fe2bf79af0c90acb`.
Previous `.84` SHA-256:
`f55632f9e40f64d11ea85be987b1268bb53a4e4307d024dd1a0836edf6f5be9b`.
Artifacts stay private and are not shipped in Git. Obtain them from the already
verified private build outputs; a missing artifact is not permission to download
an unrelated binary or use a different version under the same evidence label.

Create a new immutable source snapshot containing this workflow with
`scripts/dev.py snapshot`, using the existing private state override outside the
checkout. Transfer only that snapshot using the existing pinned VM access path;
never copy Linux 2's databases, keys, saved choices or browser profile. The workflow
source can contain new lab tooling/documentation; its product inputs must match
the accepted artifact source in both directions. A new/deleted product input
refuses casebook creation and requires a new built/tested artifact.

Inside the approved guest, substitute **absolute verified paths** below. These
variables describe private lab inputs, not product settings. `LAB_SOURCE_SHA`
must be the separately recorded new snapshot digest, not a hash taken from a
possibly modified source at execution time. The existing extracted compiled
asset directories must match the installed accepted package; assert that equality
before using them for synthetic cases. No source build is run by this command.

```sh
/usr/bin/python3 -I -B "$LAB_SOURCE/packaging/observation_lab.py" prepare \
  --source "$LAB_SOURCE" --manifest "$LAB_SOURCE_SHA" \
  --artifact-source "$ARTIFACT_SOURCE" \
  --artifact-manifest 7b7b60891825c7a06a83f44336abcd6de682844f6d349c27fe2bf79af0c90acb \
  --package "$PACKAGE85" \
  --package-sha dff41ea2cc28dd640884cf795e4e34ebc139bedd964868495740b96c55c08323 \
  --version '0.1.0~dev20261203.85' \
  --previous "$PACKAGE84" \
  --previous-sha f55632f9e40f64d11ea85be987b1268bb53a4e4307d024dd1a0836edf6f5be9b \
  --provenance /usr/share/doc/hids-development/BUILD_INPUTS.json \
  --fixture "$FIXTURE" --fixture-sha "$FIXTURE_SHA" \
  --assets "$ASSETS" --setup-assets "$SETUP_ASSETS" \
  --output "$NEW_PRIVATE_OUTPUT"
```

The output parent must be owned by the invoking user with mode0700. The new output
must not exist and must be outside either source tree; no overwrite/permission
repair occurs. Retain partial attempts. Record the returned plan path and digest
independently, then verify with the same staged tool:

```sh
/usr/bin/python3 -I -B "$LAB_SOURCE/packaging/observation_lab.py" verify \
  --plan "$PLAN" --sha256 "$PLAN_SHA"
```

Verification rereads the source inventories, artifacts, fixture, build provenance,
worker, tool/pack and exact asset inventory and regenerates argv arrays. Added,
missing or changed inputs refuse. Plan/provenance values are metadata; the pinned
artifact, clean installed-payload check and independent driver receipts remain
necessary. No security or portability attestation follows from hashes alone.

## Exercise one named case at a time

After the UUID/marker, root staging, package cleanliness and stopped-state checks,
use the named case's **argv array** as an argument list to the existing driver;
do not use `eval` or join values into a shell command. Keep root stdout/stderr and
the driver's report in a new mode0700 directory under `/opt/hids-ce3a-receipts`.
Use the existing bounded transient-service launcher (memory1GiB/tasks256, at most
1500seconds for the nine browser phases); capture exit status and report path.
Do not start the next case while a source/viewer is active or cleanup is unknown.

1. **Separate fresh-install / upgrade gates, original Linux2 only:**
   `development_package_ubuntu.py` creates private
   PID/mount/network namespaces and a copy-on-write root, including its own empty
   HIDS paths. It does not install the candidate on the running host. Require
   18/20 checks respectively, zero exit and `host_state_preserved: true`.
   Stage the same verified source and pinned `.85`/`.84` packages in a new
   root-private test directory on Linux2 using the existing pinned connection.
   Run `python3 -I -B <staged-driver> --package <package85> --sha256
   <package85-sha>` for fresh acceptance. For upgrade use `--package <package84>
   --sha256 <package84-sha> --upgrade-package <package85> --upgrade-sha256
   <package85-sha>`. These are separate platform-pinned gates, **not generated
   capture-guest argv cases**. No context activation is permitted on original Linux2.
2. **quiet:** deliberate optional **future-interval collection in this isolated
   guest only**. It uses existing dual consent, a single held owned target,
   existing proc lifecycle and executable/numeric-UID fields, then confirmed Stop.
   The casebook always includes `--scenario quiet`; omitting that option from the
   underlying driver runs the full matrix and is not this small recipe. Require
   the positive owned executable sample, lifecycle actions, preservation and
   removed authority. Record unavailable outcomes/counts rather than inventing
   complete coverage. Each run retains data and an immutable choice revision;
   repetition consumes finite headroom. There is no retry loop or resampling of
   an old event.
3. **retained:** requires a previously saved controlled fork/sample in the
   bounded last-two-interval snapshot. It performs no collection and no live PID
   lookup. Require both real HTTPS browser views, ten outer preservation checks,
   keyboard/Back/logout and enlarged-layout assertions. If its controlled sample
   is outside this view, retain that failure; do not widen history or edit rows.
4. **synthetic:** nine fixture-only browser phases include absent/mismatched
   requests, missing fields, unavailable context, hostile bytes and late logout
   responses. Require zero phase exits and four preservation checks. A prior
   receipt may be explicitly reused only when relevant source/asset inputs match;
   keep it labelled synthetic and do not count it as new live collection.

## Failures and cleanup

For private portfolio captures, the current search-media worker requires an
explicit `--package-version`. Its label does not authenticate the assets: the
outer root controller must verify installed package bytes and compare every
copied asset with that verified installation. Preserve the source/asset/image
digests and captions in the private media manifest. Keep historical `.85`/`.87`
figures labelled with their original versions; new fictional screenshots do not
prove native collection, authentication or a human walkthrough.

- Integrity, drift or unsafe path: retain the attempt, correct canonical inputs
  and create a new snapshot/casebook. Do not edit the immutable source or approve
  a failing artifact by recomputing its expected pin.
- Missing source mechanism/access, an unavailable field or sampling time/resource
  refusal is evidence, not a reason to change logging/PAM/Audit rules, grant new
  capabilities, extend deadlines or claim an executable actor. Diagnose a bounded
  failed run; do not automatically rerun until a positive sample appears.
- Store/headroom refusal happens before the scenario starts. Keep the failed
  receipt and old data. Never prune history, increase limits or reuse another
  installation identity to force a pass. Read-only/synthetic work can continue.
  The current reliability runner checks both its row planning reserve and the
  independent database page budget. A 16 MiB page limit may be reached before
  10,000 rows; the 64 MiB store-directory/WAL allowance is a different limit.
  Its report includes aggregate page counts and refuses an already exhausted
  budget before creating workloads or authorizing collection. Positive headroom
  is not a prediction that every selected workload will fit. This runner change
  does not update old pinned casebooks/artifacts or authorize an archive/reset.
- apt lock: inspect the existing updater and wait within a declared bound. Do not
  kill it, disable automatic updates or imply installation passed before unpack.
- Driver error/interruption: preserve root logs, inspect source/viewer units and
  authority; use the existing root HIDS Stop operation if needed. Require confirmed
  Stop and removal of grants/sockets/mounts before continuing. An unknown or
  surviving worker is a failed cleanup, not a completed demo.

Final checks: exact `.85` package; all sources/viewer inactive; no reusable process
START/context grants, one-use markers or optional viewer mounts; prior data/keys/
choices and OS logging/PAM policy preserved (only explicitly added controlled
interval/choice/view records are expected). Independently recheck original `.60`
and all22 installers, orderly power off only the isolated VM, retain it and its
private receipts, and verify private outputs remain under12GiB. No deletion,
original promotion, Git publication or Mac-global change is included.

The [execution record](../docs/validation/observation-lab-reproducibility.md) pins
actual source/environment/results and explicitly reused receipts. Human rehearsal,
screen readers, other architectures/distributions and production readiness remain
separate gates.
