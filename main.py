"""Run the Phase 1 offline webcam hand-gesture recognition demo."""

from __future__ import annotations

import time

import cv2

from src.gesture.classifier import GestureClassifier
from src.gesture.features import extract_features
from src.vision.camera import Camera
from src.vision.drawing import draw_hand, draw_status
from src.vision.hand_detector import HandDetector


def main() -> None:
    camera = Camera()
    detector = HandDetector()
    classifier = GestureClassifier()
    previous = time.perf_counter()
    fps = 0.0
    try:
        camera.open()
        while True:
            ok, frame = camera.read()
            if not ok:
                raise RuntimeError("Unable to read a frame from the camera")
            detections = detector.detect(frame)
            label, confidence = "unknown", 0.0
            if detections:
                detection = detections[0]
                draw_hand(frame, detection)
                result = classifier.classify(extract_features(detection.landmarks))
                label, confidence = result.label.value, result.confidence
            now = time.perf_counter()
            delta = now - previous
            fps = 1.0 / delta if delta > 0 else fps
            previous = now
            draw_status(frame, label, confidence, fps)
            cv2.imshow("Hand Gesture MVP - press Q to quit", frame)
            if cv2.waitKey(1) & 0xFF in (ord("q"), 27):
                break
    finally:
        detector.close()
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
