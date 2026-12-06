"""Geometry-only feature extraction from the 21 MediaPipe hand landmarks."""

from __future__ import annotations

from dataclasses import dataclass, field
import math
from typing import Sequence

import numpy as np


@dataclass(frozen=True)
class FeatureConfig:
    straight_finger_angle: float = 155.0
    extended_tip_ratio: float = 1.18
    folded_tip_ratio: float = 1.05
    direction_min_x: float = 0.18
    direction_min_y: float = 0.18


@dataclass(frozen=True)
class HandFeatures:
    """Projected geometry in pixels, including width-scaled relative depth.

    These are not metric world coordinates. Distances and directions below
    are normalized by the wrist-to-middle-MCP distance.
    """

    points: np.ndarray
    palm_scale: float
    geometry_valid: bool = True
    finger_angles: dict[str, float] = field(default_factory=dict)
    normalized_distances: dict[str, float] = field(default_factory=dict)
    finger_extended: dict[str, bool] = field(default_factory=dict)
    direction_vectors: dict[str, tuple[float, float]] = field(default_factory=dict)


def _point(landmark) -> np.ndarray:
    return np.array([float(landmark.x), float(landmark.y), float(getattr(landmark, "z", 0.0))])


def _angle(a: np.ndarray, b: np.ndarray, c: np.ndarray) -> float:
    first, second = a - b, c - b
    denominator = np.linalg.norm(first) * np.linalg.norm(second)
    if denominator == 0:
        return 0.0
    return math.degrees(math.acos(float(np.clip(np.dot(first, second) / denominator, -1.0, 1.0))))


def extract_features(
    landmarks: Sequence[object],
    config: FeatureConfig | None = None,
    *,
    frame_size: tuple[int, int],
) -> HandFeatures:
    """Extract geometry using the actual image ``(width, height)``.

    Example: ``extract_features(hand.landmarks, frame_size=(1280, 720))``.
    MediaPipe normalizes x by width, y by height, and z approximately by width.
    Restoring those scales before geometry avoids aspect-ratio distortion.
    """
    if len(landmarks) != 21:
        raise ValueError(f"Expected 21 hand landmarks, got {len(landmarks)}")
    width, height = frame_size
    if width <= 0 or height <= 0:
        raise ValueError("Frame dimensions must be positive")
    cfg = config or FeatureConfig()
    points = np.array([_point(landmark) for landmark in landmarks], dtype=float)
    points *= np.array([width, height, width])
    if not np.isfinite(points).all():
        return HandFeatures(points, 0.0, geometry_valid=False)
    wrist = points[0]
    raw_palm_scale = float(np.linalg.norm(points[9] - wrist))
    geometry_valid = raw_palm_scale > 1e-6
    palm_scale = max(raw_palm_scale, 1e-6)
    finger_indices = {
        "thumb": (2, 3, 4), "index": (5, 6, 8), "middle": (9, 10, 12),
        "ring": (13, 14, 16), "pinky": (17, 18, 20),
    }
    angles, distances, extended, directions = {}, {}, {}, {}
    for name, (mcp, pip, tip) in finger_indices.items():
        angles[name] = _angle(points[mcp], points[pip], points[tip])
        distances[f"{name}_tip_to_wrist"] = float(np.linalg.norm(points[tip] - wrist) / palm_scale)
        directions[name] = tuple(((points[tip] - points[mcp])[:2] / palm_scale).tolist())
        extended[name] = angles[name] >= cfg.straight_finger_angle and distances[f"{name}_tip_to_wrist"] >= cfg.extended_tip_ratio
    return HandFeatures(points, palm_scale, geometry_valid, angles, distances, extended, directions)
