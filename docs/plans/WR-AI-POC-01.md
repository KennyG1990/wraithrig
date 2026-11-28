# WR-AI-POC-01 — Recorded Performance to Local Character Video: Agent Handoff

> Migrated engineering specification and historical evidence. Original source: https://app.notion.com/p/4224618ed15b81788dfcdb21a56eca48?pvs=204. Source last edited: 2026-11-24T01:02:47.703Z. Current task status/ownership: [engineering index](https://github.com/KennyG1990/wraithrig/blob/main/docs/ENGINEERING.md). Source status claims retain their dates; this import does not run or certify product tests.

<b>Milestone:</b> WR-AI-POC-01 · <b>Prepared:</b> 2026-11-23 · America/Toronto.

<b>Status: research and execution plan ready; implementation, model installation, and tests have not been performed for this milestone.</b> Numeric gates below are proposed acceptance criteria, not measured results. This is a bounded evaluation alongside WraithRig's existing Play and Capture work; publishing this plan does not declare those release requirements complete.

## 1. Intent and the next concrete result

Prove that a performance recorded on the user's Windows computer can be reopened, selected, and used to make a reference character follow the recorded movement through a local AI model. Preserve the original recording and tracking estimates so the performance remains reusable independently of the generated video.

The first demonstration is deliberately small:

1. Record a ten-second, silent, single-person take with source footage and traceable available motion observations.
2. Restart WraithRig, turn camera acquisition off, reopen the take, and replay its movement and tracking states correctly.
3. Select an exact middle interval, initially 2.000–5.375 seconds, and prepare 81 frames at 24 fps without changing movement speed.
4. Combine that driving clip with one reference character image using a local motion-transfer model.
5. Compare source and result for action order, left/right side, timing, pauses, and character identity; retain failures as evidence.

<b>Engineering judgment: about 85% confidence that this is the most useful next development sequence.</b> It makes the existing capture work reusable and tests the central creative capability before investing in a larger generation interface. This percentage describes prioritization confidence, not the probability that a particular model meets the quality bar.

The initial 81-frame output lasts <b>3.375 seconds at 24 fps</b>. A later 121-frame trial lasts about 5.042 seconds. Neither duration should be described as ten seconds, and longer output is a separate resource qualification.

## 2. Read this pack in order

