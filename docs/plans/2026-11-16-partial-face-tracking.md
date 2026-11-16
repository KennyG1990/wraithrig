# Partial face tracking

**Status** PARTIAL. Full lane. Real recording replay, synthetic motion and rejection checks, and native window integration passed. The owner's live webcam check remains open.

Use the last genuine face mesh to anchor a short-lived pose estimate when MediaPipe returns no usable pose. Detect textured points inside that face, follow them with forward/backward optical flow, and solve a 3D pose from a spatially distributed consensus. Start at 30% of the original selected features plus an absolute minimum. The count is evidence of feature matches and cannot measure visible facial area. A direct comparison to the original frame and conservative motion bounds limit drift. Fresh full detections take over immediately. [OpenCV optical flow](https://docs.opencv.org/4.x/dc/d6b/group__video__track.html) · [OpenCV pose fitting](https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html)

The source preview currently holds only the last genuine pose and the six saved episodes all lack MediaPipe landmarks on every failed frame. Reuse the source inference loop, rendering, status, diagnostic writer, and pose-hold path. Add a focused fallback module. The preview clearly labels estimates and reports support, including with the camera preview hidden. Raw diagnostic counts and the Forza input trust and timeout behavior keep their existing meaning. No capability map was found via the local project docs and vault index. Baseline has no Git checkout.

Require native Qt validation of observed → partial → held → lost → reacquired, real C922 loss replay, synthetic motion with known direction and tests for no initial lock, full occlusion, stale reference, and low support. Measure replay timings and show the effective frame rate budget. Do not treat emitted poses as orientation ground truth for the saved loss data. Validate locally without opening the camera or changing game state. Rollback restores the existing capture integration and removes the fallback module.

## Close

The fallback seeds texture points inside the last detected face and associates their depth with nearby 3D face landmarks. It checks optical flow in both directions and fits a perspective pose to inliers. It requires 30% support, at least 8 points, spatial coverage and bounded motion. It can estimate for two seconds after the last full detection. On weak support it holds the latest estimate for up to 0.75 seconds from that estimate. The primary detector retains priority. The [Windows preview](../../.tmp/camera-fps/partial-face-panel.png) shows coverage and amber points, and diagnostics label raw model misses independently of the optional estimate.

- C922 replay accepted 134 of 241 previously rejected frames, across all six episodes. Counts by episode were 21/21, 16/18, 21/32, 59/59, 15/34 and 2/77. The recording lacks ground truth for the angles of failed frames. Most of the hand occlusion correctly fell back to the hold or lost state.
- On the public portrait fixture, partial occlusion retained 24 of 51 matching features. A known 4° image roll measured 3.1°. A 1.08× enlargement produced a depth ratio of 0.939 versus the expected 0.926. No initial lock, too few landmarks, black frame, substitute noise and expired reference all rejected.
- Native Windows Qt and the real camera worker exercised full detection, partial tracking, hold, loss and reacquisition with the video hidden. A paced raw-frame fixture ran at 59.98 received fps with 156 processed, one in flight and zero dropped. Fallback median and p95 were 0.98 ms and 3.16 ms. The FFmpeg fixture also showed all states and reported 26 queue drops; the paced result isolates the worker from that fixture source. Physical-camera throughput with this fallback remains unverified.
- Forza continues to hold and expire based on the last full detection, with the estimated pose excluded from its input. The fixture checked held and expired states from the same frames that the preview continued to estimate. Live game input was outside this test.

Owner check: Reopen **Open Capture Preview.cmd**, click **Start tracking**, then slowly turn or tilt until the face mesh drops out. Check for **Partial tracking** and an amber face that still moves. Use **Camera preview** to see the matched dots. Briefly cover your whole face and verify the preview holds and then clears. Enable **Record tracking losses** to inspect any troublesome transitions.

Suggested commit title: Estimate head motion from partial face tracking.

## AAR

- Sustain: Compare against real loss episodes and check controlled motion, missing evidence, hold and reacquisition separately.
- Improve approach: Preserve the public portrait's aspect ratio when fitting the camera frame. The stretched version failed acquisition. The first occlusion fixture also hid enough of the feature-rich region to correctly fail the support test. Move the mask boundary to produce a separate valid partial case and keep the stronger mask as rejection evidence.
- Improve tools: FFmpeg file playback did not establish stable 60 fps queue timing. A paced frame source verified the worker and timestamps in isolation.
- Highest-risk evidenced weakness: Reliable partial tracking degrades with heavy occlusion. Test with real live head turns and compare estimated motion as the model reacquires before enabling estimates for any game output.
