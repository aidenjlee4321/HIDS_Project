# Dependency and attribution observations for .87

December 3, 2026, Pacific. Read-only artifact inspection after checkpoint
`a0d75e45fe7376449a50d5bd1feb61e4e3d9d045` was approved, pushed and verified on
extra-development. The installer, application, installed state and third-party
notices were not changed. The owner subsequently approved MIT for original source;
that source-only addition is recorded below and does not rewrite the inspected artifact.

## Inputs and method

Inspected the already verified development package
`hids-development_0.1.0~dev20261203.87_arm64.deb`, 3,235,868 bytes, SHA256
`11c3bcf88c17109233e8f3d8c8d2e7d367bbd02f9f9d02f39b17c96c495a3750`.
Its source manifest is
`6f277a11fbbe65355b9c15940f7a8610ccb21eb3d7e1abe95308eaf77e90e6d4`.
[Machine-readable observations](../research/dependency-attribution87.json), SHA256
`fcd608aa0edfbecf5f5018e342d661b9336319b74e2dabfa11d459d7cf743596`, preserve exact notice/metadata/native hashes and inspected paths.

The Mac's existing archive reader inspected the pinned package's control/data
members into private outputs. No maintainer script, native binary or application
was executed, no software was installed and no global Mac configuration changed.
Only the ordinary Linux2 build account read its existing cache for notice hashes
and used readelf for three already-built HIDS native binaries. Artifact/cache
inspection needed no root privileges, HIDS records/keys,
source setting or isolated-VM startup. The separate restricted reviewer used its
existing root controller for private job setup, with only permitted source/guide
files supplied and no HIDS data access delegated.

Each declared Python License-File was present in the actual archive and its bytes
matched both the included distribution RECORD and BUILD_INPUTS.json. Package
name/version membership matched all14 requirement pins exactly. These are pinned
artifact consistency checks; a RECORD/manifest comparison does not independently
authenticate upstream authorship or establish license compatibility.

## Observed bundled Python notices

The license column reports distribution metadata, not a legal interpretation of
all transitive source. Each row has its declared notice retained in dist-info.

| Distribution | Version | Declared license | Notice files present |
| --- | --- | --- | --- |
| annotated-doc | 0.0.6 | MIT | 1 |
| annotated-types | 0.8.0 | MIT | 1 |
| anyio | 4.16.0 | MIT | 1 |
| click | 8.5.1 | BSD-3-Clause | 1 |
| fastapi | 0.162.5 | MIT | 1 |
| h11 | 0.16.0 | MIT | 1 |
| idna | 3.20 | BSD-3-Clause | 1 |
| opentelemetry-api | 1.45.2 | Apache-2.0 | 1 |
| pydantic | 2.14.3 | MIT | 1 |
| pydantic_core | 2.50.4 | MIT | 1 |
| starlette | 1.10.0 | BSD-3-Clause | 1 |
| typing_extensions | 4.16.0 | PSF-2.0 | 1 |
| typing-inspection | 0.4.5 | MIT | 1 |
| uvicorn | 0.54.0 | BSD-3-Clause | 1 |

Eight distributions report MIT, four BSD-3-Clause, one Apache-2.0 and one PSF-2.0.
The long-form notice bytes remain in the package and have individual hashes in
the JSON record. The Python interpreter itself is separately installed through
Ubuntu; it is not copied into the HIDS archive.

## Native and frontend observations

- nlohmann/json3.12.0 comes from the pinned amalgamated header/version macros;
  its MIT notice is present at
  `usr/share/doc/hids-development/nlohmann-json-LICENSE.MIT`, matching the tracked
  third-party file exactly. That notice does not license original HIDS code.
- React19.3.1 and React DOM19.3.1 have separate retained notice filenames in the
  package. Both contain the same1,088-byte notice, SHA256
  `da6d3703ed11cbe42bd212c725957c98da23cbff1998c05fa4b3d976d1a58e93`.
  Scheduler0.28.0 is in the frontend lock; the existing build cache's Scheduler
  LICENSE has those identical bytes. This is a recorded notice-content match,
  not a complete reconstructed JavaScript source/bundler graph.
- No React/Scheduler license-comment marker was found by the simple byte probes
  in the three compiled bundles. The separately packaged notice files above
  remain present; absence of a comment marker alone is not a license verdict.
- The process collector and context reader directly reference libstdc++, libgcc,
  libc and the ARM64 loader; the journal reader also references libsystemd. The
  exact ELF NEEDED names/hashes are in the JSON record. All three readelf inputs
  independently match both actual archive bytes and the pinned build provenance. These
  observations are not an audit of Python extensions, Rust crates or all transitive OS libraries.
- Debian control declares arm64, Python>=3.14/<3.15, libc6, libstdc++6, libgcc-s1,
  systemd, passwd, sudo, openssl, libnss3-tools and libsystemd0. The vendor browser
  executable is not present; only its separately prepared input manifest ships.

## Original-project decision and remaining scope

No top-level LICENSE or LICENSE.MIT existed at observed source commit a0d75e4.
Repository decision documents leave the project/dependency distribution review
open; no prior global HIDS license selection was found. The packager already
conditionally copies a future root license, so missing input is not a packaging
copy failure. [Concrete MIT proposal](../implementation/project-license-review.md)
was separately owner-approved and applied to the current source. Root LICENSE
SHA256 is `c1f1a286923297b515749683823c44c1464943c981a9b4b533dc36367e9a5982`; only trailing whitespace differs from the reviewed
private preview. The original .87 archive remains byte-identical and has no new
license file. No original-project grant was inferred from a third-party
MIT notice, frontend private:true, a Git push or this inventory.

This is a bounded attribution inventory, not a complete SPDX/CycloneDX SBOM,
vulnerability scan, legal clearance, browser-distribution review or product-release
approval. Full native/Rust/generated-helper/dependency provenance and representative
platform/security acceptance remain separate release work. Current .87 runtime
acceptance, original .60 and private media keep their existing pins. No new artifact
or repeated runtime/install acceptance was needed for the artifact inspection
and subsequent source-license/documentation update.

## Source review and final scope

Restricted Copilot claim review used only permitted packaging guide, requirements
and frontend package source. Job `hids-copilot-review-f712eac5ac854a779e9806f846cf1772`,
packet `d9aa2bf540bb9289e71ca5ef65e595d990be38428fce09c331b468ccf58d894f`,
gpt-6-luna, one request, no tools/edits; no concrete source/guide contradiction was
reported. It did not inspect the installer, inventory report, excluded builder,
private license draft or transitive sources and supplied no legal clearance.
Actual artifact bytes, records and hashes were checked independently as above.

Owner approval of original-code MIT is recorded in the decision document. This
settles that licensing choice only. Third-party files, collection/access/rule
meanings, installed .60/.87, private media, platform support and release gates
are unchanged. Git commit/push approval is still separate. No full runtime tests
or package rebuild are claimed for this documentation/license-only increment.