| Read next | Contents |
| --- | --- |
| [01 — Capture & Replay Contract](https://github.com/KennyG1990/wraithrig/blob/main/docs/plans/WR-AI-POC-01-capture-replay.md) | Source seams, schema, timing, frame accounting, replay states, and recovery. |
| [02 — Models & Local Runtime Recipe](https://github.com/KennyG1990/wraithrig/blob/main/docs/plans/WR-AI-POC-01-models-runtime.md) | Pinned workflows, exact downloads, sample inputs, settings, fallback, and local adapter. |
| [03 — Acceptance Tests, Edge Cases & Evidence](https://github.com/KennyG1990/wraithrig/blob/main/docs/plans/WR-AI-POC-01-acceptance.md) | Cue sheets, pass/fail thresholds, edge cases, resource limits, and reusable report templates. |

Read these in order; all three are part of this milestone.

Existing project context remains authoritative:

| Document | Why the agent needs it |
| --- | --- |
| [01 — Product Charter & Feature Requirements](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/01-product-charter.md) | Preserve Play, Capture, offline operation, and the full release scope. |
| [03 — Architecture & Data Contracts](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/03-architecture.md) | Reuse MotionFrame, coordinate, timestamp, chunking, and recovery contracts. |
| [04 — Animation Pipeline & Integrations](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/04-animation-pipeline.md) | Keep the editable rig/Blender path distinct from generated video. |
| [05 — Implementation Plan & Validation](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/05-implementation-validation.md) | Current qualification status and requirement traceability. |
| [Local AI Image & Video Generation — LoRA & RTX 5070 Feasibility](https://github.com/KennyG1990/wraithrig/blob/main/docs/research/2026-11-23-local-generative-media-feasibility.md) | Prior research, application/model/LoRA explanation, and unknown commercial-app internals. |

## 3. What is established, and what remains uncertain

| Established by inspected evidence | Remaining uncertainty / required check |
| --- | --- |
| The published repository is a webcam/head preview with diagnostic loss recording. Its camera pipe supplies 640×360 frames; it is not a complete performance recorder. | Notion describes newer local body/hand/gait work. Inspect that worktree before deciding which components need implementation. |
| The project's historical hardware record identifies an RTX 5070 with roughly 12 GB VRAM and 32 GB system RAM. | Confirm actual hardware, driver, free memory, disk space, and working software stack at execution time. |
| Wan Animate 2 accepts a reference image and driving video through native ComfyUI nodes. | The selected Windows/5070 configuration and its motion fidelity have not been tested here. |
| A workflow author reports a distilled INT8 run on a 12 GB RTX 3060 / 32 GB machine. | Different GPU, software, workflow version, and attention backend; this is feasibility evidence, not a result from the user's PC. |
| A generated video can be assessed against recorded movement. | Generated pixels are not a rig, editable animation curves, or a measurement of physical motion. |

Sources: [published capture source](https://github.com/KennyG1990/wraithrig/blob/750c2dd2abbb906a37db2b47be5e0eda46a5d4d0/capture_preview.py), [historical backlog](https://github.com/KennyG1990/wraithrig/blob/750c2dd2abbb906a37db2b47be5e0eda46a5d4d0/BACKLOG.md), [WraithRig — Offline Motion Studio](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/PROJECT-CHARTER-SOURCE.md), [official Wan Animate 2 integration](https://blog.comfy.org/p/wan-animate-2-is-now-available-in), [author's measured workflow report](https://github.com/Thefrizzy1/The_frizzy1-Workflows/blob/5015750786f35e920dc5352d19e606506ca583fa/workflows/wan2.2/animate-ultimate/README.md).

## 4. Decisions for this evaluation

| Decision | Default and reason |
| --- | --- |
| Primary model | <b>Wan Animate 2 distilled INT8</b>, using the official native distilled ComfyUI template. It consumes driving video directly and avoids a separate pose extractor for the primary lane. |
| Fidelity fallback | <b>Wan2.2-Animate-14B Q5\_K\_S GGUF</b>, with pose and face-video conditioning through the specified alternate workflow. It is not a guaranteed cure for insufficient RAM/VRAM. |
| Character identity | Start with a reference image. No custom LoRA training in this milestone. The fallback uses two existing inference LoRAs for speed/relighting; that is separate from training a character adapter. |
| Input | One clearly visible person, a stationary camera, compatible humanoid reference, modest movement, no audio requirement. |
| Scheduling | Finish/close capture before inference. Concurrent live tracking plus generation is a later contention test. |
| Initial output | 81 frames at 24 fps. Choose the end-to-end canvas once at G0: default <b>864×480 landscape</b> for the published landscape camera source, or <b>480×864 portrait</b> if the actual input warrants it. Use that same profile for G2–G4, preserving aspect and recording padding. A later canvas change requires its own G2 qualification. |
| Model interface | Keep generation in a separate local backend/process. WraithRig remains responsible for take selection, preparation, job status, and provenance. |
| Production scope | No cloud fallback, LoRA training, real-time generation promise, distribution packaging, or expansion of the existing release definition. |

These are selected test defaults. A change is allowed when supported by a specific failure, but must produce a new configuration ID and an explanation. Do not silently change the model, seed set, duration, resolution, or acceptance bar after seeing results.

## 5. Execution order and deliverables

| Stage | Work | Required exit evidence |
| --- | --- | --- |
| <b>G0 — Reconcile and prepare</b> | Locate the real local repo, preserve unpublished work, inventory hardware/software, identify available channels and recorder code, acquire the selected assets. | Baseline report, source revision/hashes, working-tree status, model/workflow manifest, fixture inventory. |
| <b>G1 — Record and reopen</b> | Implement/reuse a bounded take recorder and replay with source-time provenance. Apply the capture contract. | Ten-second take; fresh-process camera-off replay; frame accounting; timing and loss-state results; interruption recovery result. |
| <b>G2 — Local model baseline</b> | Run the official primary recipe outside WraithRig on a prepared fixture; repeat after restarting the backend. | Two real executions, decodable files, measured resources/time, exact recipe and logs. A cached response is not a repeated inference. |
| <b>G3 — Performance fidelity</b> | Evaluate asymmetric clips A and B with fixed neutral prompts and predeclared seeds. Use the fallback only under the decision table in page 02. | Complete event/identity scores, all selected seeds, source/output pairs, limitations by motion channel. |
| <b>G4 — WraithRig integration</b> | Add the smallest local job adapter around a configuration that passed the relevant prior gates. Reopen, select a nonzero interval, prepare, submit, retrieve, and compare. | Current-take/input/output hashes, selected interval map, offline run, cancellation/failure handling, end-to-end report. |

G1 and the independent G2 baseline may proceed in parallel. G3 does not require a polished interface. G4 depends on both reliable take handling and a qualified backend. A recorder failure should not be diagnosed by swapping generative models; a model-quality failure should not invalidate correctly saved source data.

Repository paths suggested for later implementation are <b>new proposals</b>, to reconcile with the real tree: <code>docs/experiments/WR-AI-POC-01/</code> for recipes and reports; <code>tests/fixtures/recording/</code> for small synthetic fixtures; a user-selected local take/output directory outside git for recordings and model files. Reuse existing project conventions if present. Do not commit model weights or raw personal recordings as part of routine evidence publication.

## 6. Prerequisites the next agent must actually have

The agent needs access to the user's Windows WraithRig worktree and target GPU, permission already implied by its implementation assignment to make reversible project changes, a functioning camera for live qualification, enough disk for the chosen model assets plus recordings, and one reference character image. An agent running only in a remote CPU workspace can review code and prepare fixtures; it cannot honestly report a local 5070 benchmark.

Required human input is limited to physical performances that cannot be inferred from code: the timed ten-second take and the two short asymmetric movements. Prepare the recording controls and exact cue sheet before asking the user to perform them. If usable recordings already exist, inspect and reuse them. A prerecorded upstream sample can establish G2 while live capture access is unavailable, but cannot complete G1 or G4.

Downloads require network access during setup. After assets are staged, normal recording, preparation, and inference must work locally with external networking unavailable. Loopback communication between WraithRig and ComfyUI remains allowed.

## 7. Copyable start instruction for the implementing agent

```txt
Execute WraithRig milestone WR-AI-POC-01 using this page and all three attached execution pages.

First inspect the actual local worktree, its AGENTS.md if present, uncommitted changes, and newer Body & gait implementation. Preserve that work. Report the real source revision and available channels before editing. Reuse the project's MotionFrame and recorder contracts.

Deliver a ten-second reusable silent take with honest source timing, available raw motion estimates, explicit gaps/quality, and fresh-process camera-off replay. Then evaluate the specified local Wan Animate 2 distilled INT8 recipe on an 81-frame/24-fps driving clip plus character reference. Use the documented GGUF fidelity fallback only for an identified reason. Do not train a custom LoRA.

Treat G1 recording integrity, G2 local inference, G3 motion/identity fidelity, and G4 integration as separate verdicts. Use neutral prompts, paired asymmetric clips, seeds 42/12345/8675309, and the predeclared acceptance criteria. Save every scored run and all failures. Prove that G4 uses the selected middle interval of the current take, with hashes and a time/frame map.

Implement only the smallest changes needed for these gates. Do not replace Play, require Blender for the AI-video path, label unsupported face/finger/body channels as captured, infer metric depth from an unqualified matrix, or use a remote generation fallback. Keep source takes immutable.

At each stop or handoff, record completed gate IDs, exact repo/runtime/model/workflow identifiers, artifacts, measured results, unresolved failures, and one concrete next action. If hardware or footage is missing, finish the work that does not require it and mark the affected gate BLOCKED rather than claiming a pass.
```

## 8. Completion and decision after the trial

The evaluation is complete when every required gate has an evidence-backed verdict and the next action follows from it. It is acceptable to conclude that the tested model generates attractive but insufficiently faithful motion. A reliable performance-transfer claim requires the G3 bar; one good sample does not establish reliability.

If G1–G4 pass, retain the exact working recipe and extend duration to 121 frames as a separate test before broader UI work. If G1 passes and G3 fails, WraithRig still gains a useful reusable recorder; preserve the existing rig/Blender route and document the AI path's measured limits. If hardware compatibility blocks inference, save the reproducible failure and completed recorder work without inventing a performance claim or buying hardware automatically.

[01 — Capture & Replay Contract](https://github.com/KennyG1990/wraithrig/blob/main/docs/plans/WR-AI-POC-01-capture-replay.md)

[02 — Models & Local Runtime Recipe](https://github.com/KennyG1990/wraithrig/blob/main/docs/plans/WR-AI-POC-01-models-runtime.md)

[03 — Acceptance Tests, Edge Cases & Evidence](https://github.com/KennyG1990/wraithrig/blob/main/docs/plans/WR-AI-POC-01-acceptance.md)
