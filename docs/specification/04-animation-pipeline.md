# 04 — Animation Pipeline & Integrations

> Migrated engineering specification and historical evidence. Original source: https://app.notion.com/p/4184618ed15b8192882fdeb5c9946593?pvs=204. Source last edited: 2026-11-16T06:20:31.724Z. Current task status/ownership: [engineering index](https://github.com/KennyG1990/wraithrig/blob/main/docs/ENGINEERING.md). Source status claims retain their dates; this import does not run or certify product tests.

[WraithRig — Offline Motion Studio](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/PROJECT-CHARTER-SOURCE.md)

<b>Status:</b> Engineering proposal v0.1 · animation pipeline implementation not started. <b>Prepared:</b> 2026-11-14. Exact packages, interfaces, and versions must be qualified against an actual build before support is claimed.

<table-of-contents />

## 1. What the animation workflow must produce

A take must become a usable character performance. The output includes supported body/head/finger motion and facial-expression curves, with timing preserved and omissions reported.

The dots are intermediate estimates. The animation work is to turn them into coherent rotations and expression controls, transfer those onto a character, and verify the exported result. A skeleton moving on screen is an early demonstration, not the finished handoff.

The initial destination is proposed to be Blender with one documented reference humanoid rig. Broader engine and file-format support is a later extension.

## 2. Supported capture envelopes

| Profile | Intended movement | Known limit |
| --- | --- | --- |
| Desk / head and face | Dialogue, blinking, jaw/lip motion, head turns and seated game control | Body below the desk may be absent |
| Upper body | Dialogue with arms, hands and finger gestures | Lower body intentionally excluded |
| Standing full body | Visible posture, steps, bends and arm movements | Face/fingers occupy fewer pixels; hidden depth remains estimated |

The data contract can carry all channels together. A full-body recording must state which face/finger detail was actually supported in that setup. The system must not claim a close-up facial performance from a distant face simply because it emits many landmarks.

R1 validates these profiles separately and includes a full-body take with available synchronized face/hand channels. Combining separate close-up and wide-camera recordings into one performance is not automatic in R1.

## 3. Processing stages

1. <b>Read:</b> load immutable estimates and capture metadata.
2. <b>Validate:</b> identify gaps, stale channels, impossible values and identity switches.
3. <b>Reconstruct:</b> estimate a consistent skeleton, local joint orientations and facial values.
4. <b>Calibrate:</b> apply performer dimensions, neutral expressions and capture-to-rig reference transforms.
5. <b>Clean:</b> optional reversible smoothing, bounded gap repair and contact correction.
6. <b>Retarget:</b> map motion into the chosen character's bones and facial controls.
7. <b>Preview:</b> compare original tracking, processed motion, and target character.
8. <b>Export and reopen:</b> write a destination package and inspect it in the actual target application.

Keep the processing recipe and version with every derived result. Users can change cleanup settings without recording the performance again.

## 4. Reference rig specification

The first reference rig must have a documented skeleton, meaningful bone names, stable rest pose, consistent scale, and clearly established usage rights. It must support head/neck, torso, arms, legs, hands/fingers, and facial shape keys or equivalent controls.

Provide neutral, blink-left/right, jaw opening, basic lip shapes, brow motion and a small set of expressions sufficient to demonstrate capture. It may be intentionally simple, but it cannot be a faceless skeleton if the release claims facial animation.

The developer must record:

- Rig identifier/version and source/usage rights.
- Bone hierarchy, rest transforms, anatomical axes and rotation limits.
- Unit scale and expected up/forward directions.
- Facial-control names, ranges and neutral values.
- Which tracked channels are supported, approximate, or absent.
- Example calibration and a known-good imported performance.

No commercial asset purchase is assumed. An original simple rig or appropriately licensed existing rig is an implementation choice that needs provenance.

## 5. Skeleton reconstruction and retargeting

A set of joint positions does not uniquely specify every bone's twist. Use a documented reconstruction method with anatomical limits and temporal continuity; expose uncertain motion rather than forcing arbitrary flips.

Estimate consistent limb lengths from valid calibration samples. Do not let noisy per-frame point distances stretch the character's bones. A very different character proportion needs retargeting, not direct replacement of vertex positions.

Construct local rotations relative to the parent bone and rig rest pose. Test shoulder/hip rotations, elbows/knees, wrist orientation, and fingers individually before accepting a whole performance.

Face/head/body models may each estimate head orientation. Choose one authoritative head transform and compose it relative to the reconstructed torso/neck. Do not apply two independent full head turns on top of each other.

A rig profile is a versioned mapping asset, not executable code. It contains bone maps, rest-pose offsets, scale, supported degrees of freedom, joint limits, facial maps, and root-motion settings.

## 6. Facial animation

Map named expression coefficients to the target rig's shape keys or other supported controls. Calibrate a neutral expression and optional comfortable range; retain the raw values alongside normalized curves.

Blinking, jaw opening, eyebrow motion and lip movement must remain synchronized with the take. Do not require precise screen-gaze estimation. Approximate eyeball direction may be included only when the model and rig mapping support it and it is labelled accordingly.

Preserve anatomical left/right through mirrored previews. Avoid forcing symmetrical expression when asymmetric input is available, but provide optional symmetry correction as a derived setting.

The mapping report lists unsupported expression controls. If the destination has no lip or eyelid controls, warn before export; the user can intentionally export a skeletal subset.

## 7. Hands and fingers

Translate visible hand keypoints into the reference rig's wrist and finger chains with consistent bone lengths, anatomical labels and limits. Handedness must be reconciled with camera orientation and the actor association.

