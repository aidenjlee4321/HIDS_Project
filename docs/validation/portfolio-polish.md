# Portfolio readability checkpoint — November 29–December 1, 2026

## Scope and artifact

The owner approved starting the [portfolio roadmap](../PORTFOLIO_DEMO.md#remaining-roadmap).
This checkpoint changes presentation only: existing frozen-snapshot counts precede
the activity lists; lengthy source instructions use a keyboard-operable disclosure;
the menu groups viewing, checks/Stop, and collection/maintenance. All numeric
shortcuts, fixed command arguments, confirmations and access scopes stay unchanged.
Source status is still a separate expiring sample, never a live health claim.

Installed candidate: `0.1.0~dev20261129.60`, 3,309,674 bytes.
SHA-256: `086d7b2a08fd54f27b26900f173470030d216055ef6f45994524dcd268afdc1b`.
Immutable source: `hids-src-20261129T091251Z-1bf93af30c27`;
manifest `9889f6fef82b57c701bd61da71f13183ccfd701d961a247df96b4c9d45b33f0d`.
The preceding `.59` installer remains preserved. No commit or push is authorized
by this implementation approval; `6096535` remains the local checkpoint.

## Executed checks

Paths below refer to private receipts on Linux 2, not downloadable release assets.

| Check | Result and receipt |
| --- | --- |
| Regression/build | 433 Python, 65 client, 13 HTTPS checks; types and three frontend builds passed. `/home/ivy/hids-copilot-build.uwa242qg/portfolio60-workflow/run-20261129T091358Z-e5276bd9de5c/report.json` |
| Synthetic browser | Seven phases passed. Navigation adds first-screen counts, activity-before-guidance ordering, and keyboard disclosure checks. `/home/ivy/hids-copilot-build.uwa242qg/portfolio60-browser/run-20261129T091555Z-b7fca799f7cb/report.json` |
| Isolated fresh installation | 18 checks passed. `/opt/hids-package-acceptance.4cbubhuh/report.json` |
| Isolated `.59` → `.60` upgrade | 20 checks passed. `/opt/hids-package-acceptance.0nu3j6wd/report.json` |
| Original installation/status | 25 checks passed, including preservation and real expiry. `/opt/hids-status-install.5oyfzuqy/report.json` |
| Actual installed browser | 18 browser plus eight controller checks passed, including search, SSH finding/source navigation, narrow layout, keyboard focus, real stale transition, one status request and logout. `/opt/hids-status-ui.34l49vh4/report.json` |
| Installed SSH evidence | 15 checks passed, including old-scope refusal, actual read-only mount, real expiry, no added source authority and cleanup. `/opt/hids-evidence-installed.qdtdmrfm/report.json` |
| Real terminal menu | 19 checks passed, including sudo, invalid input, cancelled Start/Stop, guided choices and archival refusal/no mutation. `/opt/hids-operator-acceptance.0bcvwyic/report.json` |
| Independent final proof | 25 checks passed; exact 789 regular files/one symlink, original stores/keys/choices, 22 installers, no authority, all product services stopped. `/opt/hids-final60.1gcdvspj/report.json` |
| Post-restart and rehearsal preservation | December 1: all 25 independent checks passed again after the owner restarted Linux 2 and the interactive viewers closed. `/opt/hids-final60.vbxaf10a/report.json` |
| Installer handoff | All 22 Desktop installers hash-verified; preceding 21 retained, guide updated. `/opt/hids-handoff60.nn8aosu1/report.json` |

The existing native collector binary is unchanged, pinned to
`e5afaa5b01e38fa9d3768f96996ad5ca5c6fcdffae3073d331677147c7c11639`.
The build checked the matching earlier native source/report. This does not relabel
historical native/full-VM `.47`, resource `.48`, or live SSH evidence `.59`
receipts as new `.60` executions.

Restricted Copilot source review completed with tools disabled and zero code
changes. Job `hids-copilot-review-f27209a28ef84274aba3d19197981de7`, packet
`a17923507a45b23dadb7f34e07ff1a53c13a2e15989f864b4c489d41761e94b7`;
result `/opt/hids-portfolio60-review.hf28iq49/result.json` reported no concrete
defect. Only selected source files were supplied, never native records or credentials.

## Preserved intermediate failures

The first source archive contained Mac metadata entries and failed exact snapshot
inventory verification before tests. A new metadata-free archive extracted into
a separate directory passed the same manifest verifier; the guard was unchanged.

Two installed-browser controller attempts failed because the ordinary browser
worker could not traverse private copied-source directories. Receipts remain
`/opt/hids-status-ui.mgf8nchq/report.json` and
`/opt/hids-status-ui.p767lzuf/report.json`. The retry made only the root-owned
copied source directories readable/traversable; private records, credentials and
test results stayed private. Source bytes, app permissions and preservation guards
did not change. Both failed controllers confirmed stopped services and preserved
process/M3/M4/logging state; neither counts as a browser pass.

## Interactive environment and remaining gates

Linux 2 is on its existing `7.0.0-44-generic` kernel. The previous boot's journal
ends in an orderly poweroff sequence; no kernel-panic explanation was established.
The initiator remains unidentified. No reboot or boot-setting change was made here.

The agent operated the actual UTM login/menu/browser route. Paced existing-password
entry succeeded. The `.59` view opened a saved process record, became stale,
logged out and returned to the menu. The `.60` grouped menu opened option 11;
keyboard navigation reached SSH finding details and the controlled loopback
triggering entry, then logout cleared records and browser closure returned to
the menu with authorization revoked. These are agent-operated UI observations,
separate from the automated browser receipts and human presenter acceptance.

Fast forwarded text and pointer clicks remained unreliable during that rehearsal.
Keyboard navigation worked with paced keys and fresh observations. The existing
SPICE integration service was active; reconnecting it did not establish a complete
input repair. No Mac settings changed. These earlier partial observations did not
close P1 or human/assistive-technology testing.
Do not describe the recording as human presentation or live collection.

### December 1 restart and keyboard route

The owner explicitly reported restarting Linux 2 because the VM captured the mouse.
This explains that interruption; it does not establish the initiator of the earlier
orderly shutdown. The resumed boot was `ccf06b84-ee05-47c5-960b-b8f41c4a73d8`,
still on `7.0.0-44-generic`. No reboot was initiated by the agent.

Avoid the forwarded Ctrl+Alt+T terminal shortcut in this setup: modifier forwarding
had coincided with UTM input capture. Instead, Super+A, a paced `hids` search and
Enter successfully opened the installed HIDS application entry without capture.
Consult UTM's current Capture Input help for its release shortcut; displayed help
varied between Control/Option and Command/Option, so no universal release shortcut
is asserted. Read-only checks found sticky, slow, bounce and mouse keys disabled;
no accessibility or Mac setting was changed. Pointer activation remained unreliable.

After an initial exploratory pass, two consecutive **short-script** keyboard runs
completed through ordinary menu **11**, at status-sample times **10:22:39 UTC** and
**10:24:18 UTC** on December 1. Each used a newly authorized viewer, the activity
skip link, a process detail, the SSH finding, its triggering original message,
stale collection status, logout, and browser closure. Both visibly reached
**Locked** with records cleared and returned to **Dashboard closed and authorization
revoked**. UTM's Capture Input checkbox stayed off. Keys were paced with screen
observations; no TLS-warning workaround or collection action was used.

These are actual agent-operated desktop observations, separate from the automated
recording and browser receipts. They validate the short recording route, **not two
complete executions of the longer menu 2 → 1 → 11 → 12 walkthrough** below the
roadmap. P1's longer-route gate therefore remains open. Human presentation fluency,
screen-reader acceptance, reliable pointer forwarding and fast typing remain
unproved. The post-rehearsal final proof above confirms all retained state unchanged,
all services stopped and no reusable source/rule authority.

## Private recording and final preservation

The automated actual-installed walkthrough passed six browser checks and five
controller preservation/cleanup checks. Receipt `/opt/hids-status-ui.6g7vj7rh/report.json`;
private output `/home/ivy/hids-copilot-build.uwa242qg/status-ui.nszvg2vf/`.
It shows the saved snapshot, process detail/original fields, informational SSH
finding and its controlled loopback message, real stale status and logout.
The interaction timeline is 140 seconds; the original VP9/WebM file is 147.08
seconds including initial blank browser startup, 1280×800 at 25 fps, without audio.
Its SHA-256 is `190b1ad688d13044192e39b213a020345b0785708304d6dc57ac50c3bb2b07f1`.
Full decoding completed and sixteen sampled frames plus the full-size overview
were visually inspected. No credentials, bootstrap address, private keys, unrelated
desktop or personal SSH identity are displayed; the visible SSH account/address
are the controlled acceptance name and loopback source. Internal lab record IDs
remain present in the original-field demonstration. Keep the video private until
its publication destination and final presentation are approved.

The normal terminal test was adapted privately to current revision 26 rather than
historical revision 8, and tests invalid selection 999 rather than treating the now
supported SSH source as unsupported. Its initial attempt found the root workflow
lock absent after reboot; restoring only that empty root-owned lock allowed the
unchanged menu operations to run. The failed attempt generated an Ubuntu Python
crash notice. Crash metadata identified this private test wrapper and an older
Copilot controller report, not a demonstrated desktop/kernel crash. Reports remain
intact; the local notice was cancelled without transmitting it.

The final proof independently checked 142 unchanged capture/storage/rule/access
source inputs against `.59` (excluding the presentation-only menu), as well as
all original manual-demo retained byte hashes. Historical `.59` live evidence and
`.47`/`.48` receipts stay explicitly historical. Publication remains separately gated.


A separate edited copy removes only the first 7.2 seconds of blank startup. It is
139.88 seconds, 1280×800/25 fps, without audio. No capture/status wait is shortened.
The original is retained. Edited SHA-256:
`ed7323d297740ac5188056ff39dfe071e17c6830def2f1048c2cc680d847996b`.
Private Mac review files are under `/private/tmp/hids-portfolio60-artifacts/`:
`hids-portfolio60-trimmed.webm` and its matching `.vtt` captions. The opening frame
was separately decoded and inspected. Captions identify automated playback,
historical controlled lab data, stopped collection, informational-only findings,
unknown/stale status and the development-build boundary. They add presentation
context without changing the dashboard. These files are not repository media or
published release assets.
