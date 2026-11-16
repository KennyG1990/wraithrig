# Non-installed camera test and format fallback

**Status** VERIFIED for the local source-build camera startup and fallback. The previously built installer does not include the new code.

The source and packaged FFmpeg binaries match. DirectShow currently exposes the C922 only at 1920×1080 at 30 fps with YUY2 or NV12. On the running reference PC, the workspace FFmpeg reproduces `Could not set video options` for both fixed MJPEG modes. An unspecified format opens YUY2 at 1080p30 and delivers 90 frames in three seconds. This supports a negotiated-format failure before any frame reaches tracking.

Keep the existing fast mode preference when available. Add an explicit Windows camera mode. When a fixed mode is rejected before the first frame, release that attempt and retry once with the device's defaults. Show the fallback and actual received FPS separately. Other errors retain their own diagnostics. Keep the app's camera and Forza controls opt-in.

Verify retry selection and the no-retry failure cases locally. Run the native source entry point with the real C922 and no game output, check fallback, tracked frames and stop/release, then test the direct Windows camera mode. No camera settings, installed program, or game configuration will be changed.

The no-retry cases passed. The two native source runs used the physical C922. The selected 720p60 mode fell back automatically and processed 45/45 frames at 29.6 received fps with 44 valid face poses. Direct Auto mode processed 46 frames at 29.6 received fps by the sample point. Both had zero queue drops and released the camera. Game output stayed off. Evidence is `.tmp/camera-fps/source-camera-fallback.json`.

**AAR.** The exact screenshot error reproduced in the source FFmpeg command. The C922 advertises a different media type from the prior 60 fps trials. Verify format negotiation on the current machine and distinguish the selected mode from what is arriving. Broad retries would obscure genuine device failures, so limit fallback to rejection of the selected format before frames arrive. The reason Windows currently exposes only the two uncompressed formats was not changed or independently isolated.
