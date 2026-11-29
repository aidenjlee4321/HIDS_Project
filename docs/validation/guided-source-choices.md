# Guided source-choice menu acceptance

November 14, 2026 (Pacific). Continued the usability roadmap within D-14a root
consent and existing local packaging authority.
[Contract](../implementation/guided-source-choices.md).

## Delivered scope

Menu **7** calls fixed root `hids-sources choose`: metadata-only source explanations,
explicit local numbers/none, review/removals and separate START or SAVE NONE.
Nothing is preselected. Cancellation and invalid/ineligible input save/start nothing.
The existing manager independently checks the original revision/fingerprint,
current eligibility, ownership and capacity after consent. Human prompts release
the source lock, including older menu 3/4 Start/Stop. A failed initialization with
retained ownership now requires confirmed scoped Stop before a later confirmation
can replace that record. Partial-source initialization isolation is unchanged.

No new HTTP route/scope, browser source control, service, source fields, logging,
trust policy, history deletion or unattended activation was added. This delivers a
guided terminal path in the everyday menu; the separate manual browser setup trial
is neither integrated nor silently replaced. The shared-manager guard applies to
the updated installed module, not an unmodified historical manual installation.

## Immutable inputs and verification

Final source `hids-src-20261115T074001Z-0179617e3b2d`, 490 files, manifest
`9542552b0b6afe88b03d4ab763fae2a2cb9ab0f346e7ec5ce66eb1ee855d639d`;
private VM root `/home/ivy/hids-copilot-build.uwa242qg/verified/`.
Later handoff/evidence documents are newer than the packaged runtime source.

The named 13-phase workflow passed **274 Python tests, 48 client tests and 13
HTTPS assertions**, TypeScript and three builds. Report:
`/home/ivy/hids-copilot-build.uwa242qg/guided-release-checks/run-20261115T071600Z-3d5bea850aec/report.json`.
Twelve guided-choice tests cover fixed/unsafe/disabled input, cancellation,
pre-consent capacity/ownership refusals, empty choice semantics, fresh confirmation,
partial failure reporting and a real temporary store/manager with fixture adapters.
Additional regressions prove failed-ownership preservation until Stop and unlocked
legacy prompts. No unit fixture opens a real source.

Synthetic browser checks passed 18 readability, 16 navigation and 13 setup cases,
with the updated source guidance. Root cleanup/preservation report:
`/opt/hids-navigation-ui.j8iz8fi1/report.json`; named workflow:
`/home/ivy/hids-copilot-build.uwa242qg/navigation-ui.135adess/run-20261115T071657Z-eec7b60ba301/report.json`.
No real records, drafts or grants were used by those intercepted browser fixtures.

## Copilot findings and disposition

Restricted source-only Copilot review identified replacement of failed-instance
ownership and legacy prompts holding the source lock. Both were corrected and
regression-tested. Review also proposed changing partial-source initialization;
that was not applied because the approved D-14a behavior and existing regressions
preserve independent selected-source outcomes, without silently changing consent.

Final follow-up `hids-copilot-review-a9c4cdeb21184b1a95ad5b313c608abc`, packet SHA-256
`794c75fc0070775d7a5a51cf5b453337e2d416e4eb9a04efe832bf576c3e3121`, suggested
blocking failed `prepare()` without an ownership record. Inspected Audit/Process
prepare methods only read recognized configuration and generate identifiers; they
do not initialize, subscribe, publish a start grant or start a unit. There is no
owned activation to clean up on that branch. The existing process-prepare regression
and confirmed-subset test cover that distinction. This suggestion was not applied;
no safety proof is inferred merely from Copilot review. All review jobs used no
tools/file edits and received no credentials, keys or retained payloads.

## Package

Installed development `.25`: `hids-development_0.1.0~dev20261115.25_arm64.deb`,
**3,086,272 bytes**, 663 payload files, SHA-256
`2a14f027ebf8a09b27026ef588f6da4d0ef89d763bea7d5f1e69a606b680022b`.
Private artifact under `/home/ivy/hids-copilot-build.uwa242qg/development-packages/`;
verified Mac copy under `/private/tmp/hids-first-build/`.
The builder reverified existing native report/source and binary SHA-256
`e5afaa5b01e38fa9d3768f96996ad5ca5c6fcdffae3073d331677147c7c11639`.
No new dependency installation was needed. Intermediate `.24` was built but not
installed or added to the desktop; `.25` supersedes it with the legacy-lock fix.

Fresh copy-on-write Ubuntu installation passed **18 checks**:
`/opt/hids-package-acceptance.6h678f_9/report.json`.
`.23` to `.25` upgrade passed **20 checks**:
`/opt/hids-package-acceptance.6lx0hgj0/report.json`.
Both preserve host state and do not constitute a fresh full-VM boot trial.

Actual stopped Linux 2 installation passed **25 status/permission/preservation
checks**: `/opt/hids-status-install.6radz9mi/report.json`.
The ordinary user's real terminal/sudo menu passed **19 checks**:
`/opt/hids-operator-acceptance.m1zxwlxz/report.json`. Guided initial/final cancellation,
unsupported source refusal, fixed desktop dispatch, old Start/Stop cancellation
and lock acquisition while prompts wait all passed. Neither START nor SAVE NONE
was accepted on the production VM. Choices/configuration/keys/process bytes,
original logging/M3/M4 baseline, stopped units and absence of a start grant passed.
The actual positive consent path uses the real store/manager only in isolated
fixtures with fake adapters; it did not repeat collection or append real choices.

Actual ordinary sandboxed Chromium over direct-leaf HTTPS passed **11 browser
checks**, with root cleanup and preservation:
`/opt/hids-status-ui.z7uzmgm0/report.json`; child report
`/home/ivy/hids-copilot-build.uwa242qg/status-ui.ha30ldlu/report.json`.
It exercised real saved records, keyboard detail return, narrow layout, actual
status staleness/no polling and logout. No real-data screenshot or TLS bypass.

Independent final proof `/opt/hids-guided-final.8j9xapzd/report.json` passed all
**12 checks**, including **42 installed-module synthetic fixture tests** for guided
choices, manager lifecycle, draft sessions and old source consent. Fixtures use
private temporary stores/fake adapters; production configuration/process bytes
were compared before and after. The original **396-file/policy/source-prefix**
baseline and clean package verification passed; installed code/all three asset
families match the tested stage. An initial proof invocation named the wrong test
class and stopped before test execution; the corrected invocation above passed.

Actual choices remain empty/version 1/revision 8; no process grant exists. All
HIDS sources/viewer are stopped. Six process events/two clean intervals, 19 M4
events, one informational finding and 16 unevaluated events remain unchanged.
The desktop has `.25`, updated instructions/checksums and all eight older
installers (nine total; intermediate `.24` is not there). No Git commit/push, Mac
settings/installations, source activation, logging change or history deletion.

The everyday guided terminal slice is delivered. Broader hands-on accessibility/
user acceptance, optional browser setup integration, live telemetry and protected
search/evidence features remain separate roadmap work. Automated tests do not
establish full accessibility certification, continuous monitoring or v0.1 readiness.
