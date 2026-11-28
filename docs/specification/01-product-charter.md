# 01 — Product Charter & Feature Requirements

> Migrated engineering specification and historical evidence. Original source: https://app.notion.com/p/4184618ed15b8170bf2adaa911f0e71a?pvs=204. Source last edited: 2026-11-16T06:20:30.336Z. Current task status/ownership: [engineering index](https://github.com/KennyG1990/wraithrig/blob/main/docs/ENGINEERING.md). Source status claims retain their dates; this import does not run or certify product tests.

[WraithRig — Offline Motion Studio](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/PROJECT-CHARTER-SOURCE.md)

<b>Status:</b> Specification v0.1 · proposed implementation design, except requirements explicitly identified as user intent. <b>Prepared:</b> 2026-11-14. Initial camera and head preview evidence is tracked in [05 — Implementation Plan & Validation](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/05-implementation-validation.md). The requirement statuses still follow their release acceptance criteria.

<table-of-contents />

## 1. Purpose and plain-language explanation

WraithRig is an offline motion studio for a PC gamer who also creates character animation. A webcam watches the performer. Local computer-vision models estimate movement. The application converts those estimates into either game-camera controls or a recorded performance that can be applied to a rigged character.

A rig is the character's skeleton and facial controls. WraithRig captures the performance; it does not need to generate the character, model its clothing, or replace the animation software used to finish a scene.

<b>Example:</b> maintainer sits at the desk and turns his head to look around a cockpit. Later he records a character delivering dialogue, blinking, gesturing, and moving its body. Both workflows use the same application, with processing appropriate to their different purposes.

The opportunity is control over calibration, responsiveness, capture, and export in one understandable workflow. Better results than the project’s current equipment are an objective to measure, not an assumed property of AI-written code.

## 2. Confirmed intent and scope authority

These statements come from the user's brief and clarification in this conversation:

| Intent ID | Confirmed intent |
| --- | --- |
| INT-01 | Run as a local desktop application using the user's webcam. |
| INT-02 | Use head movement to control the viewpoint in supported games. |
| INT-03 | Capture head, face, eyelids, lips, hands, fingers, and whole-body movement for animation and video. |
| INT-04 | Do not prioritize precise screen-gaze estimation. Eyelid and facial motion still matter. |
| INT-05 | Retain the useful visible feedback demonstrated by the webcam landmark display. |
| INT-06 | Document the project comprehensively for a nontechnical owner, future collaborators, and AI coding agents. |
| INT-07 | Keep the implementation aligned with both gameplay and animation, rather than completing only one purpose. |
| INT-08 | Estimate upper and lower body motion and individual fingers. Use detected walking to move the player's character forward in a supported game. |

Functional details below are design recommendations that operationalize the brief. They may be refined through implementation evidence. A change that removes an intent, requires cloud processing, adds a paid dependency, or changes the privacy model is a product decision rather than a routine implementation detail.

## 3. What the underlying technology provides

Current MediaPipe components supply facial landmarks and expression coefficients, hand keypoints, and estimated body pose; a combined pipeline is also documented. These are inputs for our own calibration, control, recording, and retargeting work. Landmark density does not establish physical accuracy. [Google Face Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker) · [Hand Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker) · [Pose Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker) · [Holistic Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/holistic_landmarker)

The original X-Ray Mirror supplies inspiration for readable tracking feedback. Its anatomy models and implementation are unnecessary for this product. Use upstream tracking libraries and appropriately licensed models directly.

## 4. Release vocabulary

- <b>R0 — Proof of both workflows:</b> a small game-control demonstration plus a short performance driving a reference character. This is an engineering milestone.
- <b>R1 — First complete release:</b> one qualified PC/camera configuration, one supported game path, and a complete single-performer capture-to-animation workflow with face, hands, and body.
- <b>R2 — Extensions:</b> additional destinations, more sophisticated editing, optional audio, multi-camera capture, and other improvements supported by evidence.

R1 is intentionally narrow in compatibility, not narrow in purpose. It cannot be declared complete as a head-only utility or landmark viewer. A partial-body take remains valid when deliberately selected, but the release must also demonstrate a visible full-body performance.

## 5. Canonical requirements register

This register owns requirement IDs. The other chapters explain their design and validation. Every R1 row is required for the first complete release; R2 rows are planned extensions.

### Shared application requirements

| ID | Required behaviour | Stage |
| --- | --- | --- |
| SYS-01 | Core startup, tracking, recording, playback, and the bundled capture handoff work offline with local models. No runtime account, LLM, API key, or model-download dependency. | R1 |
| SYS-02 | Discover/select a supported webcam; display actual negotiated resolution and frame delivery rate; one capture service owns the device. | R1 |
| SYS-03 | Keep interface, capture, inference, recording, and outputs responsive without an ever-growing processing queue. | R1 |
| SYS-04 | Show per-region tracking availability, stale data, and gaps; retain model confidence only where actually supplied. | R1 |
| SYS-05 | Save separate camera, gameplay, capture-calibration, and rig profiles with versioned snapshots. | R1 |
| SYS-06 | Provide useful diagnostics, version information, and a local report that excludes recordings by default. | R1 |
| SYS-07 | Distinguish camera on, game output active, and recording active; provide explicit stop controls and camera release. | R1 |
| SYS-08 | Package pinned dependencies/models; recover settings safely; retain old takes through documented schema compatibility. | R1 |

### Play mode requirements

