# Journal reader build-folder independence .91

December 3, 2026, Pacific. After owner-approved installer checkpoint `6449a90`
was committed, pushed and remotely verified on extra-development, the known
absolute-source-path dependency in .89/.90 was addressed within existing build
tooling. This changes no C++ source, runtime path, event/rule/store contract,
account privilege, API scope or collection consent. Original .60 and isolated .87
remain installed as before; .91 is a private verification candidate only.

## Change and repeatable check

The previous journal compilation supplied absolute source/include paths, embedding
one source directory in a library diagnostic and consequently changing the GNU
build ID. The retained .89/.90 ELF comparison demonstrated that difference; old
artifacts and receipts are unchanged. The builder now uses the same C++20, -O2,
warning/error flags, source order and libsystemd link, with source-relative paths
and an explicit verified source-root working directory. The separately selected
output remains absolute and an existing output/link is refused.

[Developer-only instructions](../../packaging/JOURNAL_BUILD_CHECK.md) and
[named offline scope](../../tests/integration/development_journal_build_paths.py)
verify both immutable sources and their entire collector inventories before
compilation and after the checks. No service is started or live journal opened.
The production reader is invoked only with --help; native contract/runtime tests
use committed fictional records and doubles.

Eight phases passed: two production builds from different source folders and
output locations, two help probes, native journal link/test and runtime link/test.
The contract program passed35 vectors plus its filter/normalization/authorization/
pending/cursor/transport checks; the runtime program passed lifecycle, denial,
boundary, cancellation, revocation, empty/restart/rotation, lost-ACK and slow-peer
checks. These are fresh offline native results, not live source acceptance.

All63 collector inputs matched. Comparison source
`hids-src-20261204T064225Z-bcf0f92c6326`, manifest
`bf7d004ea42da3e91d6583a4173c75c7e6df9817d5091830baff0a40ebebda1e`.
Both whole579,960-byte readers have SHA256
`1c8c84e9346b69e030c85f82a9b87a241118474fa4802590b83283451586b42b`
and contain neither absolute source directory. Compiler
`/usr/bin/aarch64-linux-gnu-g++-15`, Ubuntu15.2.0-16ubuntu1, SHA256
`1b6148236631210472bf87126432464b8c694acd02fb27e11eb8c607820fc817`.
This establishes the pinned same-host comparison, not whole-package,
cross-toolchain/header/library or general-platform reproducibility.

Private VM root `/home/ivy/hids-context-search-build-20261203`; exact scope receipt
`journalpaths91/run-20261204T071818Z-dfa05d1fc15f/report.json`, comparison.json and
phase logs alongside it. Three additional negative checks passed: same source
folder refused, wrong comparison manifest refused before output creation, and an
existing compiled output refused with its hash preserved (`refusals91.json`).

## Private artifact and independent archive comparison

Version **0.1.0~dev20261203.91**, **3,237,856 bytes**, SHA256
`c5dd4064deee5fb70e76fcbadb86722a6aaf64385c03bda421c2f795e1a7e62b`.
Source `hids-src-20261204T071652Z-11a6f8ceb90d`,705 files, manifest
`560376067b816c98e7eba4535417d36fe43094dd20db4b29109049e3ae7b84f0`;
source archive `3b5642b0813ab98b6762a35c68731bb049183228aad65dd6013b1f7934b5289e`.

Actual data/control archives were compared with [.90](installer-preflight90.md).
Same827 regular payload files/one symlink, no path additions/removals. Only journal
reader and BUILD_INPUTS bytes change; every other payload type, mode, owner/group,
file or link target is identical, including frontend/application/installer code,
code manifests, embedded guide, approved MIT LICENSE and all17 third-party notices.
Control/preinst differences are version-only. Provenance changes only version,
source manifest and journal hash. The packaged reader is byte-identical to both
independent test builds, establishing a third matching compilation. Private
inspection91.json records the comparison; the private Mac artifact hash also matches.

## Package checks and preservation

- **920 Python tests /17 dashboard phases** passed, including76 client tests,
  13 synthetic HTTPS assertions, type checking and three frontend builds.
  Full log `python91.stderr`; UI receipt
  `ui91/run-20261204T071807Z-884d44e0896e/report.json` in the private VM root.
- **Process/context native28 explicitly reused** after the builder's required
  source/test equality against
  `/home/ivy/hids-reliability-build-20261202-p1/native81/run-20261202T151007Z-e22c38dbbdfc/report.json`.
  These are separate from the newly run journal native phases above.
- **Fresh19 / .90-to-.91 upgrade21** passed with host preservation true at
  `/opt/hids-repro-install.mgaaiw1c/summary.json`; child receipts
  `/opt/hids-package-acceptance.61373154/report.json` and
  `/opt/hids-package-acceptance.m7174ccg/report.json`. The unchanged acceptance
  harness includes16 metadata-conflict cases per root. That subtest alone stubs
  stopped() in the chroot with no systemd manager; surrounding dpkg/HTTPS/reinstall/
  crash/revocation/downgrade gates are unstubbed. This is copy-on-write namespace
  acceptance, not installation on an independent machine or a new human trial.
- **Original final25** passed at `/opt/hids-final60.n8cv99gu/report.json`, preserving
  exact .60, real state/keys, empty v2/revision26 choices, all22 Desktop installers,
  stopped product/test units and no reusable authority. Old browser/load/full-VM
  receipts used by that checker remain historical, not newly executed tests.

Copilot job `hids-copilot-review-1caf9014de1c4115b7747ae3fb4cc480`, packet
`bb0b116dc2f5e369c5e9fd058e37c2b12be1c1cac09f6be16d4c64d92065710a`,
`mai-code-2-flash`, one request, no tools/edits, found no concrete guide/native-entry
contradiction. Policy-excluded builder/test scripts were not sent or disguised;
their verification is the independent compilation, byte comparison, negative
checks and package acceptance above. No compiler or general security clearance
is inferred from that limited source review.

UTM confirmed the isolated .87 VM stopped. Private lab/work outputs occupy about
7.837GiB within12GiB. No promotion, publication, retained-material deletion,
credential/trust/OS/Mac-global change or new source activation occurred. All older
failed receipts and .60/.85/.87 media labels remain intact. Other13 feature gates,
human/assistive review and release decisions remain separate. This new build-tool/
test/documentation checkpoint needs its own exact commit/push approval; do not
request the already approved/pushed 6449a90 checkpoint again.

Final two-way local comparison matched all525 non-Markdown source/test/build/
declarative inputs and the developer guide to the tested snapshot. Changed-document
links and whitespace checks passed. Weekly usage was35% used (65% remaining),
below the owner's pause threshold of18% remaining; no account setting changed.
The nine proposed Git files exclude private installers, logs, model packets,
compiled test binaries and security records.
