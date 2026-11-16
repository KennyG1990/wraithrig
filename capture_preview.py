"""Local WraithRig camera and face-tracking preview."""

import json
import queue
import subprocess
import tempfile
import threading
import time
from collections import deque
from dataclasses import dataclass, replace

import cv2
import mediapipe as mp
import numpy as np
from mediapipe.tasks.python import BaseOptions, vision
from PySide6.QtCore import QPointF, QProcess, QRectF, Qt, QThread, QTimer, QUrl, Signal
from PySide6.QtGui import (
    QColor, QDesktopServices, QFont, QImage, QPainter, QPainterPath, QPen, QRadialGradient,
    QTransform,
)
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QDialog, QFrame, QGridLayout, QHBoxLayout,
    QLabel, QMenu, QPushButton, QSizePolicy, QTabWidget, QToolButton, QVBoxLayout, QWidget,
)
from forza_trial import FORZA_EXE, camera_yaw
from partial_face import PartialFaceTracker, PartialPose, PointTracking
from tracking_dashboard import TrackingDashboard
from tracking_diagnostics import DiagnosticFrame, LossRecorder, assess_pose
from wraithrig_runtime import APP_STATE, ASSETS, ffmpeg_path, forza_worker_command
from yaw_profile import relative_yaw

PROFILE = APP_STATE / "forza-yaw-profile.json"
LOSS_SESSIONS = APP_STATE / "tracking-diagnostics"
DEVICE = "c922 Pro Stream Webcam"
MODES = {"720p · 60 fps": (1280, 720, 60), "1080p · 30 fps": (1920, 1080, 30),
         "Auto · Windows camera": None}
WIDTH, HEIGHT = 640, 360
CONTOURS = vision.FaceLandmarksConnections.FACE_LANDMARKS_CONTOURS
POSE_HOLD_SECONDS = 0.75
POSE_FRESH_SECONDS = 0.25


def detector(mode):
    return vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
        base_options=BaseOptions(model_asset_buffer=(ASSETS / "face_landmarker.task").read_bytes()),
        running_mode=mode,
        output_facial_transformation_matrixes=True,
    ))


@dataclass(frozen=True)
class HeadPose:
    matrix: tuple
    timestamp: float

    @property
    def camera_depth(self):
        # The face geometry camera looks down its negative Z axis.
        depth = -self.matrix[2][3]
        return depth if np.isfinite(depth) and depth > 0 else None


@dataclass(frozen=True)
class Preview:
    image: QImage | None
    landmarks: tuple
    observed_pose: HeadPose | None
    timestamp: float
    last_pose: HeadPose | None
    issue: str | None = None
    partial: PartialPose | None = None
    last_estimate: HeadPose | None = None
    point_tracking: PointTracking | None = None

    @property
    def pose(self):
        return self.observed_pose is not None


def pose_for_preview(preview, now, *, use_partial=True):
    if preview is None or preview.last_pose is None:
        return "lost", None
    last_pose = preview.last_pose
    if preview.pose and now - preview.timestamp <= POSE_FRESH_SECONDS:
        return "observed", last_pose
    if use_partial and preview.last_estimate:
        estimate_age = now - preview.last_estimate.timestamp
        if preview.partial is not None and estimate_age <= POSE_FRESH_SECONDS:
            return "partial", preview.last_estimate
        if estimate_age <= POSE_HOLD_SECONDS:
            return "held", preview.last_estimate
    if now - last_pose.timestamp <= POSE_HOLD_SECONDS:
        return "held", last_pose
    return "lost", None


def make_preview(frame, result, timestamp, last_pose=None, show_image=True):
    has_face = bool(result.face_landmarks)
    image = None
    landmarks = ()
    if show_image:
        height, width, _ = frame.shape
        image = QImage(frame.data, width, height, int(frame.strides[0]), QImage.Format.Format_RGB888).copy()
        if has_face:
            landmarks = tuple((p.x, p.y) for p in result.face_landmarks[0])
    matrix, issue = assess_pose(result)
    pose = None
    if matrix is not None:
        pose = HeadPose(tuple(tuple(float(value) for value in row) for row in matrix), timestamp)
    return Preview(image, landmarks, pose, timestamp, pose or last_pose, issue)


