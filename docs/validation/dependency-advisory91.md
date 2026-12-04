# Point-in-time public dependency observation

December 3, 2026, Pacific, approximately23:44. Read-only follow-up after approved
build checkpoint `a5522ee` was pushed and remotely verified on extra-development.
This increment changes documentation/observational JSON only: no application,
dependency, runtime, artifact, source, permission or machine setting was changed.

## What was checked

Queried public release metadata for every one of the14 pinned Python distributions
and the frontend lock's three non-development npm entries (React19.3.1,
React DOM19.3.1, Scheduler0.28.0). Names/versions alone were sent to the public
registries and OSV; no source, paths, records, logs, keys or credentials were sent.
No package manager, downloaded-code execution, installation or VM startup was needed.
The separate existing Copilot controller was used only for source-manifest review.

Exact machine-readable [observation](../research/dependency-advisory91.json), SHA256
`ed6fe3f3bdc979fc0fce3d78d80d94edf467f176edcf42357e9cc768d4fc1ade`.
Source commit `a5522ee6a8543e10a131ad88193079d43343bac4`; inputs:

- Python requirements SHA256
  `e9255636f66046d1a654c94c1f64c535809f24bbf57ed0cee253d14e759acba6`.
- Frontend lock SHA256
  `0f77a6e4ddc60085a46d539a2eae8352a2ee44d6b3f2b4703c3d8905fd553748`.
- Prior attribution inventory SHA256
  `fcd608aa0edfbecf5f5018e342d661b9336319b74e2dabfa11d459d7cf743596`.

The earlier archive comparisons preserve these dependency inputs through private
.91, SHA256 `c5dd4064deee5fb70e76fcbadb86722a6aaf64385c03bda421c2f795e1a7e62b`.
That is an existing artifact reference, not a new build or inspection claimed here.

## Observed results and method

All17 release requests returned HTTP200 with the expected normalized name and
exact version. All14 PyPI responses contained empty vulnerability fields. All
three npm registry integrity strings matched the corresponding lock strings.
These are metadata comparisons, not authentication of cached/installed files or
archives. PyPI explicitly distinguishes upload-supplied JSON metadata from the
uploaded file contents. [PyPI JSON API](https://docs.pypi.org/api/json/) ·
[npm lockfile format](https://docs.npmjs.com/cli/v11/configuring-npm/package-lock-json/).

One OSV batch submitted17 ecosystem/name/version queries. The HTTP200 response had
exactly17 empty result objects, no errors, no advisory IDs and no next-page tokens.
The batch method maps response order to query order and requires per-query
pagination when tokens exist. The observed result is **no matching advisory IDs
returned for this query set at this time**, not proof of no vulnerabilities.
[OSV batch API](https://google.github.io/osv.dev/post-v1-querybatch/).

A separate positive control used OSV's documented Jinja2 2.4.1 example and returned
18 advisory IDs without pagination. Jinja2 is not a HIDS dependency; those IDs
are not findings against this project or18 distinct vulnerability claims. This
only confirms the queried endpoint can return records. All original parsed
responses and the one-off fetch/control/check logs remain private under
`context-search-work/dependency-review`. Published receipt hashes refer to the
saved parsed-response files, not package archives or retained raw HTTP bytes.

Independent mechanical checks confirmed exact requirement membership, the complete
three-entry non-development npm set, normalized registry names/versions, presence
of all14 empty PyPI vulnerability fields, the17 empty OSV objects and every saved
parsed-receipt hash. No dependency update was indicated by this limited lookup;
none was performed.

## Review and verification boundary

Restricted Copilot job `hids-copilot-review-e59616f0a133433c8f38050b28eb6362`, packet
`d3fbe6e724ad27fc99aea848a8823b0a545aeff01e698e3e96efd3bbaf0e503c`,
`gpt-6-luna`, one request, no tools/edits. It checked the permitted
[developer guide](../../packaging/DEPENDENCY_REVIEW.md), requirements, package
manifest and full frontend lock. It found no concrete guide/source contradiction
and confirmed14 pins/three non-development entries/no Jinja2 dependency. It did
not receive policy-excluded scripts/research or independently verify live APIs;
those observations were checked separately above.

Application/build/test inputs remain those of the accepted .91 snapshot. No
product tests were rerun for this documentation-only increment. The prior920
Python/native/dashboard/install/preservation results remain pinned to their own
[build evidence](journal-build-paths91.md), not relabelled as new tests here.
No HIDS databases, keys or raw records were read by the lookup or reviewer.

## Still open

This is not a full transitive source/Rust/ELF/build-tool SBOM, package signature/
provenance review, native nlohmann/interpreter/OS/browser advisory audit, malware
assessment, exploitability analysis or general security clearance. Public data can
be incomplete or change later. Empty matches do not make a deployment safe or
close release, human/assistive, promotion/publication or remaining feature gates.
No API key, new account, application telemetry or automatic checking was added.

Original .60, stopped isolated .87, private .91, prior failures/media and all13
other feature proposals retain their existing status. Last preservation receipts
remain explicitly historical to this read-only step. The exact documentation/JSON
checkpoint needs its own commit/push approval; do not request a5522ee again.

Final local comparison matched all525 existing non-Markdown .91 inputs and the
embedded operator guide. The only added non-Markdown file is the observational
research JSON; no existing application/build/test input changed. JSON membership,
input/receipt hashes, relative documentation links and whitespace checks passed.
Private lab/work outputs occupy about7.838GiB within12GiB. Weekly usage was36%
used (64% remaining), below the18%-remaining pause threshold; no account setting
changed. The eight proposed Git files contain documentation/observational data
only, excluding full private responses, fetch scripts, model packets and credentials.
