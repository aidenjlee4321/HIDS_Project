# Public dependency observation: developer scope

This is a developer-only review procedure, not a product service, background
network check, dependency updater or release approval. HIDS runtime stays local;
no new application telemetry or dependency is introduced by this document.

Use the exact source commit, [Python requirements](../api/requirements-pilot.txt),
[frontend lock](../frontend/package-lock.json) and artifact evidence in the
[December 3 observation](../docs/validation/dependency-advisory91.md). That check
covers14 pinned Python distributions and the lock's three non-development npm
entries: React, React DOM and Scheduler. Build tools, OS libraries/interpreter,
the separate browser, native C++ header and embedded transitive sources are
outside this query set. A package count is not a security-coverage percentage.

Read the exact release metadata from PyPI/npm without installing or running
downloaded code. Match normalized names and versions; compare npm integrity
values with the lock only as metadata. PyPI describes its release JSON as
upload-supplied metadata, which can differ from uploaded file content. This
does not authenticate cached files, wheels, tarballs, signatures or provenance.
[PyPI JSON API](https://docs.pypi.org/api/json/) ·
[npm lockfile format](https://docs.npmjs.com/cli/v11/configuring-npm/package-lock-json/).

Submit package ecosystem/name/version queries to OSV; check HTTP success, result
membership/order and any per-query pagination. Save parsed responses privately,
record their saved-file hashes, and reject missing/error/incomplete results.
The December 3 batch contained17 empty result objects and no page tokens. A
separate known-positive API control (Jinja2 2.4.1, not a HIDS dependency) returned
18 advisory IDs. This checks that the endpoint can return records; it does not
prove completeness of the database. [OSV batch API](https://google.github.io/osv.dev/post-v1-querybatch/).

Only public package names/versions were queried. No source, private paths,
records, logs, keys or credentials were sent. No package manager, dependency
installation, VM start, collection or operating-system setting change was needed.
The observation becomes historical as public records evolve, even if pins stay
unchanged. Do not describe empty results as a clean bill of health, close other
release/security gates or change dependencies without the applicable approval.

## Subsequent release-file comparison

The separate [December 4 comparison](../docs/validation/dependency-provenance91.md)
checks the existing private .91 installer against release archives, without
changing dependencies or building another installer. All14 wheel downloads match
their recorded PyPI SHA256 digests. Of482 bundled Python files,452 match wheel
bytes; the other30 are14 pip INSTALLER files,14 rewritten RECORD files and two
empty REQUESTED markers. Shipped-file hashes in installed RECORDs are checked
separately. Do not describe all482 as identical to upstream wheel payloads.

Three npm archives match registry/lock SHA512 integrity values, and all85 files
in the prepared source cache match those archives before and after a targeted
build. Three fresh frontend builds with the existing .91 source/toolchain produce
the same nine asset files as the installer. This relates the observed cache to
reproducible asset bytes; it does not independently authenticate Node, Vite or
the entire build-tool dependency graph. The new downloaded archives themselves
were neither installed nor executed.

The vendored nlohmann header and license also match an explicit upstream commit
resolved from v3.12.0. That is a source-byte comparison, not a native binary,
signature, publisher-identity or reproducible-toolchain attestation. Archive
digest equality does not establish safe code or absence of vulnerabilities.
The earlier advisory observation keeps its own date/scope; this comparison adds
no new advisory, human, platform or release acceptance.
