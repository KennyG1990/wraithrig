# 05 — Implementation Plan & Validation

> Migrated engineering specification and historical evidence. Original source: https://app.notion.com/p/4184618ed15b814c8366f5e028bf3bd9?pvs=204. Source last edited: 2026-11-24T01:02:49.463Z. Current task status/ownership: [engineering index](https://github.com/KennyG1990/wraithrig/blob/main/docs/ENGINEERING.md). Source status claims retain their dates; this import does not run or certify product tests.

[WraithRig — Offline Motion Studio](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/PROJECT-CHARTER-SOURCE.md)

<b>Status:</b> Specification v0.1 · proposed delivery plan. <b>Prepared:</b> 2026-11-14. The local head preview is implemented. Qualification and the delivery gates below remain open.

<table-of-contents />

## 1. What this plan must deliver

The first complete release must prove both user outcomes:

1. A qualified webcam controls the viewpoint in at least one named, tested game with usable head movement.
2. The same application records available head, face, hands, fingers, and body channels into a recoverable take, lets the user review and map that performance, and opens the resulting animation correctly in the first supported animation tool.

A moving landmark preview, an isolated head tracker, or a file that has never been reopened is an intermediate result. None alone completes R1.

The canonical requirements are in [01 — Product Charter & Feature Requirements](https://github.com/KennyG1990/wraithrig/blob/main/docs/specification/01-product-charter.md). Architecture and animation contracts take precedence over convenience shortcuts during implementation. There are no committed calendar dates or effort estimates yet; qualification must establish the hardware and integration constraints first.

## 2. Delivery phases and exit evidence

| Phase | Purpose and dependencies | Required exit evidence |
| --- | --- | --- |
| 0 — Qualify the foundation | Confirm the first machine, webcam, game, animation tool, runtime versions, model assets, and distribution constraints. No prior implementation required. | A recorded qualification sheet; reproducible local environment; successful local model loading with external network blocked; actual camera formats; a tested candidate game input path; a licensed reference-rig plan. |
| 1 — Prove both paths | Build the shared frame and motion contracts after Phase 0. Connect a minimal game output and a minimal recorded character performance. | A real head-controlled game demonstration and a short saved take that drives head/facial movement on a reference character. This is a narrow technical proof, not the completed release. |
| 2 — Make capture dependable | Add all R1 tracking channels, framing profiles, recording state, playback, data integrity, and recovery on the Phase 1 contracts. | Timestamped face/hand/body recordings, honest missing-data states, repeatable playback, verified interrupted-take recovery, and separated Play/Capture transforms. |
| 3 — Complete animation delivery | Implement rig mapping, reconstruction, reversible cleanup, and export using verified takes. | A complete reference performance reopened in the pinned Blender version, with skeletal motion, finger articulation, facial curves, correct timing, and documented limitations. |
| 4 — Qualify the release | Package the tested stack and run actual hardware, game, animation, offline, and usability checks. | An installable offline build, evidence for every R1 requirement, passed profile-specific Capture performance gates, named compatibility entries, known issues, user guide, and an owner review of both workflows. |

Parallel development may begin on independent interfaces and fixtures after their contracts are fixed. Do not let parallel work silently create incompatible timestamp, coordinate, or rig conventions.

## 3. Work packages for an AI coding agent

<b>2026-11-15</b><b> · WP-01 — PARTIAL.</b> The PC, connected C922, and Blender 5.0.1 have been inventoried. A native PySide6 camera and head preview and a local MediaPipe Face Landmarker 0.10.32 probe are running on the reference machine. This is evidence for the camera input and loss-state portions of SYS-02, SYS-03, SYS-04 and PLY-05. The full requirements and Phase 0 exit remain open.

| Evidence | 720p60 MJPEG | 1080p30 MJPEG |
| --- | --- | --- |
| Camera packet rate, Low Light Compensation off, approximately one minute per mode | 59.983 fps | 30.000 fps |
| Frames processed / received, separate live probe | 3,600 / 3,600 | 1,800 / 1,800 |
| Valid face poses during that live probe | 594 | 564 |

Both live probe runs reported zero application drops. After Low Light Compensation was left off, a follow-up 720p60 run processed 600/600 frames, including 538 consecutive valid poses after acquisition. Capture timing, model throughput, and tracking coverage are separate measures. The longer runs lacked controlled full-face visibility.

The original preview was confirmed by the owner at 15 fps. Local Windows fixtures later verified preview start/stop, camera settings help, tracking with the preview hidden, and hold/reacquisition. The updated source tries the Windows-advertised camera format when DirectShow rejects a fixed MJPEG mode. On the C922 that fallback delivered approximately 29.6 fps with zero queue drops. The earlier packet measurements above still describe their historical configuration. Keep Low Light Compensation off as requested.

### Preview progress · 2026-11-16

| Slice | Implemented and tested | Remaining evidence |
| --- | --- | --- |
| Tracking controls | Preview-independent start/stop, settings and camera links, editable persistent yaw response curves, recenter, rotating head indicator with relative distance. Windows Qt and model fixtures passed. | Live distance and controlled edge-of-range review. |
| Face continuity | 750 ms display hold, live point percentage, green matches and red last-confirmed points. Partial pose uses the visible points; the old two-second cutout was removed when matching points continue to support a pose. Earlier replay produced 134 estimates on 241 raw misses. Revised lifetime passed 14.1 seconds of moving partial occlusion in a fixture. | Webcam repeat of the one-sided turn, pose continuity on model reacquisition. |
| Loss recording | Opt-in local PNG and JSON per evaluated miss, with a last-good reference. An owner-run C922 session verified 241 frames in six episodes and zero queue drops. Subsequent fixture verified point IDs, per-point rejection states, and replay in the preview. | Owner recording with the newest point schema for live diagnosis. |
| Forza Horizon 6 head look | Opt-in F8 yaw-only Free Look for the verified local Steam title. Local tests covered toggling, pause on held face, focus/expiry release, and pipe-close release. | Real cockpit motion and controller coexistence. Native opentrack qualification remains open. |
| Windows preview installer | Local x64 0.1.0 setup bundled Python, Qt, model and FFmpeg. Isolated install layout, packaged smoke and uninstall checks passed. It predates later camera fallback, distance and partial-tracking improvements. | Rebuild and check the latest source if a new installer is needed. Full license review and clean-machine qualification remain open. |

The Blender destination is Blender 5.0.1. A licensed reference humanoid and real export/reopen evidence remain open. The bounded face-loss recorder does not fulfill WP-06's full-take contract.

The packages below retain their original completion gates. WP-01 is partial, and the next prototype advances WP-05 and the newly specified gait input requirement.

| Package | Concrete deliverable | Depends on |
| --- | --- | --- |
| WP-01 — Qualification | Hardware/software inventory; chosen game and target rig/tool; actual webcam formats; local inference probe; dependency/model/asset license inventory. | None |
| WP-02 — Application foundation | Native shell, camera service, explicit state model, settings/profiles, local paths, logging, stop/shutdown behavior. | WP-01 |
| WP-03 — Motion contracts | Versioned frame/coordinate/schema definitions, timestamp provenance, recorded fixtures, transform and serialization checks. | WP-01; coordinates agreed before consumers |
| WP-04 — Head and game path | Head-pose estimator, neutral calibration, axis curves, filtering, hotkeys, adapter, loss handling, first real-game connection. | WP-02, WP-03 |
| WP-05 — Face, hands, body | Version-pinned local models, channel scheduling, performer association, expression curves, visibility states, framing diagnostics. | WP-02, WP-03 |
| WP-06 — Take recorder | Immutable estimates and metadata, optional reference video, bounded writing, chunk finalization, crash recovery, disk-space handling. | WP-03; can start with fixtures |
| WP-07 — Take review | Take browser, synchronized playback, scrubbing, markers, trim ranges, missing-data indicators, preserved originals. | WP-06 |
| WP-08 — Reference rig and retargeting | Licensed test character, rig-map format, rest-pose calibration, bone orientation and finger solving, face mapping, explicit root mode. | WP-03, WP-05, WP-06 |
| WP-09 — Animation processing | Reversible smoothing and gap treatment, bone-length constraints, optional basic contact correction, recipe versions, before/after preview. | WP-07, WP-08 |
| WP-10 — Blender handoff | Portable motion/rig package, importer, actions and facial curves, export warnings, target-version checks, reopen comparison. | WP-08, WP-09 |
| WP-11 — Offline distribution | Bundled assets and runtime, readable local storage, dependency notices, installer/update process, clean-machine test and rollback plan. | WP-02 and final chosen dependencies |
| WP-12 — Qualification and documentation | Real-hardware test runs, game/animation compatibility records, usability review, help, diagnostics and release evidence. | All relevant packages |

The first executable milestone combines small slices of WP-02/03/04 with WP-05/06/08/10. Do not spend months completing one branch before proving the other is technically viable.

### Next milestone · Full-body and hand preview with walking input

<b>WP-05 + PLY-09 · PARTIAL.</b> The new source tab uses the same camera worker in a standing profile, with the local Pose Landmarker Lite and Hand Landmarker. It displays a body skeleton, torso twist, wrist-associated fingers, and idle, walking or unavailable gait. The walking output remains a local preview.

Qt and model fixtures passed. The static body fixture produced all 33 visible joints. A separate hand close-up produced 21 landmarks. In two paced fixture runs the worker processed 70 frames at 29.88 fps and 125 at 59.50 fps with zero queue drops. Four timed synthetic tests covered step onset, stop, standstill, weight shift, squat, single steps, missing feet, torso rotation and hand association. Actual room framing, finger detail from a full-body distance, live walking and game input remain unverified.

The approved first commit was published to the private repository as <code>ea4b39c</code>. This first body slice was developed locally after that snapshot. [Private WraithRig repository](https://github.com/KennyG1990/wraithrig).

1. <b>Qualify the standing view.</b> Check whether the C922 sees head, both hands and feet through the test movements. Compare delivered and processed FPS, per-channel distinct estimates, visibility gaps, and frame-to-result time. Leave the existing desk head-tracking profile available.
2. <b>Preview body and hands.</b> Reuse the capture worker and its source timestamps. Start with the separate pose and hand tasks. The staged MediaPipe 0.10.32 Python runtime exposes both classes. Qualify the actual model assets and timings before keeping the choice. Draw an optional skeleton with shoulder and pelvis orientation, confidence per region, and anatomical left/right hands attached to the corresponding wrist. Test turns, knee bends, stepping, crossed hands, finger articulation and occlusion. Full-body framing may reduce hand detail. [Pose Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker) · [Hand Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker)
3. <b>Detect gait in the preview.</b> Use alternating lower-body movement across multiple frames. Show idle, walking and insufficient visibility. Use different start and stop conditions to prevent rapid switching. Replay genuine gait alongside idle, weight shifts, squats, single steps, occlusion and declared tracking loss. Report false starts, time to start, and time to stop from labeled frames.
4. <b>Prove one game adapter.</b> Start with a local event sink. Map walking to the chosen game's forward control only after explicit arming, then release on stop, occlusion, pause, focus loss, or worker exit. Verify no held input and test coexistence with physical controls in one named game. The walking test title is open. Forza's yaw-only trial is a separate deliverable.

Estimated hip-relative joint positions can describe motion and gait, but do not give room-space travel. Playback, take recording, and Blender retargeting keep their own acceptance gates.

## 4. Requirement-to-evidence map

| Requirement group | Main packages | Evidence required |
| --- | --- | --- |
| SYS-01–SYS-08 | WP-01/02/03/06/11/12 | Offline install/run, camera negotiation, independent states, bounded scheduling, profile persistence, portable readable records, versioned diagnostics. |
| PLY-01–PLY-08 | WP-04/12 | Axis and calibration checks, filtering/mapping ownership, tracking-loss behavior, hotkeys, named game session, comparison with the owner's existing setup. |
| PLY-09 | WP-05/04/12 | Labeled gait replay, false-start and start/stop timings, focus and input-release checks, and an owner-run session in one named game. |
| CAP-01–CAP-09 | WP-05/06/07/12 | Shared timing/provenance, full-channel takes where visible, review and trimming, opt-in video, gaps, crash recovery, portable take reopening. |
| CAP-10 | Deferred R2 | Rerunning vision inference from reference video is not an R1 completion requirement. R1 video may be retained for that later capability. |
| ANI-01–ANI-10 | WP-08/09/10/12 | Reference rig, calibration, face/finger mapping, reversible processing, explicit root behavior, Blender import, reopened output, saved mappings. |
| DOC-01–DOC-04 | WP-01/12 | Requirement ledger, practical help, license/privacy inventory, and tested version/compatibility matrix. |

Each future implementation issue or pull request should cite its requirement IDs and evidence. Keep individual pass/fail results in the eventual repository or linked test report; this page owns the acceptance policy and current project summary.

## 5. Proposed performance and reliability targets

These are initial engineering targets for the <b>qualified reference configuration</b>, not promises for every camera or computer. Phase 0 must record actual hardware and may propose justified changes before implementation relies on them. Do not quietly lower a target after a failed test.

| Area | Initial target or rule | Measurement boundary |
| --- | --- | --- |
| Head-update rate | At least 25 distinct valid head updates per second from a stable 30-fps source during the defined visible-head scenario. | Count distinct source frames with new valid estimates, not repeated UDP packets or UI redraws. |
| Application processing latency | 95th percentile at or below 60 ms in Play mode. | Host frame-arrival timestamp to adapter-send timestamp. Excludes exposure, camera buffering before arrival, game processing, and display scanout. |
| Visible response | Initial design aim: 95th-percentile end-to-end response at or below 120 ms on the qualified setup. | An external observation of physical movement and displayed response; report the method and uncertainty. This aim requires measurement before any claim. |
| Sustained capture | A 30-minute take completes and reopens without a crash, unbounded queue growth, or silent loss of required metadata. | Track delivered frames, inferred frames, gaps, write backlog, storage, and memory over time. |
| Camera release | Release the camera within 2 seconds of an ordinary stop/quit when the OS and driver respond normally. | Verify another application can open it; report driver hangs separately. |
| Export timing | Reopened animation duration differs by no more than one declared output frame. | Also inspect event alignment throughout the take; matching only the final duration does not prove synchronization. |
| Resource behavior | No sustained memory or queue growth in a steady workload; report CPU/GPU use and game-frame-rate impact. | No universal resource budget until the reference machine is known. |
| Data integrity | Strictly ordered stream timestamps, traceable source frames, explicit gaps, valid schema, preserved originals. | Repeated or missing samples must not be disguised as fresh measurements. |

For every claimed capture profile, Phase 0 defines and records minimum distinct-estimate rates and maximum missing-data fractions for face, each hand, and body; Phase 2 validates them on the visible portions of the reference performance. These profile-specific values become release gates, not optional report fields. A profile cannot be claimed as supported while its thresholds remain unset or unmet. Deliberately occluded and out-of-frame intervals are scored for honest missing-data handling rather than visible-tracking success. A shared clock does not mean every channel is measured at the same rate or accuracy.

Do not claim millimeter accuracy, exact joint angles, or improvement over TrackIR/Tobii without a suitable reference and a fair comparison. Repeatability, low jitter, perceived smoothness, latency, and physical accuracy are different measurements.

## 6. Test scenarios that protect the product intent

### Head control and game behavior

- Neutral pose, slow and fast turns, lean, roll, and return to center. Verify every enabled axis and its sign.
- Mirrored preview on/off must leave exported coordinates and game-axis meaning unchanged.
- Blinking, speaking, smiling, and mouth opening should not noticeably masquerade as rigid head rotation.
- Recenter affects the intended Play calibration; it must not rewrite a recorded take or its Capture calibration.
- Test pause, resume, loss, partial occlusion, reappearance, camera disconnect, and sleep/wake. Observe the actual game response, not only adapter packets.
- Verify which application owns curves and smoothing. Document the exact neutral opentrack configuration when WraithRig owns them.
- A second person entering the picture must not silently take over when ambiguity is detectable. Test deliberate performer reacquisition.

### Face, hands, and body

Use a repeatable performance: neutral face, several blinks, jaw open/close, a few facial expressions, slow head turns, raised arms, open/closed hands, individual finger motion where visible, elbow bends, knee bends, and a small step sequence.

Repeat under the declared supported conditions: desk/standing framing, normal lighting changes, glasses/headset if used, hand overlap, hands near the face, brief occlusion, movement toward the image edge, and turning away. Document what becomes unreliable. Do not treat an off-screen limb as a measured limb.

Inspect hand identity, wrist orientation, bone-length stability, abrupt joint flips, facial timing, root mode, and contact corrections. An attractive front view can conceal a wrong side view.

### Recording, recovery, and interchange

- Verify start/stop/countdown, cancel, take naming, frame timestamps, video timestamp mapping, markers, trimming, and playback speed.
- Interrupt a recording by terminating the process; recover finalized chunks and clearly identify the incomplete tail.
- Test unavailable camera, unwritable folder, low/full disk, disconnected storage, malformed take data, unknown schema version, and missing model or rig assets.
- Reject unsafe paths and incompatible data with useful messages. Imported profiles and take files are data, not executable plugins.
- Reopen the portable take on a clean project with the same declared dependencies.
- Import the animation into the pinned Blender version, save it, reopen it, and compare skeletal, finger, facial, timing, orientation, and scale behavior against the reference preview. Check recognizable timed gestures near the start, middle, and end of the clip so gradual drift or channel offsets cannot pass merely because total duration matches.

### Offline use and usability

Install the complete offline bundle on a clean qualified machine. Disconnect external networking while allowing the documented loopback bridge, then launch WraithRig, track, verify bridge output, record, reopen, retarget, and export. The offline requirement applies to WraithRig, its models, and its bridge; it does not require a third-party game to offer an offline mode. For an online-only target game, run the real-game test with outbound internet access blocked for WraithRig and its bridge while allowing the game's own required connections. Verify that local tracking remains independent of those connections. A missing asset must produce an actionable error rather than an undisclosed network dependency.

Observe the owner or another unfamiliar tester following the guide through both workflows. Record confusing states and failed steps. A developer demonstrating their own app is insufficient usability evidence.

## 7. Baseline comparison

Use the owner's existing TrackIR/Tobii setup and, where useful, an existing webcam tracker as practical baselines. Record the actual device, game, settings, lighting, motion sequence, and sensitivity curves. Compare responsiveness, jitter, usable motion range, recovery, setup effort, and owner preference separately.

The initial goal is a useful, controllable system for this owner. “Better than every commercial tracker” is not a justified release claim. A worse result in a particular test must remain visible in the report.

Existing local webcam-to-opentrack projects establish that the general integration pattern is practical; they do not establish WraithRig's eventual quality. See [AITrack](https://github.com/AIRLegend/aitrack) and [opentrack](https://github.com/opentrack/opentrack).

## 8. Evidence report template

Every substantive validation report should record:

- Requirement and scenario IDs; build/commit; dependency, model, adapter, and rig versions.
- Machine, OS, camera, negotiated resolution/rate, lighting/framing, and game or animation-tool version.
- Method, input fixture or reproducible movement sequence, timing boundaries, and known measurement uncertainty.
- Expected behavior and actual result; pass, fail, blocked, or not tested.
- Supporting logs, traces, screenshots, or recorded comparison with the user's chosen privacy settings.
- Remaining limitation, next action, and whether the result changes a requirement or compatibility statement.

A unit test, prerecorded-image replay, mock adapter, or simulated camera must be labeled as such. None substitutes for a real webcam, real game, or actual animation import when those are the claimed outcomes.

## 9. AI implementation contract

Before coding a package, read the project home, its canonical requirements, the relevant architecture/animation sections, and current decisions. Inspect the actual repository and pinned APIs. Do not assume a sample snippet matches the installed version.

Implement one bounded change against the agreed contracts. Preserve user work. Keep configuration and rig mappings declarative. Add tests where they address a concrete risk such as timing, coordinate transforms, recovery, or import integrity; do not create coverage targets that reward superficial tests.

For each package, report what changed, the requirement it satisfies, what was actually tested, what remains unverified, and any material limitation. Record incompatibilities instead of hiding them behind a generic success indicator.

Routine reversible implementation choices may proceed within these requirements. Changes that alter the two-workflow intent, add cloud processing, introduce ongoing costs, or materially change compatibility or privacy must be documented and resolved with the owner. This is a scope boundary, not a requirement to ask for permission for every engineering step.

## 10. R1 release checklist

- [ ] Both Play and Capture workflows complete on the qualified configuration.
- [ ] Every R1 requirement has linked evidence or an explicitly accepted, documented deviation.
- [ ] Actual webcam, game, bridge, Blender, model, and rig versions appear in the compatibility matrix.
- [ ] No gameplay sensitivity/recenter transform contaminates animation recordings.
- [ ] Face, finger, and body data survive the supported export/import path, with timed gesture alignment verified throughout the clip.
- [ ] Each claimed Capture profile meets its recorded minimum new-estimate rates and maximum missing-data fractions during defined visible intervals.
- [ ] Offline installation and operation are verified.
- [ ] Tracking loss, ambiguous performer association, and interrupted takes behave as documented.
- [ ] No known silent data loss, unsafe file handling, or misleading measurement state remains unresolved.
- [ ] Help, known issues, dependency notices, diagnostics, and recovery instructions match the build.
- [ ] Owner feedback on control feel and animation usefulness is recorded.

## Related evaluation — WR-AI-POC-01

[WR-AI-POC-01 — Recorded Performance to Local Character Video: Agent Handoff](https://github.com/KennyG1990/wraithrig/blob/main/docs/plans/WR-AI-POC-01.md)

Prepared 2026-11-23 at the user's request. This execution pack specifies a reusable ten-second take, honest timing and replay, an 81-frame local motion-transfer trial, and separate recording/inference/fidelity/integration acceptance gates. It includes exact model/workflow assets, fixtures, edge cases, bounded failure decisions, and an evidence template. It reuses the existing Capture/data contracts and requires reconciliation of newer local body/hand work before implementation.

<b>Status: documentation ready; implementation and target-PC tests not run.</b> This evaluation does not complete WP-03/WP-06/WP-07, replace the rig/Blender path, or alter the full-release checklist above.