| ID | Required behaviour | Stage |
| --- | --- | --- |
| PLY-01 | Estimate head rotation and optional relative translation; offer rotation-only operation when translation is unreliable. | R1 |
| PLY-02 | Configure each supported axis: sensitivity, response curve, dead zone, inversion, limits, and smoothing. | R1 |
| PLY-03 | Recenter and pause/resume output through configurable shortcuts usable while the game is focused. | R1 |
| PLY-04 | Send head pose through a verified local opentrack adapter into at least one named game. | R1 |
| PLY-05 | Handle acquisition, loss, and recovery predictably; never silently recenter on reacquisition. | R1 |
| PLY-06 | Save per-game profiles including adapter settings and which application owns filtering and mapping. | R1 |
| PLY-07 | Keep mouth/blink/expression changes from creating material unintended game-camera movement; keep game transforms out of capture data. | R1 |
| PLY-08 | Compare responsiveness, stability, tracking loss, and game performance against a declared baseline. | R1 |
| PLY-09 | Detect gait from sequential visible lower-body motion and map it to opt-in forward movement in one qualified game. Release input on stop, tracking loss, pause, focus loss or exit. | Next prototype |

### Capture and take-management requirements

| ID | Required behaviour | Stage |
| --- | --- | --- |
| CAP-01 | Capture synchronized available head, facial, body, left-hand, and right-hand channels for one performer. | R1 |
| CAP-02 | Organize local projects and named takes with duration, capture profile, notes, and quality summary. | R1 |
| CAP-03 | Support preflight, neutral calibration, countdown, explicit record/stop, and a visible recording timer. | R1 |
| CAP-04 | Let the user explicitly enable local reference-video recording; tracking alone must not save camera footage. | R1 |
| CAP-05 | Preserve original timestamped estimates, calibration, versions, and missing-data indicators separately from processed output. | R1 |
| CAP-06 | Reopen, play, scrub, trim, loop, and compare a take with a skeleton/character preview and optional reference video. | R1 |
| CAP-07 | Mark low-quality intervals; distinguish current-image estimates from prediction, interpolation, or manual correction. | R1 |
| CAP-08 | Preserve readable partial takes after camera failure, interruption, or disk-full conditions where possible. | R1 |
| CAP-09 | Estimate storage use, let the user choose a local project location, prevent unintended overwrite, and support portable project copies. | R1 |
| CAP-10 | Re-run vision inference from retained reference video; disclose when only landmark cleanup is possible because video was not retained. | R2 |

### Animation requirements

| ID | Required behaviour | Stage |
| --- | --- | --- |
| ANI-01 | Include or document a reference humanoid rig with verified usage rights, body bones, fingers, and facial controls. | R1 |
| ANI-02 | Map performer motion into the rig's rest pose, proportions, bone hierarchy, and supported rotation axes. | R1 |
| ANI-03 | Map blinks, mouth/jaw, eyebrows, and other supported expression coefficients into calibrated facial controls. | R1 |
| ANI-04 | Reconstruct and retarget visible hand/finger movement with anatomical left/right preserved. | R1 |
| ANI-05 | Apply reversible smoothing, trimming, bounded gap repair, and processing recipes without overwriting the original take. | R1 |
| ANI-06 | Export explicit in-place motion by default; preserve root-motion capability/status and avoid treating hip-relative points as measured room travel. | R1 |
| ANI-07 | Provide a basic optional floor/contact correction for the reference rig, with a way to disable incorrect foot locking. | R1 |
| ANI-08 | Deliver one verified Blender import/action workflow preserving skeletal motion and facial curves together. | R1 |
| ANI-09 | Reopen the exported result, check timing/scale/orientation/channels, and report anything omitted or unsupported. | R1 |
| ANI-10 | Save reusable rig maps and list missing bones, facial controls, and unsupported channels before export. | R1 |

### Documentation and support requirements

| ID | Required behaviour | Stage |
| --- | --- | --- |
| DOC-01 | Connect implementation work and validation evidence to these IDs; preserve decisions and limitations. | R1 |
| DOC-02 | Provide setup, operation, troubleshooting, and FAQ material understandable without reading code. | R1 |
| DOC-03 | Maintain separate dependency/model/rig/codec licensing and local-data inventories; document install, update, and removal. | R1 |
| DOC-04 | Maintain exact tested game, camera, OS/runtime, rig, and exporter versions; distinguish planned from verified support. | R1 |

## 6. Feature boundaries

<b>Included:</b> webcam tracking, calibration, useful previews, game head input, a gait-driven forward movement prototype, local performance recording, review and basic cleanup, mapping to a supported character, and a verified animation handoff.

<b>Outside R1:</b> precise gaze targeting; full VR tracking replacement; marker suits; professional optical-mocap accuracy claims; multiple performers; simultaneous multi-camera reconstruction; medical/biometric identification; automatically generating a character or rig from a video; clothing/hair physics; a full video editor; automatic cloud sharing; autonomous game actions such as navigation or combat.

The app must not invent movement and present it as a captured performance. Prediction and repair are allowed when clearly represented as processing, with the original preserved.

## 7. Proposed extensions

R2 candidates include synchronized multiple cameras, separate close-up face and wide body views, local audio for dialogue, more rigs, Unreal/Unity/live-avatar adapters, advanced root-motion editing, batch processing, and optional existing-device inputs. A new feature must improve control, capture, output usefulness, or reliability. Precise gaze can remain out of scope indefinitely.

A virtual webcam, voice synthesis, generative animation, or online collaboration is not implicitly authorized by the word “studio.”

## 8. Product acceptance

The owner's central question is: <b>Can I use my movement naturally in a game, then turn a performance into usable character animation without fighting the software?</b>

The delivery chapter supplies measurable tests. Passing those tests is necessary, but the owner's feedback about control feel and workflow clarity remains part of acceptance. Preferences do not replace timing, data-integrity, and export evidence.

The first camera and head throughput measurements are recorded in [05 — Implementation Plan & Validation](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/05-implementation-validation.md). The performance targets still apply to the qualified release configuration.
