# Tracking dashboard and response profiles

**Status** PARTIAL. The native Windows UI and fixture stream passed, including preview toggling with continuous pose and game-profile heartbeat. Live camera/controller feel in the updated build is open.

The current camera worker supplies both the head pose and the image preview. The Forza sender applies a fixed yaw mapping and caps. Reuse both paths. Make **Tracking** the default dashboard with a **Start tracking** button and the existing health indicators. Put video, landmarks, mirror, and the sample in a separate **Camera preview** tab. Leaving that tab stops constructing display images while keeping acquisition, pose estimates, and the opt-in F8 output running.

Use the TrackIR profile editor as a reference for motion tuning. The tracking dashboard edits a symmetric yaw curve, speed multiplier, center dead zone, smoothing time, and inversion. The curve previews steady game output in relative mouse counts and includes a live marker when tracking is available. Presets help start tuning. **Save profile** explicitly writes one validated local profile in the ignored `.wraithrig` directory. Forza takes a profile snapshot when F8 starts a new session. Keep the existing conservative movement limits. Raw poses and camera preview stay separate from game tuning.

Validate the prior default curve and caps, editable points, speed, dead zone, smoothing, inversion, invalid profile recovery and round trip. In a fixture-driven Windows window, verify the live path consumes the same pose without an image, tabs do not restart capture, preview controls work, and the helper receives the selected profile. Run isolated real webcam validation only when the existing preview/game is idle. Live game feel and controller coexistence are separate acceptance checks.

The default target matched the old yaw mapping across ±100°. The edited curve, interpolation, inversion, smoothing and limits passed isolated checks. A temporary profile passed save/load and invalid-file fallback. The Forza fixture honored the F8 snapshot and rejected an invalid profile before pressing the button. With real FFmpeg reading a fixture instead of the C922, the same worker produced poses with no image on Tracking, then images on Camera preview, then pose-only on Tracking. The native window was rendered and inspected without taking focus. No game input was sent.

**AAR.** Qt's offscreen plugin rendered the fixture with missing font glyphs. The Windows plugin with a non-displayed window rendered correctly. An initial stream check overreached by requiring zero drops during fixture startup. The rerun observed four drops before the first checkpoint and no new drops across tab transitions. It verified the intended continuity and bounded queue behavior. No physical camera throughput claim follows from that fixture.

[TrackIR 5 motion settings reference](https://www.trackir.com/trackir5/)
