# WraithRig — Offline Motion Studio

> Migrated engineering specification and historical evidence. Original source: https://app.notion.com/p/4184618ed15b81a7af53ca639b6cf59b?pvs=204. Source last edited: 2026-11-25T03:56:45.801Z. Current task status/ownership: [engineering index](https://github.com/KennyG1990/wraithrig/blob/main/docs/ENGINEERING.md). Source status claims retain their dates; this import does not run or certify product tests.

WraithRig turns webcam movement into two useful outputs: responsive head control in games, and recorded character performances for animation and video.



<b>Stage:</b> Specification v0.1 · head preview in qualification · full-body and walking milestone specified.<br /><b>Prepared:</b> 2026-11-14 · America/Toronto.<br /><b>Product owner:</b> maintainer. <b>Name:</b> WraithRig — Offline Motion Studio; a working project name chosen for this brief.

## Start here

WraithRig is a proposed desktop application that uses an ordinary webcam to estimate head movement, facial expressions, hands, fingers, and body pose. <b>Play mode</b> uses head movement for the camera and will add gait-driven forward movement in a tested game. <b>Capture mode</b> records a performance, maps it onto a compatible character, and exports usable animation.

The name combines the idea of a virtual presence with a character rig: a digital skeleton and facial controls that follow the performer. The project is independent software; the X-Ray Mirror demo is inspiration for visible tracking, not the product's codebase or a requirement to reproduce anatomy.

## Intent that must survive development

- Operate on the user's computer with locally stored models; normal use must work offline.
- Use head motion for game-camera control and detect walking to drive forward movement in a supported game. Precise screen-gaze tracking is outside the baseline.
- Capture head, face, blinking, lips, hands, fingers, and body for character animation.
- Make the tracked movement visible and understandable through optional dots, skeleton, and character previews.
- Deliver usable game input and usable animation. A convincing landmark display alone is not completion.
- Keep game sensitivity, recentering, and response curves separate from recorded motion estimates.
- Describe uncertain or missing tracking honestly. More landmarks do not establish more accurate measurement.

## Read the documentation

The reference chapters below divide product intent, user experience, engineering, animation, delivery, and project decisions. Each chapter is part of this specification and identifies its own proposed choices and limitations.

The specification contains <b>41 tracked requirements</b>, a development plan, and reference material for both technical and nontechnical readers.

| Chapter | What it documents | Start here when asked |
| --- | --- | --- |
| [01 — Product Charter & Feature Requirements](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/01-product-charter.md) | What the product is, why it exists, first-release scope, 41 requirement IDs, non-goals, and later features. | “What exactly are we making?” |
| [02 — User Experience & Operating Guide](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/02-user-experience.md) | What users see and do: setup, Play, Capture, take review, calibration, tracking loss, recovery, and local data controls. | “How will I use it?” |
| [03 — Architecture & Data Contracts](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/03-architecture.md) | How the pieces fit: native app, models, frame clocks, coordinate systems, motion schema, recording, adapters, and offline packaging. | “How should an AI implement it?” |
| [04 — Animation Pipeline & Integrations](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/04-animation-pipeline.md) | How movement becomes usable character animation: reference rig, face/fingers/body, retargeting, cleanup, root motion, export, and compatibility. | “How do I get an animation out?” |
| [05 — Implementation Plan & Validation](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/05-implementation-validation.md) | How to build and prove it: five phases, 12 work packages, requirement traceability, performance targets, real-world tests, and release gates. | “What comes next, and what counts as done?” |
| [06 — Decisions, Risks, FAQ & Sources](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/06-decisions-risks-sources.md) | Why choices were made: confirmed intent, proposals, unresolved questions, risks, practical FAQ, glossary, sources, and change history. | “Why did we choose this, and what is still unknown?” |

<b>For an AI coding agent:</b> use the reading order below, then begin with WP-01 in the implementation chapter. <b>For someone asking about the project:</b> start with the Product chapter or the FAQ; follow the relevant detailed chapter when needed.

## What counts as the first complete release?

Both workflows must be demonstrated:

1. <b>Play:</b> a real webcam controls head movement in one named, tested game with usable recenter/pause controls and predictable tracking-loss behaviour.
2. <b>Capture:</b> a recorded face, hands, and body performance can be reviewed, mapped to a reference character, exported, and reopened with its intended motion and facial expressions intact.

An earlier head-only build is a milestone, not the finished project. Full-body capture may need a wider camera position; close-up facial detail is not promised at every distance.

## Confirmed intent versus proposed design

<b>Confirmed by the user:</b> the two purposes above; ordinary webcam input; offline desktop operation; interest in detailed facial, finger, and whole-body movement; no need to prioritize precise gaze; documentation detailed enough for AI implementation and future reference.

