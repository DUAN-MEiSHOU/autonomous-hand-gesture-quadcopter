"""Offline vision demo. Run ``python main.py --help`` for camera/model options."""

from __future__ import annotations

import argparse
import time

import cv2

from src.gesture.classifier import GestureClassifier
from src.gesture.features import extract_features
from src.vision.camera import Camera, CameraConfig
from src.vision.drawing import FrameDiagnostics, draw_hand, draw_status, hand_bounds
from src.vision.hand_detector import HandDetector


WINDOW_TITLE = 'Hand Gesture MVP - Q / Esc to quit'


def _positive_integer(value: str) -> int:
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError('must be a positive integer')
    return number


def _camera_index(value: str) -> int:
    number = int(value)
    if number < 0:
        raise argparse.ArgumentTypeError('camera index must be nonnegative')
    return number


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Validate settings before opening a webcam or constructing a model."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--camera-index', type=_camera_index, default=0)
    parser.add_argument('--width', type=_positive_integer, default=1280)
    parser.add_argument('--height', type=_positive_integer, default=720)
    parser.add_argument('--model-complexity', type=int, choices=(0, 1), default=1,
                        help='0: lite, 1: full (default)')
    parser.add_argument('--small-hand-pixels', type=_positive_integer, default=64,
                        help='diagnostic warning threshold for landmark short side; not a classification gate')
    return parser.parse_args(argv)


def annotate_frame(frame, detector, classifier, diagnostics: FrameDiagnostics) -> tuple[str, float]:
    """Landmarks -> geometric features -> classification -> landmark drawing."""
    start = time.perf_counter()
    detections = detector.detect(frame)
    diagnostics.detection_ms = (time.perf_counter() - start) * 1000
    diagnostics.hand_size = None
    diagnostics.geometry_valid = True
    if not detections:
        return 'unknown', 0.0
    detection = detections[0]
    frame_size = (frame.shape[1], frame.shape[0])
    features = extract_features(detection.landmarks, classifier.config.feature, frame_size=frame_size)
    diagnostics.geometry_valid = features.geometry_valid
    result = classifier.classify(features)
    if features.geometry_valid:
        left, top, right, bottom = hand_bounds(detection.landmarks, frame_size)
        diagnostics.hand_size = (right - left, bottom - top)
        draw_hand(frame, detection)
    return result.label.value, result.confidence


def run_demo(args: argparse.Namespace) -> None:
    """Run native-resolution inference and a resizable preview; release on exit."""
    config = CameraConfig(args.camera_index, args.width, args.height)
    classifier = GestureClassifier()
    diagnostics = FrameDiagnostics((args.width, args.height), args.model_complexity,
                                   small_hand_pixels=args.small_hand_pixels)
    first_frame = True
    previous = time.perf_counter()
    try:
        with Camera(config) as camera, HandDetector(model_complexity=args.model_complexity) as detector:
            while True:
                ok, frame = camera.read()
                if not ok or frame is None:
                    raise RuntimeError('Unable to read a frame from the camera')
                if first_frame:
                    _open_preview(frame, diagnostics)
                    first_frame = False
                label, confidence = annotate_frame(frame, detector, classifier, diagnostics)
                now = time.perf_counter()
                fps = 1.0 / max(now - previous, 1e-9)
                previous = now
                draw_status(frame, label, confidence, fps, diagnostics)
                cv2.imshow(WINDOW_TITLE, frame)
                if cv2.waitKey(1) & 0xFF in (ord('q'), 27):
                    break
                if cv2.getWindowProperty(WINDOW_TITLE, cv2.WND_PROP_VISIBLE) < 1:
                    break
    finally:
        cv2.destroyAllWindows()


def _open_preview(frame, diagnostics: FrameDiagnostics) -> None:
    height, width = frame.shape[:2]
    requested = diagnostics.requested_size
    print(f'Requested capture: {requested[0]}x{requested[1]}; actual: {width}x{height}')
    print(f'Hand model: {"full" if diagnostics.model_complexity else "lite"}; inference uses actual capture size')
    if requested != (width, height):
        print('Camera resolution request not applied. No software upscaling is performed.')
    cv2.namedWindow(WINDOW_TITLE, cv2.WINDOW_NORMAL | cv2.WINDOW_KEEPRATIO)
    preview_width = min(width, 1280)
    cv2.resizeWindow(WINDOW_TITLE, preview_width, max(1, round(height * preview_width / width)))


def main() -> None:
    run_demo(parse_args())


if __name__ == "__main__":
    main()
