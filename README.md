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
[Test evidence](docs/README.md)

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

Further work on `extra-development` adds optional, separately authorized sampled
executable and numeric-user observations in a protected context view. The
[controlled Ubuntu acceptance](docs/validation/process-context-native-vm-acceptance.md)
passed actual sampling, isolation, reader-failure recovery and reboot checks.
Observation times, field availability and unverified historical association stay
explicit. The installed `.60` portfolio checkpoint remains preserved.
The separately authorized [process investigation workspace](docs/validation/process-investigation-implementation.md)
now adds event dossiers, exact request-linked sample cards and explicitly number-based
navigation. Controlled `.77` acceptance passed; a retained warm-run sampling timeout
limits reliability claims. No process lifetime, verified parent entity or new rule is inferred.
The [`.80` timing follow-up](docs/validation/process-context-deadline.md) adds complete-reply
validation and finer scheduling at the same resource allowance; two ordinary
controlled live/browser runs and reboot-preservation checks passed.
The [`.83` reliability follow-up](docs/validation/process-context-reliability.md)
adds verified worker ownership and Stop confirmation without extra privileges.
Its ten-case workload matrix, actual HTTPS trial and post-boot quiet check passed;
rapid-exit/burst gaps and bounded storage remain explicit limitations.
The [`.85` readability follow-up](docs/validation/observation-readability.md)
clarifies saved observations, missing data and time roles, improves keyboard/focus
navigation and passes enlarged narrow-layout checks. It uses existing information;
human and assistive-technology acceptance remain open.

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

Collectors, storage services, and the browser use separate unprivileged identities.
Root coordinates authorization and service lifecycle. Installation and viewing do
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

The dashboard is a snapshot, not a live feed. Process lifecycle records lack
executable/user enrichment, command arguments, and reliable calendar activity times.
Broad detection coverage, automatic remediation, and production readiness are not delivered. Automated
accessibility checks do not substitute for human or screen-reader testing.
The controlled VM results do not establish compatibility with every Ubuntu system.
