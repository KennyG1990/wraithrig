# 06 — Decisions, Risks, FAQ & Sources

> Migrated engineering specification and historical evidence. Original source: https://app.notion.com/p/4184618ed15b812f8723d8c43929b3d3?pvs=204. Source last edited: 2026-11-16T06:20:33.639Z. Current task status/ownership: [engineering index](https://github.com/KennyG1990/wraithrig/blob/main/docs/ENGINEERING.md). Source status claims retain their dates; this import does not run or certify product tests.

[WraithRig — Offline Motion Studio](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/PROJECT-CHARTER-SOURCE.md)

<b>Status:</b> Specification v0.1 · decision and reference register. <b>Prepared:</b> 2026-11-14. This page distinguishes confirmed intent, proposed engineering choices, and unresolved questions.

<table-of-contents />

## 1. What is established, and what is still a proposal?

<b>Confirmed by the user:</b> a local desktop application using a webcam; head movement for game control; face, eyelid, lip, hand, finger, and body performance capture for animation; precise gaze is not a priority; documentation must keep future AI implementation aligned.

<b>Supported by upstream documentation:</b> local landmark and expression estimation, local model loading, and webcam-to-game bridge patterns already exist. This supports the project's feasibility, not a claim about the accuracy, speed, or compatibility of an application that has not been built.

<b>Open:</b> first walking-input title, reference character rig, standing framing, profile-specific performance and release distribution. Windows, the C922 and Blender 5.0.1 were inventoried. Forza Horizon 6 is the first head-look trial.

The word “proposed” means a practical starting choice that can change with evidence. A decision marked “confirmed intent” should not be silently reinterpreted by a coding agent.

## 2. Decision register

| ID | Decision | Standing and reason | Revisit when |
| --- | --- | --- | --- |
| D-01 | Core tracking, recording, processing, and export run locally without an online service. | Confirmed intent. Package the required assets for offline operation. | Only if the owner changes the project intent. |
| D-02 | Play and Capture are both central outcomes. | Confirmed intent. R1 must complete both workflows. | Scope changes must preserve or explicitly revise this intent. |
| D-03 | Precise screen-gaze tracking is outside R1. | Confirmed priority. Blinks and eyelid movement remain part of facial capture. | A separate gaze use case is requested. |
| D-04 | Windows x64 is the first proposed platform. | Engineering default based on the game-integration use case; the owner's OS is unconfirmed. | Qualification establishes the actual machine. |
| D-05 | Start with a native Python/PySide6 application and version-pinned local vision models. | Proposed implementation; prioritize an inspectable, reproducible first build. | Packaging, performance, API support, or licensing evidence favors another stack. |
| D-06 | Use upstream models and libraries, with an original product implementation. | Proposed approach. The X-Ray Mirror reference inspires the visible tracking experience; it is not a license to copy unspecified assets or code. | A verified reusable component materially helps and its conditions are understood. |
| D-07 | Use opentrack as the first game bridge where the chosen game's support permits it. | Proposed integration. Qualify one game and exact configuration before expanding. | The target game requires another documented path. |
| D-08 | Use a reference humanoid and Blender handoff for the first animation path. | Proposed reference pipeline. Preserve facial and finger channels through the transfer. | The owner identifies a different first tool or rig. |
| D-09 | R1 targets one performer and one camera. | Proposed release boundary. Full-body, hands, and face remain supported subject to visibility and image detail. | Measured limitations justify a multi-camera extension. |
| D-10 | Preserve original motion estimates; processing creates versioned derivatives. | Proposed data-integrity rule. Video is optional and off until explicitly enabled. | Storage format evolves without sacrificing provenance or user control. |
| D-11 | In-place animation is the R1 root-motion default. | Proposed accuracy boundary. Hip-relative model output does not establish measured room travel. | A separately validated reconstruction/calibration method supports more. |
| D-12 | No automatic claim of superiority over TrackIR, Tobii, or other software. | Evidence rule. The owner's dissatisfaction motivates the work; it does not prove a new tracker is better. | Comparable measurements and practical use establish specific improvements. |
| D-13 | WraithRig — Offline Motion Studio is the working name. | Chosen for this specification. Naming and trademark clearance have not been established. | Branding or distribution warrants a separate naming decision. |

## 3. Open questions and defaults

These questions do not block this documentation. Resolve the relevant ones during qualification before promising platform, game, or rig compatibility.

