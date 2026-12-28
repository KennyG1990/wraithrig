<!-- universal-workflow:pointer:start -->
**Agent entry point** · Load [WORKFLOW.md](WORKFLOW.md) and the project adapter before work. The approved universal procedure supersedes older embedded summaries. Preserve local safety and release controls.
<!-- universal-workflow:pointer:end -->

<!-- github-decision-privacy:start -->
## GitHub privacy and decision records

Apply this rule to public and private repositories, including files, commits, issues, pull requests, reviews, comments, boards, wikis, releases, logs and attachments.

- Keep conversations private. Never quote the user, attribute remarks to them, retell a chat, or publish prompts, transcripts, chat links, session IDs or screenshots of conversations. This also applies when a template asks for the original request.
- Write the decision in your own words. Give the goal, why the approach was chosen, scope, constraints, tradeoffs and how to verify it. Include open questions and the next action when relevant. Distinguish confirmed decisions from proposals. Preserve technical credit and permission limits.
- Use repository-relative paths, environment variables or generic placeholders. Omit local directories, usernames, hostnames, private addresses, machine-specific setup and secrets. Reference a safe project artifact for evidence.
- Before publishing, inspect the full diff, commit message, outgoing text and attachments. Redact private details or keep the affected material local. Publish only the context needed to continue the work.
<!-- github-decision-privacy:end -->

# WraithRig agent entry point

**DOCUMENTATION CUTOVER — effective 2026-11-28T16:35:19-05:00 (America/Toronto).**

Read [docs/ENGINEERING.md](docs/ENGINEERING.md) before project work. This private repository is the authoritative home for WraithRig engineering specifications, research, decisions and operating instructions. **The owning project card holds** current acceptance links, status, ownership, blockers and checkpoint. **Notion is read-only for development agents** and is maintained by the documentation-maintenance role as a published summary/reference.

## Recover the task explicitly

Open the assigned project draft first. For existing issue-backed tasks only, use the connected GitHub integration or these commands.

```sh
gh issue list --repo KennyG1990/wraithrig --state open
gh issue view <number> --repo KennyG1990/wraithrig --comments
```

Current recovery: [WP-01 #1](https://github.com/KennyG1990/wraithrig/issues/1), [WP-05/PLY-09 #2](https://github.com/KennyG1990/wraithrig/issues/2), [WR-AI-POC-01 #3](https://github.com/KennyG1990/wraithrig/issues/3). Read the summary and later comments. Confirm the active claim, local source, branch/commit and next actor before editing; do not take over unnamed local work or reimplement the unpublished body/gait prototype.

## Preserve the existing development process

Follow the project's detailed specifications, acceptance matrices, source allowlist and [existing shared workflow](https://github.com/KennyG1990/Dev/blob/main/docs/engineering/WORKFLOW.md). Preserve research, planning, baseline capture, reconciliation, implementation, testing, review, evidence, handoff and lessons learned wherever required. Preserve scope/cost/privacy decisions, ownership, input arming/release safety, the Play and Capture outcomes, original rig path, and release/distribution approvals.

Record durable facts in their owning repository document; write current task state and recovery once on its card. Keep objective, status, owner/next actor, branch/commit, completed work, actual verification, blockers, next action and governing evidence easy to find. Link detailed history and exact test/commit receipts rather than copying checklists. Proposed, approved, implemented, locally tested, published and live-verified remain distinct.

Historical BACKLOG.md and SESSION-HANDOFF.md preserve evidence; their old location instructions and repository-missing claims are superseded. New human Notion input must be reconciled into GitHub with provenance. Development agents no longer maintain parallel Notion engineering logs. Instruction publication does not prove running-agent adoption.

This cutover changes documentation location only. Existing workflow, permission, integration, validation and release requirements continue.
