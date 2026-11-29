# Existing-record interpretation and missing-data explanations

This Phase 3 presentation slice uses only already-approved detail fields. It adds
no API/schema/scope, collection, rule meaning, retrospective evaluation or current
health telemetry. Existing D-12c/P-01–04/R-03 bounds and raw records are preserved.

Finding details separate stored rule constants from stored matched values. Missing
matched values are never reconstructed from the rule. Rendered program values use
the existing escaped/bounded preview. The rule identity/revision/profile, one-event
meaning, triggering-record navigation and legitimate-use alternatives are distinct
from a security verdict. Browser opening does not evaluate the rule again.

Audit details explain only recognized stored state/reason pairs. Unevaluated with
an explicitly empty evaluation list reflects the stored empty rule plan; pending
is not evidence of a currently running worker. Profile-unavailable and evaluation-
failed reasons retain their recorded granularity. Missing login identity or profile
metadata does not invent permission, process-exit or user-cause claims. Unknown/
future reason combinations use a neutral missing-reason label.

Process parent absence is specific only when the exec notification omits a parent
or the source records zero; other missing parents have an unknown cause. Stored
ACK/delivery/incomplete/stopped flags are labelled historical and distinguish false
from unavailable. They neither assert present collection health nor count lost
events. Deeper context is collapsed by default; detail/return focus, raw fields,
protected-state clearing and narrow/enlarged text remain regression gates.

[Scoped validation](../validation/record-interpretation.md).
