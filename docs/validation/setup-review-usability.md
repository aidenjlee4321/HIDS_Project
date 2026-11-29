# Source-choice review usability and lifecycle acceptance

November 14, 2026 (Pacific). Continued the Phase 2 work within existing D-14a
setup consent and P-01–P-04 packaging authority.
[Contract](../implementation/setup-review-usability.md).

## Change and scope

The separate setup UI now labels saved choices, local checkbox edits, initial
suggestions and prepared root review separately. Disabled sources explain their
requirements and saved-choice state. Changing choices invalidates the current
display request: an older response cannot display a review for different choices.
Only one request is pending, with a readable busy state; logout and generation
changes discard late responses. Expired references disappear with an explanation.
Fieldset, checkbox descriptions, review heading focus and wrapped reference text
support keyboard/narrow/enlarged-text operation.

Local edits do not revoke an already copied reference; the screen explicitly says
so. Preparing a replacement or logging out invalidates the previous server draft.
Root independently checks consent/requirements. No HTTP source action, additional
token scope, source field or collection was added. This screen remains a separately
authorized setup/lab entry: the normal HIDS menu dashboard does not acquire a source
wizard. The package retains setup assets, but this update does not replace the
older separate manual setup installation/service. Synthetic checks exercise the
new built screen; do not describe it as newly served through the normal dashboard.

The setup server now rechecks session/scope/expiry while holding the draft insertion
or root-review lock. Logout/revocation update session/draft state atomically. A
request revoked between initial authorization and insertion refuses instead of
creating an orphan draft. Root review rechecks expiry after its initial prune.
Earlier review already pruned orphan sessions; a stale insertion alone did not
establish root-use authority. The verified expiry-check gap and orphan insertion
were tightened without changing the source manager or consent policy.

## Inputs and checks

Final source `hids-src-20261115T063750Z-e3d7ecf9031e`, 487 files, manifest
`1b4823cb2249e540258f4a64751d80251c18e69de0581277d68c36cc521bf3d1`.
Private VM root `/home/ivy/hids-copilot-build.uwa242qg/verified/`.
Later evidence/handoff documents are newer than the immutable runtime source.

The named combined workflow passed all 13 phases: **260 Python tests, 48 client
tests, 13 HTTPS assertions**, TypeScript and three frontend builds. Report:
`/home/ivy/hids-copilot-build.uwa242qg/setup-ui-final-checks/run-20261115T060849Z-8f193d24c989/report.json`.
The two new Python tests exercise revocation/logout/expiry between authorization
and insertion, plus expiry between initial prune and root consumption. Actual
collector and native source fields were unchanged; no live collection was repeated.

The named browser workflow now includes the setup build as a third phase, alongside
existing dashboard readability/navigation checks. **13 setup, 18 readability and
16 navigation checks** passed. Reports:
`/opt/hids-navigation-ui.tzhoxps6/report.json` and
`/home/ivy/hids-copilot-build.uwa242qg/navigation-ui.s916u2f6/run-20261115T060919Z-6c82446e64ab/report.json`.
Setup cases include saved ineligible choices, labelled keyboard inputs, changed
choices while a response waits, matching replacement, local-hide semantics,
375-pixel width/200% text, expiry, logout late response, suggestions versus consent,
server denial and the closed existing draft body/routes. All data were synthetic
and every unrelated request aborted. Temporary browser policy was removed and
source/viewer/configuration/keys/choices/process/M3/M4 preservation passed.
The synthetic narrow screenshot was visually inspected; no full accessibility or
screen-reader certification is claimed. An initial test installed its fake clock
after scheduling the timer and failed; it was corrected to install before page
load. That attempt is retained and superseded, not counted as acceptance.

## Copilot

Source-only isolated Copilot review raised the draft/session race for inspection.
After lifecycle corrections, follow-up job
`hids-copilot-review-d51c787963cb4cd9a6e680f990a15eea` found no concrete defect in
the supplied files. Packet SHA-256
`6003355205d2beea1686a2d5ecae4c5a0725acd5a80259363fd1c92f732f131f`.
No tools or edits were used, and no retained payloads/credentials/keys were sent.

## Package acceptance

Development package `.23` is **3,084,228 bytes**, 663 payload files, SHA-256
`49944bcbe77bb1d03cb9095d08c9ec21aa34776985fc06e6ce47d5a8c6ad36fb`.
Artifact `/home/ivy/hids-copilot-build.uwa242qg/development-packages/hids-development_0.1.0~dev20261115.23_arm64.deb`.
Builder reused/reverified the existing native source/report and production binary
`e5afaa5b01e38fa9d3768f96996ad5ca5c6fcdffae3073d331677147c7c11639`;
no new dependency installation was needed.

Fresh copy-on-write installation passed **18 checks**:
`/opt/hids-package-acceptance.f9gmizbt/report.json`.
`.22` to `.23` copy-on-write upgrade passed **20 checks**:
`/opt/hids-package-acceptance.7621wpku/report.json`.
Both preserved host state; neither is a fresh full-VM boot test.

Actual stopped Linux 2 installation passed **25 status/permission/preservation
checks**: `/opt/hids-status-install.o5rpsolv/report.json`.
Ordinary sandboxed Chromium over direct-leaf HTTPS passed **11 actual browser
checks**, plus root cleanup/preservation:
`/opt/hids-status-ui.vk76y3os/report.json`; child report
`/home/ivy/hids-copilot-build.uwa242qg/status-ui.joq_mspv/report.json`.
This checks actual saved-history rendering, keyboard detail return, real status
expiry/no polling and logout. It is not a newly served setup-screen trial.

Independent final proof `/opt/hids-setup-ui-final.hkgirntq/report.json` passed all
**10 checks**, including **10 pure draft lifecycle tests against the installed
module** (synthetic in-memory sessions, no production drafts), clean package
verification and installed code/all three asset families matching the staged build.
The original **396-file/policy/source-prefix** baseline remains intact; choices
are empty/version 1/revision 8, no process grant exists and source/viewer units are
stopped. Six process events/two clean intervals and M4's 19 events/one informational
finding/16 unevaluated records are unchanged.

The desktop trial folder has `.23`, updated guide/checksums and all seven previous
installers. Private verified Mac copy is under `/private/tmp/hids-first-build/`.
No Git commit/push, Mac settings/installations, logging changes, retained-history
deletion or source activation occurred.

Remaining Phase 2 work includes integrating the separately authorized setup into
the everyday opening workflow and broader hands-on accessibility/user acceptance.
Live delivery/gap/capacity, search and new evidence remain separate roadmap gates.
