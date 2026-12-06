"""Visualization helpers for the Phase 1 demo."""

from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Sequence

import cv2
import mediapipe as mp

from src.vision.hand_detector import HandDetection


if not hasattr(mp, "solutions"):
    raise ImportError(
        "本项目需要 MediaPipe 0.x 的 mp.solutions.hands 接口。"
        "请执行: python -m pip install --force-reinstall \"mediapipe==0.10.21\""
    )

_CONNECTIONS = mp.solutions.hands.HAND_CONNECTIONS

# OpenCV uses a scale factor rather than a point-based font size.
TEXT_SCALE = 0.9
TEXT_THICKNESS = 2
TEXT_LINE_SPACING = 36


def _wrap_status_lines(lines: list[str], max_width: int) -> list[str]:
    """Wrap diagnostic text to keep enlarged lettering inside the frame."""
    wrapped = []
    for line in lines:
        current = ''
        for word in line.split():
            candidate = f'{current} {word}'.strip()
            width = cv2.getTextSize(candidate, cv2.FONT_HERSHEY_SIMPLEX,
                                    TEXT_SCALE, TEXT_THICKNESS)[0][0]
            if current and width > max_width:
                wrapped.append(current)
                current = word
            else:
                current = candidate
        wrapped.append(current)
    return wrapped


@dataclass
class FrameDiagnostics:
    """Per-frame display data; no gesture decision or history is stored here."""

    requested_size: tuple[int, int]
    model_complexity: int
    hand_size: tuple[int, int] | None = None
    small_hand_pixels: int = 64
    detection_ms: float = 0.0
    geometry_valid: bool = True


def hand_bounds(landmarks: Sequence[object], frame_size: tuple[int, int]) -> tuple[int, int, int, int]:
    """Visible landmark bounds in pixels, not a measured physical hand size."""
    width, height = frame_size
    xs = [point.x * width for point in landmarks]
    ys = [point.y * height for point in landmarks]
    return (max(0, min(width - 1, math.floor(min(xs)))),
            max(0, min(height - 1, math.floor(min(ys)))),
            max(0, min(width - 1, math.ceil(max(xs)))),
            max(0, min(height - 1, math.ceil(max(ys)))))


def diagnostic_lines(diagnostics: FrameDiagnostics, frame_size: tuple[int, int]) -> list[str]:
    """Format resolution, detection status and pixel-size hints for display."""
    width, height = frame_size
    requested_width, requested_height = diagnostics.requested_size
    model = 'full' if diagnostics.model_complexity == 1 else 'lite'
    lines = [f'Capture: {width}x{height} | requested: {requested_width}x{requested_height}',
             f'Model: {model} | detection: {diagnostics.detection_ms:.1f} ms']
    if diagnostics.requested_size != frame_size:
        lines.append('Camera resolution request not applied; using native capture')
    if not diagnostics.geometry_valid:
        lines.append('Hand: DETECTED | landmarks: INVALID GEOMETRY')
        return lines
    if diagnostics.hand_size is None:
        lines.append('Hand: NOT DETECTED')
        return lines
    hand_width, hand_height = diagnostics.hand_size
    lines.append(f'Hand: DETECTED | landmark span: {hand_width}x{hand_height} px')
    if min(hand_width, hand_height) < diagnostics.small_hand_pixels:
        lines.append(f'SMALL HAND: short side < {diagnostics.small_hand_pixels} px (heuristic only)')
    return lines


def draw_hand(frame, detection: HandDetection) -> None:
    """Draw landmarks and connections in-place on a BGR frame."""
    height, width = frame.shape[:2]
    points = [(int(point.x * width), int(point.y * height)) for point in detection.landmarks]
    for start, end in _CONNECTIONS:
        cv2.line(frame, points[start], points[end], (80, 220, 80), 2)
    for point in points:
        cv2.circle(frame, point, 4, (40, 80, 240), -1)
    left, top, right, bottom = hand_bounds(detection.landmarks, (width, height))
    cv2.rectangle(frame, (left, top), (right, bottom), (0, 220, 255), 1)


def draw_status(
    frame, label: str, confidence: float, fps: float,
    diagnostics: FrameDiagnostics | None = None,
) -> None:
    """Draw status in-place, with an opaque panel sized for the actual text."""
    lines = [f'Gesture: {label} | rule score: {confidence:.2f} | FPS: {fps:.1f}']
    if diagnostics is not None:
        lines.extend(diagnostic_lines(diagnostics, (frame.shape[1], frame.shape[0])))
    font, scale, spacing = cv2.FONT_HERSHEY_SIMPLEX, TEXT_SCALE, TEXT_LINE_SPACING
    lines = _wrap_status_lines(lines, max(1, frame.shape[1] - 32))
    text_width = max(cv2.getTextSize(line, font, scale, TEXT_THICKNESS)[0][0] for line in lines)
    (_, text_height), baseline = cv2.getTextSize('Ag', font, scale, TEXT_THICKNESS)
    first_baseline = 16 + text_height
    panel_bottom = first_baseline + (len(lines) - 1) * spacing + baseline + 8
    cv2.rectangle(frame, (8, 8), (text_width + 24, panel_bottom), (0, 0, 0), -1)
    for index, line in enumerate(lines):
        cv2.putText(frame, line, (16, first_baseline + index * spacing), font, scale,
                    (255, 255, 255), TEXT_THICKNESS, cv2.LINE_AA)