class Camera(QThread):
    failed = Signal(str)
    fallback = Signal()

    def __init__(self, mode, parent, show_image=False):
        super().__init__(parent)
        self.mode = mode
        self.stop_event = threading.Event()
        self.show_image = threading.Event()
        if show_image:
            self.show_image.set()
        self.lock = threading.Lock()
        self.process = None
        self.latest = None
        self.diagnostics = None
        self.arrivals = deque(maxlen=120)
        self.received = self.processed = self.poses = self.dropped = 0

    def read(self):
        with self.lock:
            arrivals = tuple(self.arrivals)
            return self.latest, arrivals, self.received, self.processed, self.poses, self.dropped

    def set_diagnostics(self, recorder):
        with self.lock:
            self.diagnostics = recorder

    def record_frame(self, frame_id, now, model_time, frame, result, issue, mode,
                     exception=None, partial=None, point_tracking=None):
        with self.lock:
            recorder = self.diagnostics
            if recorder is None:
                return
            counters = {
                "received": self.received, "processed": self.processed,
                "valid_poses": self.poses, "queue_drops": self.dropped,
            }
        recorder.observe(DiagnosticFrame(
            frame_id, now, model_time, frame, result, issue,
            {"device": DEVICE, "requested_width_height_rate": self.mode,
             "using_windows_format": mode is None},
            counters, exception, partial, point_tracking,
        ))

    def stop(self):
        self.stop_event.set()
        with self.lock:
            if self.process is not None and self.process.poll() is None:
                self.process.kill()

    def run(self):
        try:
            with detector(vision.RunningMode.VIDEO) as model:
                self.stream(model)
        except Exception as error:
            if not self.stop_event.is_set():
                self.failed.emit(str(error))

    def stream(self, model):
        try:
            self.stream_format(model, self.mode)
        except CameraModeRejected:
            if not self.stop_event.is_set():
                self.fallback.emit()
                self.stream_format(model, None)

    def stream_format(self, model, mode):
        ffmpeg = ffmpeg_path()
        if not ffmpeg:
            raise RuntimeError("FFmpeg is required to open the C922.")
        cmd = [
            ffmpeg, "-hide_banner", "-nostdin", "-v", "error",
            "-f", "dshow", "-rtbufsize", "64M",
        ]
        if mode is not None:
            width, height, rate = mode
            cmd.extend(("-vcodec", "mjpeg", "-video_size", f"{width}x{height}", "-framerate", str(rate)))
        cmd.extend((
            "-i", f"video={DEVICE}", "-map", "0:v:0", "-an",
            "-vf", f"scale={WIDTH}:{HEIGHT}:flags=fast_bilinear",
            "-pix_fmt", "rgb24", "-c:v", "rawvideo", "-threads:v", "1",
            "-fps_mode", "passthrough", "-f", "rawvideo", "pipe:1",
        ))
        frames = queue.Queue(maxsize=3)
        ended = threading.Event()
        errors = []
        with tempfile.TemporaryFile() as log:
            with self.lock:
                if self.stop_event.is_set():
                    return
                process = subprocess.Popen(
                    cmd, stdout=subprocess.PIPE, stderr=log, creationflags=subprocess.CREATE_NO_WINDOW
                )
                self.process = process

            def receive():
                try:
                    while not self.stop_event.is_set():
                        frame = np.empty((HEIGHT, WIDTH, 3), dtype=np.uint8)
                        count = process.stdout.readinto(memoryview(frame).cast("B"))
                        if count == 0:
                            break
                        if count != frame.nbytes:
                            raise RuntimeError("Camera stream ended in the middle of a frame.")
                        now = time.monotonic()
                        with self.lock:
                            self.received += 1
                            self.arrivals.append(now)
                            try:
                                frames.put_nowait((frame, now, self.received))
                            except queue.Full:
                                self.dropped += 1
                except Exception as error:
                    errors.append(str(error))
                finally:
                    ended.set()

            reader = threading.Thread(target=receive, daemon=True)
            reader.start()
            timestamp_ms = -1
            last_pose = None
            last_estimate = None
            partial_tracker = PartialFaceTracker()
            try:
                while not self.stop_event.is_set() and (not ended.is_set() or not frames.empty()):
                    try:
                        frame, now, frame_id = frames.get(timeout=0.2)
                    except queue.Empty:
                        continue
                    timestamp_ms = max(timestamp_ms + 1, int(now * 1000))
                    image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame)
                    try:
                        result = model.detect_for_video(image, timestamp_ms)
                    except Exception as error:
                        self.record_frame(frame_id, now, timestamp_ms, frame, None, "inference_error", mode,
                                          f"{type(error).__name__}: {error}"[:1000])
                        raise
                    preview = make_preview(frame, result, now, last_pose, self.show_image.is_set())
                    last_pose = preview.last_pose
                    if preview.observed_pose is not None:
                        partial_tracker.observe(frame, result.face_landmarks[0], last_pose.matrix, now, frame_id)
                        last_estimate = None
                    else:
                        partial = partial_tracker.estimate(frame, now)
                        if partial is not None:
                            matrix = tuple(map(tuple, partial.matrix.tolist()))
                            last_estimate = HeadPose(matrix, now)
                        preview = replace(preview, partial=partial, last_estimate=last_estimate,
                                          point_tracking=partial_tracker.tracking)
                    with self.lock:
                        self.latest = preview
                        self.processed += 1
                        self.poses += preview.pose
                    self.record_frame(frame_id, now, timestamp_ms, frame, result, preview.issue, mode,
                                      partial=preview.partial, point_tracking=preview.point_tracking)
                if not self.stop_event.is_set():
                    process.wait(timeout=3)
                    log.seek(0)
                    detail = log.read().decode(errors="replace").strip()
                    if mode is not None and not self.received and "Could not set video options" in detail:
                        raise CameraModeRejected(detail)
                    raise RuntimeError(detail or (errors[0] if errors else "The C922 stream ended."))
            finally:
                with self.lock:
                    if process.poll() is None:
                        process.kill()
                    self.process = None
                process.wait(timeout=5)
                reader.join(timeout=5)
                process.stdout.close()