Convert each hand model's native origin, scale, and orientation through the documented hand-to-body alignment. The rig profile assigns one authoritative wrist/forearm transform; finger articulation is composed beneath it without applying wrist rotation twice. Preserve anatomical hand association, and mark the alignment uncertain when the needed body or hand observations are unavailable.

Handle crossed hands, hands near the face, open/closed fingers and temporary occlusion. When finger pose is unavailable, a configurable neutral/held preview may be used, but the original recording remains marked missing.

A two-dimensional-looking hand overlay can still have ambiguous depth and twist. Validate the rig from side and oblique views, not only from the capture camera.

The next full-body preview should deliver the shoulders, torso, pelvis, arms, hands and fingers, thighs, knees and feet with visible per-region state. Gait-driven game input is a separate control path. Walking in place can drive a game while the captured root remains in-place.

## 8. Root motion, floor and feet

<b>Default R1 output: in-place animation.</b> Preserve body articulation while making the absence of measured room translation explicit.

A pelvis-centred pose does not measure how far the performer walked. Estimated root movement is an optional named mode with scale/calibration requirements and visible uncertainty. Do not integrate arbitrary hip motion indefinitely and describe the result as accurate locomotion.

A floor plane can support contact correction for a calibrated setup. Basic foot locking should use evidence of contact and provide an override; an intentionally lifted foot must not be glued to the floor.

Without a calibrated room frame, correction operates against an explicitly configured rig-space floor and inferred contact state. This is a reversible animation heuristic, not a measurement of the performer's floor position or locomotion. The processing report records the floor definition and this distinction.

Review foot sliding, penetration, drifting root, knee flips and changing leg length. Corrections are derived edits with their own settings, never changes to the original estimates.

## 9. Cleanup and missing data

R1 cleanup includes trim, optional smoothing, bounded short-gap interpolation, and basic reference-rig contact correction. The UI should make the result reversible.

The processing recipe records channel selection, time range, filter parameters, interpolation limit, calibration/rig version and software version. Long missing intervals remain marked for review. A smoother curve is not proof of a more accurate performance.

Keep game-specific dead zones and head-motion amplification out of this pipeline. Recorded animation can use future frames during cleanup; live game control cannot wait for them.

## 10. First export contract

<b>Proposed R1 handoff:</b> a portable WraithRig motion/rig-map package plus a Blender importer that creates armature animation and facial shape-key curves, with a reproducible saved Blender scene/action result.

The package identifies:

- Source take and processing recipe/version.
- Output sample rate and start/end times.
- Skeleton hierarchy, rest pose, scale and coordinate conventions.
- Local bone rotations/translations and explicit root-motion mode.
- Named facial curves and channel mapping.
- Gaps, approximations and deliberately omitted channels.
- Importer and tested Blender version.
- Validation results and source/export hashes where useful.

Resample from actual source timestamps to the requested export rate. Interpolated samples do not become new camera observations.

BVH may be a later skeletal-only option; it is not the complete facial-performance format. FBX/glTF and engine exporters need their own channel-preservation tests. Do not promise every format carries all expressions, finger curves or root conventions identically.

## 11. Export verification

Reopen a representative export in the actual target application. Confirm duration, frame rate, orientation, scale, anatomical side, rest pose, body movement, fingers, facial curves and root mode.

A successful file-write message proves only that a file exists. The evidence package must include the reopened result and channel report. Preserve the original take if export fails.

Test at least one expression-heavy close-up, one hand gesture take, and one full-body sequence. The reference sequences should include a neutral start/end to expose offsets and drift.

## 12. Game and animation compatibility register

Forza has a local preview adapter with fixture evidence. Live compatibility remains open. Blender 5.0.1 was inventoried and still needs the reference-rig/export acceptance run.

| Destination | Planned role | Current status / required proof |
| --- | --- | --- |
| opentrack | Local head-pose bridge | Planned; six-axis fixture and one named game needed |
| Forza Horizon 6 | Opt-in F8 yaw-only Free Look trial | Local helper checks passed. Live cockpit and controller coexistence are open. |
| First selected game | Real Play-mode acceptance | Unknown; title/version/protocol/settings needed |
| Blender + reference rig | Complete capture-to-animation handoff | Proposed; importer/export round trip needed |
| Additional Blender rigs | Reusable character mapping | Later; per-rig bone/expression qualification |
| Unreal Live Link | Optional live animation destination | Later; external source plugin and tested channel map |
| Unity / other engines | Optional import or live adapter | Later; target rig/version and integration needed |
| VRM / avatar protocols | Optional live character use | Later; protocol and expression mappings needed |
| TrackIR / Tobii input | Optional alternate sensor source | Later; access, licensing and actual benefit unverified |

Unreal provides an extensible external animation-data interface; this establishes an integration route, not existing WraithRig support. [Epic Live Link documentation](https://dev.epicgames.com/documentation/unreal-engine/live-link-in-unreal-engine?lang=en-US)

## 13. Multiple-camera roadmap

Future multi-camera capture can improve visibility and reconstruction. A separate close-up face camera may preserve detail while another sees the whole body.

Required work includes camera intrinsics/lens calibration, extrinsics into a common frame, time synchronization, actor correspondence and residual/error reporting. Geometric triangulation combines corresponding observations from multiple views; it is not equivalent to averaging model predictions. [FreeMoCap triangulation explanation](https://docs.freemocap.org/concepts/triangulation/)

Design the v1 data model for multiple source IDs, but keep multi-camera reconstruction outside R1 until those prerequisites are implemented and tested.
