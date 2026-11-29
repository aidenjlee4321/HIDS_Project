# Process event-button feedback — November 14, 2026

Owner reported process rows such as `exit · PID … · TID …` seeming unpressable,
and questioned the missing activity time during the first-build trial.

## Reproduction and UI correction

A separate ordinary sandboxed Chromium used the actual installed `.15` assets
with intercepted, entirely synthetic responses; no server/listener, root grant,
production-store query or source activity was used. The user's open viewer was
left untouched. Process/event/finding/trigger/logout handlers all worked, but a
process click placed its details 3,541 pixels below the viewport, with scroll still
zero in a 750-pixel viewport. This explains why a successful click appeared inert.
Before receipt:
`/home/ivy/hids-copilot-build.uwa242qg/ui-button-repro.3hyh2pjb/report.json`.

The dashboard now focuses and scrolls the selected detail section into view, marks
it clearly, and provides **Back to selected row**, which restores keyboard focus.
Only the latest selected record's request may populate details; request IDs and
authorization generation checks prevent older selections or sessions publishing.
Logout clears the panel. Unavailable records receive an explicit message.

The observation timestamp is now labelled **Observed by HIDS**; repetitive
“activity time unavailable” text on each process row is removed. The explanation
of boot-relative source timing appears once above the list. No event field,
clock conversion, backend scope, source meaning or stored record was changed.

Copilot reviewed the inspected UI/session source and found no concrete defect:
`hids-copilot-review-32541e2e68a746e7b40ac08b74ea3f20`, packet
`e73905c3f41f147ac799c2675aed14a9b828d255db7d82f9a50212183f8b506a`.
One `gpt-6-luna` request; zero tools and model-applied changes. No production data,
credentials, keys or tokens were supplied.

## Verification

Artifact snapshot: `hids-src-20261114T222201Z-2f7c6df8ad98`, 440 source files.
Manifest: `ca805ed6fb25517d5c3e134e82ae9ca7d25c7955d73437746d0542bf54ebfeb6`.
Named 13-phase report:
`/home/ivy/hids-copilot-build.uwa242qg/ui-button-release-checks/run-20261114T214815Z-d59e267d5403/report.json`.
198 Python tests, 24 client tests, 13 actual HTTPS session assertions, TypeScript
and three frontend builds passed without skips.

New explicit synthetic browser regression:
`tests/integration/dashboard_usability_browser.py`.
Report:
`/home/ivy/hids-copilot-build.uwa242qg/ui-usability-final-checks/ui-button-check.9bu1q88v/report.json`.
Ten assertions passed: detail loads, visible heading, keyboard focus, return focus,
Audit/finding/trigger handlers, last selection wins despite delayed earlier data,
clear observation labels and logout. The selected panel began at y=169 in a
750-pixel viewport after clicking. The test routes all browser traffic to synthetic
fixtures or aborts it; it does not claim TLS/backend integration acceptance. An
initial delayed-response fixture patched fetch after SessionClient had captured it;
that fixture timeout was corrected by installing the patch before app startup.

Version: `0.1.0~dev20261114.16`, 3,066,084 bytes, Ubuntu 26.04 arm64/Python 3.14.
SHA-256: `1851e2ce12f2609f054ced894ee2873ab73978af44142041069b88e98cf6b229`.
VM artifact:
`/home/ivy/hids-copilot-build.uwa242qg/development-packages/hids-development_0.1.0~dev20261114.16_arm64.deb`.
Verified Mac copy:
`/private/tmp/hids-first-build/hids-development_0.1.0~dev20261114.16_arm64.deb`.

Independent `.15`→`.16` copy-on-write upgrade/reinstall/downgrade, frozen HTTPS,
revocation and configuration SIGKILL/retry acceptance passed:
`/opt/hids-package-acceptance.uej1ycnl/report.json`. Host state remained preserved.
The first isolated-root attempt inherited the now-installed host package status
while intentionally hiding host /opt, so dpkg's inherited prerm could not import
its code. The lab fixture now strips only HIDS package metadata in its disposable
copy-on-write root; it never removes host metadata. Failed receipt:
`/opt/hids-package-acceptance.u7v_e57f/report.json`.
This test-only correction follows the immutable package snapshot:
`hids-src-20261114T222454Z-88cb3952b33b`, manifest
`8223d65c8356fee760bb38f3d57d0617cb873d748a1a2f0d1895578515955fd9`.

After the owner confirmed the browser closed, the closed viewer's residual sockets
were stopped through the normal viewer-only control. Its saved status recorded the
existing 35-minute RuntimeMax timeout (`Result=timeout`, SIGTERM); no source unit
was active. Normal `dpkg --install` upgraded `.15`→`.16` on Linux 2.
Installed receipt: `/opt/hids-ui-install.fnph5fw_/report.json`. All seven assertions
passed: installation/version, byte-identical 71 retained config/history files,
original baseline preservation, `dpkg --verify`, inactive units and no pending grant.
A private retained-state archive precedes the update in the same root-only folder.
Installed assets exactly match the build exercised by the browser regression.
The desktop `HIDS First Build` folder now contains `.16`, refreshed instructions
and checksums for both installers; the `.15` installer was retained. All source/
viewer units remain inactive. No new source activation, record deletion, Mac system
change, commit or push is part of this follow-up. The earlier publication approval covered the
preceding checkpoint, not these new changes.

## Activity-time meaning

The native process connector supplies a monotonic event timestamp, not a calendar
UTC timestamp. The kernel assigns `ktime_get_ns()` to process events; its UAPI
labels the field as nanoseconds since boot. See the primary
[kernel implementation](https://raw.githubusercontent.com/torvalds/linux/master/drivers/connector/cn_proc.c)
and [interface](https://raw.githubusercontent.com/torvalds/linux/master/include/uapi/linux/cn_proc.h).
The accepted C-02 contract intentionally retains that value losslessly and records
collector observation UTC separately; it does not pretend the two time roles are
the same. A calibrated wall-clock estimate for newly collected events could be a
separate design change, preserving provenance/clock-change limitations. This UI
correction does not authorize a new clock mapping, schema change or historical
backfill. [Existing contract](../implementation/process-live-pipeline-review.md).
