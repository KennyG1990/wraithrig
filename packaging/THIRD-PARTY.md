# WraithRig local preview bundle

This build is assembled locally from the reference PC's installed runtime and downloaded Face Landmarker assets. Its third-party redistribution terms have not been cleared for a public release.

- Python 3.12.10, from the [Python release](https://www.python.org/downloads/release/python-31210/).
- PySide6 and Qt, from [Qt for Python](https://doc.qt.io/qtforpython-6/licenses.html). Runtime distribution metadata is retained with the package.
- MediaPipe 0.10.32 and its Face Landmarker bundle, from [Google AI Edge](https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker). The sample portrait is the upstream MediaPipe test fixture.
- NumPy and OpenCV wheels and their dependencies, from the pinned preview environment. Their wheel notices are included.
- FFmpeg is bundled as a separate executable from the locally installed Gyan build. Its accompanying license and readme are included. See [Gyan releases and source](https://www.gyan.dev/ffmpeg/builds/) and [FFmpeg licensing](https://ffmpeg.org/legal.html).
- PyInstaller packages the preview runtime. NSIS packages the Windows installer.
