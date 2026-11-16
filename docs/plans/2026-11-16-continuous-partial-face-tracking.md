# Continue partial face tracking while points agree

**Status** PARTIAL. Full lane. The timer failure reproduced and its correction passed a moving occlusion fixture and the native preview. The user's live turn remains unchecked.

The screenshots show a mixed set of confirmed and unconfirmed points in one frame and all red in the other. No source loss session accompanies these images, so the exact reason for their transition is unknown. The old source independently reproduced a definite shutdown with identical partly covered portrait frames. It reported 24 of 51 matches through 1.9 seconds, then zero points and `reference_expired` at 2.1 seconds.

Allow the same validated partial pose to keep the reference usable. Base expiry on time since the last supported pose. Keep matching against the original full-detection frame, retaining the current correspondence, spread, motion, and depth gates. The full face model supplies the next reference when it reacquires. Keep point IDs and recording schema, the short preview hold and the game trust boundary. The prior plan and source define the owning surfaces. No Git checkout or project capability map is available. This changes the preview lifetime capability; record it in the handoff and README.

Validation requires the reproduced scenario to continue past two seconds, genuine moving partial-side fixtures at several angles, correct stop/expiry when support goes away, native Qt status and coverage with the old reference still active, and full detector reacquisition. Use a public portrait fixture and no webcam or game input. Rollback restores the previous timer and matching documentation.

## Close

The timer now measures time since the last validated pose. Fresh estimates are still fitted against the original full-detection frame. If there is no usable pose for two seconds, that reference expires and needs a new full detection. The preview retains its shorter 750 ms hold for display. Point IDs and all fit thresholds are unchanged. [OpenCV pose fit](https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html)

- Retested the baseline frames at the same timestamps. The new tracker reported 24 of 51 points at 2.1 seconds, where the old one had reported zero.
- Sustained the same anchor on 360 moving, partially occluded fixture frames through 14.1 seconds, with at least 24 of 51 points. The estimated roll moved from −3.2° to +3.1° and relative depth varied between 0.941 and 1.070.
- A full mask stopped estimating immediately, then expired the reference after two seconds without a supported pose. Exposing the same partial view after expiry still required reacquisition. A new genuine detection resumed tracking with a new reference.
- The native Windows Qt preview showed **Partial tracking** and live coverage with the original full detection 14.1 seconds old, then returned to **Face tracked** and **Full mesh** when the full detection resumed. The trial pose resolver continued to report lost for the aged full observation. No camera or game inputs were used.

Owner check: Reopen **Open Capture Preview.cmd**, click **Start tracking**, rotate slowly to the edge and hold the angle for more than five seconds with one side visible. Move slightly while watching **Points tracked** and the head indicator. Enable **Record tracking losses** before the test if the pose still cuts out, so we can distinguish timeouts from geometry rejection.

Suggested commit title: Keep partial head tracking active while a pose is supported.

## AAR

- Sustain: Hold the exact image constant through the suspected timeout to distinguish a timer from point rejection.
- Improve approach: Tie a continuation rule to verified evidence instead of time since the model last returned a full mesh.
- Improve tools: The session directory lacks a recording for the screenshot pair. Use the diagnostics status in the next user-run capture to attribute a live loss.
- Highest-risk evidenced weakness: In-plane fixture motion exercises timer and render continuity, with real out-of-plane turns still requiring a camera test.
