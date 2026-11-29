# SSH integration readiness: evidence before the owner decision

November 15, 2026 (Pacific). **Proposal readiness, not delivered SSH support.**
At this pre-implementation checkpoint the installed package was `.27`. No journal payload was opened, source started,
group membership granted, or SSH dashboard right issued for this review.
Later [installed acceptance](ssh-source-acceptance.md) records the implemented approved slice.
[Proposed bounded contract](../implementation/ssh-source-integration-review.md).
Existing approvals remain valid; the new managed source/access amendment was explicitly approved November 15 after this review.

## Native context research and sequencing

The [controlled C++ study](../research/process-context-feasibility.md) reproduced
cross-UID executable-link denial and an executable change within the same pinned
process/start identity. The manifest-bound repeat passed seven checks, including
owned-child cleanup, stopped services and original state preservation. This does
not establish event-time process context or authorize production enrichment.
Recommendation: defer R-04 production work and advance the roadmap's existing-log
path, subject to the explicit R-06 decision. No approved rollout is reversed.

## Read-only metadata and final installed-state check

Private Linux 2 report: `/opt/hids-ssh-readiness.6qy8hogk/report.json`.
Eleven checks passed. Both exact proposed executable paths resolve canonically to
root-owned regular files with root-owned, non-writable, non-symlink ancestors.
The nonlogin reader has no permanent journal membership; its service is absent.
The libsystemd header exists. Two bounded system-journal metadata samples were
root:systemd-journal 0640; `test -r` as the reader with no extra groups and empty
capabilities failed for both. The check did not open payloads or test access with
the proposed supplementary groups. It is not proof of actual delivery.

The same final check verified installed version `.27`, clean package files,
stopped sources/viewer, absent process grant, unchanged configuration/process
bytes during the check, original 396-file baseline and logging-policy/source-prefix
preservation. Earlier full `.27` acceptance remains in
[record interpretation](record-interpretation.md). No new installer was built from
the research snapshot and no commit/push occurred.

## Existing M2 offline workflow: executed, not live

Source snapshot `hids-src-20261115T103136Z-d337ce147860`, manifest SHA-256
`c848ba1ad9c8c4c2cbb7fee5bb529e6cbbb0b7a848a455846cadd005c443f3ae`.
Ordinary-user Ubuntu AArch64 run, no publishing:
`scripts/dev.py _validate --repo <snapshot> --expected-manifest <above> --output <private> --no-publish`.

All three phases passed with zero skips: libsystemd dependency compile, existing
offline regressions, and workflow tests. Native fake-source, framing, independent
Python validation, socket-pair and lifecycle fixtures exercised reusable components;
no live journal was opened. The report is
`/home/ivy/hids-copilot-build.uwa242qg/m2-reuse-checks/validation-20261115T102144Z-fc8131659c70/validation.json`.
This establishes reusable code, not installable-source eligibility, actual producer
coverage, new HTTP authority, or new live acceptance. The older owner-reported M2
trial keeps its explicitly limited provenance.

## Copilot review and dispositions

Restricted source-only job `hids-copilot-review-ec1f0dc2fb1b4b53a647897a652e38a3`;
packet SHA-256
`4ea544a89ed8c5ac1b941d30cbcf7353a290f21618f062a79bfea079a43bea4c`.
No tools/edits, real journal records, keys or credentials were provided.

| Review point | Inspection and disposition |
|---|---|
| Native reader and Linux IO assume UID 997 | Confirmed portability gate: resolve/pin trusted account identity in both paths during approved integration. Current VM numeric IDs are observations only. |
| Generic IO staging lacks all per-field checks | Packet omitted the normalizer. `journal_collector.cpp::normalize()` already checks per-field caps, duplicates, binary/NUL and UTF-8 before IPC. No current oversized-message IPC leak is established by that review claim; preserve and test both validation boundaries. |
| Setup deliberately rejects journal eligibility | Expected current boundary. Implement eligibility only after synthetic and intended-role source gates pass; do not turn it green on metadata alone. |
| New catalog could strand old revisions | Preserve both existing registry hashes, exact old choices/IDs and archives when adding a narrowly versioned catalog. Required compatibility acceptance. |
| Dashboard allowlist rejects an SSH scope | Expected current boundary. Only an approved exact new scope may add the new family; every old credential must remain denied. |

These are investigated design/implementation gates, not claims that unimplemented
SSH features currently work. Copilot review does not substitute for owner approval
or runtime tests. After approval, implement synthetic contracts first, then bounded
live, negative-control, capacity, browser and fresh/upgrade preservation acceptance.
The proposed running reader's broad underlying journal access and message privacy
remain real tradeoffs even if all tests pass.
