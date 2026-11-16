"""Hands-free cockpit look for Forza Horizon 6 on Windows."""

import ctypes
from ctypes import wintypes
import json
import math
import os
from pathlib import Path
import sys
import threading
import time
from yaw_profile import DEFAULT, MAX_STEP, YawProfile, relative_yaw


def _steam_install():
    """Use a configured location or a single matching Steam installation."""
    configured = os.environ.get("FORZA_EXE")
    if configured:
        return Path(configured)
    libraries = []
    if os.environ.get("STEAM_LIBRARY"):
        libraries.append(Path(os.environ["STEAM_LIBRARY"]))
    elif os.name == "nt":
        if os.environ.get("ProgramFiles(x86)"):
            libraries.append(Path(os.environ["ProgramFiles(x86)"]) / "Steam")
        libraries.extend(Path(d + ":/SteamLibrary") for d in "CDEFGHIJKLMNOPQRSTUVWXYZ")
    matches = [root / "steamapps" / "common" / "ForzaHorizon6" / "forzahorizon6.exe" for root in libraries]
    installed = [p for p in matches if p.is_file()]
    if len(installed) != 1:
        raise SystemExit("Specify FORZA_EXE to select a game installation.")
    return installed[0]


VK_RBUTTON = 0x02
VK_F8 = 0x77
MOUSEEVENTF_MOVE = 0x0001
MOUSEEVENTF_RIGHTDOWN = 0x0008
MOUSEEVENTF_RIGHTUP = 0x0010
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
MAX_HEARTBEAT_AGE = 0.35


def camera_yaw(matrix):
    # The camera faces the player, so camera-right is the player's left.
    return math.degrees(math.atan2(-matrix[0][2], matrix[2][2]))


class YawMotion:
    """Map new observed head yaw to bounded relative mouse movement."""

    def __init__(self, neutral, timestamp, profile=DEFAULT):
        self.neutral = neutral
        self.position = 0
        self.last_timestamp = timestamp
        self.profile = profile
        self.filtered = 0.0

    def update(self, yaw, timestamp):
        if timestamp <= self.last_timestamp:
            return 0
        dt = timestamp - self.last_timestamp
        self.last_timestamp = timestamp
        target = self.profile.target(relative_yaw(yaw, self.neutral))
        smoothing = self.profile.smoothing_ms
        weight = -math.expm1(-1000 * dt / smoothing) if smoothing else 1.0
        self.filtered += weight * (target - self.filtered)
        movement = max(-MAX_STEP, min(MAX_STEP, round(self.filtered) - self.position))
        self.position += movement
        return movement


class FreeLook:
    def __init__(self, mouse, key_down=False):
        self.mouse = mouse
        self.key_down = key_down
        self.window = None
        self.motion = None

    def stop(self):
        self.motion = None
        if self.window is not None:
            if not self.mouse.release():
                return False
            self.window = None
        return True

    def update(self, window, key_down, sample, now):
        pressed = key_down and not self.key_down
        self.key_down = key_down
        stamp = sample.get("sent")
        fresh = isinstance(stamp, (int, float)) and 0 <= now - stamp <= MAX_HEARTBEAT_AGE
        state = sample.get("state") if fresh else "lost"
        yaw = sample.get("yaw")
        frame = sample.get("frame")
        if state == "observed" and (
            not isinstance(yaw, (int, float)) or not math.isfinite(yaw)
            or not isinstance(frame, (int, float)) or not 0 <= now - frame <= 0.25
        ):
            state = "lost"

        if self.window is not None:
            if self.motion is None or pressed or window != self.window or state not in ("observed", "held"):
                return "F8 to resume" if self.stop() else "Releasing Free Look…"
            if state == "held":
                return "Pose held · view steady"
            dx = self.motion.update(yaw, frame)
            if dx and not self.mouse.move(window, dx):
                return "Input stopped · F8 to retry" if self.stop() else "Releasing Free Look…"
            return "Cockpit look active · F8 to stop"

        if window is None:
            return "Focus Forza Horizon 6"
        if state != "observed":
            return "Face the camera before pressing F8"
        if pressed:
            try:
                profile = YawProfile.from_payload(sample["profile"]) if "profile" in sample else DEFAULT
            except ValueError:
                return "Invalid response profile"
            if not self.mouse.begin(window):
                return "Could not start Free Look · release right mouse and retry F8"
            self.window = window
            self.motion = YawMotion(yaw, frame, profile)
            return "Cockpit look active · F8 to stop"
        return "Face forward and press F8"