| ID | Question | Current default | Why the answer matters |
| --- | --- | --- | --- |
| Q-01 | What OS, CPU, GPU, RAM, and free storage will run it? | Windows x64 proposed; no assumed GPU acceleration. | Determines runtime, packaging, resource budget, and available inference backends. |
| Q-02 | What webcam and actual capture formats are available? | Start with the existing webcam; measure delivered resolution and rate. | Sensor quality, buffering, field of view, and exposure affect tracking and latency. |
| Q-03 | Forza Horizon 6 is the head-look trial. Which game should receive walking input first? | Qualify the walking adapter against one named game. | Head look and locomotion use different inputs and require separate live tests. |
| Q-04 | What specifically feels wrong with the current trackers? | Measure jitter, delay, drift, range, recovery, and setup effort separately. | Defines which improvements matter most to the owner. |
| Q-05 | Which animation tool and character rig should be the first target? | A licensed reference humanoid and a pinned Blender version. | Determines skeleton conventions, facial controls, importer, and export expectations. |
| Q-06 | Is standing full-body framing practical in the available room? | Separate desk, upper-body, and standing profiles. | Affects visibility and detail; one distant webcam may not resolve fine finger/face motion. |
| Q-07 | Are reference videos wanted, and where should takes live? | Motion estimates saved; video requires an explicit choice. | Affects storage, privacy, review, and later model reprocessing. |
| Q-08 | Is this for personal use, public source distribution, or a packaged product? | Treat distribution as unconfirmed; keep dependency and asset records now. | Changes packaging, support, license review, and release obligations. |
| Q-09 | Which extra tools or outputs matter after the first release? | Defer extra game protocols, Unreal/Unity integrations, VRM, multi-camera, and audio. | Prevents expansion from displacing the two core workflows. |

No hardware purchase, paid service, or external account is assumed by this specification.

## 4. Risk register

| Risk | Consequence | Design response and evidence |
| --- | --- | --- |
| Camera buffering, low frame rate, or poor exposure | Sluggish or unstable control despite fast inference. | Qualify actual capture delivery; separate sensor/application/display latency; document lighting and camera settings. |
| Occlusion, extreme rotation, or leaving the frame | Unobserved movement is guessed or jumps on return. | Per-channel missing/estimated states; bounded holds; explicit reacquisition; test actual game behavior. |
| More dots mistaken for more physical accuracy | False confidence in depth, joint orientation, or tiny movements. | Show provenance and visibility; validate independently; never market landmark count as an accuracy measurement. |
| A wide body shot loses face and finger detail | Simultaneous channels exist but fine performance is weak. | Qualify framing profiles separately; give specific warnings; keep later multi-camera support an extension. |
| Smoothing adds delay or hides failures | Attractive preview, poor game feel, inaccurate animation timing. | Separate Play/Capture processing; measure response and jitter independently; preserve raw estimates. |
| Two applications apply curves or recentering | Exaggerated, inconsistent game movement. | Explicit mapping ownership; documented bridge configuration and axis tests. |
| Independent model coordinates do not align | Twisted wrists, detached hands, or conflicting head/body motion. | Named transforms and ownership rules; retain anatomical association; inspect front and side views. |
| Room motion is inferred from hip-relative pose | Floating/sliding character or misleading distance claims. | In-place default; explicit estimated-root mode; rig-space contact correction labeled as a heuristic. |
| CPU/GPU contention or unsupported backend | Tracking stalls while the game is running. | Profile on the actual machine with the game active; bounded queues; verify the exact backend rather than assuming acceleration. |
| Rig or interchange mismatch | Correct motion data produces a broken character or loses facial animation. | Reference rig, saved mapping, explicit unsupported channels, and an actual reopen test in the target tool. |
| Crash, disk failure, or corrupted take | Irreplaceable performance lost or partly overwritten. | Incremental recoverable chunks, integrity checks, immutable originals, visible recovery outcomes, portable data. |
| A background person becomes the performer | Wrong game input or a contaminated take. | Session-local association; avoid automatic reassignment when ambiguous; mark interruption and deliberately reacquire. |
| Dependencies, models, or assets have incompatible terms | A prototype cannot be distributed as intended. | Version/hash/license inventory for code, model weights, rigs, and bundled components separately; resolve before distribution. |
| Scope expands before either workflow works | A broad demo never becomes a useful product. | Two narrow vertical proofs early; first-release boundaries; explicit deferred features. |
| Documentation or APIs drift | AI agents implement stale assumptions. | Pin versions, record decision changes, link tests, and update the requirement and guide when behavior changes. |

The project owner resolves intent and priority. The implementer documents technical evidence. No person or team has been assigned implementation work by this document.

## 5. Questions people are likely to ask

### What is WraithRig?

A proposed offline desktop motion application. It turns webcam observations into head controls for a supported game or recorded movement for a rigged animated character.

### How does it work?

A camera delivers frames. Local vision models estimate landmarks, expressions, and pose. WraithRig assigns timing and coordinate meaning, handles missing information, and routes the data into separate Play and Capture processing. Capture adds recording, character mapping, cleanup, and a verified animation handoff. See [03 — Architecture & Data Contracts](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/03-architecture.md).