class CameraModeRejected(RuntimeError):
    pass


class Viewfinder(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(510, 310)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.preview = None
        self.landmarks = True
        self.mirror = True
        self.fresh = True
        self.prompt = "Camera is off"

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.fillRect(self.rect(), QColor("#090e14"))
        if self.preview is None or self.preview.image is None:
            painter.setPen(QColor("#94a4b7"))
            painter.setFont(QFont("Segoe UI", 15))
            painter.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, self.prompt)
            return
        image = self.preview.image
        scale = min(self.width() / image.width(), self.height() / image.height())
        width, height = image.width() * scale, image.height() * scale
        left, top = (self.width() - width) / 2, (self.height() - height) / 2
        rect = QRectF(left, top, width, height)
        painter.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        painter.save()
        if self.mirror:
            painter.translate(self.width(), 0)
            painter.scale(-1, 1)
        painter.drawImage(rect, image)
        painter.restore()
        if not self.landmarks or not self.fresh:
            return
        if self.preview.point_tracking is not None:
            tracked, lost = [], []
            for sample in self.preview.point_tracking.points:
                x, y = sample.last_xy
                point = QPointF(left + (1 - x if self.mirror else x) * width, top + y * height)
                (tracked if sample.state == "tracked" else lost).append(point)
            painter.setPen(QPen(QColor("#ff7884"), 2))
            for point in lost:
                painter.drawEllipse(point, 2.8, 2.8)
            pen = QPen(QColor("#a7ffdb"), 4)
            pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            painter.setPen(pen)
            if tracked:
                painter.drawPoints(tracked)
            return
        if not self.preview.landmarks:
            return
        points = [
            QPointF(left + (1 - x if self.mirror else x) * width, top + y * height)
            for x, y in self.preview.landmarks
        ]
        for color, weight in (("#102125", 3.2), ("#a7ffdb", 1.4)):
            painter.setPen(QPen(QColor(color), weight))
            for edge in CONTOURS:
                painter.drawLine(points[edge.start], points[edge.end])
        painter.setPen(QPen(QColor("#e0ffef"), 2.1))
        painter.drawPoints(points)


