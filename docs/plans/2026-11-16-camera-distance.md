# Relative camera distance

**Status** PARTIAL. Full lane. Windows fixture and model replay passed. The live webcam check remains open.

Display forward and backward movement in the source app's shared Tracking status panel. The current face transform already carries translation, while the orientation widget reads only rotation and the yaw chart reads only yaw. Reuse depth from the same transform by negating camera-space Z. The model uses a virtual perspective camera, so display a percentage relative to the first observed position or a new **Center preview** reference. [MediaPipe 3D Face Transform](https://developers.googleblog.com/mediapipe-3d-face-transform/)

Change the source renderer and preview state in `capture_preview.py`. The distance readout and bounded face scale follow the same observed, held, and lost states as head rotation. The first live pose and **Center preview** set neutral, stop and restart clear it, and a missing or unusable depth shows a dash. The camera preview and Tracking tab share the visual. The sample shows orientation and does not set a live distance baseline. A single webcam provides relative estimates, so neither absolute units nor new game input belongs in this change.

Baseline search covered the source pose, renderer, status panel, and Forza sender, plus the local docs and project vault index. The workspace has no Git checkout or project capability map. The existing sender uses yaw only. No capability-map delta. The only executable rollback is restoring the changed source file. No live camera, game, installer, or persistent setting mutation is needed.

Acceptance requires a syntax check, a native Qt fixture for closer/farther/centered/held/lost/unusable depth, a fresh camera reference and recenter check, visual inspection in the actual source window, and a scaled-image replay with the actual model. The owner checks real leaning motion after reopening. Store rendered evidence under `.tmp/camera-fps`.

## Close

The source app now reads camera-space depth from the existing pose, displays the signed change in distance as a percentage, and sizes the illustrated head within its ring. A brief loss keeps the last distance and scale. An expired pose clears the readout and restores neutral scale. **Center preview** resets depth and yaw. Sample viewing never establishes a camera baseline.

AST parsing passed. The native Windows Qt window rendered the [five preview states](../../.tmp/camera-fps/distance-preview-check.png) at its minimum size. A fixture through the normal refresh path verified centering, closer and farther movement, pose hold and expiry, zero and behind-camera depth rejection, recentering, stop reset and sample isolation. The real MediaPipe detector returned monotonically decreasing depth magnitudes of 81.8, 65.4 and 55.3 on the public fixture at 80%, 100% and 120% image scale. These values establish the direction of the estimate on the fixture. The user has yet to verify live movement.

Owner check: Reopen **Open Capture Preview.cmd**, click **Start tracking**, sit normally until **Face tracked**, and click **Center preview**. Lean toward the camera and then back while watching **Camera distance** and the face graphic.

Suggested commit title: Show relative camera distance in the tracking preview.

## AAR

- Sustain: Verify the sign of the depth with video state fixtures and genuine model output.
- Improve approach: Keep distance relative to a user-set reference until the camera geometry is calibrated.
- Improve tools: The project has no Git checkout. Use the inspected file and the native fixture as the baseline.
- Highest-risk evidenced weakness: No evidenced risk delta. Actual leaning and the effect of real head turns on the reported distance remain unverified.
