"""Bounded local capture of camera frames with unusable head tracking."""

from collections import Counter
from dataclasses import dataclass
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import queue
import shutil
import threading
from uuid import uuid4

import cv2
import numpy as np

from partial_face import PartialPose, PointTracking


MAX_FAILURE_FRAMES = 600
MAX_BYTES = 256 * 1024 * 1024
DISK_RESERVE = 64 * 1024 * 1024
WRITER_QUEUE = 48

REASONS = {
    "no_face_landmarks": "MediaPipe returned no face landmarks for this frame.",
    "missing_transform": "MediaPipe returned landmarks without a head transform.",
    "unexpected_transform_count": "MediaPipe returned more than one head transform for the single-face tracker.",
    "invalid_transform_shape": "The returned head transform was not a 4×4 matrix.",
    "nonfinite_transform": "The returned head transform contained nonfinite values.",
    "invalid_rotation": "The returned transform had a degenerate or reflected orientation.",
    "inference_error": "MediaPipe raised an exception while evaluating this frame.",
}


def assess_pose(result):
    """Return the usable matrix and a machine-observed failure reason."""
    if not result.face_landmarks or not result.face_landmarks[0]:
        return None, "no_face_landmarks"
    matrices = result.facial_transformation_matrixes
    if not matrices:
        return None, "missing_transform"
    if len(matrices) != 1:
        return None, "unexpected_transform_count"
    matrix = matrices[0]
    if matrix.shape != (4, 4):
        return None, "invalid_transform_shape"
    if not np.isfinite(matrix).all():
        return None, "nonfinite_transform"
    determinant = float(np.linalg.det(matrix[:3, :3].astype(np.float64)))
    if not math.isfinite(determinant) or determinant <= 1e-6:
        return None, "invalid_rotation"
    return matrix, None


@dataclass(frozen=True)
class DiagnosticFrame:
    frame_id: int
    arrival_s: float
    model_time_ms: int
    image: np.ndarray
    result: object
    issue: str | None
    camera: dict
    counters: dict
    exception: str | None = None
    partial: PartialPose | None = None
    point_tracking: PointTracking | None = None


def finite(value):
    if value is None:
        return None
    number = float(value)
    return number if math.isfinite(number) else None


def encode_frame(sample, episode, reference):
    bgr = cv2.cvtColor(sample.image, cv2.COLOR_RGB2BGR)
    ok, png = cv2.imencode(".png", bgr, (cv2.IMWRITE_PNG_COMPRESSION, 1))
    if not ok:
        raise ValueError("Could not encode a camera frame.")
    gray = cv2.cvtColor(sample.image, cv2.COLOR_RGB2GRAY)
    p05, median, p95 = np.percentile(gray, (5, 50, 95))
    raw = sample.result
    faces = raw.face_landmarks if raw is not None else []
    transforms = raw.facial_transformation_matrixes if raw is not None else []
    metadata = {
        "episode": episode,
        "frame_id": sample.frame_id,
        "arrival_monotonic_s": sample.arrival_s,
        "model_timestamp_ms": sample.model_time_ms,
        "frame_width": int(sample.image.shape[1]),
        "frame_height": int(sample.image.shape[0]),
        "preview_mirrored": False,
        "observed_result": sample.issue or "valid_pose",
        "explanation": REASONS[sample.issue] if sample.issue else "Usable head pose on the last tracked frame.",
        "physical_cause": None,
        "inference_exception": sample.exception,
        "camera": sample.camera,
        "counters": sample.counters,
        "model_output": {
            "face_landmark_counts": [len(face) for face in faces],
            "face_landmarks_xyz": [[[finite(p.x), finite(p.y), finite(p.z)] for p in face] for face in faces],
            "head_transforms": [
                {"shape": list(matrix.shape), "row_major": [finite(x) for x in matrix.flat]}
                for matrix in transforms
            ],
        },
        "image_measurements": {
            "scope": "whole camera frame",
            "luma_0_255": {"p05": float(p05), "median": float(median), "p95": float(p95)},
            "fraction_dark": float(np.mean(gray < 32)),
            "fraction_bright": float(np.mean(gray > 223)),
            "laplacian_variance": float(cv2.Laplacian(gray, cv2.CV_32F).var()),
        },
        "last_good": reference,
    }
    if sample.partial is not None:
        metadata["partial_estimate"] = {
            "matching_points": sample.partial.matched,
            "original_points": sample.partial.original,
            "points_xy_normalized": sample.partial.points,
            "head_transform": sample.partial.matrix.tolist(),
        }
    if sample.point_tracking is not None:
        tracking = sample.point_tracking
        metadata["point_tracking"] = {
            "reference_frame_id": tracking.reference_frame_id,
            "pose_status": tracking.pose_status,
            "matching_points": tracking.matched,
            "original_points": len(tracking.points),
            "points": [
                {
                    "id": point.id,
                    "nearest_landmark_index": point.nearest_landmark,
                    "state": point.state,
                    "reference_xy_normalized": point.reference_xy,
                    "last_confirmed_xy_normalized": point.last_xy,
                }
                for point in tracking.points
            ],
        }
    return png.tobytes(), (json.dumps(metadata, allow_nan=False, indent=2) + "\n").encode("utf-8")


