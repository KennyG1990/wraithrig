# 02 — User Experience & Operating Guide

> Migrated engineering specification and historical evidence. Original source: https://app.notion.com/p/4184618ed15b8122bfb1c17577419ae7?pvs=204. Source last edited: 2026-11-16T06:20:31.101Z. Current task status/ownership: [engineering index](https://github.com/KennyG1990/wraithrig/blob/main/docs/ENGINEERING.md). Source status claims retain their dates; this import does not run or certify product tests.

[WraithRig — Offline Motion Studio](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/PROJECT-CHARTER-SOURCE.md)

<b>Status:</b> Specification v0.1 · proposed implementation design, except requirements explicitly identified as user intent. <b>Prepared:</b> 2026-11-14. An initial camera-preview slice is implemented. Release workflow status and test evidence are tracked in [05 — Implementation Plan & Validation](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/05-implementation-validation.md).

<b>Current preview · </b><b>2026-11-16</b><b>.</b> Click <b>Start tracking</b> on Tracking to use the yaw curve and status without displaying video, or switch to Camera preview for the feed, landmarks and mirror. Center preview sets the reference for head turn and approximate distance. Settings contains Performance, Windows Camera settings and C922 camera controls. Stop tracking before opening the C922 dialog. The owner asked to leave Low Light Compensation off.

During a face loss, the preview estimates pose while matching points remain sufficient. <b>Points tracked</b> gives the share and count. Green dots are current matches and red rings show unmatched points at their last confirmed positions. If the fit fails, the preview holds the last usable pose for up to 0.75 seconds and then clears it. <b>Record tracking losses</b> saves PNG and JSON evidence locally when enabled. The F8 Forza head-look trial is available in the preview. Full takes and animation export remain planned.

<table-of-contents />

## 1. Experience goals

The user should be able to tell what the camera sees, what the software inferred, what is being sent to a game, and what is being saved. The normal interface uses ordinary language; diagnostic detail is available when it explains a problem.

Proposed primary navigation: <b>Play · Capture · Takes · Settings</b>. Share camera selection and status across modes while keeping their calibration and output controls separate.

## 2. First-run setup

1. Explain the two workflows and local operation in a short welcome screen.
2. Choose a detected camera. Show the negotiated format and a live preview after the user starts it.
3. Check lighting, face visibility, focus, and delivery rate. Give specific feedback such as “Your hands are outside the picture” rather than a generic quality score.
4. Choose a capture framing profile: desk/head and face, upper body, or standing full body.
5. Set a local recording folder and display available space.
6. For Play, select an output profile and calibrate a comfortable neutral head position.
7. For Capture, record a short neutral face/body sample and choose the reference rig or a compatible saved rig profile.

A complete installer should contain required models. An optional model installer must identify what it downloads and finish before the offline workflow is advertised as ready. Missing models should produce a repair action, not a hidden network request.

## 3. Layout and controls

| Surface | Main content | Primary actions |
| --- | --- | --- |
| Play | Head preview, connection state, selected game profile, simple sensitivity controls | Start/stop output, recenter, pause, open advanced mapping |
| Capture | Camera and skeleton/character preview, framing, regional tracking status, recording settings | Calibrate, countdown, record, stop |
| Takes | Take list, timeline, optional reference video, rig preview, quality/gap markers | Play, scrub, trim, process, export |
| Settings | Camera formats, models, storage, shortcuts, updates, diagnostics | Change settings, export local diagnostic report, reset a selected profile |

Advanced settings must not obscure record and stop controls. Colour is supplementary: every state has a text label. The user can operate primary controls by keyboard, resize the window, and read status at normal desktop scaling.

The landmark/skeleton display is optional. It diagnoses tracking and communicates motion; it is not a completion criterion for the animation feature.

## 4. State model

Maintain three independent states: <b>camera acquisition</b>, <b>game output</b>, and <b>recording</b>. The UI may summarize them but must not collapse them into one misleading “running” switch.

| State | Meaning and required behaviour |
| --- | --- |
| Camera off | Device released; no image processing. Start camera is available. |
| Acquiring | Frames arriving, but a valid performer/pose is not established. Output remains inactive or follows the explicit loss policy. |
| Tracking | Required channels are current. Optional missing regions do not disable unrelated healthy channels. |
| Degraded | Some regions, frame rate, or latency have degraded; show the affected function. |
| Lost | Required head/performer signal is stale or absent; show this immediately and apply the documented output policy. |
| Output paused | No new user head movement is applied to the game; the camera may remain active and its indicator stays on. |
| Recording | Motion is being written to a named take; show timer, channel coverage, and the optional reference-video indicator separately. |
| Recovering | Restore the camera or partial take; describe what was retained and what is missing. |
| Error | State the specific failure, its effect, and the next useful action. Preserve existing takes. |

Starting tracking must not silently begin a recording. Stopping a take does not necessarily stop the camera. <b>Stop camera</b> always ends acquisition and releases the device. Exiting during recording finalizes recoverable data before quitting where the operating system permits.

## 5. Play workflow

The user selects a game profile, starts the camera, checks the head preview, and presses recenter while sitting comfortably. A test view demonstrates yaw, pitch, roll, and available translation before game output begins.

Sensitivity controls explain their effect: “A small head turn produces a larger in-game turn.” Separate axis settings support limited movement and personal comfort. Do not force the user to look so far away that the monitor is no longer visible.

Provide configurable shortcuts for recenter, pause/resume output, and stop camera. Check conflicts and display the active shortcut. Do not silently install privileged drivers or claim exclusive keyboard control.

<b>Mapping ownership:</b> a profile identifies whether WraithRig or opentrack performs smoothing and response curves. Apply them once. The default proposed path puts the product's tuning in WraithRig and uses neutral mapping/filtering in the bridge after verifying the chosen adapter.

