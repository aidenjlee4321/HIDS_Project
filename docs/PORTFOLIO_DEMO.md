# Portfolio demonstration plan

**Priority set by the owner:** a presentable engineering portfolio project;
a general-purpose product release is a distant goal. No new feature work is
needed unless it removes a demonstrated obstacle to this walkthrough.

## Acceptance checklist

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

## First five-minute presentation — preserved lab history

Use the dedicated Linux 2 lab VM, already prepared with `.59`. Keep collection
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
