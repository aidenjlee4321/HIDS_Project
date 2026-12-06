# HIDS — a local Linux security monitoring project

HIDS collects explicitly authorized Ubuntu activity, validates and stores it locally,
and presents records and explainable single-event findings in a protected dashboard.
The project explores how to make the collection boundary, missing evidence, and
security findings understandable without running the whole application as root.

**Portfolio development build.** A working Ubuntu installer and bounded end-to-end
acceptance exist. This is a demonstration of systems and security engineering,
not production endpoint protection. The current priority is a stable, reproducible
portfolio demonstration; broader product development is deferred.

[Demo walkthrough](docs/PORTFOLIO_DEMO.md) ·
[Exact installed checkpoint](docs/current-state.md) ·
[Installation and prerequisites](packaging/DEVELOPMENT.md) ·
[Test evidence](docs/README.md) · [Portfolio review handoff](docs/PORTFOLIO_HANDOFF.md)

## What works

- Explicit process lifecycle collection: fork, exec, and exit events with recorded
  process/thread identifiers and clear limits on available context and time.
- An optional, narrowly filtered SSH journal source with separate collection consent.
- Independent event validation and private SQLite stores with bounded growth,
  deduplication, and refusal rather than automatic history deletion at capacity.
- A local HTTPS dashboard with fresh root-authorized access, bounded frozen history,
  record details, snapshot search, and source-status snapshots.
- An optional informational SSH watchpoint, evaluated only after separate explicit
  preparation and authorization. Findings explain the condition and link to evidence;
  a match is not an attack verdict.
- Ubuntu development packaging, preserved identities/history on tested upgrades,
  recovery checks, keyboard navigation, and readable record summaries.

The Linux Audit pipeline also has scoped lab acceptance and retained-history
presentation. A fresh installation does not manufacture that lab's Audit history.
Installed `.60` retains a separately root-authorized, 30-second SSH
capture-evidence sample. It describes observations since activation began,
not recent activity, complete capture or a health verdict.

The current portfolio build also brings saved activity ahead of long explanations
and groups the operator menu while preserving existing permissions and confirmations.
[Validation and remaining presentation gates](docs/validation/portfolio-polish.md).

Two installation tracks are kept distinct:

| Checkpoint | Where it runs | What it demonstrates |
| --- | --- | --- |
| Preserved `.60` | Original Linux2 lab | Saved process/Audit/SSH history, informational findings, scoped search/status and the existing private 2:20 automated walkthrough |
| Private `.98` | Separate controlled Ubuntu ARM64 acceptance VM | Same bounded observation/search features, with clearer search controls and manual recovery of unavailable frozen pages |

The [private .97 recovery checks](docs/validation/saved-view-recovery97.md) address an
unavailable-page dead ends across existing views. Retry reads the same frozen
page, and failed continuations identify the last valid page. SSH finding counts
are checked before display. Fault and expiry checks preserve existing authorization
boundaries; no collection or newer snapshot is added.

The [private .98 detail checks](docs/validation/context-detail98.md) reject malformed
sample details before rendering. Existing records and controls remain usable;
valid unavailable samples and lossless numeric boundaries remain supported.

The [private .94 usability batch](docs/validation/usability94.md) improves filter
explanations, field-linked errors and keyboard/screen-reader cues without changing
collection or access. A captioned offline fictional-data walkthrough is prepared
privately. Earlier builds keep their original evidence and media pins.

The earlier [private .93 refresh](docs/validation/portfolio-refresh93.md) aligned
build provenance and presentation materials with unchanged `.92` runtime bytes.
The retained isolated process store has reached
its existing page limit, so presentation uses read-only or clearly fictional
routes. Actual installed search passed; the separate event/sample walkthrough
could not find its controlled fixture in the bounded slice and remains failed.
No history is removed to manufacture another capture pass.

The [approved search contract](docs/validation/context-search-acceptance.md) starts
no collection and grants no new rights to existing tokens. The original `.85`
casebook/visuals and `.87` search captures keep their historical pins; current
private media is identified separately by its manifest.

The optional workspace groups reported numbers; it does not establish process
lifetimes or verified parent relationships. A later sample is never presented as
proof of the actor at an earlier event. `.85` passed controlled sampling, installed
HTTPS/browser and enlarged-layout checks. The [lab recipe](packaging/OBSERVATION_LAB.md)
pins artifacts, dependencies, owned fixtures and explicit installation/capture steps;
it is not a turnkey installer or evidence for other platforms.

