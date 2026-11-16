"""Isolated verification for the installed Windows executable."""

import json
from pathlib import Path
import subprocess
import time

from PySide6.QtCore import QProcess, Qt
from PySide6.QtWidgets import QApplication

from capture_preview import Window
from wraithrig_runtime import ASSETS, FROZEN, ffmpeg_path, forza_worker_command


def run(output_path):
    if not FROZEN or not (ASSETS / "face_landmarker.task").is_file():
        raise RuntimeError("Smoke checks must run from an installed bundle.")
    app = QApplication([])
    window = Window()
    window.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, True)
    window.show()
    app.processEvents()
    if app.platformName() != "windows" or window.start_button.text() != "Start tracking":
        raise RuntimeError("The native Tracking tab did not start.")
    window.tabs.setCurrentWidget(window.view)
    window.show_sample()
    preview = window.view.preview
    if not preview or not preview.pose or len(preview.landmarks) < 468:
        raise RuntimeError(f"The installed model/sample failed: {window.error.text()}")

    ffmpeg = ffmpeg_path()
    devices = subprocess.run(
        [ffmpeg, "-hide_banner", "-devices"], capture_output=True, text=True,
        creationflags=subprocess.CREATE_NO_WINDOW, timeout=12, check=True,
    )
    if "dshow" not in devices.stdout:
        raise RuntimeError("Bundled FFmpeg has no DirectShow input.")

    helper = QProcess()
    program, arguments = forza_worker_command()
    helper.start(program, arguments)
    try:
        if not helper.waitForStarted(5000):
            raise RuntimeError("The packaged Forza helper could not start.")
        deadline = time.monotonic() + 8
        status = ""
        while time.monotonic() < deadline and not status:
            helper.waitForReadyRead(600)
            status += bytes(helper.readAllStandardOutput()).decode("utf-8")
            if helper.state() == QProcess.ProcessState.NotRunning:
                break
        if not any(msg in status for msg in ("Focus Forza", "Face the camera")):
            raise RuntimeError(f"The packaged helper did not report standby: {status!r}, exit {helper.exitCode()}")
    finally:
        helper.closeWriteChannel()
        if helper.state() != QProcess.ProcessState.NotRunning and not helper.waitForFinished(4000):
            helper.kill()
            helper.waitForFinished(2000)
            raise RuntimeError("The packaged helper did not stop on closed input.")
    if helper.exitCode():
        raise RuntimeError(f"The packaged helper exited with code {helper.exitCode()}.")

    window.close()
    report = {
        "status": "passed", "qt_platform": app.platformName(),
        "sample_landmarks": len(preview.landmarks), "sample_head_pose": preview.pose,
        "bundled_ffmpeg_directshow": True, "forza_helper_stdout": status.strip(),
        "forza_helper_eof_exit": helper.exitCode(), "camera_or_game_input": False,
    }
    Path(output_path).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return 0
