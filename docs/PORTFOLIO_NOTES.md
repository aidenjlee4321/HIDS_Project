# Portfolio explanation and interview preparation

These are draft presentation materials, not claims of a published release.
Use the exact accepted build and test receipts in `current-state.md` when adding
numbers. Describe your own contribution and AI assistance accurately; be prepared
to explain and modify the code you present.

## Short project description

HIDS is an Ubuntu host-monitoring project with native C++ collection, independent
Python validation and private SQLite storage, and an authorized local dashboard.
It demonstrates explicit collection consent, privilege separation, bounded failure
handling, and informational findings that link back to the observed event.
The available development build is deliberately narrower than production endpoint
protection: missing context, unknown collection health, and detection limits remain
visible rather than being replaced with optimistic claims.

The [capability matrix](PORTFOLIO_CAPABILITIES.md) distinguishes preserved `.60`
from optional `.85` and links exact evidence. The optional branch now demonstrates
later executable/numeric-UID samples and request-linked dossiers; it does not
verify the actor at an earlier event, process lifetime or ancestry. The
[pinned lab recipe](../packaging/OBSERVATION_LAB.md) is a controlled reproducibility
procedure, not a public download or broad deployment claim.

## Draft resume bullets

- Developed an Ubuntu host-monitoring pipeline using C++20 collectors, Unix-domain
  sockets, independently validated Python ingestion, SQLite, and a React/TypeScript
  dashboard served through a protected local HTTPS API.
- Implemented explicit source authorization, separate unprivileged service roles,
  bounded storage and snapshot access, and explainable single-event findings;
  validated failure recovery, access isolation, and installation/upgrade behavior
  through automated and controlled live-VM tests.

Adjust the verbs to reflect what you personally designed, implemented, and can
defend. Do not describe the project as production-grade, broadly deployed, a
complete intrusion detector, or a proven prevention system.

## Engineering decisions worth explaining

**Separate collectors from the store.** Native code handles the OS-facing source
and outgoing representation; Python validates independently before owning SQLite
writes and rule evaluation. The extra process/IPC boundary adds lifecycle and
backpressure complexity but permits distinct identities and validation boundaries.

**Root authorizes; it does not run everything.** Root coordinates explicit starts,
scoped access, and lifecycle operations. Collectors, storage services, and the
browser have separate ordinary identities. This reduces ambient privilege; it does
not make a compromised journal reader harmless, since its service-time journal
access can exceed the product's exact filter.

**Snapshots make access and meaning bounded.** A fresh authorization exposes a fixed
view of selected stored records. That makes paging and access expiry tractable but
means the display is not a live feed. A stale status sample and saved event history
must be explained separately.

**Evidence is not a health or attack verdict.** A successful new event commit can
support an activation-scoped retention observation. READY, a connection, a duplicate,
or an empty interval cannot. Likewise, a matching SSH message supports the precise
informational condition, not an inference about intent or a failed password check.

**Preserve failures and history.** Capacity is bounded without automatic pruning;
unknown schemas and unconfirmed outcomes fail visibly. Old failed test receipts
remain distinct from corrected passing runs. This costs convenience and requires
careful recovery design, but avoids silently fabricating a clean result.

**A request link is not an actor identity.** A fork/exec notification can request
a later lookup; even equal endpoint witnesses cannot exclude an intervening exec
or user change. Preserve executable bytes/numeric UIDs as separate observations,
with field availability and timing, rather than retitling the earlier event.
Reported PID groups are useful navigation without claiming process entities.

**Reproduce a small experiment before adding scope.** Pin artifacts, runtime and
frontend inputs, fixture code/binary, guest identity and browser assets. Separate
original-host copy-on-write installation gates from capture-guest trials. A
casebook verifies inputs, while independent execution receipts establish results.
A refused wrong-host attempt remains failed evidence; guards are preserved.

## Questions to rehearse

- Trace one event from the native interface to a dashboard detail. Which boundaries
  independently validate it, and what happens if an acknowledgement is lost?
- What happens after a backend crash or reboot? Which data survives, and why does
  retained configuration not constitute fresh collection/evaluation authority?
- What can each service identity read or write? What risk remains in the journal
  reader, shared backend identity, root coordinator, and browser preparation?
- How do missing executable/user/time fields constrain a rule or its explanation?
- What do synthetic, isolated-install, live-source, browser, and resource tests
  establish separately? What has not been tested on a representative deployment?
- Why is a matching requesting event weaker than verified historical executable/
  user identity? How can equal PID/start ticks still admit an intervening change?
- Which parts can be reproduced from pinned artifacts/fixtures, and which receipts
  depend on Ubuntu ARM64, exact browser dependencies or approved lab VM wiring?
- Which files or decisions did you author/review personally, which were AI-assisted,
  and can you explain or change the code live without overstating your contribution?
- Why do we stop at a portfolio demonstration rather than add more detectors now?

The strongest demonstration is a clear explanation of a bounded working system,
an honestly described failure, and the regression that prevents its recurrence.
