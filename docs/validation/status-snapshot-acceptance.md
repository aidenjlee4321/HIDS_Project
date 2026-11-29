# Explicit source-status snapshots — November 14, 2026 (Pacific)

The owner explicitly answered “Approve snapshots (Recommended)” to the
[R-01 access/freshness decision](../implementation/status-access-review.md).
This approves one root-authorized metadata assessment per explicit status-enabled
opening, not live polling, broader collection, source control or Git publication.
Existing approvals are preserved. This is the first roadmap Phase 1 slice; complete
delivery/gap/capacity telemetry and live status are not implemented.

## Delivered behavior and limits

`sudo hids-dashboard open --recent-process --retained-audit --with-status
--temporary-browser-userns` explicitly requests a fresh `dashboard:inspect`
session for approved frozen history plus fixed read-only source metadata. The
operator must run the command on one line. Plain opening remains the old
`dashboard:read` mode, performs no status capture and gains no extra rights.
Existing credentials are never upgraded.

The root launcher performs one bounded child assessment, with a five-second
timeout and four-second producer completion bound. It reads existing setup,
preflight, service/ownership metadata only. It does not subscribe to a source,
sample logs/events, read event stores or collect process context. Normal history
preparation remains the separately approved frozen-history path. Capture failure
leaves a new unmatched nonce; old status cannot be silently reused.

Only the three recognized source entries, saved-choice boolean, eligibility,
abstract state and allowed quality placeholders enter the response. No paths,
ownership UUIDs, PIDs, invocation IDs, unit overrides, credentials or event payloads
are exposed by status. The root-owned 0440 file is readable by the designated
backend, bound read-only into its existing restricted namespace. The backend has
zero capabilities. Ordinary users cannot directly read the file.

The GET-only `/v0/source-status` independently requires `dashboard:inspect` and
accepts no query/body/path selection. File consumers validate trusted parent/file
identity, permissions/GID/link count, bounded strict JSON, closed versions/shapes,
current session nonce, current boot and the original monotonic witness. Missing,
unsafe or invalid status is unavailable without blocking history. Rollback or
invalid clocks fail closed; expiry is not a new authentication lifetime.

The server computes age from the original collection start, including collection
delay. The browser adds elapsed monotonic time conservatively from request start.
Both expire at 30 seconds. Reload/service restart/copy do not create a fresh sample;
an explicit root reopening creates a new nonce and sample. The page fetches status
once and ages locally, with no background network or root refresh.

The panel separates saved choice, start eligibility and assessed component state
from delivery and from historical records. Process components are stopped in this
trial. The separate Audit reader is intentionally unassessed: its health timer is
not a reader. Authentication-log collection is unsupported. **Delivery remains
unconfirmed and gap/capacity remain unknown.** No current positive telemetry or
complete-coverage claim is manufactured from service readiness or inactivity.

## Copilot and full synthetic workflow

Source-only Copilot review:
`hids-copilot-review-cf30c96ed3b143028585b20923bee1e2`, packet
`b77da9b1bbb269da18baac8551992b5b22047802ac08da84409f2fec03f95e78`.
One `gpt-6-luna` request, no tools or applied changes; no concrete defect found.
Only inspected implementation source was supplied, not real snapshots, records,
keys or credentials. Subsequent changes were lab tests and operator documentation;
the reviewed runtime implementation is unchanged.

First full integrated snapshot: `hids-src-20261115T015634Z-bcab2bee97ab`, manifest
`729c40ab4b189bf143e42bfe608b20f648e21941b88c9c51d55bddcb122db222`.
Thirteen named phases passed without skips: **223 Python tests, 40 client tests,
13 HTTPS session assertions, TypeScript and all three frontend builds**.
Report: `/home/ivy/hids-copilot-build.uwa242qg/status-integration-checks/run-20261115T010419Z-7b26780feffe/report.json`.
New checks cover original-age restart behavior, exact expiry, clock rollback,
cross-boot/future/nonfinite refusal, deep copies, bounded shape, injected-positive
telemetry rejection, legacy/foreign/no-token/query/verb denial, expiry and
unavailable-provider independence. Client tests cover explicit scope transport,
closed response parsing and stale semantics.

Synthetic projection tests additionally exercise hypothetical delivery, gaps,
capacity and failure states; those fixtures do not establish a real producer for
these signals. [Earlier prototype evidence](status-preview-foundation.md) remains
historical and is superseded only for the now-approved integration.

## Installed and actual-browser acceptance

First candidate `.18` SHA-256:
`8eb1baf0f2ff2c8bdead850fb52b63a8fdc6b75de5ffde2a28ab8a796f40886f`.
Its disposable fresh-install/reinstall/`.17`→`.18` upgrade/downgrade-refusal and
installed config crash/retry acceptance passed all 19 checks, preserving host state:
`/opt/hids-package-acceptance.9rgnm_l9/report.json`.

