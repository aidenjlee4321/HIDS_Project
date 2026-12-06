# HIDS agent guide

Scope: all work in this repository. This is the active entry point, consolidated
December 5, 2026. Existing owner instructions/approvals remain authoritative;
this documentation change adds no implementation, collection or publication rights.

## Start with the current task

Read [current state](docs/current-state.md), then only the relevant rows of the
[authority map](docs/implementation/agent-authority-map.md). Before changing behavior,
privileges, fields, schemas or acceptance, read the applicable accepted contract
and [architecture/security constraints](docs/implementation/agent-constraints.md).
Use source and scoped receipts to resolve uncertainty. Complete histories are
[agent guidance](docs/history/agent-guidance-through-2026-12-05.md) and
[session handoffs](docs/history/current-state-through-2026-12-05.md); load them for
specific decision tracing, not by default. Historical "current", "unapproved" or
"pending commit" statements retain their dates and do not override later approvals.
Record agreed decision changes and their rationale, using an ADR where appropriate.
Draft schemas, examples and todo.md are not decision authority or proof that a
scoped implementation is missing/complete. Reconcile stale claims without weakening
accepted architecture, privacy or evidence requirements.
Keep this guide for durable rules. Put dated run/approval narratives in scoped
validation/history documents; keep the handoff brief and link to their evidence.

## Working constraints

Priorities: host safety, project progress, then avoiding unnecessary interruptions.
The owner prioritizes a presentable portfolio; general product readiness is later.
Work autonomously on reversible implementation, tests, documentation and approved
VM tasks. Diagnose routine access/dependency/tool failures and try safe alternatives.
Use existing approvals; do not ask again for settled decisions or completed pushes.

Ask only for a specific commit/push, a fundamental architecture/product/value
change or reversal, breakage needing owner attention, or a blocker unresolved with
available access/approvals. Prepare concrete work first. Between completed steps,
obtain the exact tested/reviewed Git checkpoint approval and verify its publication.
Batch related routine fixes/results; preserve the owner's larger-batch preference.
Generic continuation does not approve the other 13 expansion proposals.

Mac permission covers project edits and private temporary build/snapshot/test
outputs. Ask separately for Mac settings, installations, credentials/SSH setup or
other changes outside that scope. Broad Linux VM authorization does not grant
Mac-global authority. Keep existing pinned host-key verification; never bypass it.
Do not delete retained records, evidence, artifacts, VMs or unrelated work without
explicit approval. Keep secrets/raw security records/full logs out of Git and chat.

Check account weekly usage before work and between bounded tasks. At 18% remaining
(82% used), pause and notify the owner. This is resumable; after the owner resumes,
do not repeatedly pause at the same threshold in that weekly window. Never
purchase/reset limits or change account settings without approval. This operating
checkpoint is not a provider-enforced account-wide cap.

## Preserve the accepted design

- Ubuntu 26.04 only as the initial platform. C++20 source collection/normalization → private Unix
  sockets/JSON Lines → independent Python validation/SQLite → localhost FastAPI →
  React/TypeScript/Vite dashboard. Python owns SQLite writes; preserve both sides'
  validation, versioned boundaries, bounded growth/deduplication/WAL and migrations.
- Detection/explanation only: no automatic remediation or threat-remediation
  recommendations. No confidence probabilities, scores or automatic qualitative
  confidence labels; severity describes impact, not certainty. Show matched
  conditions, missing evidence, benign explanations and limitations.
- Installation/startup/discovery/runtime must not alter Ubuntu journald, PAM,
  auditd configuration or Audit rules. Never compete with auditd for its stream.
  Explicit lab policy experiments need their existing opt-in/restoration guards.
- Human security-data access requires explicit root/sudo authorization per fresh
  session; group membership alone is insufficient. Preserve unprivileged roles,
  scoped rights, root coordination and justified adapter capabilities. Old tokens
  gain no rights. Localhost requires authentication, backend authorization,
  Host/Origin and CSRF defenses; no arbitrary shell/SQL/filesystem endpoints.
- Collection needs explicit selected-source confirmation first; metadata preflight
  is not log sampling, a hidden subscription or procfs context collection. Choices
  surviving restart do not restart collection. Preserve scoped Stop/revocation,
  ownership/survivor refusal, service sandboxing and current resource limits.
- Keep records/sidecars/backups/exports/temporary evidence private and local by
  default. No default cloud/telemetry dependency; treat collected text as untrusted.
  Authorized service access differs from human access; do not claim protection
  from compromised root. Minimize collection and sanitize fixtures.
- Activity, observation, sampling and receipt times remain distinct. Do not invent
  activity time or replace unknowns with zero/empty strings. PID groups/request
  links/later executable-UID samples do not establish process lifetimes, verified
  ancestry or the earlier actor. Current search/pages cover frozen bounded views;
  retry of the same page is not new collection or snapshot refresh.
- Use pinned ECS 9.5.0 meanings, Core first; `hids.*`/unsettled schema paths remain
  provisional. Preserve native provenance; never use textual `event.original` as
  an arbitrary structured container. Discovery of a field does not authorize
  collecting/retaining it. Preserve scoped availability states and graceful
  degradation; missing history/status is not proof of delivery or no activity.
- v0.1 rules evaluate one event and link/explain that event. Multi-event correlation,
  graphs/identity, broader fields/rules/refresh/export/archive/platform/release
  work require their own decisions; do not hide correlation in enrichment.
  Arguments remain default-off; environment/memory collection stays excluded.

## Run only the applicable verification

Use the [verified workflow](docs/development-workflow.md), named affected scopes
and explicit experiments. Keep full logs private and inspect summaries first.
Use `scripts/m3_workflow.py` for supported M3 work; extend named scopes rather
than claiming unsupported tests ran. Native/privilege changes need Ubuntu evidence.
Reuse unchanged tiers only after required input equality, retaining original pins.
Do not rerun a whole ladder after a documentation-only change.

Preserve failures and distinguish synthetic UI, actual HTTPS, native capture,
human/assistive acceptance and release claims. Never turn unavailable prerequisites
into passing acceptance or modify history/limits to manufacture a result. Read the
[current lab boundaries](docs/current-state.md#vm-and-next-run-prerequisites)
before VM/source work; the retained isolated process store is full.

Use the [bounded Copilot workflow](docs/implementation/copilot-collaboration.md)
when useful. Respect file/packet restrictions and specific egress consent; no
native records, logs, credentials, model tools, edits or Git authority are delegated.
Do not disguise excluded files or broaden a rejected request. Independently verify
findings; prior reviews stay pinned and do not become new reviews of changed code.
