# Accurate SSH source coverage and manual-watchpoint guidance — `.49`

Inspection found a stale source-panel assertion: “No deployed authentication-log
adapter in this build.” R-06 SSH collection had already been approved, implemented
and installed. The nearby source guide also said no authentication detector
existed without explaining the separately approved R-07 informational watchpoint.
Neither statement accurately communicated the delivered feature set.

The panel now describes the optional supported SSH journal profile, explicit
selection/START and exclusion of other authentication logs. The guide explains
menu 10 future preparation, evaluation after collection and confirmed Stop, and
menu 11 fresh findings. It states that evaluation is manual and establishes
neither a password check nor an attack. No new controls, source fields, scope,
rule meaning, positive delivery assertion or metadata producer were added.

Only two frontend runtime inputs changed from `.48`: `source_status_panel.tsx`
and `source_guidance.tsx`. All **84 backend/rule/schema source inputs** were
byte-compared against installed `.48` before testing and remained unchanged.
The historical `.48` evaluator/load and `.47` fresh full-VM evidence remain
scoped to their actual artifacts; neither is relabelled as a new `.49` run.

## Accepted artifact and checks

Artifact `hids-development_0.1.0~dev20261117.49_arm64.deb`, **3,300,080 bytes**,
SHA-256 `6d0ab09c107f304be829ff6fc4a95fb283bd791981f00aeb557c45ea76b76dc2`.
Source `hids-src-20261117T200512Z-a2d829cef1bc`, 567 files, manifest
`bc8b6212aae35d2c297d85bb7d31fe53f6f58f8bcc80b333c850d5c97af6be34`.
Documentation after that snapshot is separate from the immutable installer.

Passed **402 Python / 60 client / 13 HTTPS**, types/build and six synthetic
browser phases: readability, navigation, setup, search, SSH messages and SSH
findings. A new navigation check verifies the manual SSH guidance. Two new actual
installed-browser checks verify supported SSH coverage/selection limits and the
manual watchpoint instructions. No new tests merely mirror a static constant.

| Receipt | Result |
| --- | --- |
| `/opt/hids-sourcecopy49.sj8m6bto/report.json` | Backend-byte comparison, regressions, browser, build and isolated package checks passed |
| `/home/ivy/hids-copilot-build.uwa242qg/sourcecopy49-browser/run-20261117T175922Z-918cb43b4c72/report.json` | Six browser phases, zero skips |
| `/opt/hids-package-acceptance.7v5rn1mg/report.json` | 18 isolated fresh installation checks |
| `/opt/hids-package-acceptance.s7yt1xi8/report.json` | 20 `.48` → `.49` upgrade checks |
| `/opt/hids-install49.v07ntncw/report.json` | 25 installed status checks and real HTTPS/browser passed |
| `/opt/hids-status-ui._dy7w833/report.json` | 18 actual browser + 8 controller checks |
| `/opt/hids-final49.7og7k5p3/report.json` | 20 independent final preservation checks |

Restricted source-only Copilot review
`hids-copilot-review-1ef18f03c6404de193192f5a3cd3e9a6`, normalized packet
`b02a22372f404bad49954662b6bf3cc19333fa81ebd4c51221c209e1641a4e89`,
found no concrete misleading assertion, collection/control promise or accessibility
regression in the supplied correction. Actual browser checks independently verify
the rendered behavior. No model tools/edits or real records/secrets were supplied.

## Preservation and limits

Exact installed 780 regular payload files/one Python symlink, original six process /
19 Audit / ten SSH records, two SSH evaluations/one finding, eight older SSH
records unevaluated, IDs/keys, empty v2/revision-26 choices, original 396-file/policy
guard and accepted fixed Audit archive/live prefix are preserved. All product,
evaluator, viewer and generated test units are stopped; no reusable authority.
Temporary browser user-namespace policy was removed after the synthetic runs.

Handoff `/opt/hids-handoff49.hb75djh_/report.json` verifies twenty Desktop
installers: all nineteen previous versions remain alongside `.49`. Previous
README/checksum list are retained privately; new handoff writes ran as ordinary
`ivy`. A private Mac installer copy matches the artifact, with no Mac installation.
No commit/push, history deletion, new source/permission/rule, OS logging change,
original VM reboot or Mac/UTM setting change occurred.

This corrects communication, not monitoring coverage. Status remains a single
root-authorized 30-second sample with delivery/gaps/capacity unconfirmed. Broader
human/screen-reader, representative/longer workload and original default-boot
gates remain open. Current `resources`/`sustained` tiers still explicitly pin `.48`;
repin/verify before any future run against a changed installed artifact.