<b>Proposed engineering defaults:</b> Windows x64 first; a native desktop interface; existing local tracking models; opentrack as the first game adapter; Blender and one reference humanoid rig as the first animation destination. These choices can be revised with evidence without changing the purpose.

<b>Open:</b> first walking-test game, reference rig, standing capture space and lighting, and live qualification of Forza head look.

## Current state and next meaningful work

<b>2026-11-16</b><b> · WP-01 — PARTIAL.</b> The non-installed Windows preview runs on a Logitech C922. Tracking runs with the feed hidden. The preview includes a turning face, relative camera distance, editable yaw profiles, partial face tracking, and optional local loss recordings with per-point coverage. Its F8 Forza Horizon 6 cockpit helper passed local tests. Live controller coexistence and cockpit response remain open.

With Low Light Compensation off, earlier camera packet tests reached 59.98 fps at 720p and 30.00 fps at 1080p. The later Windows-format fallback ran at about 29.6 fps on the C922 with zero queue drops. The local Windows 0.1.0 installer passed an isolated layout test. The latest head-tracking changes are in the source build.

<b>Body, hands, and walking input · PARTIAL.</b> The source app has a Body & gait tab with a standing skeleton, torso twist, wrist-aligned finger tracking, and a walking state. Motion and native app fixtures passed. Head-to-toe performance, live walking and game input still need qualification. See [05 — Implementation Plan & Validation](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/05-implementation-validation.md).

## Guidance for AI coding agents

Read the Product and Features chapter first, then Architecture and Data Contracts, Animation and Integrations, and Implementation and Validation. Consult User Experience for every visible workflow and Decisions/FAQ for unresolved choices.

Use requirement IDs in work items and test evidence. Keep intended design, implemented behaviour, and measured results distinct. Record a design change with its reason and affected requirements; do not silently remove one of the two product workflows to simplify implementation.

Workspace workflow: [preserved engineering operating contract and original sources](https://github.com/KennyG1990/Dev/blob/main/docs/engineering/WORKFLOW.md). This new project's own specification supplies its scope; unrelated project backlogs and holds are not imported.

## Research and future extensions

[WR-AI-POC-01 — Recorded Performance to Local Character Video: Agent Handoff](https://github.com/KennyG1990/wraithrig/blob/main/docs/plans/WR-AI-POC-01.md)

Prepared 2026-11-23. The next evaluation has a complete execution pack: capture/replay contract, exact local model recipes, test fixtures, pass/fail criteria, edge cases, and evidence templates. Start here for the recorded-performance-to-character-video trial. <b>Status: plan documented; implementation and local GPU tests not run.</b> Existing Play/Capture release requirements remain in force.

[Local AI Image & Video Generation — LoRA & RTX 5070 Feasibility](https://github.com/KennyG1990/wraithrig/blob/main/docs/research/2026-11-23-local-generative-media-feasibility.md)

Recorded 2026-11-23. Explains the application/model/LoRA distinction, verified local options for the RTX 5070 and 32 GB RAM, unknown commercial-app internals, and a possible relationship to WraithRig's animation work. This is research for future evaluation; it does not add generation features to the current release requirements or claim implementation. [Matching GitHub research document](https://github.com/KennyG1990/wraithrig/blob/main/docs/research/2026-11-23-local-generative-media-feasibility.md).

## Document maintenance

Historical maintenance context follows. The [engineering index](../ENGINEERING.md) and owning GitHub issues are the current recovery entry points after cutover. Detailed facts belong in their owning chapter; Notion presents a maintained summary. The approved head-tracking source snapshot is on GitHub at commit <code>ea4b39c</code>. The first body and gait preview is in the local source workspace. [Private WraithRig repository](https://github.com/KennyG1990/wraithrig). Keep superseded decisions for context and update the current requirement when its decision changes.

[01 — Product Charter & Feature Requirements](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/01-product-charter.md)

[02 — User Experience & Operating Guide](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/02-user-experience.md)

[03 — Architecture & Data Contracts](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/03-architecture.md)

[04 — Animation Pipeline & Integrations](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/04-animation-pipeline.md)

[05 — Implementation Plan & Validation](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/05-implementation-validation.md)

[06 — Decisions, Risks, FAQ & Sources](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/06-decisions-risks-sources.md)

[Local AI Image & Video Generation — LoRA & RTX 5070 Feasibility](https://github.com/KennyG1990/wraithrig/blob/main/docs/research/2026-11-23-local-generative-media-feasibility.md)

[WR-AI-POC-01 — Recorded Performance to Local Character Video: Agent Handoff](https://github.com/KennyG1990/wraithrig/blob/main/docs/plans/WR-AI-POC-01.md)
