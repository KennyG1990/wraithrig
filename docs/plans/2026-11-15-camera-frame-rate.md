# C922 frame rate qualification

**Status** PARTIAL. Full camera delivery and processing every received frame were verified for both modes during the approved temporary test. A controlled visible-face run remains open. Low Light Compensation was restored and read back on.

**Goal** Recover the nominal 1080p30 and 720p60 MJPEG delivery of the connected C922. Test whether the initial Play head tracker can process every delivered frame while the user remains in view.

## 1. Isolate the camera

Use the existing named-device FFmpeg DirectShow probe and start from the 15.00 / 14.84 fps packet baseline in [BACKLOG.md](../../BACKLOG.md). Compare bright steady light against the original conditions when available. If both modes remain slow, inspect Windows Low Light Compensation and compare DirectShow with Media Foundation or another USB port as evidence permits. Logitech and Microsoft document that this UVC setting permits the camera to vary the rate.

Use video only, with the output discarded. Verify both modes for 60 seconds each after warmup. Report negotiated rate, packet count, observed duration, effective rate, and timestamp gaps. Target nominal delivery within 1% to account for Windows timing and sample boundaries. Flag unusually long gaps or missing packets separately instead of treating the mean as proof of zero loss.

If a standing device setting needs to change, get the current value and describe the exact reversible change to maintainer before applying it. The fallback is its recorded original value. Avoid driver replacement unless evidence points to the driver.

## 2. Check the initial tracker

Use the existing Python and capture tools. Stage pinned head-tracking dependencies and the upstream Face Landmarker model in a workspace-local scratch environment. Keep frames in memory and log counts/timing only. Count input frames, processed frames, dropped frames, and valid head-pose results independently. Use the synchronous video API with a bounded queue and ordered timestamps so results can be checked against the actual input. Fully visible head in a controlled seated session is the valid-pose test. An occluded head is a separate negative case and must produce loss rather than simulated motion.

Verify zero application drops over a sustained live run on the qualified modes and one valid tracked head pose for each frame in the visible test. Check queue bounds and latency alongside counts. If processing cannot keep up, measure capture/decode, resizing, and inference separately before changing the model or reducing its input size.

The scope is camera and a head-tracking probe. Game integration, Capture mode body/hand throughput, and offline release packaging remain separate WP-01 evidence. Record measured results and any remaining inputs in the backlog and handoff.

- [Logitech C922 frame-rate guidance](https://support.logi.com/hc/en-us/articles/360023345533-Maintain-a-constant-720p-60fps-stream-with-the-C922-webcam)
- [Microsoft UVC auto-exposure priority](https://learn.microsoft.com/en-us/windows-hardware/drivers/stream/ksproperty-cameracontrol-auto-exposure-priority)
- [Google Face Landmarker API](https://developers.google.com/edge/api/mediapipe/python/mp/tasks/vision/FaceLandmarker)
