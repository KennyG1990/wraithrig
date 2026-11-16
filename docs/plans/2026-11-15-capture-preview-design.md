# Capture preview

**Goal** Give maintainer a native WraithRig window where he can see the C922 image, see which face geometry was tracked, and check whether tracking is keeping up with the camera.

The Notion UX chapter calls for an optional overlay, a clear camera state, and a distinction between the incoming camera and observed tracking. A still mockup would only show the layout. A browser would add a second camera path and permissions model. Use the installed PySide6 desktop runtime and the named FFmpeg C922 path already measured at both rates.

- The 16:9 preview is the main surface. Start and stop, camera mode, landmarks, and mirror are directly accessible. The camera starts off. A public sample photo exercises the same face pipeline.
- The inspector shows requested and received rates, processed frames, pose frames, and application drops. Display mirroring only affects the picture and its matching overlay. On tracking loss clear the overlay promptly and report the state.
- The camera and MediaPipe CPU inference run outside the Qt event loop. Use a bounded frame queue and share only the latest matching image and result with the renderer. Frames stay in memory.
- Reuse the pinned scratch model environment for this preview. The project launcher sets local paths. No camera setting changes or product installer are part of this change.

## Validate

Render and inspect the desktop layout using the fixture. Verify landmark and mirror controls, a missing fixture/face, and stopped camera state. Exercise the normal Start camera and Stop camera controls on Windows and observe real frame counts and a released device. Keep the earlier full-rate packet and tracking measurements distinct from the UI preview. Acceptance of the user's experience still requires the user to view the live window.
