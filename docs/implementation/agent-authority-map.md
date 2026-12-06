# Where the accepted HIDS decisions live

Use this map after [current state](../current-state.md). Read the row for the
behavior being changed, its contract and its linked evidence; the full historical
handoff is not a normal startup dependency. This is an index of existing decisions,
not approval of new work. Later explicit owner instructions take precedence.

| Area / existing approval | Contract and evidence entry point | Preserve the boundary |
| --- | --- | --- |
| Architecture / initial release | [Architecture](../architecture.md), [ADR-007](../decisions/007-initial-release-scope.md), [release scope](../release-scope.md), [experience](../product-experience.md) | Separate native collection/Python validation and storage; v0.1 individual-event explanation, v0.2 correlation remains planned |
| Security and evidence | [Threat model](../threat-model.md), [evidence policy](../confidence.md), [standing constraints](agent-constraints.md) | Root-authorized human access, least privileges, local/private records, uncertainty without confidence scores; no remediation |
| M1/M2 lifecycle | [M1 acceptance](../validation/m1-pilot-validation.md), [M2 acceptance](../validation/m2-lifecycle-validation.md), [collector guide](../../collector/README.md) | Independent component/native claims; passing a selected path is not full milestone/release acceptance |
| M3 Linux Audit | [Specification/register](m3-linux-audit-spec.md), [closeout](m3-closeout.md), [verification](../../tests/integration/M3-README.md), [workflow](../m3-workflow.md) | Existing Audit integration, scoped current-tail consent, separate reader/backend, bounded framing/recovery/health; preserve guards and unsupported cases |
| Audit preservation baseline | [Approved retention-loss baseline](../validation/audit-retention-preservation-blocker.md) | Original loss remains recorded; exact private archives/prefix/inode guards are required, never delete logs or weaken guards to run a test |
| M4 pilot / handoff / bounded real-data scope | [Pilot](m4-pilot-contract.md), [handoff](m4-handoff-contract.md), [acceptance](m4-acceptance-review.md), [first-rule contract](m4-first-rule-review.md) | Preserve bounded import/evaluation/storage consent, original history and rule meaning; no broad reevaluation or new detectors |
| D-12a/b/c human access | [Retained-history contract](m4-history-view-review.md), [acceptance](../validation/m4-history-view-acceptance.md) | Fresh explicit UID0/sudo authorization; synthetic and bounded retained-history scopes remain distinct; each history route enforces history:read |
| D-14a first-run / source control | [First-run contract](first-run-control-review.md), [acceptance](../validation/first-run-acceptance.md), [control](source-control-status.md) | Browser drafts, explicit root confirmation/START/STOP, no unattended restart; inactive/owned state and actual revision rechecked |
| Guided choices / capacity | [Guided choices](guided-source-choices.md), [capacity](source-choice-capacity.md) | Preserve immutable versions/revisions, operation-lock release/recheck, ownership and scoped Stop; archive choices only through its exact confirmed contract |
| C-01–04 process pipeline | [Live pipeline](process-live-pipeline-review.md), [acceptance](../validation/process-pipeline-acceptance.md), [earlier one-shot trial](process-adapter-trial-review.md) | Later pipeline approval supersedes one-shot-only restriction; no invented wall activity time, new enrichment/rules, automatic deletion/restart or wider access |
| P-01–04 dashboard / development installer | [First-build contract](first-build-dashboard-review.md), [acceptance](../validation/combined-dashboard-acceptance.md), [operator guide](../../packaging/DEVELOPMENT.md) | Closed frozen views, scoped rights, explicit local leaf lifecycle, no CA/global trust; fresh development install is not general release approval |
| R-01 / R-01b status and SSH capture evidence | [Metadata status](status-access-review.md), [capture evidence](ssh-capture-evidence-review.md) | Fresh root-authorized read-only samples,30-second freshness, no hidden background collection/control or new rights for old tokens |
| R-03 snapshot search | [Contract](snapshot-search-review.md), [acceptance](../validation/snapshot-search-acceptance.md) | Typed filters within the already authorized frozen snapshot; no wider disk query, export, query-time SQLite access or old-token rights |
| R-06 SSH collection/display | [Contract](ssh-source-integration-review.md), [acceptance](../validation/ssh-source-acceptance.md) | Optional explicit activation, exact bounded journal profile; no permanent group/logging changes or implied outcome parser/detector |
| R-07 SSH informational watchpoint | [Contract](ssh-watchpoint-review.md), [acceptance](../validation/ssh-watchpoint-acceptance.md), [recovery](../validation/ssh-watchpoint-recovery.md) | Default off, fresh future interval, confirmed Stop/manual evaluation and fresh view scope; no old-history evaluation/password/attack/account verdict |
| R-04 optional process context | [Foundation](process-context-foundation-review.md), [controlled VM](process-context-test-environment-review.md), [native evidence](../validation/process-context-native-vm-acceptance.md), [reliability](../validation/process-context-reliability.md) | Default-off bounded stat/status/exe samples and numeric UIDs; original .60 workload activation is not approved; preserve deadlines/caps/roles and unverified historical association |
| CE-3A process workspace | [Contract](process-investigation-review.md), [acceptance](../validation/process-investigation-implementation.md) | Exact request links, dossiers and reported-number navigation; no CE-3B process entities, ancestry graph or new collection |
| D-SEARCH context sample filters | [Contract](context-search-review.md), [acceptance](../validation/context-search-acceptance.md) | Separately approved fresh exclusive scope and typed same-sample UID/state filters; menu15/old tokens retain their rights, no new disk history |
| Existing-data readability / same-page retry | [Readability contract](observation-readability.md), [.94 evidence](../validation/usability94.md), [.95 recovery](../validation/recovery95.md), [.97 lists](../validation/saved-view-recovery97.md), [.98 details](../validation/context-detail98.md) | Manual retry of the same frozen page is not refresh; preserve no-focus-stealing, cancellation, expiry and logout; unavailable fixtures remain failed |
| Schema / field discovery | [Schema process](../schema-design-process.md), [draft schema](../event-schema.md), [field research](../research/field-discovery.md), [authentication](../research/authentication.md), [connector](../research/process-connector.md) | ECS9.5.0 reference, provisional hids.*; separate candidate/native/normalized/rule fields and sensitive-value approval; availability states and later source contracts govern |
| MIT / dependencies | [Original-code license decision](project-license-review.md), [LICENSE](../../LICENSE), [dependency procedure](../../packaging/DEPENDENCY_REVIEW.md) | Approved standard MIT applies to original code; third-party notices intact; scoped advisory/byte comparisons are not SBOM/security/release clearance |
| External model review | [Copilot workflow](copilot-collaboration.md) | Exact allowed files/packet bounds/specific egress consent; no tools, edits, records, logs, credentials or Git delegation; independently validate |
| Verification / lab recipes | [Development workflow](../development-workflow.md), [M3 workflow](../m3-workflow.md), [observation lab](../../packaging/OBSERVATION_LAB.md) | Immutable source/input/artifact pins, named scopes, original failures, private logs, explicit reuse only after required equality; no automatic source activation |

## Decisions that remain separate

D-SEARCH was approved; the [other13 gates](next-development-decisions.md) remain
unapproved: D-IDENTITY, D-PARENT, D-TIME, D-RELIABILITY, D-RULE-SUFFIX, D-RULE-UID,
D-FIELDS, D-REFRESH, D-EXPORT, D-ARCHIVE, D-CHOICE-EPOCH, D-PLATFORM and D-RELEASE.
The original-code MIT choice is settled; it does not close broader release gates.
Arguments remain default-off under their independent privacy gate. Environment/
memory collection and automatic remediation remain excluded. A generic continue,
proposal, model replay, test pass or Git approval grants none of these expansions.
Human rehearsal/assistive acceptance, original-build promotion, public media/download
and Mac-global changes retain their respective decisions. Use the
[limitation priorities](product-utility-roadmap.md#current-limitation-priorities)
for independent work ordering; do not reopen settled approvals.
