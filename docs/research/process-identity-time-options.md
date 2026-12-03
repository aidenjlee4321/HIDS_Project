# Process identity, parent and time options

December3,2026. **Decision research only**, for D-IDENTITY/D-PARENT/D-TIME/
D-RELIABILITY in the [decision index](../implementation/next-development-decisions.md).
No process entity, new field/source, clock conversion or automatic restart is
implemented or authorized here. Current R-04/CE-3A meanings stay unchanged.

## Evidence already available

The [first study](process-context-feasibility.md) observed an executable change
with equal start ticks and denied cross-account executable access. The
[expanded experiments](../validation/process-context-expansion-research.md)
observed dumpability changes, repeated exec and leader exit; the
[continuation](../validation/process-context-identity-pressure.md) exercised
nonleader exec, a controlled credential transition and reparenting. Its reuse/
ABA cases were synthetic, not forced kernel PID reuse. The existing
`collector/research/context_binding_model.hpp` deliberately never verifies
historical association; its boolean is policy, not a proven identity algorithm.
Its namespace identifiers and executable tokens are hypothetical model inputs,
not additional fields already collected by the R-04 product. Do not import the
model's witness vocabulary into a production schema by implication.

The [accepted current workspace](../implementation/process-investigation-review.md)
matches request UUID, source/boot/lifecycle scope and PID/TID/action. That binds
**request provenance**, not the sampled executable/user to the earlier event.
The [reliability matrix](../validation/process-context-reliability.md) documents
rapid-exit/burst gaps and capacity refusals. One [new-kernel quiet case](../validation/observation-lab-reproducibility.md)
does not establish complete lifetime capture or continuous availability.

## D-IDENTITY: what can and cannot identify a process

Primary interface checks, December3:

