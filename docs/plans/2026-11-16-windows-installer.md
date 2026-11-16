# WraithRig Windows installer

**Status** VERIFIED for the local preview installer. The [setup executable](../../dist/WraithRig-Setup-0.1.0-preview.exe) and [SHA-256 sidecar](../../dist/WraithRig-Setup-0.1.0-preview.exe.sha256) passed the isolated install, startup, and uninstall checks. This is separate from the live webcam and game acceptance gates.

Build an unsigned Windows x64 preview installer. Reuse the existing Qt application, CPU landmark model, FFmpeg camera path, and Forza helper. PyInstaller bundles the runtime with the local test asset and model. NSIS builds an installable executable with a per-user default path, a Start menu shortcut, and an uninstaller. Profile data lives under the user's local app data in the installed version. Do not install into the user's normal profile during this task.

Build into the workspace. Test with an isolated install path, suppressed shell and registry integration, a stripped PATH, and no Python source environment. Launch the installed executable and verify native Qt startup, packaged MediaPipe model and sample, the bundled DirectShow-capable FFmpeg, and Forza helper pipe startup and exit. Verify the uninstaller removes shipped files while leaving an unrelated marker. No webcam capture, game input, or standing settings are needed. Retain the installer, SHA-256, and smoke report. Scope the resulting build to local use pending a separate third-party redistribution review.

The installed test used the native Windows Qt platform, produced 478 landmarks and a head pose from the installed sample, enumerated DirectShow support from bundled FFmpeg, and received standby text from the frozen helper. The helper exited cleanly when its pipe closed. The uninstaller left only the unrelated marker. The interactive default-folder shortcut and registry path were intentionally skipped by the test. The JSON report is `.tmp/packaging/smoke-bd0cd516d9be4d5784b86b4f780171ab/installed-smoke.json`.

**AAR.** Isolating the build environment kept an obsolete system Python backport out without changing the host. NSIS needed scoped execution because the sandbox refused its x86 compiler with a DLL relocation error. The frozen app initially loaded an unrelated ICU DLL resolved from PATH, causing a Qt entry-point error. A C++ runtime alignment experiment did not solve it. Removing the foreign ICU binaries made the identical Qt build pass. The build now restricts analysis PATH and filters those foreign outputs. Require a standalone launch from the installed artifact, since successful compilation alone missed this fault.

- [PyInstaller Windows packaging notes](https://pyinstaller.org/en/latest/common-issues-and-pitfalls.html)
- [NSIS scripting reference](https://nsis.sourceforge.io/Docs/Chapter4.html)
- [FFmpeg licensing](https://ffmpeg.org/legal.html)
