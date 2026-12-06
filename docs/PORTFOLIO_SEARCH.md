# A two-minute context-search story

Updated December5,2026, Pacific. Prepared presentation **.94**; the isolated VM has since advanced to `.97`. Private review materials only.
[Capability matrix](PORTFOLIO_CAPABILITIES.md) ·
[Implementation acceptance](validation/context-search-acceptance.md) ·
[Current capture status/provenance](validation/usability94.md) ·
[Historical .87 captures](validation/context-search-portfolio.md).

## Ready presentation route

Use the prepared `.94` candidate's six **fictional-data screenshots** and their matching
captions. Its [capture/inspection checks](validation/usability94.md) are
complete; the separate retained-event walkthrough remains failed/unavailable. The earlier .87/.93 sets remain preserved separately. The current images use .94 frontend assets;
they do not show native capture, a real authenticated session or a security incident.
Keep that explanation visible whenever using them. The captions and image hashes
are in the private media manifest outside the repository; no new image is published
or committed. Images02,03,04 and05 are the primary candidates;01 supplies context
and06 illustrates clearing the interface.

A self-contained private HTML presentation now combines all six images, captions
and keyboard-accessible section links. It loads without a server, external requests
or scripts; it is an image-led rehearsal rather than the authenticated application.
The private `demo-manifest.json` identifies its reviewed file and checksum.

The original Linux2 .60 remains the existing interactive demonstration track.
The isolated .97 VM has no desktop/display, and its retained process store is full.
Automated browser acceptance does not make a local guest GUI or human walkthrough
ready. Do not add a display, change trust/network settings, install another build over .60
or use an unprepared live browser route to perform
this storyboard. A later personal walkthrough remains a separate gate.

## Storyboard

| Time | Private image / action | Narration |
| --- | --- | --- |
| 0:00–0:20 | 01-synthetic-search-snapshot.png | “This is the .94 interface with four fictional samples. Search covers this frozen, shortened slice; it is not a live feed or all disk history.” |
| 0:20–0:45 | 02-synthetic-observed-uid-filter.png | “Both filters must match the same later sample. Here observed real UID1000 and observed executable availability select two samples. Numeric equality is not a person or earlier actor identity.” |
| 0:45–1:05 | 03-synthetic-unavailable-filter.png | “An unavailable executable field is itself a recorded state we can find. Permission denial supplies no attack verdict.” |
| 1:05–1:30 | 04-synthetic-unavailable-detail.png | “This fictional sample has denied executable and real UID fields, but an observed effective UID. The sample and its requesting event remain distinct. Sampling and receipt labels have different roles; this example renders within one visible second and separately shows a0.5ms monotonic duration.” |
| 1:30–1:50 | 05-synthetic-zero-is-not-unavailable.png | “A denied real UID cannot match UID0. Zero matches here describe the query and included slice, not system safety or complete collection.” |
| 1:50–2:05 | 06-synthetic-locked.png | “The illustrated logout removes filters and results. Actual old-scope denial, fresh root authorization, expiry and HTTPS were checked separately; an intercepted screenshot cannot prove them.” |

Timings are a narration outline, not a performance/startup guarantee. All IDs,
paths, timestamps, counts and states in these six images come from the fictional
fixture. In an eventual real-data walkthrough, read an actually observed UID from
an included sample and report the actual result counts. If the value or sample
is unavailable, preserve that result and use the clearly labelled figures; do
not infer a value, widen history or collect more to reproduce these numbers.

## Questions worth explaining

- Why freeze a slice? It gives each session a bounded, explicit selection and
  stable pagination. Loading newer data needs fresh root authorization.
- Why distinguish UID0 from unavailable? Missing evidence is not an observed
  numeric zero. A rule or filter must not silently invent the missing value.
- Why keep request links separate from identity? They identify the request for
  a later lookup; they do not prove that the later observed process was the actor
  when the earlier event occurred.
- Why a fresh search scope? It explicitly authorizes the added server operation
  with typed inputs and unchanged slice limits. It does not prevent an authorized
  viewer from reasoning about values they can already read.

Human/assistive review, final media selection, publication destination and original
build promotion remain pending owner decisions. The13 other feature proposals
remain unapproved. No new detector, collection, export or live refresh is needed
for this explanation.
