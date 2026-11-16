"""Head pose estimation from visible parts of the last detected face."""

import math
from dataclasses import dataclass

import cv2
import numpy as np


MIN_SUPPORT = 0.30
MIN_POINTS = 8
MAX_UNSUPPORTED_SECONDS = 2.0
_CAMERA_AXES = np.diag((1.0, -1.0, -1.0))  # MediaPipe to OpenCV camera axes.
_FLOW = {
    "winSize": (17, 17),
    "maxLevel": 2,
    "criteria": (cv2.TERM_CRITERIA_COUNT | cv2.TERM_CRITERIA_EPS, 20, 0.03),
}


@dataclass(frozen=True)
class PartialPose:
    matrix: np.ndarray
    original: int
    points: tuple

    @property
    def matched(self):
        return len(self.points)


@dataclass(frozen=True)
class PointSample:
    id: int
    nearest_landmark: int
    state: str
    reference_xy: tuple
    last_xy: tuple


@dataclass(frozen=True)
class PointTracking:
    reference_frame_id: int | None
    pose_status: str
    points: tuple[PointSample, ...]

    @property
    def matched(self):
        return sum(point.state == "tracked" for point in self.points)


@dataclass
class _Anchor:
    gray: np.ndarray
    bounds: tuple
    pixels: np.ndarray
    points_3d: np.ndarray
    camera: np.ndarray
    matrix: np.ndarray
    rotation: np.ndarray
    translation: np.ndarray
    area: float
    image_size: tuple
    landmark_indices: np.ndarray
    last_pixels: np.ndarray


def _area(points):
    return cv2.contourArea(cv2.convexHull(points.reshape(-1, 2).astype(np.float32)))


def _make_anchor(frame, landmarks, matrix):
    height, width = frame.shape[:2]
    matrix = np.asarray(matrix, dtype=np.float64)
    center_depth = -matrix[2, 3]
    if center_depth <= 0:
        return None
    face = np.array([(p.x * width, p.y * height, p.z * width) for p in landmarks])
    indices = np.flatnonzero(np.isfinite(face).all(axis=1))
    face = face[indices]
    if len(face) < MIN_POINTS:
        return None
    corners = cv2.convexHull(face[:, :2].astype(np.float32))
    left, top, w, h = cv2.boundingRect(corners)
    # Reject tiny faces and allow room for motion around the registered features.
    if min(w, h) < 30:
        return None
    x0, y0 = max(0, left - 48), max(0, top - 48)
    x1, y1 = min(width, left + w + 48), min(height, top + h + 48)
    if x1 <= x0 or y1 <= y0:
        return None
    gray = cv2.cvtColor(frame[y0:y1, x0:x1], cv2.COLOR_RGB2GRAY)
    mask = np.zeros_like(gray)
    mask = cv2.fillConvexPoly(mask, np.rint(corners - (x0, y0)).astype(np.int32), 255)
    mask = cv2.erode(mask, np.ones((13, 13), np.uint8))
    pixels = cv2.goodFeaturesToTrack(gray, 80, 0.012, 5, mask=mask)
    if pixels is None or len(pixels) < MIN_POINTS * 2:
        return None
    pixels = pixels.reshape(-1, 2)

    # Lift each texture point along its camera ray using depth from nearby mesh vertices.
    # The MediaPipe task uses a 63-degree virtual vertical FOV.
    focal = height / (2 * math.tan(math.radians(63 / 2)))
    cx, cy = width / 2 - x0, height / 2 - y0
    offsets = pixels.astype(np.float64) - (cx, cy)
    distances = np.sum((offsets[:, None] - (face[:, :2] - (width / 2, height / 2))) ** 2, axis=2)
    closest = np.argpartition(distances, 2, axis=1)[:, :3]
    weights = 1 / (np.take_along_axis(distances, closest, axis=1) + 4)
    z_relative = np.sum(face[closest, 2] * weights, axis=1) / np.sum(weights, axis=1)
    z_at_points = center_depth * (1 + (z_relative - np.median(face[:, 2])) / focal)
    origin = _CAMERA_AXES @ matrix[:3, 3]
    points = np.column_stack((offsets * z_at_points[:, None] / focal, z_at_points)) - origin
    camera = np.array(((focal, 0, cx), (0, focal, cy), (0, 0, 1)))
    return _Anchor(gray, (x0, y0, x1, y1), pixels, points, camera, matrix,
                   np.zeros((3, 1)), origin.reshape(3, 1), _area(pixels), (width, height),
                   indices[np.argmin(distances, axis=1)], pixels.copy())


