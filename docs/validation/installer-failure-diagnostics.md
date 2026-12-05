# Preserve installer-test failure evidence

December 5, 2026. Test-only follow-up on `extra-development` after published
capacity checkpoint `640af384b71db83bcb496a7ee2076c7a05d5b958`.
`main` remains `6d1dc52`. No production installer, account policy, resolver,
collection, permissions, schema, limits or installed host state changed.

## What the retained anomaly establishes

The earlier `.91` predecessor installation failed in the namespace acceptance
runner at `getpwnam('hids-ingest')`, before upgrading to `.92`. Its retained
report is `/opt/hids-package-acceptance.41wepx5y/report.json`. All three expected
service-account lines are absent from its retained overlay passwd file, and the
retained postinst entry is a character-device whiteout. These are observations,
not an explanation of why the account creation or package-script unpacking did
not appear in that test root. A later diagnostic run and unchanged repeat passed.

The runner had written initial package output to `/tmp/install.log` inside a
temporary filesystem. That log vanished on namespace exit. The old failed
receipt therefore cannot establish the cause, and its lost output is not
recovered by this work. No speculative account/NSS or installer workaround was
applied. The original anomaly remains **unexplained**, not fixed or erased.

## Harness correction

On a post-chroot acceptance failure, the runner now places bounded diagnostics
in the failed worker's root-private JSON receipt before that environment exits:

- Return code and final 4,096 characters of each initial package-install output
  stream, with truncation flags. If the first `dpkg` call itself raises, its
  captured stdout and stderr are retained rather than losing stdout. Output from
  an unrelated later command is not newly copied into these diagnostic fields.
- Presence booleans for exactly the three expected local service-account names;
  no account records, user profiles or password fields are retained.
- Bounded passwd/group lookup configuration lines with comments removed, plus
  only this package's status and version fields.
- The postinst entry's file kind, using metadata only. Script contents, symlink
  targets and device contents are not read.

Metadata reads reject nonregular or oversized files: 64 KiB for passwd/NSS and
8 MiB for package status. Shadow/gshadow, key files and product records are not
read by the diagnostic helper. These are root-private test artifacts, not a new
API, dashboard, support-bundle/export feature or general-purpose secret scrubber.
The existing subprocess output capture and command deadlines are unchanged;
the new limits bound retained diagnostic tails, not a new streaming log engine.

The original failed status and exception type are set before collecting extra
evidence. An error while collecting diagnostics is recorded separately and cannot
make the test pass or replace its primary error. A missing subprocess stderr is
also tolerated by the existing failure printer. Success-path checks are unchanged.
Failures before the existing post-chroot acceptance block and timeout handling
have not been redesigned by this increment.

## Verification actually executed

Seven new regressions passed locally, covering initial success followed by a
lookup failure, both output streams when the first command fails, unrelated
command-output exclusion, bounded/empty streams, selected metadata/privacy,
missing/symlinked/oversized metadata, byte preservation, and diagnostic-error
fallback retaining the original failure. All **933 Python tests** passed on the
supported Ubuntu host, no skips; the seven are included in that count.
The unchanged previously verified `.92` native sender was reused.

The actual namespace plan had exactly three cases, using the existing pinned
`.91` and `.92` packages with no new artifact build:

| Case | Actual result |
| --- | --- |
| Fresh `.92` | Passed all 19 acceptance checks |
| `.91` → `.92` | Passed all 21 acceptance checks |
| Deliberate failure after successful initial `.92` installation | Inner test remained failed with `KeyError`; all eight outer diagnostic assertions passed |

The third case used a separately hashed private test-script copy that inserts one
controlled exception at the old lookup boundary. It did not change the pinned
source or installer, poison real accounts, alter resolver configuration, or
simulate a fix for the historical cause. Its receipt retained initial stdout,
successful package status, all three local role-presence flags and a regular
postinst entry after namespace teardown. Those observations **differ from the
original failure** and demonstrate that the new receipt can distinguish them.

All three cases preserved the host. The enclosing proof also verified exact
hashes of 2,463 protected data/key/config/choice/account/NSS/logging/PAM files.
Original Linux2's established preservation check then passed all 25 assertions,
retaining installed `.60`, real state, keys, empty choices and all 22 installers.
The separate `.92` acceptance VM stayed stopped and retained throughout.
The normal runs did not reproduce the historical anomaly; no stability or
root-cause fix is inferred from their success.

## Exact evidence

Source snapshot `hids-src-20261205T131844Z-0f38c1e49a01`, 715 files, manifest
`03a382189555dcba923a05c911ff110bdfeed71346ce27ff7b1936d7ca8b2c11`.
Archive SHA-256:
`47325f10eea117c0f079d917c8cfda33c125789f021067ee894cce087bd80a78`.
Private work: `context-search-work/installer-diagnostics-20261205/`.
Ubuntu unit receipt:
`/home/ivy/hids-context-search-build-20261203/installer-diagnostics-checks/report.json`.
Namespace plan/result: `/opt/hids-install-diagnostics.mras2jch/summary.json`.

Fresh receipt: `/opt/hids-package-acceptance.s843c8yb/report.json`.
Upgrade: `/opt/hids-package-acceptance.jd502q23/report.json`.
Expected failed receipt: `/opt/hids-package-acceptance.2hh1m9vs/report.json`.
Injected script SHA-256:
`2460ca5e78f26839003149bd9c0dc70ee9457264450137b68d7aa12592104945`.
Original preservation: `/opt/hids-final60.hs3sdrao/report.json`.
Full installation/failure logs stay root-private on the VM and out of Git.

## Review and remaining boundaries

The affected implementation is test code, excluded by the current Copilot source
packet policy. No excluded files were relocated or disguised to submit them.
A single source-free generic checklist question was sent through the existing
restricted reviewer, with zero files, logs, identifiers, records or credentials:
573 bytes, packet `0a1ed1138c7c6c6b5491b38da36ef1a7fdb9a45511da2afc82dd39c6a0ec50d7`,
job `hids-copilot-review-1d39fb780f9347ca8c1e3403bf02d0fb`, auto-selected
`gpt-6-luna`, one request/no reported changes. It returned a comment that no source
was supplied, not the requested checklist. That response is **not counted as
code review or independent validation**. No further model request loop was used.
Verification rests on the regressions, actual namespace cases, source inspection
and preservation proofs above.

This step improves future failure evidence only. Broader installer/OS compatibility,
the historical root cause, release acceptance and all 13 pending feature decisions
remain open. No native/live source or browser campaign is relabelled as newly
executed here. The owner subsequently answered “continue” to the exact request to
commit and push this five-file checkpoint to HIDS_Project on `extra-development`.
That publication is approved; Git history and remote refs record its completion.
`main` is not included in this approved operation.
