# Ordinary-user operator menu — November 14, 2026 (Pacific)

The owner directed continued implementation of the usability roadmap. This
[R-02 first slice](../implementation/operation-workflow.md) wraps existing approved
root operations in an ordinary-user terminal menu and Linux application entry.
It introduces no new collection, session scope, privileged service, browser source
control, authentication policy or history-retention change.

## Delivered and reviewed

Search Linux applications for **HIDS**, or run `hids-menu` as an ordinary user.
The menu offers new history/status opening, readable source checks, separately
confirmed process Start/owned Stop, field/operation help and Quit. Only fixed sudo
commands can run; menu input never becomes command text, arguments or a file path.
The menu rejects root, mismatched UIDs, extra arguments and nonterminal use.
Opening/checking/closing does not start collection. Closing does not imply Stop.

The readable root overview separates choices, eligibility and component assessment
from delivery. It explains unsupported/absent fields, the unassessed Audit reader
and finite saved-choice history. The existing start path now checks its refusal
conditions before asking START. Full history, held ownership, unknown activity or
unmet process prerequisites cannot reach the prompt. The manager independently
reassesses after confirmation; Stop remains available at full history.

The 16-revision limit and all immutable revisions remain unchanged. A larger
history-preserving capacity migration, a browser source wizard and broader
accessibility/user workflow acceptance remain unfinished Phase 2 work. The menu
does not add live status or positive delivery/gap/capacity telemetry.

Copilot runtime/documentation review:
`hids-copilot-review-45c82c2eec784d96bda5892c5b514fea`, packet
`004cbd856da510b87d6ecc7ce2c478b79f4a19ccaa8c962603bac10209918200`.
One `gpt-6-luna` request, zero tools or applied changes, no concrete defect found.
Only inspected allowed source was supplied; no records, status samples, secrets
or credentials. Desktop/shell/build packaging was checked independently, not
represented as a file inside that restricted reviewer packet.

## Executed checks

Eleven new unit tests cover command injection attempts, root/setuid/nonterminal/
argument refusal, fixed dispatch, no authorization for help/exit/EOF/interruption,
capacity/ineligible/held-state refusal before consent, cancelled Start, fresh
manager handoff, Stop at full capacity and metadata-only delivery wording.
The narrow local test passed with the existing Mac Python. A wider local group
could not import FastAPI, so its required full execution used the existing pinned
Linux environment; no Mac dependency was installed.

Final immutable build source: `hids-src-20261115T023711Z-97c1d91eac49`, 469 files.
Manifest: `12a096896d5949325504bc8c5275cd2a4e08c22fb2330c1083ef2b4254461b1f`.
Named 13-phase workflow passed without skips: **234 Python tests, 40 client tests,
13 HTTPS assertions, TypeScript and three frontend builds**.
Report: `/home/ivy/hids-copilot-build.uwa242qg/operator-final-checks/run-20261115T014802Z-799e0070fe5b/report.json`.
Unchanged native/dependency inputs were reused only after the existing explicit
source/binary/recipe/provenance checks; no new collector behavior is claimed.

Independent disposable filesystem acceptance:

- Fresh `.20` install/reinstall: 18 checks passed, including ordinary menu/terminal
  desktop packaging and absence of autostart, preserved host state:
  `/opt/hids-package-acceptance.ptuj85ke/report.json`.
- `.19`→`.20` upgrade/reinstall/downgrade refusal: 19 checks passed, preserved host
  state: `/opt/hids-package-acceptance.un69h3we/report.json`.
- Both retain existing configuration SIGKILL/retry and identity/history checks.

Actual stopped update and status/history regression: all **25** checks passed at
`/opt/hids-status-install.0ywpbhhy/report.json`. This includes byte-preserving
installation, explicit/legacy scopes, real expiry/restart, private file/namespace
boundaries, invalid status and capture-timeout independence. Its private backup
and full report remain on Linux 2.

The installed operator acceptance used a separate verified snapshot,
`hids-src-20261115T024040Z-96627172f1fd`, manifest
`b7a39bf733a596af1e7289f1d266f392d1b70505d60ab9bc40ceb3b7ed4bff42`.
Differences from the build snapshot are the test's explicit isolated import path
and updated trial instructions; runtime files match the reviewed build.
All **15** installed checks passed:
`/opt/hids-operator-acceptance.t4lq7ts7/report.json`.

The test ran the actual installed menu as ivy on a fresh controlling PTY, used
one real sudo password prompt, read source metadata, cancelled both START and STOP,
returned to the menu and exited. Authentication used the already authorized VM
password only in memory/private terminal input; no transcript/password was saved.
Invalid menu input, direct ordinary-user source access and nonterminal/root menu
use were refused. Config/choices/keys/process bytes and M3/M4/logging were unchanged;
sources/viewer remained stopped and no start grant existed.

The real desktop file was parsed under the ordinary account. Final verification
also passed `desktop-file-validate` and ordinary-account global desktop lookup.
This proves registration/terminal dispatch metadata and the installed terminal
workflow; it is not a claim of automating a GNOME application-menu click. The
existing actual-browser acceptance is reused because frontend assets are identical;
the new menu's fixed Open dispatch is covered separately by unit checks.

## Artifact, preservation and handoff

Installed version: **`0.1.0~dev20261115.20`**, 3,080,926 bytes.
SHA-256: `094013f8541bb1b3b7c6ff04712fbacff8d44d6efa48d7d7a5738bb37d66b325`.
VM artifact: `/home/ivy/hids-copilot-build.uwa242qg/development-packages/hids-development_0.1.0~dev20261115.20_arm64.deb`.
Verified Mac temporary copy: `/private/tmp/hids-first-build/hids-development_0.1.0~dev20261115.20_arm64.deb`.
The package adds sudo as a declared runtime dependency, without altering its policy.

All **12** final independent checks passed:
`/opt/hids-operator-final.qfdgbjlk/report.json`.
The original 396-file/logging/source-prefix baseline matches, installed package
verification is clean, code matches the verified build, browser assets are unchanged,
the desktop entry is registered/valid, installed instructions cover the menu,
choices remain empty at revision 8 and no start grant exists. All source/viewer
units were required inactive. Six process records and original M3/M4 history remain.

The Linux 2 desktop `HIDS First Build` folder contains `.20`, updated instructions
and verified checksums, retaining all four earlier desktop installers. Its previous
instructions/checksums were privately backed up. No source activation, history
deletion, OS logging/global-trust change, Mac system setting, commit or push occurred.
This evidence/handoff follows the immutable build snapshot; no test result is
claimed to have been bytes already inside that snapshot.
