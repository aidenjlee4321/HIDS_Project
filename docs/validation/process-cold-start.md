# Process backend readiness before collector startup

Fresh Ubuntu acceptance exposed a cold-start ordering failure in `.44`. The native
collector connected to the socket before the Python backend had finished startup
and SQLite initialization. Its first exchange has a two-second deadline. Recorded
backend startup consumed more than that budget; the interval retained transport
failure with no observed events. Increasing the emulator memory allowance did not
resolve it, so memory pressure is not claimed as the cause.

A source-free regression uses actual private systemd services, a three-second
backend readiness delay and an unchanged two-second synthetic exchange deadline.
It never subscribes to a kernel source or opens a real HIDS store. The old ordering
reproduced collector/backend exit 1 with an unforced failed outcome and collector
startup preceding backend readiness. Receipt:
`/opt/hids-startup.qpbacbf_/report.json`; source manifest
`3d767cf6d8c085912f8ad9e3618de40d45a912e22ce7d800ac4cdb388e1f9cb3`.

The fix explicitly starts the existing backend service through its existing
`Sockets=` listener, waits for the existing READY FIFO, then starts the collector
and performs its normal lease handshake. A cancellation check prevents a source
start after cancellation. Root remains an activation supervisor; the backend
and collector keep their existing separate identities and empty capability sets.
No larger timeout, broader source/access grant, protocol/schema change or automatic
activation was added. Incomplete and failed interval evidence remains retained.

The same regression now records readiness before collector startup, both exits
zero and an unforced stopped outcome. Receipt:
`/opt/hids-startup.fo2a_lc8/report.json`. Original source/policy/history preservation
and stopped-state checks passed for both runs. The existing source-control suite,
388 Python / 60 client / 13 HTTPS checks and isolated fresh package installation
also passed; the live fresh-OS flow remains separately tracked.

Candidate `.45`: `0.1.0~dev20261117.45`, 3,299,106 bytes, SHA-256
`37dd04dbc816f5ee9ab7cf3768f47d313e5ad2e146d2821806198c4245eea12e`.
Immutable source `hids-src-20261117T124612Z-a4e5733c858c`, manifest
`47337f9e41488c2d24f3c71b6574a63df6fc21ed90384ca950d05a9667a2095f`.
Build controller: `/opt/hids-startup-fix-launch.5bpq3_co/controller.log` records
the exact retained report path. Isolated `.41` → `.45` upgrade passed all 20
checks with host state preserved: `/opt/hids-package-acceptance.wdic3xfy/report.json`.

Source-only Copilot review `hids-copilot-review-626cdc563be74d6aa1473beab8aef165`,
packet `617a8ae75d49b2c59872112461db21f87c78f4d3306523d0187d2377b93f18c4`,
found no concrete defect. It executed no model tools and changed no files.
[Full guest acceptance and its retained intermediate failures](fresh-ubuntu-guest-acceptance.md)
remain the authority for actual collection, HTTPS, browser and reboot outcomes.


The fix subsequently passed actual native fork/exec/exit in the fresh OS. A cold
HTTPS launch then required a separate bounded-readiness correction; final `.47`
completed protected browser and real reboot acceptance. See the final closeout
above for the `.44` → `.45` → `.47` path and retained incomplete-stop evidence.