class HeadOrientation(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedHeight(90)
        self.pose = None
        self.state = "lost"
        self.face_scale = 1.0

    def show_pose(self, state, pose, face_scale=1.0):
        if self.state != state or self.pose is not pose or self.face_scale != face_scale:
            self.state = state
            self.pose = pose
            self.face_scale = face_scale
            self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        center = QPointF(self.width() / 2, self.height() / 2)
        painter.setPen(QPen(QColor("#3b4d60"), 1))
        painter.drawEllipse(center, 34, 34)
        painter.translate(center)
        painter.scale(self.face_scale, self.face_scale)
        painter.translate(-center)

        if self.pose is None:
            rotation = np.eye(3)
            edge, light, shadow = "#637589", "#3c4d60", "#263340"
        else:
            basis = np.asarray(self.pose.matrix)[:3, :3]
            rotation = basis / np.linalg.norm(basis, axis=0)
            if self.state in ("partial", "held"):
                edge, light, shadow = "#ffd09c", "#9c693b", "#493527"
            else:
                edge, light, shadow = "#a7ffdb", "#3f8c83", "#244943"

        def project(x, y, z):
            screen_x, screen_y = rotation[:2] @ (x, y, z)
            return center + QPointF(float(screen_x), -float(screen_y))

        # Orthographic silhouette of a rotated ellipsoid, with Z pointing toward the camera.
        radii = np.array((21.0, 29.0, 17.0))
        horizontal = rotation[0] * radii
        vertical = -rotation[1] * radii
        width = float(np.linalg.norm(horizontal))
        shear = float(horizontal @ vertical) / width
        height = max(0.0, float(vertical @ vertical) - shear * shear) ** 0.5
        ellipse = QPainterPath()
        ellipse.addEllipse(QRectF(-1, -1, 2, 2))
        silhouette = QTransform(width, shear, 0, height, center.x(), center.y()).map(ellipse)
        fill = QRadialGradient(center + QPointF(-6, -15), 47)
        fill.setColorAt(0, QColor(light))
        fill.setColorAt(1, QColor(shadow))
        painter.setPen(QPen(QColor(edge), 1.35))
        painter.setBrush(fill)
        painter.drawPath(silhouette)

        painter.setClipPath(silhouette)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        pen = QPen(QColor(edge), 1.65)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        painter.setPen(pen)

        def visible(x, y, z):
            surface_normal = np.asarray((x, y, z)) / (radii * radii)
            return rotation[2] @ surface_normal > 0

        for side in (-1, 1):
            if visible(side * 9, 6, 15):
                painter.drawLine(project(side * 6, 6, 16), project(side * 12, 6, 13))
        if visible(0, 0, 17):
            nose = QPainterPath(project(0, 4, 18))
            nose.lineTo(project(0, -2, 23))
            nose.lineTo(project(-2.5, -4, 17))
            painter.drawPath(nose)
        if visible(0, -11, 16):
            mouth = QPainterPath(project(-5.5, -11, 15))
            mouth.quadTo(project(0, -14, 16), project(5.5, -11, 15))
            painter.drawPath(mouth)


STYLE = """
QWidget { background: #121a24; color: #e9f0fa; font: 14px 'Segoe UI'; }
QLabel#brand { font-size: 27px; font-weight: 700; color: #f5f8ff; }
QLabel#section { font-size: 17px; font-weight: 650; }
QLabel#quiet, QLabel[role="quiet"] { color: #a1b1c3; }
QLabel#mode { color: #b3c3d6; font-weight: 600; }
QLabel#rate { font-size: 43px; font-weight: 720; color: #b2ffdb; }
QLabel#status { color: #c8fbe6; font-weight: 600; }
QLabel#error { color: #ffc2a9; }
QFrame#panel { background: #192431; border: 1px solid #2b3c4e; border-radius: 12px; }
QFrame#panel QLabel, QFrame#panel QCheckBox, QFrame#controls QCheckBox { background: transparent; }
QFrame#rule { background: #304154; max-height: 1px; min-height: 1px; }
QPushButton, QComboBox, QToolButton {
    background: #263446; color: #edf5ff; border: 1px solid #3d5369;
    border-radius: 7px; min-height: 29px; padding: 4px 12px;
}
QPushButton:hover, QComboBox:hover, QToolButton:hover { background: #32455a; }
QPushButton:focus, QComboBox:focus, QCheckBox:focus, QToolButton:focus { border: 1px solid #a5ffdb; }
QMenu { background: #1b2735; border: 1px solid #405469; padding: 5px; }
QMenu::item { padding: 8px 22px 8px 11px; }
QMenu::item:selected { background: #354a5e; }
QMenu::item:disabled { color: #8193a6; }
QTabWidget::pane { border: 0; }
QTabBar::tab { background: #1a2734; color: #a5b8cb; padding: 9px 17px; margin-right: 3px; }
QTabBar::tab:selected { background: #2b3c4e; color: #d6ffed; border-bottom: 2px solid #aaf2d1; }
QSpinBox, QDoubleSpinBox {
    background: #263446; color: #edf5ff; border: 1px solid #3d5369;
    border-radius: 6px; padding: 5px 8px; min-height: 23px;
}
QPushButton#primary { background: #aaf2d1; border-color: #aaf2d1; color: #0b271e; font-weight: 700; }
QPushButton#primary:hover { background: #c6ffe4; }
QPushButton:disabled, QComboBox:disabled { color: #8394a5; background: #202b39; }
QCheckBox { spacing: 6px; padding: 3px; }
"""


def label(text, name=""):
    item = QLabel(text)
    item.setObjectName(name)
    return item


class Window(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("WraithRig | Tracking")
        self.resize(1136, 740)
        self.setMinimumSize(920, 615)
        self.setStyleSheet(STYLE)
        self.camera = None
        self.closing = False
        self.problem = ""
        self.opened_at = 0.0
        self.control_process = None
        self.control_started = 0.0
        self.performance_dialog = None
        self.forza_process = None
        self.loss_recorder = None
        self.preview_center = None
        self.current_yaw = None
        self.depth_center = None
        self.dashboard = TrackingDashboard(PROFILE)
        self.dashboard.center.clicked.connect(self.center_preview)
        self.dashboard.center.setToolTip("Set your current head turn and distance as the preview center.")
        self.view = Viewfinder()
        self.tabs = QTabWidget()
        self.tabs.addTab(self.dashboard, "Tracking")
        self.tabs.addTab(self.view, "Camera preview")
        self.start_button = QPushButton("Start tracking")
        self.start_button.setObjectName("primary")
        self.start_button.clicked.connect(self.toggle_camera)
        self.sample_button = QPushButton("Try sample")
        self.sample_button.clicked.connect(self.show_sample)
        self.mode = QComboBox()
        self.mode.addItems(MODES)
        self.mode.setAccessibleName("Camera format")
        self.overlay = QCheckBox("Landmarks")
        self.overlay.setChecked(True)
        self.overlay.setToolTip("During loss, green dots are matched. Red rings mark each lost point's last confirmed position.")
        self.overlay.toggled.connect(self.show_landmarks)
        self.mirror = QCheckBox("Mirror")
        self.mirror.setChecked(True)
        self.mirror.toggled.connect(self.show_mirror)

        self.status = label("Camera off", "status")
        self.forza_status = label("", "quiet")
        self.forza_status.setWordWrap(True)
        self.forza_status.hide()
        self.loss_status = label("", "quiet")
        self.loss_status.setWordWrap(True)
        self.loss_status.hide()
        self.orientation = HeadOrientation()
        self.rate = label("—", "rate")
        self.target = label("", "quiet")
        self.target.setWordWrap(True)
        self.mode.currentTextChanged.connect(self.set_target)
        self.set_target()
        self.values = {}
        self.error = label("", "error")
        self.error.setWordWrap(True)
        self.error.hide()

        self.settings = QToolButton()
        self.settings.setText("Settings")
        self.settings.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self.settings_menu = QMenu(self.settings)
        self.settings_menu.addAction("Performance", self.show_performance)
        self.settings_menu.addSeparator()
        self.settings_menu.addAction("Windows Camera settings", self.open_windows_camera)
        self.controls_action = self.settings_menu.addAction("C922 camera controls", self.open_camera_controls)
        self.controls_action.setToolTip("Stop the preview to open the camera driver controls.")
        self.settings_menu.addSeparator()
        self.loss_action = self.settings_menu.addAction("Record tracking losses")
        self.loss_action.setCheckable(True)
        self.loss_action.setToolTip("Save failed camera frames and tracking data locally.")
        self.loss_action.toggled.connect(self.set_loss_capture)
        self.settings_menu.addAction("Open tracking diagnostics", self.open_loss_diagnostics)
        self.settings_menu.addSeparator()
        self.forza_action = self.settings_menu.addAction("Forza Horizon 6 trial")
        self.forza_action.setCheckable(True)
        self.forza_action.toggled.connect(self.set_forza_trial)
        self.forza_checkbox = QCheckBox("Forza output")
        self.forza_checkbox.toggled.connect(self.forza_action.setChecked)
        self.forza_action.toggled.connect(lambda _checked: self.forza_checkbox.setChecked(
            self.forza_action.isChecked()
        ))
        self.settings_menu.aboutToShow.connect(self.update_settings_actions)
        self.settings.setMenu(self.settings_menu)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(24, 20, 24, 16)
        outer.setSpacing(14)
        title = QHBoxLayout()
        title.addWidget(label("WraithRig", "brand"))
        title.addSpacing(10)
        title.addWidget(label("Offline Motion Studio", "mode"))
        title.addStretch()
        title.addWidget(label("On this PC", "quiet"))
        title.addSpacing(8)
        title.addWidget(self.settings)
        outer.addLayout(title)

        body = QHBoxLayout()
        body.setSpacing(14)
        body.addWidget(self.tabs, 1)
        panel = QFrame()
        panel.setObjectName("panel")
        panel.setFixedWidth(238)
        stats = QVBoxLayout(panel)
        stats.setContentsMargins(17, 17, 17, 16)
        stats.setSpacing(10)
        stats.addWidget(label("Tracking status", "section"))
        stats.addWidget(self.status)
        stats.addWidget(self.forza_checkbox)
        stats.addWidget(self.forza_status)
        stats.addWidget(self.loss_status)
        stats.addSpacing(7)
        stats.addWidget(label("Received rate", "quiet"))
        stats.addWidget(self.rate)
        stats.addWidget(self.target)
        stats.addSpacing(8)
        rule = QFrame()
        rule.setObjectName("rule")
        stats.addWidget(rule)
        measurements = QGridLayout()
        measurements.setVerticalSpacing(12)
        for row, title_text in enumerate(("Received", "Processed", "With face pose", "Dropped")):
            measurements.addWidget(label(title_text, "quiet"), row, 0)
            value = label("—")
            value.setAlignment(Qt.AlignmentFlag.AlignRight)
            measurements.addWidget(value, row, 1)
            self.values[title_text] = value
        point_label = label("Points tracked", "quiet")
        self.point_value = label("—")
        self.point_value.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.point_value.setAccessibleName("Face tracking points matched")
        help_text = "During a face loss, this is the share of original tracking points that match the current frame."
        point_label.setToolTip(help_text)
        self.point_value.setToolTip(help_text)
        point_row = measurements.rowCount()
        measurements.addWidget(point_label, point_row, 0)
        measurements.addWidget(self.point_value, point_row, 1)
        stats.addLayout(measurements)
        stats.addStretch()
        stats.addWidget(label("Head orientation", "quiet"))
        stats.addWidget(self.orientation)
        distance_row = QHBoxLayout()
        distance_label = label("Camera distance", "quiet")
        self.distance_value = label("—")
        self.distance_value.setAccessibleName("Relative camera distance")
        tooltip = "Estimated depth relative to your centered position. Use Center preview on the Tracking tab to reset it."
        distance_label.setToolTip(tooltip)
        self.distance_value.setToolTip(tooltip)
        distance_row.addWidget(distance_label)
        distance_row.addStretch()
        distance_row.addWidget(self.distance_value)
        stats.addLayout(distance_row)
        body.addWidget(panel)
        outer.addLayout(body, 1)

        controls = QFrame()
        controls.setObjectName("controls")
        toolbar = QHBoxLayout(controls)
        toolbar.setContentsMargins(0, 0, 0, 0)
        toolbar.setSpacing(8)
        toolbar.addWidget(self.start_button)
        toolbar.addWidget(self.sample_button)
        toolbar.addSpacing(6)
        toolbar.addWidget(self.mode)
        toolbar.addStretch()
        toolbar.addWidget(self.overlay)
        toolbar.addWidget(self.mirror)
        outer.addWidget(controls)
        outer.addWidget(self.error)
        self.tabs.currentChanged.connect(self.preview_tab_changed)
        self.preview_tab_changed(self.tabs.currentIndex())

        self.timer = QTimer(self, interval=16)
        self.timer.setTimerType(Qt.TimerType.PreciseTimer)
        self.timer.timeout.connect(self.refresh)
        self.timer.start()

    def preview_tab_changed(self, index):
        showing = self.tabs.widget(index) is self.view
        for control in (self.sample_button, self.overlay, self.mirror):
            control.setVisible(showing)
        if self.camera:
            if showing:
                self.view.prompt = "Waiting for a camera image…"
                self.camera.show_image.set()
            else:
                self.camera.show_image.clear()
            self.view.preview = None
            self.view.update()

    def center_preview(self):
        if self.current_yaw is not None:
            self.preview_center = self.current_yaw
            pose = self.orientation.pose
            self.depth_center = pose.camera_depth
            self.update_pose_preview("observed", pose)

    def update_pose_preview(self, state, pose):
        yaw = camera_yaw(pose.matrix) if pose else None
        self.current_yaw = yaw if state == "observed" else None
        self.dashboard.center.setEnabled(self.current_yaw is not None)
        if self.preview_center is None and self.current_yaw is not None:
            self.preview_center = self.current_yaw
        angle = relative_yaw(yaw, self.preview_center) if yaw is not None and self.preview_center is not None else None
        self.dashboard.chart.set_input(angle, held=state in ("partial", "held"))

        depth = pose.camera_depth if pose else None
        if self.depth_center is None and state == "observed":
            self.depth_center = depth
        scale = 1.0
        distance = "—"
        if depth is not None and self.depth_center is not None:
            scale = max(0.72, min(1.12, self.depth_center / depth))
            change = round(100 * (depth / self.depth_center - 1))
            if change:
                direction = "farther" if change > 0 else "closer"
                distance = f"{abs(change)}% {direction}"
            else:
                distance = "Centered"
        self.distance_value.setText(distance)
        self.orientation.show_pose(state, pose, scale)

    def update_settings_actions(self):
        self.controls_action.setEnabled(self.camera is None and self.control_process is None)

    def set_loss_capture(self, enabled):
        if not enabled:
            if self.camera:
                self.camera.set_diagnostics(None)
            if self.loss_recorder:
                self.loss_recorder.stop()
            return
        if self.loss_recorder and not self.loss_recorder.done.is_set():
            self.loss_action.setChecked(False)
            self.show_error("Wait for the previous diagnostic session to finish saving.")
            return
        try:
            self.loss_recorder = LossRecorder(LOSS_SESSIONS, mp.__version__)
        except OSError as error:
            self.loss_action.setChecked(False)
            self.show_error(f"Could not open the local diagnostics folder. {error}")
            return
        if self.camera:
            self.camera.set_diagnostics(self.loss_recorder)
        self.loss_status.setText("Loss capture on · 0 saved")
        self.loss_status.setToolTip(str(self.loss_recorder.folder))
        self.loss_status.show()

    def open_loss_diagnostics(self):
        path = self.loss_recorder.folder if self.loss_recorder else LOSS_SESSIONS
        if not path.is_dir() or not QDesktopServices.openUrl(QUrl.fromLocalFile(str(path))):
            self.show_error("No tracking diagnostics folder could be opened.")

    def refresh_loss_capture(self):
        if not self.loss_recorder:
            return
        accepting, queued, written, reason = self.loss_recorder.status()
        done = self.loss_recorder.done.is_set()
        if not accepting and self.loss_action.isChecked():
            self.loss_action.setChecked(False)
        if accepting:
            message = f"Loss capture on · {written} saved"
        elif not done:
            message = f"Saving loss frames · {written}/{queued}"
        elif reason:
            message = f"Loss capture stopped · {written} saved. {reason[:135]}"
        else:
            message = f"Loss capture off · {written} saved"
        if self.loss_status.text() != message:
            self.loss_status.setText(message)
            self.loss_status.setToolTip("\n".join(filter(None, (str(self.loss_recorder.folder), reason))))
        if done and self.closing and not self.camera and not self.forza_process:
            self.close()

    def set_forza_trial(self, enabled):
        if not enabled:
            if self.forza_process is not None:
                self.forza_process.closeWriteChannel()
            self.forza_status.hide()
            return
        if self.forza_process is not None:
            self.forza_action.setChecked(False)
            return
        if not FORZA_EXE.is_file():
            self.forza_action.setChecked(False)
            self.show_error("The trial could not find the verified Forza Horizon 6 installation.")
            return
        process = QProcess(self)
        self.forza_process = process
        process.readyReadStandardOutput.connect(lambda: self.read_forza_status(process))
        process.finished.connect(lambda code, status: self.forza_finished(process, code))
        process.errorOccurred.connect(lambda error: (
            self.forza_finished(process, 1) if error == QProcess.ProcessError.FailedToStart else None
        ))
        self.forza_status.setText("Forza trial · F8 to start or stop")
        self.forza_status.show()
        program, arguments = forza_worker_command()
        process.start(program, arguments)

    def read_forza_status(self, process):
        while process.canReadLine():
            status = bytes(process.readLine()).decode("utf-8", errors="replace").strip()
            if process is self.forza_process and self.forza_action.isChecked():
                self.forza_status.setText(f"Forza trial · {status}")

    def forza_finished(self, process, code):
        if process is not self.forza_process:
            return
        self.forza_process = None
        process.deleteLater()
        was_enabled = self.forza_action.isChecked()
        self.forza_action.setChecked(False)
        if code == 2:
            self.show_error("Windows did not confirm release of Free Look. Press and release right mouse once.")
            self.closing = False
        elif was_enabled or code:
            self.show_error("The Forza trial input helper stopped.")
        if self.closing and self.camera is None:
            self.close()

    def update_forza_trial(self, pose_state, pose):
        process = self.forza_process
        if process is None or not self.forza_action.isChecked() or process.state() != QProcess.ProcessState.Running:
            return
        if process.bytesToWrite() > 4096:
            self.forza_action.setChecked(False)
            self.show_error("Forza trial stopped because input updates backed up.")
            return
        observed = pose if pose_state == "observed" else None
        sample = {
            "sent": time.monotonic(),
            "state": pose_state,
            "yaw": camera_yaw(observed.matrix) if observed else None,
            "frame": observed.timestamp if observed else None,
            "profile": self.dashboard.profile.payload(),
        }
        process.write((json.dumps(sample) + "\n").encode("utf-8"))

    def show_performance(self):
        if self.performance_dialog is None:
            dialog = QDialog(self)
            dialog.setWindowTitle("WraithRig | Performance")
            dialog.setMinimumWidth(445)
            layout = QVBoxLayout(dialog)
            layout.setContentsMargins(22, 20, 22, 16)
            layout.setSpacing(12)
            layout.addWidget(label("Performance", "section"))
            paragraphs = (
                ("Camera rate", "Requested is the selected camera mode. Received is the video actually arriving. "
                 "The C922 can lower its frame rate in dim light when Low Light Compensation is on."),
                ("Tracking", "Processed counts frames checked for tracking. With face pose counts frames with a "
                 "pose returned by the face model. Dropped counts frames WraithRig could not process in time."),
                ("Partial tracking", "Matching face points can keep the preview moving as long as they "
                 "support a head pose. The percentage is the share of original points that match. "
                 "When too few points agree on a pose, the preview holds the last pose briefly."),
                ("Change Low Light Compensation", "Stop the preview, then choose Settings → C922 camera controls "
                 "→ Camera Control. Turning it off may make the picture darker in dim light."),
            )
            for heading, explanation in paragraphs:
                layout.addWidget(label(heading))
                item = label(explanation, "quiet")
                item.setWordWrap(True)
                item.setMaximumWidth(475)
                layout.addWidget(item)
            row = QHBoxLayout()
            windows = QPushButton("Windows Camera settings")
            windows.clicked.connect(self.open_windows_camera)
            row.addWidget(windows)
            row.addStretch()
            done = QPushButton("Done")
            done.clicked.connect(dialog.accept)
            row.addWidget(done)
            layout.addLayout(row)
            self.performance_dialog = dialog
        self.performance_dialog.open()

    def open_windows_camera(self):
        if not QDesktopServices.openUrl(QUrl("ms-settings:camera")):
            self.show_error("Open Windows Settings → Bluetooth & devices → Cameras.")

    def open_camera_controls(self):
        if self.camera is not None or self.control_process is not None:
            return
        ffmpeg = ffmpeg_path()
        if not ffmpeg:
            self.show_error("FFmpeg is required to open the C922 camera controls.")
            return
        try:
            self.control_process = subprocess.Popen(
                [ffmpeg, "-hide_banner", "-nostdin", "-f", "dshow",
                 "-show_video_device_dialog", "true", "-list_options", "true",
                 "-i", f"video={DEVICE}"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
        except OSError as error:
            self.show_error(str(error))
            return
        self.control_started = time.monotonic()
        self.start_button.setEnabled(False)
        self.start_button.setToolTip("Close the C922 controls to start the camera.")

    def set_target(self):
        mode = MODES[self.mode.currentText()]
        self.target.setText(f"Requested {mode[2]} fps" if mode else "Using Windows camera format")

    def show_mode_fallback(self):
        mode = MODES[self.mode.currentText()]
        if mode and self.camera and not self.camera.stop_event.is_set():
            self.target.setText(f"{mode[1]}p{mode[2]} MJPEG unavailable · using Windows camera format")

    def show_landmarks(self, checked):
        self.view.landmarks = checked
        self.view.update()

    def show_mirror(self, checked):
        self.view.mirror = checked
        self.view.update()

    def show_sample(self):
        try:
            raw = np.frombuffer((ASSETS / "portrait.jpg").read_bytes(), dtype=np.uint8)
            bgr = cv2.imdecode(raw, cv2.IMREAD_COLOR)
            if bgr is None:
                raise ValueError("Could not decode the sample image.")
            rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
            with detector(vision.RunningMode.IMAGE) as model:
                result = model.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))
            self.view.preview = make_preview(rgb, result, time.monotonic())
            self.view.fresh = True
            self.view.update()
            self.orientation.show_pose("observed", self.view.preview.observed_pose)
            self.status.setText("Sample photo")
            self.error.hide()
            self.reset_counts()
        except Exception as error:
            self.show_error(str(error))

    def reset_counts(self):
        self.rate.setText("—")
        self.point_value.setText("—")
        for value in self.values.values():
            value.setText("—")

    def toggle_camera(self):
        if self.camera:
            self.stop_camera()
            return
        self.problem = ""
        self.opened_at = time.monotonic()
        self.error.hide()
        self.set_target()
        self.view.preview = None
        self.preview_center = None
        self.depth_center = None
        self.update_pose_preview("lost", None)
        self.view.prompt = "Opening camera…"
        self.view.update()
        self.reset_counts()
        self.status.setText("Opening camera")
        self.start_button.setText("Stop tracking")
        self.mode.setEnabled(False)
        self.sample_button.setEnabled(False)
        self.camera = Camera(MODES[self.mode.currentText()], self, self.tabs.currentWidget() is self.view)
        if self.loss_action.isChecked():
            self.camera.set_diagnostics(self.loss_recorder)
        self.camera.failed.connect(self.camera_failed)
        self.camera.fallback.connect(self.show_mode_fallback)
        self.camera.finished.connect(self.camera_finished)
        self.camera.start()

    def stop_camera(self):
        self.forza_action.setChecked(False)
        self.loss_action.setChecked(False)
        self.view.preview = None
        self.depth_center = None
        self.update_pose_preview("lost", None)
        self.point_value.setText("—")
        self.view.prompt = "Closing camera…"
        self.view.update()
        self.status.setText("Closing camera")
        self.start_button.setEnabled(False)
        self.camera.stop()

    def camera_finished(self):
        self.forza_action.setChecked(False)
        self.loss_action.setChecked(False)
        self.camera.deleteLater()
        self.camera = None
        self.view.preview = None
        self.depth_center = None
        self.update_pose_preview("lost", None)
        self.view.prompt = "Camera is off"
        self.view.update()
        self.status.setText("Camera unavailable" if self.problem else "Camera off")
        self.start_button.setText("Start tracking")
        self.start_button.setEnabled(True)
        self.mode.setEnabled(True)
        self.set_target()
        self.sample_button.setEnabled(True)
        self.reset_counts()
        if self.closing:
            self.close()

    def camera_failed(self, detail):
        self.problem = detail
        if "Could not set video options" in detail:
            self.show_error("Windows rejected the camera format.\n" + detail)
        else:
            self.show_error(detail)

    def show_error(self, detail):
        lines = detail.splitlines()
        summary = next((line for line in lines if not line.startswith("[") and not line.startswith("Error opening")),
                       lines[-1] if lines else "Camera could not start.")
        self.error.setText(summary)
        self.error.setToolTip(detail)
        self.error.show()

    def refresh(self):
        self.refresh_loss_capture()
        if self.control_process and self.control_process.poll() is not None:
            self.control_process = None
            self.start_button.setEnabled(True)
            self.start_button.setToolTip("")
            if time.monotonic() - self.control_started < 0.6:
                self.show_error("The C922 controls could not open. Close other apps using the webcam and retry.")
        if not self.camera or self.camera.stop_event.is_set():
            return
        preview, arrivals, received, processed, poses, dropped = self.camera.read()
        now = time.monotonic()
        recent = [t for t in arrivals if now - t <= 1.5]
        if len(recent) > 1 and recent[-1] > recent[0]:
            rate = (len(recent) - 1) / (recent[-1] - recent[0])
            self.rate.setText(f"{rate:.1f}")
        else:
            self.rate.setText("—")
        for key, count in zip(self.values, (received, processed, poses, dropped)):
            self.values[key].setText(f"{count:,}")
        if preview is None:
            if now - self.opened_at > 10:
                self.camera_failed("The C922 did not deliver frames. Check whether another app is using it.")
                self.stop_camera()
            return
        pose_state, pose = pose_for_preview(preview, now)
        self.update_pose_preview(pose_state, pose)
        if self.forza_process is not None:
            self.update_forza_trial(*pose_for_preview(preview, now, use_partial=False))
        fresh = now - preview.timestamp <= POSE_FRESH_SECONDS
        tracking = preview.point_tracking
        if fresh and tracking is not None:
            matched, total = tracking.matched, len(tracking.points)
            coverage = f"{matched / total:.0%} ({matched}/{total})"
        else:
            coverage = "Full mesh" if fresh and preview.pose else "—"
        self.point_value.setText(coverage)
        if now - preview.timestamp > POSE_HOLD_SECONDS:
            self.view.preview = None
            self.view.prompt = "Waiting for camera frames"
            self.status.setText("Camera stalled")
            self.view.update()
        else:
            statuses = {"observed": "Face tracked", "partial": "Partial tracking",
                        "held": "Pose held", "lost": "Tracking lost"}
            status = statuses[pose_state]
            if self.status.text() != status:
                self.status.setText(status)
            if self.tabs.currentWidget() is self.view and preview.image is not None and (
                self.view.preview is not preview or self.view.fresh != fresh
            ):
                self.view.preview = preview
                self.view.fresh = fresh
                self.view.update()

    def closeEvent(self, event):
        if self.camera or self.forza_process or (self.loss_recorder and not self.loss_recorder.done.is_set()):
            self.closing = True
            self.forza_action.setChecked(False)
            self.loss_action.setChecked(False)
            if self.camera:
                self.stop_camera()
            event.ignore()
        else:
            event.accept()


def main():
    app = QApplication([])
    window = Window()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
