# Windows installer build

The local x64 preview bundle includes the Python runtime, PySide6, MediaPipe Face Landmarker, the sample portrait, and a separate FFmpeg executable. The installer defaults to a per-user installation with a Start menu shortcut and uninstall entry. A saved yaw profile lives in the user's local WraithRig data folder and is preserved by uninstall.

## Build prerequisites

1. Stage the preview packages and model as described in the root README. Also fetch the optional sample portrait because it is part of this bundle.
2. Use Python 3.12 x64 and stage PyInstaller 6.22.3 and PySide6 Essentials 6.11.0 in a clean environment under `.tmp/packaging/build-venv`. This avoids packages from the system interpreter.
3. Extract the [portable NSIS 3.11 archive](https://sourceforge.net/projects/nsis/files/NSIS%203/3.11/nsis-3.11.zip/download) to `.tmp/packaging/nsis`. The build also accepts an explicit `-MakeNsis` path.
4. Put the same FFmpeg build on PATH. The reference build uses Gyan FFmpeg 9.0.2 full with its accompanying LICENSE and README.

~~~powershell
uv venv --python python '.tmp\packaging\build-venv'
uv pip install --python '.tmp\packaging\build-venv\Scripts\python.exe' 'pyinstaller==6.22.3' 'PySide6-Essentials==6.11.0'
.\packaging\Build-Windows.ps1
.\packaging\Test-Windows.ps1
~~~

The build writes `dist/WraithRig-Setup-0.1.0-preview.exe` and its SHA-256 file. The test uses NSIS's private layout-only mode to unpack the installer in a scratch path without creating shortcuts, registering uninstall information, or using the normal user-data path. It checks the installed executable with Python and FFmpeg removed from PATH, then runs the generated uninstaller. Live webcam and game checks are separate.

See [third-party notes](THIRD-PARTY.md) before distributing the build.
