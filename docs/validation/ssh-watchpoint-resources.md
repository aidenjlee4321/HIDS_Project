# SSH watchpoint lifetime limits and installed-worker load

This is the historical `.37` receipt. Current resource tooling targets installed
`.41` and also has a separate [bounded sustained/competing-load tier](ssh-watchpoint-sustained-load.md).
The measurements below retain their original environment, version and scope.

Installed `.37` production code, native inputs, rules, package, real source data
and access policy are unchanged. This adds repeatable synthetic acceptance tests;
there is no new installer or collection/evaluation of real history.

## What ran

`tests/unit/test_ssh_capacity.py` exercises the exact lifetime boundaries using
ordinary private fixture stores:

- 100 matched evaluations produce exactly 100 findings. A new evaluation at the
  cap refuses, retaining prior rows and its frozen pending binding. Exact replay
  at the cap still succeeds without replacing timestamps, IDs or result values.
- 32 completed source/activation bindings retain all prior plans. Binding 33 is
  refused without insertion; an existing binding can still be replayed.

The complete named SSH offline tier passed **66 tests**, including those two new
boundaries: VM build base `/home/ivy/hids-copilot-build.uwa242qg`, report
`ssh-load-offline/run-20261116T235248Z-2b40617c0185/report.json`. Its immutable
snapshot is `hids-src-20261116T235119Z-6295a61ef693`, 549 files, manifest
`9f592aad40e3fe94766c6ddc13dc21119071fbfb59f932bd9fa3b5a3a10720dd`.

`tests/integration/ssh_watchpoint_resources_ubuntu.py` then ran the **installed**
`engine.detection.ssh_worker.main` in 20 isolated transient services, with the same
primary-only backend identity, zero capabilities, NoNewPrivs, hidden production
configuration/stores/runtime, read-only synthetic source, writable fixture-only
derived directory and existing **128 MiB / 120 seconds / eight tasks** limits.
The worker's own isolation checks must pass before any evaluation. Root makes
fresh fixture-only decision files; it does not mint product source or browser
rights. No journal API or authentication attempt is used.

Two 100-entry snapshots were tested, each once initially and nine explicit replays:

- **match:** supported producer/exact synthetic message, yielding 100 informational
  findings. The frozen reader displays the existing maximum 32 in pages of 20/12,
  with truncation and all exact source links valid.
- **max-fields:** large valid entries using full message, cursor and selected field
  lengths, control/quote escaping, maximum numeric emitter IDs and journal clocks.
  Unsupported message grammar yields 100 **unable**, zero findings. This stresses
  large normalization/storage/view representations; it is not a claim to enumerate
  every possible maximum byte combination or authentication-message variant.

Each replay retains the same logical binding/evaluation/finding hash and source
main-file hash. Every reader projection passes integrity, page/response budget and
exact source-link checks. Each completed service has no main PID and unchanged CPU
accounting over a two-second idle observation; it is then explicitly stopped.
RemainAfterExit is used **only by the measurement harness** to retain cgroup
counters after process exit; production unit behavior is unchanged.

## Measured results

Passing workflow:
`/opt/hids-ssh-load2-workflow/run-20261116T235433Z-6d25e3d5418e/report.json`.
Private detailed report: `/opt/hids-ssh-resources.dcqjhfsk/report.json`.
The VM used AArch64, kernel **7.0.0-42-generic**, four online vCPUs,
9,624,208 KiB reported RAM and systemd 259 (259.9-0ubuntu0.1).
The original result is retained as `original-report.json` beside it; environment
metadata was added only after confirming the same boot ID as all 20 decisions.

| Observed metric | match | max-fields |
|---|---:|---:|
| Actual installed-worker invocations | 10 | 10 |
| Initial start-to-completion, seconds | 0.2037 | 0.2844 |
| Nine replay wall-time range, seconds | 0.1135–0.1369 | 0.2091–0.2882 |
| CPU-time range per invocation, seconds | 0.102608–0.121172 | 0.198584–0.273322 |
| Maximum cgroup memory peak, bytes | 18,083,840 | 35,717,120 |
| Largest retained derived fixture store, bytes | 282,624 | 106,496 |
| Main database pages | 69 | 26 |
| Frozen source projection, bytes | 116,685 | 2,925,515 |
| Retained evaluation/finding counts | 100 / 100 | 100 / 0 |
| Displayed findings | 32, explicitly truncated | 0 |