### Can it really track eyelids, lips, hands, fingers, and a body?

Existing models expose those kinds of measurements. The planned product combines them; usable detail depends on framing, visibility, lighting, motion, camera quality, and model limitations. A feature being supported does not mean every joint is accurately observed in every frame.

### Do all those dots make it more accurate than TrackIR or Tobii?

No. Dots are model outputs. Their number does not establish physical accuracy, latency, or robustness. A useful comparison requires a defined task and measurements on the owner's setup.

### Does it need to know where my eyes are looking?

Precise gaze is unnecessary for the core head-control goal. Eye-region landmarks, eyelid movement, and blinks can still contribute to facial animation. Gaze tracking remains outside the first release.

### Will it work with the internet disconnected?

That is a core requirement. The complete installation must include required runtime/model assets. No cloud inference, account, subscription, or online model call is part of the proposed core workflow. Installation and update distribution are distinct from runtime operation.

### Does it require TrackIR, Tobii, a suit, or markers?

The first implementation is designed around an ordinary webcam. It does not require those existing trackers or a capture suit. Whether the owner's particular webcam is sufficient for each framing profile must be measured.

### Can one camera capture a whole performance perfectly?

No. Hidden body parts, depth ambiguity, small distant hands, and motion blur remain real constraints. The software must distinguish observed estimates from missing or reconstructed data. Multiple cameras may help a later version, but require calibration and synchronization.

### Does WraithRig generate a character or rig?

No. It captures and processes movement for a compatible rigged character. The initial reference character demonstrates the workflow. Custom character creation and automatic rig generation are outside R1.

### Can I use the animation in a game or a rendered video?

That is the intended Capture outcome. The first documented path produces a rigged performance through Blender. Additional engine/file-format support must be tested with the actual rig and required channels; a skeletal-only transfer is not a complete facial-performance transfer.

### Will every game accept the head tracking?

No. Game compatibility depends on the actual input path and game support. R1 must name and test one working combination. Later entries belong in a tested compatibility matrix, not a blanket “all games” promise.

### Why not treat body landmarks as exact movement around the room?

Some pose outputs are expressed relative to the hips. They can describe body configuration without establishing the performer's absolute room position. In-place animation is the initial default; room travel requires a separately validated method.

### Why might a captured character's feet slide?

Estimated motion, imperfect timing, rig proportions, ambiguous depth, and uncertain contact can all contribute. Reversible contact correction can improve the animation, but an inferred contact state is not a measured floor position.

### Must it record webcam video?

No. Original motion estimates are the core take data. Optional reference video supports review. In R1 it is retained for possible future reprocessing; rerunning the vision models on that video is an R2 capability. Without video, a later model cannot recover new visual information from landmarks alone.

### Will I need a powerful GPU?

That is unresolved. CPU execution is the proposed baseline for qualification. Backend support and actual processing cost must be checked for the chosen models, operating system, and runtime; owning a GPU does not prove the selected SDK can use it.

### Can I play and capture at the same time?

The architecture keeps camera use, game output, and recording as independent states so this can be supported without applying game sensitivity to captured motion. The combined workload must be qualified, and a busy Capture path must not create an ever-growing Play delay.

### How will an AI coding agent know when it is done?

By satisfying the requirement IDs, work-package exits, data contracts, and real-world acceptance tests. “The code runs” and “the dots move” are insufficient. See the implementation and validation chapter linked from the project home.

### Is the application already built?

The local Windows preview includes tracking with the feed hidden, response curves, estimated distance, partial face continuity and opt-in loss recording. A yaw-only F8 helper for Forza and an earlier 0.1.0 Windows package passed local checks. Whole-body, hands, gait output, recorded takes and Blender export remain planned. See [05 — Implementation Plan & Validation](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/05-implementation-validation.md).

## 6. Glossary

| Term | Meaning here |
| --- | --- |
| Landmark | A model's estimated point on a visible or inferred body/face/hand structure. |
| Head pose / 6DoF | Head orientation plus position: three rotational and three translational components. Components can have different reliability. |
| Blendshape / expression curve | A value that drives a facial shape or expression control over time. It is not precise screen gaze. |
| Rig | A character's skeleton, control definitions, and facial deformation controls. |
| Retargeting | Converting a captured performance to the proportions, rest pose, and controls of a particular character. |
| Inverse kinematics / IK | Solving joint rotations to place a limb or end point under constraints. |
| Root motion | Movement of the character's overall root through its scene, distinct from limbs moving around an in-place body. |
| Calibration | Establishing a reference such as camera geometry, neutral head pose, performer proportions, or character rest pose. These are separate calibrations. |
| Latency / jitter | Delay in response / unwanted fluctuation. Reducing one does not automatically reduce the other. |
| Provenance / confidence | Where a value came from / an estimator's declared reliability signal. A missing confidence field is not perfect certainty. |