def write_atomic(path, data):
    temp = path.with_suffix(path.suffix + ".partial")
    temp.write_bytes(data)
    temp.replace(path)


class CaptureLimit(RuntimeError):
    pass


class LossRecorder:
    def __init__(self, root, model_version, max_frames=MAX_FAILURE_FRAMES, max_bytes=MAX_BYTES):
        started = datetime.now(timezone.utc)
        self.folder = root / f"{started:%Y%m%dT%H%M%SZ}-{uuid4().hex[:8]}"
        self.folder.mkdir(parents=True, exist_ok=False)
        self.started = started.isoformat()
        self.model_version = model_version
        self.max_frames = max_frames
        self.max_bytes = max_bytes
        self.queue = queue.Queue(maxsize=WRITER_QUEUE)
        self.lock = threading.Lock()
        self.done = threading.Event()
        self.accepting = True
        self.stop_reason = ""
        self.last_good = None
        self.ongoing = False
        self.episode = 0
        self.queued = 0
        self.written = 0
        self.written_bytes = 0
        self.reasons = Counter()
        self.thread = threading.Thread(target=self.write_loop, name="tracking-diagnostics", daemon=True)
        self.thread.start()

    def stop(self):
        with self.lock:
            self.accepting = False

    def status(self):
        with self.lock:
            return self.accepting, self.queued, self.written, self.stop_reason

    def observe(self, sample):
        with self.lock:
            if not self.accepting:
                return
            if sample.issue is None:
                self.last_good = sample
                self.ongoing = False
                return
            if self.last_good is None:
                return

            first = not self.ongoing
            if first:
                self.episode += 1
                self.ongoing = True
            try:
                self.queue.put_nowait((self.episode, first, self.last_good, sample))
            except queue.Full:
                self.accepting = False
                self.stop_reason = "Disk writer could not keep up. Later failed frames were not saved."
                return
            self.queued += 1
            if self.queued >= self.max_frames:
                self.accepting = False
                self.stop_reason = f"Reached the {self.max_frames}-frame capture limit."

    def save_pair(self, stem, sample, episode, reference):
        image, metadata = encode_frame(sample, episode, reference)
        size = len(image) + len(metadata)
        if self.written_bytes + size > self.max_bytes:
            raise CaptureLimit(f"Reached the {self.max_bytes // (1024 * 1024)} MiB session limit.")
        if shutil.disk_usage(self.folder).free < DISK_RESERVE + size:
            raise CaptureLimit("Not enough free space to continue saving camera frames.")
        write_atomic(self.folder / (stem + ".png"), image)
        write_atomic(self.folder / (stem + ".json"), metadata)
        self.written_bytes += size

    def write_loop(self):
        try:
            while True:
                try:
                    episode, first, good, failed = self.queue.get(timeout=0.1)
                except queue.Empty:
                    with self.lock:
                        if not self.accepting and self.queue.empty():
                            break
                    continue
                reference = f"episode-{episode:03d}-last-good"
                if first:
                    self.save_pair(reference, good, episode, None)
                self.save_pair(f"frame-{failed.frame_id:08d}", failed, episode, {
                    "frame_id": good.frame_id,
                    "seconds_since_last_pose": round(failed.arrival_s - good.arrival_s, 6),
                    "head_transform": good.result.facial_transformation_matrixes[0].tolist(),
                    "image": reference + ".png",
                    "tracking_data": reference + ".json",
                })
                with self.lock:
                    self.written += 1
                    self.reasons[failed.issue] += 1
        except Exception as error:
            with self.lock:
                self.accepting = False
                self.stop_reason = str(error)
        finally:
            with self.lock:
                self.accepting = False
                self.last_good = None
                summary = {
                    "schema_version": 1,
                    "started_utc": self.started,
                    "mediapipe_version": self.model_version,
                    "frame_limit": self.max_frames,
                    "failed_frames_queued": self.queued,
                    "failed_frames_saved": self.written,
                    "reason_counts": dict(self.reasons),
                    "stop_reason": self.stop_reason or "Recording stopped.",
                    "reason_note": "These are the returned outputs or validation failures. The model does not report the physical cause of a missed face.",
                }
            while not self.queue.empty():
                self.queue.get_nowait()
            try:
                write_atomic(self.folder / "session.json", (json.dumps(summary, indent=2) + "\n").encode("utf-8"))
            except OSError as error:
                with self.lock:
                    self.stop_reason = f"Could not write session summary: {error}"
            finally:
                self.done.set()
