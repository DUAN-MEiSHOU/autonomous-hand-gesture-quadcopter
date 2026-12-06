"""MediaPipe hand landmark detection; gesture rules do not belong here."""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import mediapipe as mp


if not hasattr(mp, "solutions"):
    raise ImportError(
        "本项目需要 MediaPipe 0.x 的 mp.solutions.hands 接口。"
        "请执行: python -m pip install --force-reinstall \"mediapipe==0.10.21\""
    )


@dataclass(frozen=True)
class HandDetection:
    """Landmarks and metadata for one detected hand."""

    landmarks: tuple[object, ...]
    handedness: str
    confidence: float


class HandDetector:
    """Detect up to ``max_num_hands`` hands using MediaPipe Hands."""

    def __init__(
        self,
        max_num_hands: int = 1,
        min_detection_confidence: float = 0.7,
        min_tracking_confidence: float = 0.7,
        model_complexity: int = 1,
    ) -> None:
        if model_complexity not in (0, 1):
            raise ValueError("model_complexity must be 0 (lite) or 1 (full)")
        self._hands = mp.solutions.hands.Hands(
            static_image_mode=False,
            max_num_hands=max_num_hands,
            model_complexity=model_complexity,
            min_detection_confidence=min_detection_confidence,
            min_tracking_confidence=min_tracking_confidence,
        )

    def detect(self, frame) -> list[HandDetection]:
        """Return detected hands from a BGR OpenCV frame."""
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = self._hands.process(rgb)
        detections: list[HandDetection] = []
        if not result.multi_hand_landmarks:
            return detections

        handedness = result.multi_handedness or []
        for index, hand in enumerate(result.multi_hand_landmarks):
            classification = handedness[index].classification[0] if index < len(handedness) else None
            detections.append(
                HandDetection(
                    landmarks=tuple(hand.landmark),
                    handedness=classification.label if classification else "Unknown",
                    confidence=float(classification.score) if classification else 0.0,
                )
            )
        return detections

    def close(self) -> None:
        self._hands.close()

    def __enter__(self) -> "HandDetector":
        return self

    def __exit__(self, *args) -> None:
        self.close()
