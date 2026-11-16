# Forza Horizon 6 cockpit trial

**Status** PARTIAL. The local trial and fixture checks are complete. The parked cockpit test is pending.

This plan records the original physical-hold trial. The [hands-free follow-up](2026-11-15-forza-hands-free.md) supersedes its activation steps.

Design requirement — Forza Horizon 6. Steam build 26422872 and executable 6.483.970.0 are present. Vendor documentation identifies mouse emulation as an experimental route because Forza has no native head-pose interface. The published WP-01 release gates remain open.

## Scope

Reuse the current live head pose and its loss state. Add a small yaw-only trial that sends standard Windows relative mouse movement for the verified Forza executable, only while it is foreground and the user physically holds the right mouse button. The first observed pose after a new press is neutral. Cap total offset and per-frame movement. Brief tracking loss sends no movement, prolonged loss requires the user to release and press again, and stopping the camera disarms the trial. Do not synthesize button presses, install a virtual device, or write game files or settings. The user handles the game's own controls.

## Acceptance

1. Verify output is disabled by default. With a test sink, verify yaw mapping, recenter on a new press, caps, zero movement during the held pose, and fail-closed behavior on focus loss or expired pose. Confirm the intended executable path and Windows input structure.
2. maintainer parks in Horizon Solo and confirms physical right-button mouse Free Look in a cockpit view. With the preview on, arm the trial, switch to Forza, face forward, and hold right mouse. Small head turns should turn only the in-car view. Let go and confirm no further output. Check that the usual wheel or controller remains usable and that loss does not move the view.
3. Report the simulated mapping check and observed game behavior separately. Any injected input rejected by the game ends this route. The trial remains experimental until maintainer observes it on his installed build. Stop camera or uncheck the trial to undo the active change.

The local run verified the installed executable path, native input structure, rejection of a non-game process, neutral capture, duplicate-frame rejection, caps, and stopping on focus or pose loss. The native Settings action starts unchecked and arming did not send any Windows input. The updated preview was opened with camera and output off. The game was not running when checked. No in-game response has been observed.

**AAR.** Vendor documentation changed the plan from a native head-pose receiver to a separate mouse Free Look trial. Keep it separate from the formal opentrack qualification. Foreground and held-button requirements keep output scoped to a deliberate test. The key remaining uncertainty is whether this installed build accepts ordinary Windows mouse movement for Free Look while using the project’s regular driving input.

- [Beam's Forza test route](https://beam.eyeware.tech/games/forza-horizon-6/)
- [Windows SendInput](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-sendinput)
- [Forza Code of Conduct](https://support.forza.net/hc/en-us/articles/360035563914-Forza-Code-of-Conduct)
