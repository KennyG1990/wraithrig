# 03 — Architecture & Data Contracts

> Migrated engineering specification and historical evidence. Original source: https://app.notion.com/p/4184618ed15b81869b81f02f97e2eacf?pvs=204. Source last edited: 2026-11-16T06:20:32.810Z. Current task status/ownership: [engineering index](https://github.com/KennyG1990/wraithrig/blob/main/docs/ENGINEERING.md). Source status claims retain their dates; this import does not run or certify product tests.

[WraithRig — Offline Motion Studio](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/PROJECT-CHARTER-SOURCE.md)

<b>Status:</b> Engineering proposal v0.1 · initial head-preview prototype in qualification. <b>Prepared:</b> 2026-11-14. Exact packages, interfaces, and versions must be qualified against an actual build before support is claimed.

<b>Current prototype · </b><b>2026-11-16</b><b>.</b> A bounded Windows camera worker uses FFmpeg DirectShow and a Windows-format retry. Local Face Landmarker runs synchronously. The preview separates observed transforms, evidence-supported partial estimates and brief holds. The diagnostic writer captures evaluated misses with model and per-point provenance only when enabled. An isolated Forza yaw helper reads observed states by pipe. Body and hands, MotionFrame v1, full takes and animation handoff remain planned. See [05 — Implementation Plan & Validation](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/05-implementation-validation.md).

<table-of-contents />

## 1. Architecture intent

Build one local capture and tracking foundation with two independent consumers: game control and animation capture. The interface orchestrates services; it must not own the timing of inference or recording.

<b>Invariant:</b> game recentering, dead zones, amplification, prediction, and axis limits never modify the recorded source performance. A ten-degree physical turn may drive a much larger game-camera turn while the take retains the original estimate.

## 2. Components and contracts

| Component | Owns | Must not do |
| --- | --- | --- |
| Camera service | Device lifetime, negotiated format, frame IDs, image buffers, timestamps and device failures | Open separate competing streams for every tracker |
| Model adapters | Face/head, hand and body inference; backend/version metadata | Apply game curves or pretend missing regions were detected |
| Pose normalization | Coordinate conversion, named channels, validity and scale labels | Relabel model-estimated depth as measured room position |
| Gameplay processor | Neutral reference, mapping, causal filtering, output-loss policy | Rewrite capture calibration or stored motion |
| Recorder | Immutable timestamped estimates, events, profile snapshots and optional reference video | Depend on how quickly the preview redraws |
| Animation processor | Reconstruction, retargeting, cleanup recipes and export preparation | Destructively replace the original take |
| Output adapters | Protocol-specific units, serialization, supported channels and destination status | Infer universal game/rig compatibility |
| Desktop UI | Setup, previews, controls, take review and explanations | Block capture/inference while drawing a timeline |
| Diagnostics | Timing, throughput, gaps, memory/resource observations and version reports | Upload footage or call a smooth preview proof of accuracy |

A shared frame buffer and bounded work queues avoid unnecessary copies and accumulated delay. The first implementation should use the simplest thread/process arrangement that meets measured requirements; a distributed service architecture is unnecessary.

## 3. Proposed initial technology choices

<b>Platform:</b> Windows x64 first, pending actual-PC discovery. Other platforms are later targets.

<b>Candidate stack:</b> Python core, PySide6 native desktop UI, OpenCV camera adapter, MediaPipe tracking adapters, and a local opentrack output. A Blender importer/add-on is the first animation consumer. These are proposed defaults, not an assertion that every current package combination is compatible.

Phase 0 must install a supported interpreter/package combination, confirm the actual APIs and model outputs, perform an offline smoke test, and pin working versions. Evaluate a combined tracking task against separate face/hand/pose tasks; prefer the approach that supplies required channels and predictable timing in the tested runtime.

<b>Acceleration:</b> start with a measured CPU-compatible path. Google's current Python BaseOptions reference says GPU support is limited to Ubuntu. An NVIDIA card does not establish Windows GPU support for this particular SDK. If CPU performance is inadequate, qualify another backend or native component with compatible models and export parity before adopting it. [Google BaseOptions](https://developers.google.com/edge/api/mediapipe/python/mp/tasks/BaseOptions)