class _MouseInput(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG), ("dy", wintypes.LONG), ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD), ("dwExtraInfo", ctypes.c_size_t),
    ]


class _InputPayload(ctypes.Union):
    # The mouse member is at least as large and aligned as the other INPUT members.
    _fields_ = [("mouse", _MouseInput)]


class _Input(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("payload", _InputPayload)]


class ForzaMouse:
    def __init__(self, executable):
        self.executable = os.path.normcase(str(executable.resolve(strict=True)))
        self.user = ctypes.WinDLL("user32", use_last_error=True)
        self.kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        self.user.GetForegroundWindow.argtypes = []
        self.user.GetForegroundWindow.restype = wintypes.HWND
        self.user.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
        self.user.GetWindowThreadProcessId.restype = wintypes.DWORD
        self.user.GetAsyncKeyState.argtypes = [ctypes.c_int]
        self.user.GetAsyncKeyState.restype = ctypes.c_short
        self.user.SendInput.argtypes = [wintypes.UINT, ctypes.POINTER(_Input), ctypes.c_int]
        self.user.SendInput.restype = wintypes.UINT
        self.kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        self.kernel.OpenProcess.restype = wintypes.HANDLE
        self.kernel.QueryFullProcessImageNameW.argtypes = [
            wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR, ctypes.POINTER(wintypes.DWORD),
        ]
        self.kernel.QueryFullProcessImageNameW.restype = wintypes.BOOL
        self.kernel.CloseHandle.argtypes = [wintypes.HANDLE]
        self.kernel.CloseHandle.restype = wintypes.BOOL
        self.last_window = None
        self.last_match = False

    def target_window(self):
        window = self.user.GetForegroundWindow()
        if not window:
            return None
        pid = wintypes.DWORD()
        if not self.user.GetWindowThreadProcessId(window, ctypes.byref(pid)):
            return None
        key = (window, pid.value)
        if self.last_window != key:
            self.last_window = key
            self.last_match = self.is_game_process(pid.value)
        return window if self.last_match else None

    def is_game_process(self, pid):
        handle = self.kernel.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
        if not handle:
            return False
        try:
            name = ctypes.create_unicode_buffer(32768)
            size = wintypes.DWORD(len(name))
            return bool(self.kernel.QueryFullProcessImageNameW(handle, 0, name, ctypes.byref(size))) and (
                os.path.normcase(name.value) == self.executable
            )
        finally:
            self.kernel.CloseHandle(handle)

    def down(self, button):
        return bool(self.user.GetAsyncKeyState(button) & 0x8000)

    def send(self, flag, dx=0):
        event = _Input(0, _InputPayload(_MouseInput(dx, 0, 0, flag, 0, 0)))
        return self.user.SendInput(1, ctypes.byref(event), ctypes.sizeof(event)) == 1

    def begin(self, window):
        return bool(window and self.target_window() == window and not self.down(VK_RBUTTON)
                    and self.send(MOUSEEVENTF_RIGHTDOWN))

    def move(self, window, dx):
        return bool(dx and window and self.target_window() == window and self.send(MOUSEEVENTF_MOVE, dx))

    def release(self):
        # Release a button this sender owns even if focus just moved away.
        return self.send(MOUSEEVENTF_RIGHTUP)


def run_worker():
    mouse = ForzaMouse(_steam_install())
    look = FreeLook(mouse, key_down=mouse.down(VK_F8))
    closed = threading.Event()
    latest = {}
    lock = threading.Lock()

    def read_requests():
        nonlocal latest
        try:
            for line in sys.stdin:
                request = json.loads(line)
                if not isinstance(request, dict):
                    raise ValueError("Invalid preview message.")
                with lock:
                    latest = request
        finally:
            closed.set()

    reader = threading.Thread(target=read_requests, daemon=True)
    reader.start()
    previous = ""
    try:
        while not closed.is_set():
            with lock:
                sample = latest
            status = look.update(mouse.target_window(), mouse.down(VK_F8), sample, time.monotonic())
            if status != previous:
                print(status, flush=True)
                previous = status
            closed.wait(0.012)
    finally:
        deadline = time.monotonic() + 0.4
        while not look.stop():
            if time.monotonic() >= deadline:
                return 2
            time.sleep(0.02)
    return 0


if __name__ == "__main__":
    raise SystemExit(run_worker())
