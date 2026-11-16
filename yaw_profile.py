"""Validated horizontal-look mapping shared by the editor and Forza sender."""

from dataclasses import dataclass
import json
import math
import os
import tempfile


KNOTS = (0, 10, 20, 30, 45)
MAX_OFFSET = 24
MAX_STEP = 4


def relative_yaw(yaw, center):
    return (yaw - center + 180.0) % 360.0 - 180.0


def number(value, low, high):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and low <= value <= high


@dataclass(frozen=True)
class YawProfile:
    speed: float = 1.0
    dead_zone: float = 2.0
    smoothing_ms: int = 0
    invert: bool = False
    points: tuple = (8, 16, 24, 24)

    def target(self, degrees):
        effective = max(0.0, abs(degrees) - self.dead_zone)
        outputs = (0, *self.points)
        magnitude = outputs[-1]
        for index, end in enumerate(KNOTS[1:], start=1):
            if effective <= end:
                span = end - KNOTS[index - 1]
                fraction = (effective - KNOTS[index - 1]) / span
                magnitude = outputs[index - 1] + fraction * (outputs[index] - outputs[index - 1])
                break
        signed = math.copysign(min(MAX_OFFSET, magnitude * self.speed), degrees)
        return -signed if self.invert else signed

    def payload(self):
        return {
            "version": 1, "speed": self.speed, "dead_zone": self.dead_zone,
            "smoothing_ms": self.smoothing_ms, "invert": self.invert, "points": self.points,
        }

    @classmethod
    def from_payload(cls, raw):
        if not isinstance(raw, dict) or type(raw.get("version")) is not int or raw["version"] != 1:
            raise ValueError("Unknown profile format.")
        speed = raw.get("speed")
        zone = raw.get("dead_zone")
        smoothing = raw.get("smoothing_ms")
        invert = raw.get("invert")
        points = raw.get("points")
        if not (number(speed, 0.25, 3) and number(zone, 0, 12)
                and type(smoothing) is int and 0 <= smoothing <= 250
                and isinstance(invert, bool) and isinstance(points, (list, tuple))
                and len(points) == len(KNOTS) - 1
                and all(type(point) is int and 0 <= point <= MAX_OFFSET for point in points)
                and all(a <= b for a, b in zip(points, points[1:]))):
            raise ValueError("Profile settings are out of bounds.")
        return cls(speed, zone, smoothing, invert, tuple(points))


DEFAULT = YawProfile()
PRESETS = {
    "Balanced": DEFAULT,
    "Precision": YawProfile(dead_zone=3, smoothing_ms=65, points=(3, 9, 18, 24)),
    "Quick": YawProfile(speed=1.2, dead_zone=1, points=(11, 20, 24, 24)),
}


def load_profile(path):
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        return YawProfile.from_payload(raw), ""
    except FileNotFoundError:
        return DEFAULT, ""
    except (OSError, ValueError):
        return DEFAULT, "Saved profile could not be loaded. Balanced is active."


def save_profile(path, profile):
    validated = YawProfile.from_payload(profile.payload())
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as handle:
            temporary = handle.name
            json.dump(validated.payload(), handle, indent=2)
            handle.write("\n")
        os.replace(temporary, path)
    finally:
        if temporary and os.path.exists(temporary):
            os.unlink(temporary)