## 7. Primary-source register

Sources checked for this specification on 2026-11-14. These describe upstream capabilities, not a completed WraithRig implementation. Recheck exact versions and model cards during qualification.

| Source | What it supports and what it does not prove |
| --- | --- |
| [MediaPipe Python setup](https://developers.google.com/edge/mediapipe/solutions/setup_python) | Local Python setup and model-asset loading. The chosen packaged build still requires clean-machine/offline verification. |
| [Face Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker) | Facial landmarks, expression outputs, and transformation data. Does not establish WraithRig accuracy or a ready-made character rig. |
| [Hand Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker) | Hand landmarks and handedness-related outputs. Coordinates must be interpreted according to the actual model/API. |
| [Pose Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker) | Body-pose outputs, including hip-relative world coordinates. Those outputs do not establish absolute room locomotion. |
| [Holistic Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/holistic_landmarker) | Combined body/face/hand estimation concept. Verify the installed API and output schema instead of assuming every platform wrapper exposes identical features. |
| [Python BaseOptions](https://developers.google.com/edge/api/mediapipe/python/mp/tasks/BaseOptions) | Delegate configuration and a documented platform restriction for Python GPU support. Do not assume Windows GPU acceleration. |
| [opentrack repository](https://github.com/opentrack/opentrack) | Local head-tracking inputs/outputs and filters. Supported protocols do not prove every game works. |
| [opentrack quick-start guide](https://github.com/opentrack/opentrack/wiki/Quick-Start-Guide-%28WIP%29) | Input/output/filter configuration and mapping concepts. Pin and verify the actual installed bridge configuration. |
| [opentrack plugin API](https://github.com/opentrack/opentrack/blob/master/api/plugin-api.hpp) | Primary code reference for integration conventions. Validate exact packet layout and units against the chosen implementation; do not infer wire format from a diagram. |
| [AITrack](https://github.com/AIRLegend/aitrack) | Existing local webcam head estimation feeding opentrack. Demonstrates a useful architecture precedent, not a WraithRig benchmark. |
| [Unreal Engine Live Link](https://dev.epicgames.com/documentation/unreal-engine/live-link-in-unreal-engine?lang=en-US) | An extension path for external animation data. Unreal support is not included merely by mentioning this API. |
| [FreeMoCap triangulation](https://docs.freemocap.org/concepts/triangulation/) | Multi-view reconstruction concepts and calibration requirements. Does not imply that a second camera automatically fixes all pose errors. |
| [Tobii head-tracking explanation](https://help.tobii.com/hc/en-us/articles/360019437578-Technology-behind-head-tracking) | Head tracking as a distinct movement signal. WraithRig's priority remains head motion and animation, not gaze. |
| [MediaPipe repository license](https://github.com/google-ai-edge/mediapipe/blob/master/LICENSE) | A code-license reference. Model weights, rigs, examples, and other bundled dependencies still need their own records. |
| [X-Ray Mirror reference](https://masterofvfx2070.github.io/xray-mirror/) | The visual inspiration provided by the user. Its existence does not establish permission to copy its implementation or guarantee capture quality. |

<b>Source cautions:</b> Google's Holistic page has displayed inconsistent summary landmark totals; the schema must follow the pinned model/API, not a marketing count. Model outputs and “world” coordinate labels are not interchangeable across face, hands, and body. Exact counts, platform support, and licensing must be verified against the assets actually shipped.

## 2026-11-16 · Added intent

Ken wants to move from head tracking to full-body pose and fingers. He also wants real gait to produce forward movement in games. The first test case is walking in place under a standing framing profile. The initial adapter proof uses a local test sink; game compatibility is verified per title. Keep webcam loss frames private and record only opt-in diagnostics locally.

## 8. Documentation ownership and change control

The project home is the entry point. Product requirements own scope. The UX chapter owns observable behavior. Architecture owns shared data and timing contracts. The animation chapter owns rig/processing/export semantics. The delivery chapter owns acceptance evidence. This page owns decision rationale and unresolved questions.

When a decision changes, update its standing and reason, the affected requirements, and the relevant tests/guide. Keep the previous rationale as history rather than leaving contradictory current instructions in two chapters. The eventual repository owns executable code and reproducible test artifacts; link its version and evidence from these pages.

Use <b>proposed → implemented → tested → released</b> deliberately. A merged change is not automatically tested on the owner's hardware. A passing fixture is not automatically a supported game or rig. Do not mark the whole project complete after finishing only Play or only Capture.

<b>Change log — v0.1, </b><b>2026-11-14</b><b>:</b> Created the project charter, user workflows, requirement register, architecture, animation pipeline, implementation plan, validation policy, decisions, risks, FAQ, glossary, and source register. No software implementation or release occurred as part of this documentation work.