- A pidfd refers to the task/process selected when it is opened. The documented
  child/zombie guarantees require specific unreaped-child conditions; they do not
  retroactively bind a delayed external event to a later lookup. [pidfd_open](https://man7.org/linux/man-pages/man2/pidfd_open.2.html)
- `stat` starttime is measured in clock ticks after boot. Finite tick values are
  witnesses, not executable identity. [proc_pid_stat](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html)
- A held proc descriptor does not reserve a numeric PID. After the original task
  dies it does not become a descriptor for a replacement sharing that number;
  operations usually fail instead. [Kernel procfs documentation](https://docs.kernel.org/filesystems/proc.html)
- Numbers are namespace-relative; procfs visibility depends on its mount vantage.
  [PID namespace documentation](https://man7.org/linux/man-pages/man7/pid_namespaces.7.html)

**Inference:** equal event PID and later endpoint witnesses cannot distinguish
all allowed histories. A task might have changed executable/credentials before
lookup or changed and returned between endpoints. A stable replacement can also
be sampled after the event's task ended. An exact sample/request link does not
resolve those histories. These statements combine the interface limits with
the repository's controlled and synthetic evidence; no new kernel experiment
is claimed.

| Option | Utility / trust cost | Smallest next gate |
| --- | --- | --- |
| A: keep CE-3A, recommended | Existing exact links and reported-number navigation remain useful without new collection or inferred identity | Already approved; no new decision needed to keep it |
| B: observation-cohort research | Model birth-observation references, exec transitions, partial capture and invalidation; a logical cohort is still not a verified OS entity | Authorize pure/owned-fixture research only. No product entity ID, parent edge or field migration follows |
| C: stronger event-bound evidence | Could require a new event source, kernel-facing mechanism or privilege/data contract | Compare source availability, race/identity guarantees, permissions, teardown, privacy and compatibility first; obtain its own architecture decision |

Do not synthesize `process.entity_id` by hashing PID/start ticks, reuse a current
pidfd as an old-event witness, infer whole-process death from one thread exit, or
glue incomplete intervals across producer/boot/namespace boundaries. Unknown gaps
cannot be repaired by declaring a cohort complete.

Acceptance for B/C must distinguish reused numbers before lookup, same-tick
collisions, repeated/ABA exec and UID changes, nonleader exec, leader-vs-last-thread
exit, missing/late/duplicate events, producer restart and unknown namespace scope.
If multiple histories yield identical available input, outputs must retain the
ambiguity. A claim of stronger identity needs an additional discriminator and
actual evidence for it, not merely a green model test. New schema/retention/view
rights and migration need a second concrete review before implementation.

## D-PARENT: a record fact is not ancestry

Keep current native parent TGID/TID fields and number-based navigation. The
continuation's reparenting case changed a parent while its child start witness
remained stable; a later sampled parent would describe that endpoint, not prove
who launched the earlier event. [Exec documentation](https://man7.org/linux/man-pages/man2/execve.2.html)
also distinguishes replacement of an executable and thread effects from a new
process birth.

If later requested, separately choose (1) a new sampled current-parent field,
with its own retention/access/consistency contract, or (2) historical parent
entities/edges. The latter depends on accepted lifetime/vantage/binding semantics;
approving the former cannot authorize it. Missing parents, reparenting, reuse,
partial history, namespaces and cycles/inconsistent input must remain explicit.
No ancestor walk or current-state scan fills old gaps. Recommendation: defer both
while the existing reported-number view meets the portfolio need.

## D-TIME: useful clocks without invented activity time

The accepted lifecycle contract calls its native value monotonic nanoseconds;
sample timing names `CLOCK_MONOTONIC`. This does not give an accepted UTC mapping
or prove that every recorded clock has the same boot/namespace reference.

Upstream **Linux v7.0** `cn_proc.c` assigns lifecycle timestamps using
`ktime_get_ns()`. Kernel documentation identifies that accessor family with
monotonic time, which excludes suspend; it is distinct from real-time UTC and
suspend-aware boottime. This is an inspected upstream source, **not verification
of Ubuntu's exact patched running build**. [v7.0 source](https://raw.githubusercontent.com/torvalds/linux/v7.0/drivers/connector/cn_proc.c),
[ktime documentation](https://docs.kernel.org/core-api/timekeeping.html).

Real time can step and slew; monotonic time also has frequency adjustments and
excludes suspend. Time namespaces can apply offsets to monotonic/boottime values.
[clock_gettime](https://man7.org/linux/man-pages/man2/clock_gettime.2.html),
[time namespaces](https://man7.org/linux/man-pages/man7/time_namespaces.7.html).

**Recommended A:** keep calendar activity time unavailable; preserve exact native,
observation, receipt and sample values with their existing meanings. No approval
is needed to retain that already accepted behavior.

**Optional B, research only:** propose bounded fresh calibration observations
bracketing UTC reads with an identified monotonic clock, scoped to a verified
source/build/boot/vantage. Example arithmetic `anchor_utc + (native - anchor_mono)`
is only a conditional mapping, not an emitted source timestamp or an error bound.
Unknown clock changes between anchors can invalidate it; equal endpoint offsets
cannot rule out an intervening clock excursion. No probability/confidence label,
silent `@timestamp` fill, old-row rewrite or ordering across unrelated stores.

Before any display contract, define assumptions, permitted interpolation interval,
read-window/precision metadata, refusal on missing/cross-boot/unknown-vantage data
and what clock changes cannot be ruled out. Keep an estimate separately labelled
and versioned; physical error cannot be promised bounded without evidence for
the clock-stability assumptions. Owner approval of calibration data/semantics is
separate from research and from any ECS export policy.

Acceptance vectors include UTC step/ABA, slew, suspend, namespace offsets,
delayed event delivery, sampling/receipt lag, identical displayed seconds,
uint64 precision, reboot and old records without anchors. Use synthetic clocks
first; do not change real host clocks, time namespaces or boot configuration
under this preparation task.

## D-RELIABILITY: availability is also authorization

Keep current optional limits, honest gaps/refusals and manual fresh consent after
failure. A restart cannot inherit a revoked generation or independently resume
collection from saved choices. [R-04](../implementation/process-context-foundation-review.md)
and the measured matrix remain authoritative.

If automatic recovery is later wanted, prepare a separate consent-duration,
attempt/backoff/aggregate-resource and revocation contract: fresh generations,
no resurrection of queued work, lifecycle independence, retained diagnostics and
bounded recovery refusal. Likewise, a new event-bound source is an architecture
proposal, not an optimization. Neither increasing budgets/privileges nor waiting
for an eventually successful run is acceptance of the current design.
