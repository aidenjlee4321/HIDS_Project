# Portfolio demonstration plan

**Priority set by the owner:** a presentable engineering portfolio project;
a general-purpose product release is a distant goal. No new feature work is
needed unless it removes a demonstrated obstacle to this walkthrough.

[Remaining roadmap](#remaining-roadmap) · [Demo walkthrough](#demo-walkthrough) · [Verified baseline](#baseline-acceptance-checklist--59)

## Remaining roadmap

Updated December 1, 2026.

December 2 work ordering follows the owner's
[current limitation priorities](implementation/product-utility-roadmap.md#current-limitation-priorities).
Complete independent reliability, accessibility, reproducibility and private
presentation preparation before work needing owner participation or approval.
The manual and publication acceptance gates below remain required for their
respective claims; a pending gate does not block unrelated approved preparation.

**Destination:** a reliable, understandable portfolio demonstration with a short
recording and accurate repository materials. General product readiness remains
deferred. This is a plan; documenting a phase does not mark it implemented or
authorize publication, new data access, collection or rule meanings.

### Starting point

- `.60` presentation polish is now installed and tested; [execution record](validation/portfolio-polish.md). Local checkpoint `6096535` still contains the preceding `.59`; new changes are uncommitted and nothing has been pushed.
- The latest actual-data browser demonstration passed 18 walkthrough checks and
  six SSH-evidence checks. Its screens were visually inspected. Record details,
  search, finding-to-source navigation, expiry and logout worked.
- The interactive terminal-menu attempt encountered unreliable forwarded keyboard
  input. A subsequent VM restart was observed; its cause is unconfirmed. After
  disk unlock, package integrity, original data, empty choices and stopped services
  were checked again. Kernel `7.0.0-44-generic` was observed after recovery.
- These observations do not establish a successful manual presentation or a new
  full reboot-acceptance result. The exact older receipts remain separately pinned.

| Order | Deliverable | Completion gate |
| --- | --- | --- |
| P1 | Reliable interactive demo environment | Two uninterrupted walkthroughs using the normal menu/browser route |
| P2 | Activity-first landing page | Authorized snapshot information is useful above the fold; accessibility and scope checks pass |
| P3 | Simpler operator menu | Common viewing actions are easy to find; existing command/authorization behavior is preserved |
| P4 | Reviewed 2–3 minute demo recording | The final tested build is shown clearly, with private information excluded |
| P5 | Publication-ready repository | Claims, links and media match the build; owner approves the exact commit/push |

P1 takes priority. Drafting the P2/P3 layouts can proceed while diagnosing the VM,
but their installed acceptance requires a usable environment. Freeze the recording
only after P1–P3 pass. Complete publication preparation before requesting Git approval.

### Execution status — December 1

P2/P3 are implemented and packaged in `.60`, with the regression, synthetic browser,
fresh/upgrade, installed browser and expiry checks passing. Two consecutive
short-script agent-operated keyboard rehearsals passed through menu 11, process
detail, SSH finding/original message, stale status, logout and revocation with UTM
capture off. P1 remains open for two complete runs of the longer menu 2 → 1 → 11 → 12
walkthrough. Pointer/fast text forwarding remains unreliable; use the GNOME HIDS
application entry instead of the terminal shortcut associated with capture.
A reviewed private 2:20 automated recording and matching captions are prepared;
they do not establish human or screen-reader acceptance or authorize publication.
Post-restart/rehearsal independent preservation passed all 25 checks.
See the [execution record](validation/portfolio-polish.md) for exact evidence and limits.

### P1 — Make the interactive demonstration repeatable

1. Preserve the existing installer, records, keys, choices and failed receipts.
   Inspect available VM/OS evidence around the input failures and restart before
   attributing either to HIDS or changing the environment.
2. Check the normal login, terminal focus, modifier-key release, password entry,
   menu launch and isolated-browser launch. Keep a distinction between automation
   input faults, desktop faults and application failures.
3. Run the read-only walkthrough below through the ordinary menu/browser route.
   Repeat it once without hidden recovery steps. Check that viewing starts no
   source, logout removes access, and browser closure leaves viewing stopped.
4. Verify the data/choice baseline and package afterward. Record the actual build,
   kernel, access route and any remaining uncertainty; retain the passing automated
   browser demonstration as separate evidence.

**Done when:** two interactive runs complete without unexplained interruption,
authentication-entry problems or TLS-warning workarounds, with data unchanged and
sources stopped. Mark anything that still requires presenter participation honestly;
an automated browser pass does not close the manual gate. If the environment needs
a disruptive repair, prepare a reversible proposal and apply the standing approval
rules rather than treating this roadmap as blanket permission.

### P2 — Put useful saved activity on the first screen

1. Sketch a compact first screen using the existing authorized snapshot: available
   record/finding counts, clear links to activity and findings, and a concise
   indication that this is saved history.
2. Move lengthy source guidance and technical explanations into clearly labelled
   expandable sections. Keep essential snapshot, missing-information and stale/
   unknown-state limitations visible near the information they qualify.
3. Derive counts and summaries only from the existing bounded authorized view.
   Label any truncation or snapshot limits. Do not add disk-history scans, infer
   collection health, or call observation/storage time the actual activity time.
4. Verify desktop and narrow/enlarged-text layouts, keyboard order, visible focus,
   record/finding navigation, empty/unavailable states, logout and real expiry.

**Done when:** a reviewer can understand the project and find meaningful saved
activity within one minute, without scrolling through long explanatory text first.
Existing scopes, field meanings and freshness rules remain unchanged. Review the
changed frontend with the restricted Copilot workflow and independently check its
findings. Package and verify the resulting build before replacing the accepted one.

### P3 — Make common menu actions easy to find

1. Put activity viewing, findings viewing and source requirements in a short,
   clearly labelled viewing group. Group advanced setup, archival and evaluation
   operations separately; keep the scoped Stop action easy to reach.
2. Reuse the existing fixed commands and explicit scope flags. Retain established
   numeric shortcuts where practical. If navigation changes, update the menu help,
   installed guide, walkthrough and affected tests together.
3. Preserve ordinary-user execution, fresh root authorization and separate START,
   STOP and evaluation confirmations. A simpler label must not silently authorize
   broader history access, start collection or evaluate old records.
4. Exercise selection, cancellation, invalid input, interrupted authorization,
   browser closure and return to the menu through the actual interactive route.

**Done when:** viewing actions are understandable without reading all twelve
operations, advanced actions remain reachable, and existing safety/access behavior
passes its checks. Obtain a focused Copilot review of changed menu/launcher source;
keep the current reviewer restrictions intact.

### P4 — Produce the short demonstration

1. Freeze one passing installed artifact after P2/P3, preserving its predecessor.
   Update its version, checksum and receipt references; do not record changed UI
   while describing it as the older `.59` artifact.
2. Rehearse a 2–3 minute script: purpose and boundaries; one saved process record;
   one informational finding and its triggering entry; honest status limitations;
   logout and closure. Identify the records as historical controlled lab examples.
3. Capture only the app content needed for that story. Complete authentication
   privately; exclude passwords, bootstrap links, tokens, private keys and unrelated
   desktop content. Inspect actual source text before including it in public media.
4. Review the recording for legibility, pacing and accurate labels. If a wait is
   edited out, label the elapsed time. Do not portray a synthetic fixture or a
   pre-existing finding as newly collected/evaluated live.
5. Keep the reviewed recording private until publication is approved, and verify
   stopped services and preserved data after capture.

**Done when:** the complete recording is readable, accurate, locally playable and
matched to the final tested build. Prefer existing VM/browser capture capabilities.
Ask before any required Mac system setting, installation or permission change;
project/temporary-output approval alone does not authorize those changes.

### P5 — Finish the repository and publication handoff

1. Align the README, architecture explanation, prerequisites, walkthrough, current
   state and resume/interview notes with the exact recorded build. Distinguish
   implemented, experimental and deferred features, and explain AI assistance
   and personal contribution accurately.
2. Review screenshots/video and repository contents for private information; verify
   links and clearly identify synthetic media. State whether an installer is
   actually available rather than implying a hosted download exists.
3. Complete the affected test tiers and one final installed-demo/preservation pass.
   Record failures and corrections without relabelling earlier evidence. Reuse
   unchanged historical receipts with their original versions instead of rerunning
   unrelated suites after every wording change.
4. Prepare a concrete reviewable checkpoint. Request approval for its exact local
   commit and push to `aidenjlee4321/HIDS_Project` on `main`. The earlier approval
   for commit `6096535` does not authorize another commit or a push.
5. After approval, verify the commit and remote result, and check any published
   media/link from a reviewer's perspective. Publishing a release asset or video
   elsewhere needs its own intended destination and authorization.

**Done when:** the approved repository presentation and recording agree, public
links work, known limits are easy to find, and the owner can explain the demonstrated
design choices. Then stop feature expansion and reassess the project's value and
next investment with the owner.

### Execution and stopping rules

Use small reversible changes and the existing verified workflow. Review relevant
source changes with Copilot; never provide credentials or native security records,
and do not claim review of files excluded by its allowlist. Run checks appropriate
to the change, then verify the integrated artifact before a new handoff. Preserve
old installers and all historical evidence. Do not reset an evidence baseline or
change OS logging to make a test pass.

Continue routine diagnosis and implementation within existing approvals. Pause for
commits/pushes, fundamental architecture/access/value decisions, Mac system changes,
or a blocker requiring owner action. At 18% weekly usage remaining, notify and pause
as agreed; an owner instruction to resume continues work. This planning task itself
does not begin P1–P5 implementation or authorize another Git operation.

## Baseline acceptance checklist — `.59`

- [x] Close `.59` live SSH evidence acceptance and restricted runtime Copilot review.
- [x] Promote the passing build and verify original data/keys/empty choices,
  stopped services, exact payload and preserved older installers. Every failed receipt remains.
- [x] Verify the read-only walkthrough components on the dedicated Linux 2 lab VM:
  actual `.59` browser record/finding navigation, search, keyboard use, logout,
  independent sample expiry and stopped-source access. This is automated rehearsal;
  a human presentation or screen-reader pass is not claimed.
- [x] Add an inspected, clearly labelled synthetic UI screenshot with provenance.
  A live recording remains optional; do not present the fixture as live capture.
- [x] Check entry-point links, architecture claims, prerequisites and evidence scope.
- [x] Prepare draft engineering explanations, resume bullets and interview questions;
  retain explicit contribution/AI-assistance and evidence limitations.
- [x] Obtain the owner's local commit approval, conditional on an additional test pass.
- [ ] Obtain push approval before publishing the checkpoint.

Accepted `.59` and exact receipts are in [current state](current-state.md).
The installed automated browser rehearsal passed 18 checks plus 8 controller checks
at `/opt/hids-status-ui.i1bxvw46/report.json`; new-scope/real expiry acceptance
passed 15 checks at `/opt/hids-evidence-installed.bmttegnx/report.json`.
The live SSH source/API/native-browser test passed in its explicitly labelled split
lab topology. Native process first-install/capture/browser/reboot receipts remain
`.47`; do not describe them as a `.59` rerun.

<a id="demo-walkthrough"></a>

## First five-minute presentation — preserved lab history

Use the dedicated Linux 2 lab VM, already prepared with `.60`. Keep collection
stopped and its historical test records intact. This presentation demonstrates
saved observations and previously produced findings; it does not pretend to
create events or findings live. Public images remain synthetic unless separately
inspected and sanitized. The presenter should personally run these steps before
an interview; automated checks do not establish presentation fluency.

1. **Purpose and boundaries (30 seconds).** Explain local monitoring and explainable
   informational findings. Show the README's collector, validation/store, root
   authorization and ordinary-browser boundaries. State the tested Ubuntu target.
2. **Show source requirements (45 seconds).** Run `hids-menu`, choose **2**, and
   explain why saved choices and an eligible source do not authorize collection.
   Do not choose Start. Explain that opening/closing a view is independent of Stop.
3. **Inspect saved activity (75 seconds).** Choose **1**, open a process record and
   its original fields. Explain thread exit versus whole-process exit. Missing
   executable/user/calendar activity time stays missing; receipt time is not a
   substitute. Identify the examples as retained controlled lab intervals.
4. **Explain a saved finding (90 seconds).** Close the viewer, choose **11**, open
   the historical informational SSH finding and its **Triggering SSH entry**.
   Show the recorded condition, manual-evaluation label and benign explanations.
   Explain menu **10**'s separate future preparation, collection, confirmed Stop
   and evaluation workflow without executing it on old history. An invalid-account
   message is not an attack verdict or a failed password check.
5. **Show honest uncertainty and closure (60 seconds).** Log out and confirm detail
   access disappears. Close the viewer, then choose **12** for the separately
   authorized evidence sample. With collection stopped, retention/gap/capacity stay
   unconfirmed. After 30 seconds the sample becomes stale; saved history remains
   usable. Close the viewer and leave collection and viewing stopped.

## Optional later live demonstration

Prepare a separate nonpersonal installation before a live capture presentation;
keep Linux 2's original history/keys/empty choices untouched. Start only an explicitly
selected source, perform one controlled ordinary child-process or loopback SSH
operation, confirm Stop and inspect that interval. A new informational SSH finding
requires preparation **before** its new interval and separate evaluation **after**
confirmed Stop. Never evaluate old history or delete records to clean up a demo.
The 100-record SSH trial budget and finite activation/evaluation limits still apply.

Cold nested Chromium correctly became stale before rendering positive evidence in
some trials. The passing `.59` live test used a native sandboxed Linux 2 browser
with the isolated guest backend through a temporary pinned loopback SSH forward.
That test topology is not a product remote-view mode, a `.59` reboot result or
proof that every cold machine can show a 30-second sample before expiry.

## Materials and review

The repository README is the entry point. Draft [resume bullets and interview preparation](PORTFOLIO_NOTES.md) explain the engineering decisions and claim boundaries. Keep installation prerequisites in
`packaging/DEVELOPMENT.md`, detailed operation in `docs/USER_TRIAL.md`, and artifact
and acceptance status in `docs/current-state.md`. Use the architecture diagram to
explain responsibility and privilege boundaries; historical design documents are
not proof of implemented features.

The final review should answer: Can a reviewer understand the goal in one minute?
Can they tell what runs, which evidence is synthetic/live, and what remains missing?
Does the demonstration work without hidden cleanup or deleting data? Do its claims
match the pinned build? Is every screenshot free of private information?

Deferred beyond this milestone: new process enrichment, event-time calibration,
additional detectors, correlation, unattended monitoring, wider platform support,
and production release gates. Existing security and data-preservation requirements
continue to apply to the portfolio build.
