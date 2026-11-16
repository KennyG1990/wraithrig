# Per-point face tracking coverage

**Status** PARTIAL. Full lane. Synthetic replay, native rendering and recorder tests passed. Live camera validation and replay of the previous C922 capture remain open.

Add **Points tracked** and per-point colors for the existing partial face tracker. Green marks a current confirmed match. Red marks a point that is no longer confirmed at its latest confirmed position. Use IDs that stay stable for an entire loss episode and report the nearest original mesh landmark as a region reference. Show coverage even when the matched points cannot support a head pose. A normal detection reports **Full mesh**. MediaPipe returns a mesh but exposes no per-point visibility score for this task. [MediaPipe task output](https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker?tab=Python)

Reuse the existing sparse-flow points, camera overlay, Tracking status panel and loss JSON writer. The tracker currently returns accepted pose inliers only. Extend its pass/fail paths to publish point status independently of pose acceptance. Keep the 30% pose threshold, two-second reference lifetime and Forza behavior. Record the per-point diagnostics as an optional JSON field and retain the existing accepted-pose field and model failure codes. Existing recordings are read-only. No Git checkout or project capability map was found. No capability-map delta.

Accept with a paired replay preserving the saved baseline pose count, deterministic point state and identity checks across partial loss, complete loss, timeout and reacquisition, and a native Qt render including the mirrored overlay and the coverage readout on both tabs. Verify JSON status codes and stable reference IDs. Use isolated inputs without opening the webcam or touching game state. Rollback restores the changed source modules.

## Close

Added the coverage row and per-point overlay. Below the pose threshold the tracker completes forward/backward matching for any candidates so it can still report individual points. Red rings use the last verified positions. A reference timeout marks the points expired. A new full mesh starts a new reference and resets IDs. The optional `point_tracking` JSON block includes reference frame ID, pose decision, counts, per-point ID, nearest zero-based mesh landmark index, status and original and last confirmed positions. Model failure and existing partial-estimate records remain independent.

- The [Windows Qt fixture](../../.tmp/camera-fps/point-coverage-check.png) showed 47% coverage with 24/51 matched, 13/51 with the whole pose held, 0/51 under complete occlusion, and Full mesh on reacquisition. Verified the green and red pixels in mirrored and unmirrored views and their removal when Landmarks is off.
- JSON writer drained two recorded losses and preserved all 51 IDs and positions from the reference. Verified an accepted estimate, a raw miss with no estimate, and their distinct counts. In-memory checks passed for expired references, last confirmed positions and the new reference ID.
- Compared the previous decision branches with the new tracker on 96 controlled motion and occlusion frames. Decisions agreed on all 96 and all 48 accepted matrices matched. Median/p95 fallback times were 1.33/2.13 ms.
- The prior C922 session was absent from the source diagnostics folder. No actual webcam or game was opened in this task.

Owner check: Reopen the source launcher, click **Start tracking**, and switch to **Camera preview** with **Landmarks** checked. Turn slowly and watch for green dots, red rings and **Points tracked**. Enable **Record tracking losses** before starting to record point states for review.

Suggested commit title: Show and log per-point face tracking coverage.

## AAR

- Sustain: Verify point coverage independently of whole-face pose and preserve the raw model result beside the fallback.
- Improve approach: Keep a reproducible public portrait fixture for pose-regression testing so ephemeral private recordings remain optional.
- Improve tools: The prior replay script assumed a nonempty session folder. A paired controlled replay replaced that unavailable run.
- Highest-risk evidenced weakness: Green points can be concentrated into too small an area for useful pose estimation. Separately report the cause of pose rejection in JSON and keep the spread guard.