A later [private licensed .89 candidate](docs/validation/licensed-installer89.md)
includes the approved original-code MIT notice and current viewing guide, with
fresh/upgrade checks. Its historical installation and media pins remain labelled
separately from the current private candidate.

[Private search storyboard](docs/PORTFOLIO_SEARCH.md) ·
[Capability/evidence matrix](docs/PORTFOLIO_CAPABILITIES.md) ·
[Optional observation walkthrough](docs/PORTFOLIO_DEMO.md#optional-observation-walkthrough) ·
[Scoped reliability results and retained failures](docs/validation/process-context-reliability.md)

## Interface example

![Dashboard process detail showing a synthetic exit event and explicit missing-data limitations](docs/images/synthetic-process-detail.png)

Actual frontend, **synthetic browser-test data**. This illustrates record readability
and honest capture limitations; it does not depict live monitoring. [Image provenance](docs/images/README.md).

## Architecture and trust boundaries

```mermaid
flowchart LR
    OS[Existing Linux interfaces] --> C[C++ collectors and normalization]
    C -->|Unix sockets / JSON Lines| P[Python validation and private SQLite]
    P -->|Authorized frozen read view| API[Local FastAPI HTTPS service]
    API --> UI[React / TypeScript dashboard]
    R[Explicit root authorization] -. start / stop and scoped access .-> C
    R -. fresh dashboard session .-> API
```

Collectors and Python storage use separate unprivileged identities, and the
browser runs as an isolated ordinary user. Python backends and the frozen-view
service share `hids-ingest`; service filesystem restrictions add separation,
not independent user identities for every component. Root coordinates explicit
authorization and lifecycle; the process runtime coordinator keeps only CAP_CHOWN. Installation and viewing do
not authorize collection. Remembered choices do not restart collection after boot.
No journald, PAM, auditd configuration, or Audit-rule change is required by the
application. See the [architecture](docs/architecture.md) and
[accepted decisions](docs/decisions/) for detailed boundaries and historical context.

## Run or inspect

The tested development package targets **Ubuntu 26.04 arm64, Python 3.14, and
systemd**. It is not a Mac installer. The tested browser is prepared separately;
its exact version, libraries, direct-leaf TLS setup, and sandbox prerequisites are
listed in the [installation guide](packaging/DEVELOPMENT.md). The artifact references in
this checkout describe verified local development packages, not a hosted download.

On a prepared installation, run `hids-menu` under an ordinary account. The menu
requests sudo for the particular privileged action; Start, Stop, and rule evaluation
retain their own confirmations. Follow the [demo guide](docs/PORTFOLIO_DEMO.md)
rather than enabling unfamiliar sources or changing system logging.

For source review, start with `collector/` (C++), `engine/` (storage and detection),
`api/` (authorization and read views), `frontend/` (dashboard), and `tests/`.
The [build workflow](api/README.md) describes immutable source snapshots and named
validation workflows. Linux service and live-source tests require their documented
isolated environments; they are not generic commands to run against personal data.

## Validation and limitations

Testing covers malformed and replayed input, storage failures, process crashes,
permission boundaries, session expiry, browser behavior, packaging, upgrades, and
controlled live Ubuntu trials. Results are tied to exact artifacts and environments;
older resource or reboot receipts do not automatically validate a newer build.
Consult [current state](docs/current-state.md) for the accepted build and open gates.

The dashboard is a snapshot, not a live feed. Lifecycle records lack executable/
user identity and reliable calendar activity times. Optional later samples can
contain executable bytes and numeric UIDs, with unverified historical association;
arguments/environment, durable process identities and verified ancestry remain absent.
Broad detection coverage, automatic remediation, and production readiness are not delivered. Automated
accessibility checks do not substitute for human or screen-reader testing.
The controlled VM results do not establish compatibility with every Ubuntu system.

## Dependency attribution and project licensing

The [pinned .87 attribution inventory](docs/validation/dependency-attribution87.md)
records the installer’s retained third-party notices and dependency metadata.
Original HIDS contributions are licensed under [MIT](LICENSE). Third-party
components retain their own terms and notices; the [license decision record](docs/implementation/project-license-review.md)
describes that boundary. The inspected .87 installer is unchanged and does not
contain this subsequently added source-license file. A future package build will
include it through the existing packaging path. No new installer or public
release is implied.
