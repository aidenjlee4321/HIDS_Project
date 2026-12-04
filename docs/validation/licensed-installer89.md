# Private licensed development installer .89

December 3, 2026, Pacific. After owner-approved checkpoint `eb23648` was committed,
pushed and remotely verified on `extra-development`, a private installer was built
with the already approved original-code MIT license and current viewing guide.
This is packaging verification within the existing development scope, not a new
feature, release, publication or promotion over either installed build.

## Candidate and changes

Version **0.1.0~dev20261203.89**, **3,236,328 bytes**, SHA256
`a01c57f2fc59e289572583b67c2279252a06655c36a52aba14256b79018f699f`.
There are **827 regular payload files and one symlink**. Source
`hids-src-20261204T051741Z-4461ae904c50`,701 files, manifest
`e44465ddf604221b880a654ba9c686203ccfef3e68067d2898f28f94531e3bf1`.
The source archive SHA256 is
`0d54edec7206f2376d7776d6e5e18b4173a4b583900f18815bad28f25d0652cc`.
Private VM build root: `/home/ivy/hids-context-search-build-20261203`.
Neither installer nor private build/inspection receipts are committed to Git.

Actual data/control archives were compared against accepted
[.87](context-search-acceptance.md), whose original bytes remain unchanged:

- The only added payload path is `usr/share/doc/hids-development/LICENSE`, SHA256
  `c1f1a286923297b515749683823c44c1464943c981a9b4b533dc36367e9a5982`,
  exactly matching the approved root LICENSE. No payload path was removed.
- The embedded README now explains retained notices, menu15 and menu16's fresh
  exclusive frozen-search authorization, slice limits and unavailable-value meaning.
  It does not create a desktop or broaden old credentials or collection rights.
- All17 previously inventoried third-party notice files are byte-identical to .87.
  Distribution/runtime pins and frontend asset bytes are unchanged. The inventory
  remains observational, not a full SBOM, vulnerability scan or legal clearance.
- Apart from README, BUILD_INPUTS and the rebuilt journal reader, every shared
  payload path has the same type, mode, owner/group and file bytes or link target.
  The existing Python symlink remains the sole symlink. Control/preinst change
  only the package version; postinst/prerm and all other control metadata match.
- Journal-reader bytes differ, SHA256
  `ddf231c8f7c708be4ef9cd27d19ad18b8f89e737542308242e789a33c9dc0cbe`.
  ELF comparison found differences only in `.rodata` and `.note.gnu.build-id`;
  replacing the one exact old source-directory string and build-ID section makes
  the entire old binary equal the new one. `.text` is byte-identical. This exposes
  an existing build-path dependency, not byte-reproducible distribution packaging.
  Process/context binaries remain exactly .87. Provenance changes only version,
  source manifest and the accurately recorded journal-reader hash.

Final eight archive guards passed at `inspection89.json`; the ELF diagnostic is
`native-diff89.json`, both in the private VM build root. The private Mac copy was
independently hash-verified against the VM artifact.

## Payload-count reporting correction and retained intermediate results

The builder previously counted the four DEBIAN control files in `payload_files`,
although they are absent from the data archive. Actual .87 has826 regular payload
files plus one symlink; its immutable original receipt reported830 staged regular
files. The historical acceptance description now distinguishes those counts.
Earlier receipts and artifact bytes have not been rewritten.

New focused regression first reproduced **6 versus2** on a synthetic stage with
two data files, four control files and the allowed interpreter link. The corrected
counter excludes DEBIAN from the count while continuing to audit its bytes and
links. All three regressions pass, including private-key content in preinst and
an unexpected control-directory symlink being refused.

The intermediate `.88` passed911 Python tests and17 dashboard phases before this
count fix; it remains private, uninstalled and superseded by .89. Its SHA256 is
`a40fa1ffa15f64fc2f2702c86e5915b131960fb1f4fe65f03333d86f852a48b5`.
Its old counter reported831 staged regular files, rather than827 payload files.
The .89 inspection first stopped on a verifier text expectation (`Menu 16` versus
Markdown `Menu **16**`), then correctly refused a claim of wholly identical native
bytes. Both outcomes are retained privately. Only the verifier expectation was
corrected; the native exception was accepted after the exact ELF comparison above.
No product change or looser source/provenance guard was used to make them pass.

## Verification actually run

- **914 Python tests**, including the three new count/content regressions, passed
  with no skips. Full log: `python89.stderr` in the private VM build root.
- **17 dashboard phases**, including76 client tests,13 synthetic HTTPS assertions,
  type checking and three frontend builds, passed. Receipt:
  `ui89/run-20261204T051826Z-4241ca52029f/report.json` in that root.
- **28 native phases explicitly reused**, not rerun. Required native source/test
  equality is enforced by the builder against
  `/home/ivy/hids-reliability-build-20261202-p1/native81/run-20261202T151007Z-e22c38dbbdfc/report.json`.
  The journal reader was freshly compiled with existing warning/error flags.
- **Fresh18 / .87-to-.89 upgrade20** passed with host preservation true in both
  cases, using the unchanged original-Linux2-only copy-on-write namespace harness.
  Controller `/opt/hids-repro-install.a_w3qu29/summary.json`; child receipts
  `/opt/hids-package-acceptance.tzidr1zh/report.json` (fresh) and
  `/opt/hids-package-acceptance.rtdbtuia/report.json` (upgrade). These exercise packaged
  runtime HTTPS/frozen fixtures, identity/keys/choices preservation, restart
  revocation, crash/retry and downgrade refusal. They are not an independent
  full-VM installation, new native collection or a new human browser trial.
- **Original final25** passed at `/opt/hids-final60.lctcoao2/report.json`:
  exact .60 payload and real state/keys, empty v2/revision26
  choices, all22 Desktop installers, stopped product/test units and no reusable
  authority are preserved. The existing checker's browser/load/full-VM receipts
  remain explicitly historical, not newly executed acceptance.

Restricted Copilot review: job
`hids-copilot-review-c286160380854947b54f08d7a35902fe`, packet SHA256
`f3755b978a373a6a569b97b258f20d13ac748506c59e795ed4ba98afa7596507`,
`gpt-6-luna`, one request, no tools/edits. It found no concrete guide/interface
contradiction. Review covered the permitted guide/existing menu, launch and search
source only. Builder/tests are excluded by its policy and were not sent or disguised;
their verification is the independent regression/build/archive/install work above.

## Preserved boundaries and next gate

Original Linux2 remains installed at .60; the acceptance VM remains stopped with
.87 installed. No new collection, source field, rule, scope, history export,
policy/trust/credential/Mac-global change, installer publication or deletion occurred.
The .87 screenshots and prior .85/.60 materials retain their original labels.
The13 other feature proposals remain unapproved. Human/assistive walkthrough,
promotion, public media/release destination and other-platform acceptance remain
separate owner-dependent gates. This exact source/documentation checkpoint needs
its own commit/push approval before beginning another roadmap step.

Final local comparison matched all524 non-Markdown source/test/build/declarative
inputs in both directions and the embedded guide against the tested source.
Changed-document links and whitespace checks passed. The private lab/work outputs
occupy about7.801GiB within12GiB; no retained material was deleted. UTM confirmed
the acceptance VM stopped; its hardware was not edited. Weekly use was30% used
(70% remaining), below the owner's pause threshold of18% remaining. No account
setting changed. Remote read-back confirms eb23648 on extra-development and
unchanged main at d8f4e19; this new11-file checkpoint remains uncommitted.
