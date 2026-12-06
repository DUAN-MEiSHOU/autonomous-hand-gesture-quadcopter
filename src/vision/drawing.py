"""Visualization helpers for the Phase 1 demo."""

from __future__ import annotations

import cv2
import mediapipe as mp

from src.vision.hand_detector import HandDetection


if not hasattr(mp, "solutions"):
    raise ImportError(
        "本项目需要 MediaPipe 0.x 的 mp.solutions.hands 接口。"
        "请执行: python -m pip install --force-reinstall \"mediapipe==0.10.21\""
    )

_CONNECTIONS = mp.solutions.hands.HAND_CONNECTIONS


def draw_hand(frame, detection: HandDetection) -> None:
    """Draw landmarks and connections in-place on a BGR frame."""
    height, width = frame.shape[:2]
    points = [(int(point.x * width), int(point.y * height)) for point in detection.landmarks]
    for start, end in _CONNECTIONS:
        cv2.line(frame, points[start], points[end], (80, 220, 80), 2)
    for point in points:
        cv2.circle(frame, point, 4, (40, 80, 240), -1)


def draw_status(frame, label: str, confidence: float, fps: float) -> None:
    """Draw gesture label, confidence, and FPS in-place."""
    text = f"Gesture: {label}  confidence: {confidence:.2f}  FPS: {fps:.1f}"
    cv2.rectangle(frame, (8, 8), (min(frame.shape[1] - 8, 620), 45), (0, 0, 0), -1)
    cv2.putText(frame, text, (16, 33), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
