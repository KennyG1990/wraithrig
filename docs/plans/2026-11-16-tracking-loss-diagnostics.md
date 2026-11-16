# Tracking loss diagnostics

**Status** VERIFIED for loss recording. Source fixture, storage checks, and a completed user-run C922 session verified the recorder. Tracking robustness remains open.

The current tracker holds the last valid pose briefly and clears the overlay when the current frame has none. There is no saved evidence for the failed frame. Add an explicit, local **Record tracking losses** control, off at startup. After the first valid pose, save each processed frame without a usable pose, including the first brief held interval. Log the preceding tracked frame once per loss episode for comparison. Frames are the exact unmirrored images fed to the detector. The preview can stay hidden.

Use one shared pose validation path to label the observed failure. Report missing landmarks, missing or invalid transforms, and inference exceptions distinctly. Store returned landmarks and transforms, frame and model timestamps, tracking counters, last-known pose, and image brightness and sharpness measurements. The public detector result does not explain why it returned no landmarks. Store this uncertainty explicitly. Frames dropped by acquisition or input queues never entered inference and have no image record.

The writer uses a bounded queue and a visible stop condition if it cannot keep up, exceeds the per-session limit, or cannot write. Disable capture when tracking stops or the user turns it off. Drain pending writes and keep data in the local application state directory with an **Open tracking diagnostics** action. No remote upload or desktop screen capture.

Use a local fixture to verify acquisition without logging, loss, hold, repeat failure, recovery, missing/invalid transforms, and reporting limits. Exercise the actual Windows Qt entry point and camera worker with fixture video in a hidden test window. The user is using the physical camera, so do not take it over or save live images during implementation.

The native Windows fixture produced Face tracked, Pose held, and Tracking lost, and then reacquired. All 16 evaluated failures after acquisition were saved with matching PNG and JSON files. One last-good reference was saved. The camera queue had two frames that never reached inference. The loss-frame count matched actual detector failures rather than frames assumed from fixture playback. Separate checks covered each failure classification, lossless PNG equality, valid/invalid numeric payloads, a second episode, an inference exception, frame and byte limits, and visible queue overflow.

**AAR.** The first native test wrongly assumed the fixture reader would drop no frames. Instrumenting the boundary where a model result exists provided an exact oracle for what could be saved. Keep acquisition drops separate from evaluated failures, and report physical causes as unknown until evidence supports them.

## Live follow-up

The 2026-11-16 user-run source session saved 241 failed frames and six last-good references. Every image had a matching JSON file, each episode was contiguous, and the queue-drop counter was zero. All failures were `no_face_landmarks`. Four episodes exceeded the 750 ms pose hold. Visual review showed head turns or pitch in five episodes and partial occlusion in the sixth. Image brightness was stable at each transition, and full-frame brightness/contrast preprocessing recovered zero frames.

Offline replay with MediaPipe 0.10.32 recovered 58 of 241 failures by lowering face-detection confidence to 0.30 in VIDEO mode. A 1.8× square crop anchored to the last-good face bounds recovered 123 of 241 at default confidence in IMAGE mode. On the two last-good references that the crop could redetect, the forward direction differed by 2.9° and 10.1° from the live pose. The replay selectively sampled losses and their last-good references. These counts measure pose output on replay, with live angle accuracy and reacquisition still open. No executable change was made.

**Follow-up AAR.** Preserve the actual tracking inputs for controlled replay. Read both `frame-*.json` and `episode-*-last-good.json` and assert the session totals before analysis. Reporting crop recovery on its own could hide angle jumps on reacquisition, so pair recovery counts with comparison against a valid reference.

[Face Landmarker result and configuration](https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker?tab=Python)
