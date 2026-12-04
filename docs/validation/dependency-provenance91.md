# Release-byte comparison for private .91

December 4, 2026, Pacific. After owner-approved observation checkpoint `6973ade`
was pushed and remotely verified on extra-development, the existing private .91
dependency files were compared with public releases. No dependency or application
code changed, no archive was installed, and no new installer was built/promoted.
Newly downloaded archive contents were not executed. Three targeted frontend
builds used the already prepared Linux2 source/cache/toolchain only.

[Machine-readable results](../research/dependency-provenance91.json), SHA256
`249a0de1ffd816c65e880d1ac738768d97c6c19322330a63b189384a24f03fa4` ·
[Developer interpretation](../../packaging/DEPENDENCY_REVIEW.md#subsequent-release-file-comparison).
Source commit `6973adecf9be0552c60ea377ef9b8f0e9121b64d`; target
`hids-development_0.1.0~dev20261203.91_arm64.deb`,3,237,856 bytes, SHA256
`c5dd4064deee5fb70e76fcbadb86722a6aaf64385c03bda421c2f795e1a7e62b`.
The pinned Debian archive was inspected as data, not installed or executed.

## Python: published bytes versus installation metadata

All14 selected release wheels matched their recorded PyPI SHA256 and size.
Thirteen are universal Python wheels; pydantic-core uses the matching
CPython3.14/AArch64 manylinux wheel. Published archive URLs/digests are in the
result JSON. Metadata came from the retained release-specific responses in the
[earlier observation](dependency-advisory91.md), not an unpinned latest-version
lookup. [PyPI release JSON API](https://docs.pypi.org/api/json/).

All482 bundled runtime files first matched actual .91 BUILD_INPUTS hashes.
Then452 files matched wheel bytes exactly, including Python code, data/notices,
distribution metadata and the pydantic-core native extension. No wheel file was
omitted from the bundled distribution inventory. Wheel RECORD digests/sizes were
also checked against their contents.

The other30 are installation metadata:14 INSTALLER files containing pip,14
rewritten RECORD files and two empty REQUESTED markers (FastAPI/Uvicorn). Installed
RECORD hashes/sizes were checked for every shipped non-RECORD file. These30 are
**not claimed identical to upstream wheel payloads**. They remain separate,
preserved artifact metadata rather than unexplained source differences.
[PyPA installed-project metadata specification](https://packaging.python.org/en/latest/specifications/recording-installed-packages/).

## npm cache and rebuilt assets

React19.3.1, React DOM19.3.1 and Scheduler0.28.0 tarballs matched both registry/lock
SHA512 integrity and registry SHA1 values; package names/versions inside the
archives also matched. All85 files in the prepared Linux2 cache matched the
corresponding archive file sets, byte hashes and sizes in both directions. A
second inventory confirmed those package trees unchanged after rebuilding.
[npm lock integrity format](https://docs.npmjs.com/cli/v11/configuring-npm/package-lock-json/).

Three fresh dashboard/history/setup builds from verified .91 source produced
the exact nine HTML/JS/CSS asset files in the pinned Debian archive, including
complete file membership, sizes and hashes. Packaged React/React DOM notices
also matched their archive LICENSE bytes. The source manifest was checked before
and after; no application source changed. Source manifest
`560376067b816c98e7eba4535417d36fe43094dd20db4b29109049e3ae7b84f0`;
Nodev26.13.1 SHA256
`de21e5b6e081aa16f86413aeba8c77fac44670cb6fe2748cc7c00329e6e6aa3a`.

Private build receipts are under
`/home/ivy/hids-context-search-build-20261203/dependency-assets.o5s642_w`;
summary `/home/ivy/hids-context-search-build-20261203/asset-provenance-summary.json`.
This relates the observed cache to reproduced asset bytes, not independent
authentication of Node, Vite, every build tool or the historical build environment.

## Vendored native source

The nlohmann/json v3.12.0 ref resolved to upstream commit
`55f93686c01528224f448c19128836e7df245f72`. Both vendored files match that commit:

- Header:953,436 bytes, SHA256
  `aaf127c04cb31c406e5b04a63f1ae89369fccde6d8fa7cdda1ed4f32dfc5de63`.
- License:1,076 bytes, SHA256
  `46a65cffd1ea955132d95a8dd921640714a8d6b537d2e4e482d31145ae95b603`.

[Pinned upstream header](https://github.com/nlohmann/json/blob/55f93686c01528224f448c19128836e7df245f72/single_include/nlohmann/json.hpp) ·
[Pinned upstream license](https://github.com/nlohmann/json/blob/55f93686c01528224f448c19128836e7df245f72/LICENSE.MIT).
This is source-byte equality, not native binary/compiler attestation or a new
licensing decision.

## Preservation, review and remaining limits

Restricted Copilot review: job `hids-copilot-review-295447e59c1b44528e641952443cc805`,
packet `a18be3bf1c5da2ff5c05a376c74869521cf0f2dcf67f79232bd3c75171c64b65`,
`gpt-6-luna`, one request, no tools/edits. It found no concrete guide/source
contradiction and confirmed the manifest counts and interpretation limits. It
reviewed only the permitted guide/manifests/native source reference, not private
archives/receipts or policy-excluded scripts/research; it did not independently
verify cryptographic results. Those checks were performed separately above.

Original final25 passed at `/opt/hids-final60.nglg6zsi/report.json`: exact .60,
real records/keys, empty v2/revision26 choices, all22 installers, stopped product/
test units and absent reusable authority preserved. Its older browser/load/full-
VM receipts remain historical. The isolated .87 VM was not started or promoted.
No source collection, policy/trust/credential/Mac-global change or retained-material
deletion occurred. Private .91 bytes and prior media/failed receipts remain intact.

Full downloaded archives, file inventories, comparison scripts and build logs stay
private under `context-search-work/dependency-provenance`; only the bounded result
JSON/documentation is proposed for Git. A local comparison initially ran before
its private inventory copy finished and refused with FileNotFoundError. The copy
was awaited and all files then matched; the ordering note is retained.

This check adds release-byte evidence for14 Python/three npm distributions and
one vendored native component. It is not a signature/publisher-identity review,
complete transitive Rust/ELF/OS/interpreter/browser SBOM, safe-code assessment or
new vulnerability scan. The earlier advisory observation keeps its own date and
query set. Previous .91 Python/native/installation results are not rerun or
relabelled here; new execution consists of three targeted asset builds and the
preservation checker. Human/assistive, promotion/publication and all13 other
feature gates remain separate. This checkpoint requires its own exact Git approval;
6973ade is already approved/pushed/remotely verified.

Final checks confirmed all526 existing non-Markdown inputs unchanged, with only
the new observational research JSON added; the embedded operator guide also
matches .91. Archive/receipt/source hashes, result membership/counts, relative
documentation links and whitespace checks passed. Private retained lab/work
outputs occupy about7.862GiB within12GiB. Weekly usage was39% used (61% remaining),
below the18%-remaining pause threshold; no account setting changed. The eight-file
proposed Git checkpoint excludes downloaded code, private inventories, scripts,
logs, model packets and credentials.
