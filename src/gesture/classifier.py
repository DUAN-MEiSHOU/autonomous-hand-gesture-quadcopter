"""Conservative rule-based classification over extracted hand geometry."""

from __future__ import annotations

from dataclasses import dataclass

from src.gesture.features import FeatureConfig, HandFeatures
from src.gesture.labels import GestureLabel


@dataclass(frozen=True)
class ClassifierConfig:
    feature: FeatureConfig = FeatureConfig()
    min_confidence: float = 0.60


@dataclass(frozen=True)
class Classification:
    label: GestureLabel
    confidence: float


class GestureClassifier:
    """Classify one frame's features. No temporal filtering is performed."""

    def __init__(self, config: ClassifierConfig | None = None) -> None:
        self.config = config or ClassifierConfig()

    def classify(self, features: HandFeatures) -> Classification:
        if not features.geometry_valid:
            return Classification(GestureLabel.UNKNOWN, 0.0)
        e = features.finger_extended
        thumb, index, middle, ring, pinky = (e[name] for name in ("thumb", "index", "middle", "ring", "pinky"))
        candidates: list[tuple[GestureLabel, float]] = []
        if all((thumb, index, middle, ring, pinky)):
            candidates.append((GestureLabel.OPEN_PALM, 1.0))
        if not any((thumb, index, middle, ring, pinky)):
            candidates.append((GestureLabel.FIST, 1.0))
        if index and not any((thumb, middle, ring, pinky)):
            x, y = features.direction_vectors["index"]
            if abs(x) >= self.config.feature.direction_min_x and abs(x) > abs(y):
                candidates.append((GestureLabel.POINT_RIGHT if x > 0 else GestureLabel.POINT_LEFT, min(1.0, abs(x) / 0.45)))
        if thumb and not any((index, middle, ring, pinky)):
            x, y = features.direction_vectors["thumb"]
            if abs(y) >= self.config.feature.direction_min_y and abs(y) > abs(x):
                candidates.append((GestureLabel.THUMB_DOWN if y > 0 else GestureLabel.THUMB_UP, min(1.0, abs(y) / 0.45)))
        if len(candidates) != 1 or candidates[0][1] < self.config.min_confidence:
            return Classification(GestureLabel.UNKNOWN, 0.0)
        return Classification(*candidates[0])