<b>Packaging:</b> bundle model assets and dependencies. The product cannot require an internet fetch on first tracking use, dynamic CDN imports, an LLM call, or a browser session. [Google desktop setup and model bundling](https://developers.google.com/edge/mediapipe/solutions/setup_python)

## 4. Frame acquisition and synchronization

A source frame has a session ID, source ID, increasing frame ID, timestamp, dimensions, pixel format, orientation, and camera-profile reference.

Use a monotonic session clock. Prefer a trustworthy hardware capture timestamp when available. Otherwise store host-arrival time and label it accordingly; do not claim it is exposure time. Keep wall-clock UTC only for human-readable session dates.

Preserve the camera's original timestamp and clock identity. Convert it into the session's monotonic timebase using a documented offset/drift mapping and record mapping quality. Camera reconnects or timestamp resets begin a new source epoch and a discontinuity event. Never subtract timestamps from different clocks directly.

Each inference result references the original source frame/time and separately records inference start/end. Completion time must not replace capture time. Channels completing at different times are joined by source frame/time, never merely by latest arrival.

<b>Play scheduling:</b> newest useful frames win; bound queue depth and drop outdated work. Repeating an output packet does not count as another camera measurement.

<b>Capture scheduling:</b> preserve sample times, channel age and gaps. The pipeline may use live inference, post-process retained video later, or both, but must state which occurred. The initial release records available live estimates; optional reference video preserves future reprocessing capability. It must not silently invent a fixed-rate sequence when the camera actually dropped frames.

A variable-rate take is resampled only for preview/export, with interpolation provenance. Add audio only after its timestamp relationship to the session clock is implemented and validated.

## 5. Coordinate conventions

Use named coordinate frames in every interface and serialized take.

| Frame | Proposed convention |
| --- | --- |
| Image I | Original unmirrored upright image; origin top-left; x right, y down. Keep pixels and normalized coordinates distinct. |
| Camera C | Right-handed; x image-right, y up, z toward the camera/viewer. Camera forward is negative z. |
| Body B | Pelvis-midpoint origin with axes parallel to C; metres with an explicit scale-status label. |
| Head H | Anatomical head-local frame: x performer's right, y up, z toward back of head. Forward is negative z. |
| Rig R | Destination rig's documented local frames and rest pose; converted by a named rig profile. |
| Room W | Optional calibrated floor/world frame. Absent unless a validated reconstruction or calibration supplies it. |

Store rotations as normalized quaternions in <b>w, x, y, z order</b>, mapping local coordinates into their parent frame. Angles used in computations are radians. Use quaternion continuity before interpolation to avoid sign-related flips.

Every transform names its source and target frames. Scale uses metres internally, with scale status such as model-estimated, user-scaled, or geometrically-calibrated. Normalized image depth is not metres and must not be multiplied by an arbitrary constant without a documented model.

Each model adapter declares its original coordinate origin, scale, and orientation. Hand-local coordinates are aligned to the corresponding body wrist/forearm through a documented transform; they are not treated as camera-space positions merely because an SDK calls them world landmarks. Preserve anatomical left/right association through conversion. The rig profile chooses one authoritative wrist/forearm transform and composes finger motion beneath it, avoiding duplicate wrist rotation.

Google's body “world landmarks” are hip-relative model outputs. They are not a room-space root trajectory. [Pose Landmarker coordinate documentation](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker)

Preview mirroring is display-only. A fixture with a raised anatomical right hand must remain right-handed in recordings, game adapters, and animation exports regardless of preview settings.

## 6. MotionFrame v1 contract

Define and validate a machine-readable schema before implementing downstream consumers. Use a backend adapter to translate model-specific indexing into a versioned semantic schema.

| Field group | Minimum information |
| --- | --- |
| Identity | schema\_version, session\_id, source\_id, source\_epoch, frame\_id, per-session subject\_track\_id |
| Time | capture\_time\_ns in session timebase; original\_device\_timestamp and clock\_id when available; clock\_mapping\_id/quality; timestamp\_origin; inference\_start/end; observation\_age per channel |
| Context | camera\_profile\_id, capture\_calibration\_id, model/runtime IDs and hashes |
| Head | orientation and frame; optional translation, units and scale status; independent validity for each |
| Face | landmark set/schema, expression names and coefficients, neutral-calibration reference |
| Hands | anatomical left/right, landmark sets, optional local joint rotations, channel validity |
| Body | named points or model-index schema, coordinate frame, optional reconstructed joints |
| Quality | current-image estimate, prediction, interpolation, manual edit, or missing; confidence only if supplied |
| Events | acquisition/loss, identity ambiguity, camera change, interrupted sequence and relevant mode events |

For JSON interchange, serialize nanosecond clock values losslessly, for example as decimal strings. Numeric arrays contain finite numbers or explicit nulls for absent values; reject NaN and infinity before game, graphics, or export calls.

Confidence values from different models are not automatically comparable probabilities. A backend that lacks per-landmark confidence reports “not supplied,” not 100%. A point inferred from the current image is still an estimate, not a physical sensor measurement.

A schema version mismatch must produce a specific compatibility error. Additive optional fields may be ignored only under a documented version policy.

## 7. Head-pose processing

The head adapter supplies rotation and relative translation separately. Fit head pose using stable facial geometry or an available model transformation; measure sensitivity to jaw/blink/expression changes. Do not derive control simply from the nose's image position.

Gameplay neutral is a profile transform applied after normalization. Rotation gain, translation gain, dead zones, smoothing and output limits are independent. Offer rotation-only operation. Translation remains estimated unless calibrated and validated.

Prediction, if introduced, is bounded and separately identified in diagnostics. It must not be recorded as the original physical pose. Tune causal filtering against both lag and stability rather than minimizing jitter alone.

One performer is tracked per session. Subject locking is a session-local spatial and motion association, not biometric identity recognition. If multiple people create ambiguity, mark an interruption and require deliberate reacquisition rather than silently switching. Do not claim that every identity swap during full occlusion can be detected.

## 8. Game adapter

The first bridge sends head pose to opentrack locally. A dedicated adapter owns serialization, axis conversion and compatibility tests. The opentrack API lists position axes and yaw/pitch/roll channels; its exact receiver representation must be checked against the pinned build before coding the sender. [opentrack](https://github.com/opentrack/opentrack) · [axis definitions](https://github.com/opentrack/opentrack/blob/master/api/plugin-api.hpp)

The implementation task must establish packet layout, byte order, units, Euler order/signs, and expected send cadence with a six-axis test fixture. Convert internal metres/radians to the verified receiver convention only at this boundary. Do not assume an arbitrary JSON pose will be accepted.

Use loopback as WraithRig's default destination and document the bridge's own listener configuration. An on-machine UDP connection does not require internet.

Avoid double smoothing and duplicate response curves. Record transformation ownership in the game profile. Never hide body/face data in head-pose channels; those need their own future adapters.

The UI's tracking-loss and pause states must be mapped to behaviour actually observed in the chosen game/protocol. “Stop sending” is not a universal guarantee that every game holds its last camera pose.

### Planned gait channel and game output

Compute shoulder and pelvis axes from stable body landmarks with timestamps and visibility. Align hand-local landmarks through the matching body wrist while keeping anatomical identity. Evaluate if pose and hand inference need different cadences, and preserve frame provenance when combining them.

A gait classifier consumes multiple frames of fresh leg, knee and foot motion relative to the torso and hips. Its output is an intent state with a timestamp and confidence or reason. Keep it independent of head Free Look, room translation, physical controller input, and any captured character root. The adapter emits only the configured forward action when armed and the named title is foreground. Neutralize stale, paused or lost output and release it on focus loss or provider exit.

## 9. Recording format

Proposed v1 layout: a local project directory, a JSON project manifest, separate take directories, and a versioned take manifest.

Each take contains:

- Immutable motion-estimate chunks and a timestamped event log.
- Camera/capture-calibration snapshots, model hashes and schema IDs.
- Optional reference video with a frame-to-session-time map.
- Processing recipes and derived animation in separate locations.
- Rig profile snapshots, export reports and destination version information.

A simple initial motion format is rotating JSON Lines chunks finalized about once per second, with optional compression after a chunk is sealed. File length, sequence, checksum and schema version are recorded in the manifest. Profile actual storage/CPU overhead before choosing a more complex binary format.

Write the active tail to an in-progress file, flush at documented intervals, and finalize atomically. Recover validated chunks after a crash and mark the incomplete tail. An unfinished take is not automatically corrupt in its entirety.

Capture-time settings are immutable snapshots. Changing today's profile cannot silently change yesterday's recording. Project duplication must preserve relative references or explicitly copy required media.

## 10. Privacy, input validation and update boundaries

Core operation requires no remote service. Keep camera/video, motion, diagnostics, and models on the machine. Network-capable adapters are disabled or local by default; a future LAN feature requires an explicit configuration.

Imported profiles and project manifests are data. Do not evaluate code, automatically load arbitrary executable URLs, or deserialize unsafe objects from them. Validate sizes, schemas, file paths and numeric bounds.

Updates are explicit, versioned, and never replace a model during a take. Retain a way to identify the previous runtime/model combination and calibration compatibility. Diagnostic exports omit recordings and identifying media by default.

Review code dependencies, model weights, bundled rigs, codecs, and redistributables separately. A software repository license does not automatically cover every model or asset. WraithRig's distribution license remains an open decision.

## 11. Extension points and implementation discipline

Design source IDs and timestamp contracts so multiple cameras can be added later. That extension requires camera calibration, synchronization, correspondence, and shared reconstruction; it is not implemented by averaging two incompatible body predictions.

Keep the recorder independent of any one model, game, or character. Keep the rig mapper independent of the webcam SDK. Use replay fixtures for axis/timing/missing-data/serialization tests and real cameras/games for claims requiring runtime evidence.

Do not introduce a cloud backend, microservice fleet, training platform, new model architecture, or native rewrite without a demonstrated need tied to the requirements. Technical choices should remain easy to replace at adapter boundaries.