class PartialFaceTracker:
    def __init__(self):
        self.reference = None
        self.anchor = None
        self.prepared = False
        self.tracking = None
        self.last_supported_at = None

    def observe(self, frame, landmarks, matrix, timestamp, frame_id=None):
        self.reference = frame, landmarks, matrix, frame_id
        self.anchor = None
        self.prepared = False
        self.tracking = None
        self.last_supported_at = timestamp

    def _report(self, pose_status, states=None, measured=None):
        anchor = self.anchor
        if states is None:
            states = [pose_status] * len(anchor.pixels)
        else:
            tracked = states == "tracked"
            anchor.last_pixels[tracked] = measured[tracked]
        origin = anchor.bounds[:2]
        original = ((anchor.pixels + origin) / anchor.image_size).tolist()
        last = ((anchor.last_pixels + origin) / anchor.image_size).tolist()
        self.tracking = PointTracking(self.reference[3], pose_status, tuple(
            PointSample(index + 1, int(mesh_index), state, tuple(start), tuple(end))
            for index, (mesh_index, state, start, end) in enumerate(
                zip(anchor.landmark_indices, states, original, last)
            )
        ))

    def estimate(self, frame, timestamp):
        if self.reference is None:
            return None
        if timestamp - self.last_supported_at > MAX_UNSUPPORTED_SECONDS:
            if self.tracking is not None and self.tracking.pose_status != "reference_expired":
                self._report("reference_expired")
            return None
        try:
            if not self.prepared:
                self.prepared = True
                self.anchor = _make_anchor(*self.reference[:3])
            if self.anchor is None:
                return None
            estimate = self._estimate(frame)
            if estimate is not None:
                # Renew only after fresh matches against the original full detection pass the pose fit.
                self.last_supported_at = timestamp
            return estimate
        except cv2.error:
            # The primary detector and its normal pose-loss behavior remain available.
            if self.anchor is not None:
                self._report("tracking_error")
            return None

    def _estimate(self, frame):
        anchor = self.anchor
        x0, y0, x1, y1 = anchor.bounds
        gray = cv2.cvtColor(frame[y0:y1, x0:x1], cv2.COLOR_RGB2GRAY)
        minimum = max(MIN_POINTS, math.ceil(MIN_SUPPORT * len(anchor.pixels)))
        guesses, _ = cv2.projectPoints(anchor.points_3d, anchor.rotation, anchor.translation, anchor.camera, None)
        measured, forward, errors = cv2.calcOpticalFlowPyrLK(
            anchor.gray, gray, anchor.pixels, guesses.astype(np.float32),
            flags=cv2.OPTFLOW_USE_INITIAL_FLOW, **_FLOW,
        )
        measured = measured.reshape(-1, 2)
        height, width = gray.shape
        flowed = forward.ravel().astype(bool)
        clear = flowed & (errors.ravel() <= 19)
        in_bounds = ((measured >= 8) & (measured < (width - 8, height - 8))).all(axis=1)
        states = np.full(len(anchor.pixels), "forward_flow_failed", dtype=object)
        states[flowed] = "patch_mismatch"
        states[clear] = "outside_search"
        selected = np.flatnonzero(clear & in_bounds)
        if not len(selected):
            self._report("insufficient_points", states, measured)
            return None
        source = anchor.pixels[selected]
        target = measured[selected]
        returned, backward, _ = cv2.calcOpticalFlowPyrLK(
            gray, anchor.gray, target, source.copy(), flags=cv2.OPTFLOW_USE_INITIAL_FLOW, **_FLOW,
        )
        verified = backward.ravel().astype(bool) & (np.linalg.norm(returned - source, axis=1) <= 1.3)
        states[selected] = "round_trip_failed"
        selected = selected[verified]
        states[selected] = "tracked"
        if len(selected) < minimum:
            self._report("insufficient_points", states, measured)
            return None
        ok, rotation, translation, inliers = cv2.solvePnPRansac(
            anchor.points_3d[selected], measured[selected], anchor.camera, None,
            anchor.rotation.copy(), anchor.translation.copy(), useExtrinsicGuess=True,
            iterationsCount=60, reprojectionError=2.2, confidence=0.98,
        )
        if not ok or inliers is None:
            self._report("pose_fit_failed", states, measured)
            return None
        matched = selected[inliers.ravel()]
        states[selected] = "pose_outlier"
        states[matched] = "tracked"
        if len(matched) < minimum:
            self._report("insufficient_inliers", states, measured)
            return None
        if _area(anchor.pixels[matched]) < 0.22 * anchor.area:
            self._report("insufficient_spread", states, measured)
            return None
        delta, _ = cv2.Rodrigues(rotation)
        previous, _ = cv2.Rodrigues(anchor.rotation)
        step, _ = cv2.Rodrigues(delta @ previous.T)
        depth_ratio = translation[2, 0] / -anchor.matrix[2, 3]
        if not (
            np.isfinite(rotation).all() and np.isfinite(translation).all()
            and np.linalg.norm(rotation) <= math.radians(28)
            and np.linalg.norm(step) <= math.radians(9)
            and 0.65 <= depth_ratio <= 1.55
        ):
            self._report("motion_outside_limits", states, measured)
            return None
        anchor.rotation, anchor.translation = rotation, translation
        pose = anchor.matrix.copy()
        pose[:3, :3] = _CAMERA_AXES @ delta @ _CAMERA_AXES @ pose[:3, :3]
        pose[:3, 3] = _CAMERA_AXES @ translation.ravel()
        self._report("estimated", states, measured)
        points = (measured[matched] + (x0, y0)) / anchor.image_size
        return PartialPose(pose, len(anchor.pixels), tuple(map(tuple, points.tolist())))