<b>Tracking-loss policy:</b> maintain a stable last valid output for a bounded interval, then enter a visible lost state with the adapter's tested behaviour. Whether a game holds the view or recentres on stopped packets must be documented per profile. Reacquisition blends into the resumed output; it must not silently redefine neutral. Exact thresholds belong in the versioned profile and are tuned through tests rather than asserted universally.

Opening the mouth, blinking, and gesturing should not materially move the game camera when the head is still. A failed hand tracker must not disable otherwise valid head control.

### Planned standing and walking preview

Use a standing framing check for both hands, knees, and feet, then show limb and finger landmarks by region. The preview indicates whether gait is idle, walking, or unavailable. Game input requires an armed profile and shows whether forward movement is active. A stop, loss of reliable feet/legs, pause, or leaving the target game returns forward input to neutral.

## 6. Capture workflow

### Prepare

Choose a project, take name, framing profile, and rig. The preflight view shows which requested regions are visible and whether the character mapping supports them. Capture may proceed with deliberately selected partial coverage; missing regions must remain explicit.

Keep the reference-video option off until the user enables it. In R1, reference video supports review and is retained for possible future reprocessing; rerunning vision inference is an R2 capability. Saving only motion estimates supports cleanup and retargeting but cannot reconstruct the original images.

### Perform

A configurable countdown gives the performer time to move into position. Display elapsed time and a simple coverage indicator. Start/stop can use a shortcut. Changes that invalidate camera format, calibration, performer association, or model versions are deferred until the take ends, or explicitly split the take into a new segment.

Use session-local performer association based on spatial and motion continuity, not biometric identification. When association becomes ambiguous, mark a visible interruption and require deliberate reacquisition rather than assigning another person automatically. A single-camera tracker cannot guarantee detection of every identity swap that occurs while the performer is fully hidden.

### Review

After stopping, show the take, duration, channels recorded, gaps, and any recovery warnings. Play the skeleton/character and optional video on one timeline. Provide scrubbing, looping, playback speed, and selection of a trim range.

A split or comparison view should help answer: “Did the tracker misunderstand me, or did the rig mapping cause this?” The original and processed versions remain distinguishable.

### Prepare animation

Select the rig profile. Review its unsupported bones or facial controls. Apply optional cleanup, preview the result, and choose an output. Before writing an export, summarize frame rate, duration, units, root-motion mode, supported channels, and destination path.

After export, present the validation report and a way to locate the output. “File written” and “reopened successfully in the destination” are separate states.

## 7. Calibration rules

Keep four concepts distinct:

- <b>Camera calibration/settings:</b> format, lens/geometry information when available, exposure, orientation.
- <b>Gameplay neutral:</b> the user's comfortable head reference and response mapping.
- <b>Capture calibration:</b> performer proportions, neutral expression, pose reference, and optional floor/scale.
- <b>Rig mapping:</b> destination rest pose, bone names, proportions, and facial controls.

A game recenter must not rewrite capture calibration. Moving the camera or changing a significant format/geometry setting flags affected calibration as stale. Older takes retain the snapshots used when recorded.

Preview mirroring changes only presentation. Labels always describe the performer's anatomical left and right; recorded data and output mappings must not flip when the preview toggle changes.

## 8. Framing and honest feedback

A desk profile favours head/face detail; an upper-body profile adds gestures; a standing profile includes the visible whole body. At the same image resolution, a wider view gives each eye and finger fewer pixels. The setup preview must communicate this geometric tradeoff.

Feedback should say what is known: “Face not detected,” “Right hand outside frame,” “Pose estimate stale,” or “No confidence value supplied by this model.” Do not show a fabricated 98% accuracy badge.

Temporary inference or interpolation can make a preview smoother, but reconstructed motion remains marked in the recording and editing views.

## 9. Failure and recovery matrix

| Situation | User-facing result |
| --- | --- |
| Camera busy or permission denied | Explain the device/permission issue and allow retry or another camera. |
| Camera disconnected | Pause affected output, finalize recoverable motion, mark the interruption, and offer reconnect. |
| Storage nearly full | Display remaining capacity and estimated time; prevent starting a take that cannot be safely written. |
| Storage write fails | Stop recording cleanly where possible; preserve intact chunks; identify the recovered take. |
| Application restarts after a crash | Offer recovery of unfinished takes; identify the incomplete tail. |
| Computer sleeps/resumes | Record the timing gap; reacquire explicitly; do not invent continuous movement. |
| Rig lacks facial controls | Show which expressions cannot be transferred; do not silently label the result a full performance. |
| Unsupported model/project version | Explain the mismatch and available compatible version/migration. |
| Game receives no movement | Distinguish tracker output, adapter connection, and game support instead of guessing the cause. |

## 10. Local data and user control

The application exposes what each project contains: motion data, profile/calibration snapshots, optional video, derived processing, and exports. Deleting a take lists the affected files and requires a deliberate action. Updating a profile does not retroactively change stored takes.

Optional audio is a later feature with separate permission and recording controls. Diagnostic reports exclude images, audio, and recordings unless deliberately included. Core settings do not require account registration.

## 11. Help content and usability evidence

Provide short guides for first Play setup, first Capture take, calibration, understanding the dots, dealing with tracking loss, mapping a character, reopening an export, and recovering a take.

Usability validation should observe someone completing both workflows from the guide. Record where they hesitate or misunderstand state. A successful developer demo is not evidence that an unfamiliar user can complete the workflow.

The initial documentation must answer “what do I click, what should I see, and what does failure mean?” Technical concepts such as timestamp origins and coordinate transforms belong in engineering detail, with plain-language explanations linked from the UI only when useful.
