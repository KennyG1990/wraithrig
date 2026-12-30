# Full-body tracking, fingers, and walking input

**Status** SPECIFIED. Next WP-05 prototype and PLY-09 walking experiment. [Notion implementation and validation](https://app.notion.com/p/4184618ed15b814c8366f5e028bf3bd9)

The staged Windows MediaPipe 0.10.32 Python runtime exposes `PoseLandmarker` and `HandLandmarker`. It does not expose `HolisticLandmarker` in that interface. Start with the separate tasks. Model loading, timing and standing visibility are the first implementation checks.

The standing preview tracks the shoulders, torso, hips and upper-body rotation; elbows, wrists, hands and fingers; thighs, knees, ankles, heels and toes. A separate gait state drives forward input in one tested game while the user walks, including walking in place. The existing head-only profile remains available. Forza Horizon 6 is the existing head-look trial. The first walking-input game and Blender rig are open.

## Delivery and acceptance

1. **Qualify the standing capture.** Use the existing C922 worker with Low Light Compensation left off. Check head-to-toe framing, fingertip detail, occlusion and performance at the modes the camera actually opens. Pin the local pose and hand models and measure arrival rate, distinct estimates by channel, queue drops and latency. Compare the separate tasks with a combined model if the pinned runtime supports it. [Pose Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker) · [Hand Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker)
2. **Render the body and hands.** Keep input frame IDs and monotonic timestamps. Derive torso and pelvis orientation from shoulders and hips, align each detailed hand with the matching body wrist and keep anatomical side through mirroring. Show valid and missing channels separately. Accept only after visible head-to-toe movement, joint bends, torso rotation, crossing hands, finger curls, and deliberate occlusion pass the standing test.
3. **Detect walking in the preview.** Use sequential, alternating leg, knee, and foot motion relative to the hips. Use distinct start and stop conditions. Report idle, walking and insufficient visibility. Test forward steps, walking in place, standstill, weight shifts, one foot movement, squats, sitting and occluded feet against labeled sequences. Record false starts, missed gait, time to start and time to stop. Hip-relative estimates do not establish room travel.
4. **Qualify the game adapter.** Verify that a local test sink receives forward down and up transitions. After choosing a game and binding, require explicit arming and foreground focus. Release on walk stop, stale or missing tracking, pause, focus loss or process exit. Check physical control coexistence and prove it in the selected game before calling walking output supported. The Forza head helper and animation root motion are separate consumers.

## Head-preview baseline

| Capability | Evidence | Open |
| --- | --- | --- |
| C922 throughput and Windows-format fallback | Historical 59.98 fps at 720p and 30.00 at 1080p with compensation off. Later fallback reached about 29.6 fps on the C922 with zero drops. | Sustained coverage for a standing subject. |
| Head panel and yaw profile | Source UI starts with video hidden, supports adjustable/saved curves, recenter, illustrated orientation and relative distance. Native fixtures passed. | Live distance and control feel. |
| Partial face and loss capture | A live recorder run saved 241 frames across six episodes. Earlier fallback replay returned 134 estimates. The current support-based continuation passed 14.1 seconds of fixture occlusion. The app shows per-point state and saves it when recording is enabled. | Live sustained one-sided turn on the current build and latest diagnostic schema. |
| F8 Forza Free Look | Local yaw helper fixtures passed stop, hold, focus and pipe-close behavior. | Live cockpit and controller coexistence. |
| Windows 0.1.0 installer | Bundled preview layout, executable smoke and uninstall passed in isolation. | Latest source rebuild and distribution review. |
| Blender | 5.0.1 available. | Reference rig, full recording and export/reopen test. |
