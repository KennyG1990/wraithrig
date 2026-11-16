"""Paths and process entry points for source and installed WraithRig."""

import ctypes
from ctypes import wintypes
import os
from pathlib import Path
import shutil
import sys


FROZEN = bool(getattr(sys, "frozen", False))
SOURCE = Path(__file__).resolve().parent
ASSETS = SOURCE / ("assets" if FROZEN else ".tmp/camera-fps")
APP_STATE = (Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local") / "WraithRig"
             if FROZEN else SOURCE / ".wraithrig")


def ffmpeg_path():
    if FROZEN:
        bundled = SOURCE / "tools" / "ffmpeg.exe"
        return str(bundled) if bundled.is_file() else None
    return shutil.which("ffmpeg")


def forza_worker_command():
    if FROZEN:
        return sys.executable, ["--forza-worker"]
    return str(Path(sys.executable).with_name("pythonw.exe")), [
        "-X", "utf8", "-B", str(SOURCE / "forza_trial.py"),
    ]


def open_worker_streams():
    """Recover Qt's inherited pipes in a windowed build with no Python stdio."""
    if sys.stdin is not None and sys.stdout is not None:
        return
    import msvcrt

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.GetStdHandle.argtypes = [wintypes.DWORD]
    kernel.GetStdHandle.restype = wintypes.HANDLE
    kernel.GetFileType.argtypes = [wintypes.HANDLE]
    kernel.GetFileType.restype = wintypes.DWORD

    def stream(identifier, mode, flags):
        handle = kernel.GetStdHandle(identifier)
        if not handle or kernel.GetFileType(handle) != 3:
            raise OSError("The input helper requires redirected pipes.")
        fd = msvcrt.open_osfhandle(handle, flags | os.O_BINARY)
        return os.fdopen(fd, mode, encoding="utf-8")

    if sys.stdin is None:
        sys.stdin = stream(-10, "r", os.O_RDONLY)
    if sys.stdout is None:
        sys.stdout = stream(-11, "w", os.O_WRONLY)