`tests/integration/status_snapshot_ubuntu.py` first installed `.18` only after
confirming the pinned VM identity, package digest and inactive viewer/sources.
It retained a private backup and proved all **71** pre-update config/process files
byte-identical after installation. All 23 initial installed checks passed:
`/opt/hids-status-install.9x5eusd5/report.json`.
They include actual TLS requests, plain-mode no capture/status denial, explicit
inspection, root/backend/ordinary-user file boundaries, zero capabilities,
read-only namespace mount, real 30-second expiry, stale restart with revoked old
session, explicit root refresh/revocation/logout, unsafe file refusal, nonce
mismatch and simulated capture timeout with working history. Final harness adds
empty/oversize/replacement-race and cross-boot file checks.

The actual isolated ordinary-user Chromium/leaf-TLS UI passed all **11** checks,
plus five root cleanup/preservation checks:
`/opt/hids-status-ui.l194z380/report.json`, browser report
`/home/ivy/hids-copilot-build.uwa242qg/status-ui.y29apw_h/report.json`.
Verified fixed source entries, unconfirmed-delivery wording, no source-control
buttons, real client timer expiry, one status request only, 375-pixel wrapping,
keyboard detail/return focus, stale-status history access and logout clearing.
Actual frozen counts remained six process events, 19 Audit history events and
one informational finding. No production screenshot or event payload was copied
to the Mac. The temporary exact-browser userns permission was confirmed removed.

The initial browser harness closed its context after Playwright had already
stopped, masking its result with an event-loop error. Cleanup was corrected and
the complete run passed. Its failed receipt is retained at
`/opt/hids-status-ui.z3ld2ivu/report.json`; source/history preservation and policy
cleanup passed even in that failed harness run. No runtime fix was needed.

## Final package and handoff

The final installed package is **`0.1.0~dev20261115.19`**, 3,075,586 bytes.
SHA-256: `0f89fee1c0d01231778c97a3321f7cf96973d18edd122be706b61ab1e0077ee2`.
Artifact: `/home/ivy/hids-copilot-build.uwa242qg/development-packages/hids-development_0.1.0~dev20261115.19_arm64.deb`.
Verified private Mac copy: `/private/tmp/hids-first-build/hids-development_0.1.0~dev20261115.19_arm64.deb`.

Final immutable source: `hids-src-20261115T021253Z-0e4fd506045e`, 463 files,
manifest `a60c0d0d4e43b070d09101fd0cb9a9999736c2c99a44bef3cc3d1e821c9feaf7`.
The complete 13-phase workflow passed again on that snapshot with the same
223 Python/40 client/13 HTTPS assertions and frontend validation:
`/home/ivy/hids-copilot-build.uwa242qg/status-final-checks/run-20261115T012139Z-d1bec1220106/report.json`.
Native/dependency inputs were unchanged and reused only after the builder's
source/recipe/binary/provenance checks; no new native behavior is claimed.

Final fresh/reinstall/`.18`→`.19` upgrade/downgrade/config-crash acceptance passed
all 19 checks, preserving host state:
`/opt/hids-package-acceptance.yyvm37s8/report.json`.
The normal stopped installation then passed **all 25** extended installed status
checks, including the added bounds, file-replacement race and cross-boot tests:
`/opt/hids-status-install.yimzfpk5/report.json`.
The private pre-update backup is retained alongside each installed report.

Final independent proof: `/opt/hids-status-final.z53egod1/report.json`.
All ten checks passed: the original **396-file** M3/M4/logging/source-prefix
baseline matches, `dpkg --verify` is clean, `.19` is installed, its runtime and
built assets are byte-identical to the actual-browser-accepted `.18`, the installed
guide explains status, saved choices remain empty at revision 8, no process grant
exists, the installer digest matches and the desktop handoff is ready. All source
and viewer units were required inactive before this proof. No grant/session remains.

The Linux 2 desktop `HIDS First Build` folder now contains `.19`, its updated
instructions and verified checksums, retaining all three earlier desktop
installers. Earlier instructions/checksums were privately backed up before update.
The immutable package retains the reviewed runtime and adds the installed guide's
explicit status option, scope and freshness limits. This final evidence and
handoff clarification follow the immutable build snapshot; they are not claimed
to be bytes already inside that source manifest.

All checks preserve the original M3/M4/logging baseline, retained process records,
source identities, keys and saved choices. No source activation, OS logging/global
trust change, new Mac system setting, automatic history deletion, commit or push
is authorized by this work. Actual live delivery/gap/capacity telemetry remains
the next evidence/design boundary, not a passing claim from this snapshot slice.
