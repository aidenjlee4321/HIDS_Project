# Process-context feasibility under the existing collector role

November 15, 2026 (Pacific). **Controlled research, not product enrichment.**
The installed product remains `.27`. No production process field, stored event,
source grant, permission, group, package or HTTP scope was changed by this study.

## Why this research was needed

The approved C-02 native lifecycle contract explicitly excludes `/proc` enrichment.
The roadmap's R-04 therefore needs evidence and a separate collection/privacy
amendment before production implementation. Reversible VM laboratory work uses
only processes created for the test; it does not activate HIDS or inspect unrelated
processes. This is not permission to turn on sampled context for real events.

## Observed environment and method

Pinned Linux 2 UUID `46330e53-4a53-4a94-b9d4-0adefd192ab7`, Ubuntu AArch64;
G++ `15.2.0-16ubuntu1`. The existing `hids-process` nonlogin role is UID 992/GID 969
on this VM; these are observations, not portable constants. Its collector unit has
NoNewPrivileges, empty capability sets, no extra groups, ProtectSystem=strict,
ProtectHome, PrivateTmp/Devices, kernel/control-group protections and AF_UNIX/
AF_NETLINK restrictions. It does not set ProtectProc. The observed proc mount had
no hidepid option. No setting was changed to improve access.

Native source: `collector/research/process_context_probe.cpp`, SHA-256
`943e3e88a4e6b0a0496817dc75fe482c9763d5250cd61c3673031668172fbec0`.
Strict build: C++20/O2/Wall/Wextra/Werror. Executed binary SHA-256
`00154c1b235052d7660ad24a93afda0421a1800163090c52d6ac385d6ba7fa64`.
Private result `/opt/hids-context-probe.d7q55q3d/report.json`.
A reproducible pinned controller is `tests/integration/process_context_probe_ubuntu.py`.
Its second successful run passed all seven preservation/cleanup checks in
`/opt/hids-context-probe.t5qt29jb/report.json`, using source snapshot
`hids-src-20261115T103136Z-d337ce147860`, manifest
`c848ba1ad9c8c4c2cbb7fee5bb529e6cbbb0b7a848a455846cadd005c443f3ae`.
It reproduced both fixture outcomes and the same binary digest. These are two
successful runs of the same controlled cases, not broader process coverage.

The C++ probe reads only self and its direct child, or an exact controller-created
other-UID fixture. No process enumeration, netlink subscription, arguments,
environment, command-line/cwd read, event store or log payload is used. Per-file
reads are capped: status 8 KiB, stat/executable link 4 KiB. It emits fixed booleans
and tick frequency, not paths, UIDs, PIDs or raw metadata. Native executable-link
values are compared in memory. The ordinary role checks its own zero capability
sets, NoNewPrivileges and absence of extra groups. The test adds no privilege.

The owned child deliberately has parentheses/spaces in its task name, then execs
a known system sleep executable. A pidfd is opened before the transition and
checked for liveness/exit. A separate root-controller-created nobody sleep process
provides the cross-UID fixture. Both children are terminated/reaped by their owners;
transient test services are stopped. No PID recycling is forced and no clock changes
occur. An initial strict-compiler indentation error was corrected before the
successful trial; its failed report remains retained, not counted as evidence.

## Observations, not assumptions

| Controlled case | Result |
|---|---|
| Owned child executable link/UID line | Readable under the intended role |
| Task name containing parentheses | Start-tick parser worked on the controlled fixture |
| Same pinned child after exec | Executable link changed while start ticks remained equal |
| Pinned child after exit/reap | pidfd reported exit |
| Other-UID controlled sleep | Executable link denied; UID line/start ticks readable |
| Tick frequency | 100 ticks/second in this VM; no equivalence to event clock established |

These are two fixtures, not a universal cross-account access map. Access can vary
with credentials, dumpability, LSM policy and process lifetime. pidfd/start witnesses
help describe a sampled incarnation but do not prove that a later path describes
the executable at a previous cn_proc event. Opening a pidfd after a delayed event
also cannot itself rule out PID reuse before that open. No event-time binding,
nonleader exec, UID-change race, suspend/clock calibration, hostile path or sustained
load claim follows from this small lab.

The Linux man-pages document the executable-link access check and process-lifetime
limits ([proc_pid_exe](https://man7.org/linux/man-pages/man5/proc_pid_exe.5.html)),
stat fields and permission-sensitive values
([proc_pid_stat](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html)), and
pidfd identity/exit behavior
([pidfd_open](https://man7.org/linux/man-pages/man2/pidfd_open.2.html)). These primary
references explain interfaces; the controlled VM observations above are separate
local evidence, not inferred test results.

## Preservation and decision consequence

The successful controller verified configuration/keys/choices/process bytes,
original M3/M4/logging baseline and stopped source/viewer units. It did not run a
product source or alter OS policy. Normal `.27` remains usable.

Recommendation: leave production `/proc` context unimplemented for now. The useful
next security evidence should not depend on treating sampled executable/UID values
as authoritative event fields or adding ptrace/DAC privileges to get more paths.
The roadmap explicitly permits advancing an existing-log source when process context
cannot support a reliable condition. Pursue the already researched narrow SSH
journal profile next, subject to its product collection/access amendment. This
preserves the native process collector and does not reverse an approved R-04 rollout:
R-04 production enrichment was never approved.
