# WraithRig engineering records

**DOCUMENTATION CUTOVER — effective 2026-11-28T16:35:19-05:00 (America/Toronto).** [Coordinator](https://github.com/KennyG1990/Dev/issues/1).

## Authority and recovery

This private repository holds durable engineering specifications, research, decisions and operating instructions. Each active task has one owning GitHub issue; comments and linked commits/test records retain detailed history. Notion is the maintained human summary/reference. Current engineering records are read and written in GitHub.

A checkout does not include Issues. Use GitHub tools or:

```sh
gh issue list --repo KennyG1990/wraithrig --state open
gh issue view 1 --repo KennyG1990/wraithrig --comments
gh issue view 2 --repo KennyG1990/wraithrig --comments
gh issue view 3 --repo KennyG1990/wraithrig --comments
```

| Work / recovery summary | Governing acceptance |
|---|---|
| [WP-01 head/offline/game qualification — #1](https://github.com/KennyG1990/wraithrig/issues/1) | [Implementation and validation](specification/05-implementation-validation.md) |
| [WP-05/PLY-09 local body/gait reconciliation — #2](https://github.com/KennyG1990/wraithrig/issues/2) | [Body/gait plan](plans/2026-11-16-body-hands-and-walking.md) and chapter 05 |
| [WR-AI-POC-01 evaluation — #3](https://github.com/KennyG1990/wraithrig/issues/3) | [POC acceptance](plans/WR-AI-POC-01-acceptance.md) |

Read the recovery summary and subsequent comments before acting: objective; status; owner/next actor; branch/commit; completed work; verification; blockers/unresolved decisions; next concrete action; specification and evidence. Preserve existing local claims. An unnamed agent remains unnamed until identified; do not assign yourself another session's work.

## Durable documentation

- [01 — Product Charter & Feature Requirements](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/01-product-charter.md)
- [02 — User Experience & Operating Guide](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/02-user-experience.md)
- [03 — Architecture & Data Contracts](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/03-architecture.md)
- [04 — Animation Pipeline & Integrations](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/04-animation-pipeline.md)
- [05 — Implementation Plan & Validation](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/05-implementation-validation.md)
- [06 — Decisions, Risks, FAQ & Sources](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/06-decisions-risks-sources.md)
- [Local AI Image & Video Generation — LoRA & RTX 5070 Feasibility](https://github.com/KennyG1990/wraithrig/blob/main/docs/research/2026-11-23-local-generative-media-feasibility.md)
- [WR-AI-POC-01 — Recorded Performance to Local Character Video: Agent Handoff](https://github.com/KennyG1990/wraithrig/blob/main/docs/plans/WR-AI-POC-01.md)
- [01 — Capture & Replay Contract](https://github.com/KennyG1990/wraithrig/blob/main/docs/plans/WR-AI-POC-01-capture-replay.md)
- [02 — Models & Local Runtime Recipe](https://github.com/KennyG1990/wraithrig/blob/main/docs/plans/WR-AI-POC-01-models-runtime.md)
- [03 — Acceptance Tests, Edge Cases & Evidence](https://github.com/KennyG1990/wraithrig/blob/main/docs/plans/WR-AI-POC-01-acceptance.md)

The [original project charter/hub source](specification/PROJECT-CHARTER-SOURCE.md) retains intent, prior status claims and provenance. Its old maintenance instructions are historical; this index and the owning issues govern current recording after cutover.

## Preserved process and boundaries

Read the [preserved shared workflow and original source snapshots](https://github.com/KennyG1990/Dev/blob/main/docs/engineering/WORKFLOW.md). Project specifications and existing local ownership/gates retain their scope; only recording destinations change.

Keep the existing requirement IDs, proposed thresholds, acceptance matrices, recorded decisions and release gates. Plan/reconcile before implementation; report exact changed requirements, actual tests and remaining limits. Proposed, approved, built, locally tested, published and live-verified are distinct. A source snapshot does not prove live behavior.

Keep offline operation, honest missing/held tracking, separate Play/Capture transforms, explicit arming and input release, the original rig/export path, and the scope/cost/privacy decision boundaries. Documentation-only migration runs no camera, game, model, GPU, installer or service.

Maintain the existing source allowlist. Exclude scratch data, model payloads, recordings, environments, `.wraithrig` and installer binaries. Existing licenses/public-distribution approvals remain unchanged.

## Source reconciliation and maintenance

- Twelve project Notion pages were fetched; linked common workflow requirements were also read and preserved in the private shared workflow record. six specification chapters plus the research and three-part POC pack are accounted for. Existing GitHub research was reused with its missing follow-up link added.
- No native file blocks, unknown blocks or truncation markers were observed in those page fetches. Ordinary comment checks returned no comments. Suggested-edit discovery is unavailable (`upgrade_required`): preserve source URLs; do not claim inaccessible suggestions were migrated.
- Body/gait source is reported local and postdates the published snapshot. [Issue #2](https://github.com/KennyG1990/wraithrig/issues/2) records this discrepancy; do not report it as published code.
- Historical claims that the repository did not exist are superseded by the verified private repository and `main` history. Historical hardware tests retain their original scope and dates.
- Development agents write engineering records here once. The documentation-maintenance role updates designated Notion managed sections with GitHub sources and synchronization time. Human edits are reconciled as input; original history and URLs remain.
- Recurring synchronization configuration, failures and coverage are recorded in [Dev #1](https://github.com/KennyG1990/Dev/issues/1). A manual copy is not evidence of recurrence. Cutover publication and running-agent adoption are separate.
