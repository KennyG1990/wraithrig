# Forza Horizon 6 hands-free trial

**Status** PARTIAL. The hands-free helper and its release behavior passed local checks. No live cockpit response or driving input coexistence has been observed.

Forza's mouse Free Look uses a right-button hold. Replace the trial's physical hold requirement with F8 to start or stop, while Forza is focused. Start from the current valid head pose and keep the existing yaw limits. A brief held pose leaves the view steady. Tracking that expires, leaving Forza, or stopping the camera ends the held button. Another F8 press is required to resume.

Run the Windows input sender in a small child process. The child owns only the right-button press it sent. It checks foreground and recent camera updates, and releases on shutdown or if the preview's pipe closes. No game files, in-game settings, driving inputs, or system configuration are changed.

Use a recording sink to test F8 edges, motion caps, button ownership, focus and tracking loss, late input, and watchdog shutdown without touching the desktop mouse. Test startup and shutdown through the native app. A parked cockpit test must still confirm the game responds and the wheel/controller remains usable.

The fixture verified F8 edge handling, a held pose without movement, expiry, focus loss, stale preview heartbeat, and release after a failed send. A separate child with an intercepted input sink recorded one press and one release when its input pipe closed. The real child started and stopped through the native Settings menu without sending game input.

**AAR.** The release checks used an intercepted input sink to exercise failure paths outside the game. A separate sender keeps release handling independent of the UI event loop. The remaining risk is how the installed game handles standard Windows button and movement input during ordinary driving.

On 2026-11-16 maintainer reached the Forza cockpit with a controller. Read-only process checks found two preview windows, zero camera captures, and zero F8 helpers. Both preview processes were subsequently closed. No cockpit response or controller result was observed. Restart one preview, arm the trial, and check F8 while parked before comparing steering, throttle, and brake on a slow pass with tracking off versus on. The normal process check omitted the live processes, and a scoped read against the Windows process provider found them. No app focus or game input was changed by the agent.