Every run completed below the existing timeout and memory cap; 35,717,120 bytes is
about **34.1 MiB**. At each post-run sample, retained store data plus existing metadata/write
reserves fit within 16 MiB. Runtime admission remained enabled; a separate
transient WAL high-water sampler was not used. The matched first batch reported 10,395,648 accounted write bytes; the
large/unable batch 5,001,216. Replay samples reported zero accounted writes. This
shows why retained size and write accounting are distinct; do not interpret disk
size alone as storage write cost.

Source fixture creation and reader verification occur **outside** the timed
worker. The wall measurement includes transient-service startup, namespace setup,
Python startup, source loading, evaluation, durable storage and worker exit. Source
files were recently generated, and accounted physical reads were zero: these are
warm-cache lab observations, not cold-disk benchmarks. Memory is cgroup peak, not
whole-VM usage or browser memory. The complete named resources tier took 12.042
seconds including fixture setup/verification and the two idle observations.

This is a bounded 20-invocation load/replay campaign for a one-shot manual worker,
not an hours-long continuous-monitoring soak, field-throughput guarantee, stable
cross-machine percentile or approved release-performance threshold. Native journal
collection, live IPC, other sources, dashboard/browser memory and competing host
loads are outside the measurements. Broader sustained resource/release gates stay
open; the existing engineering caps are not redefined by these observations.

## Provenance, isolation and review

Passing resource snapshot `hids-src-20261116T235406Z-5fb9c8fc21ee`, 549 files,
manifest `01d69342ac505e55cbc328862758fdd6afa8975843c81343f565832fedea1230`.
The offline and resource snapshots differ only by an explicit traversal mode on a
synthetic harness directory. The first resource attempt failed before fixture data
creation because umask 077 had narrowed mode 711 to 700. Report
`/opt/hids-ssh-resources.zeoytmam/report.json` confirms cleanup and preserved real
state; the correction changes no production permission or code. All real HIDS
services and fixture transient services ended stopped, real configuration/store/
rule-runtime hashes and original 396-file/Audit policy/source-prefix baseline
matched, and the installed package verified clean.

Restricted source-only Copilot review
`hids-copilot-review-56f719e5c8154591b47e7d43445c9228`, packet
`c8fec5cc5925ae399568808986b87d418e9c503766d5b6973f80fc0df95804fd`,
found no concrete defect in the stated count/replay/reader bounds. No model tools,
file changes, real records, credentials or private databases were delegated.
Actual test evidence and independent preservation checks remain the acceptance.

Repeat on a manifest-verified immutable snapshot using the named scopes:

```sh
python3 -B scripts/ssh_watchpoint_workflow.py offline \
  --expected-manifest MANIFEST_SHA256 --output PRIVATE_OUTPUT
sudo python3 -I -B scripts/ssh_watchpoint_workflow.py resources \
  --expected-manifest MANIFEST_SHA256 --output ROOT_PRIVATE_OUTPUT
```

At this checkpoint the resource tier was fixed to Linux 2 and installed `.37`. It retains bounded
synthetic fixture databases/reports, stops only its generated transient services,
and does not activate product sources or change groups, OS logging, boot policy,
trust, credentials or Mac settings. Neither old evidence nor product history is
deleted. The existing default-boot limitation is unchanged; see
[actual boot evidence](ssh-watchpoint-reboot.md).

## Independent final preservation

Final **12-check proof** passed:
`/opt/hids-ssh-resources.dcqjhfsk/final-proof.json`. The original 396-file/Audit
policy/source-prefix baseline and old source configuration, keys, immutable choices
and store bytes match the earlier boot manifest. All 777 regular installed payload
files plus one Python symlink match the staged `.37` package; the installer SHA-256
is still `3d91701554d845184e8c0ca0a7aafa1e3d496b868222a0f09f940fc9e3cb1c48`.
All fifteen Desktop installers retain valid checksums. Saved choices remain empty
v2/revision 26; no source grant or rule preparation/intent/worker authority exists.
Product and transient test units are stopped, and no permanent reader groups were
added. The real ten SSH entries, two prior evaluations/one informational finding,
eight older unevaluated entries and all older process/Audit state remain unchanged.
No commit/push, OS setting change, new installer, history deletion or Mac system
change occurred. Current checkout adds tests/verification documentation only.
