"""Regression checks for resolution-independent geometry and diagnostics.

Run with: python -m unittest discover -s tests -v
No webcam, GUI, or network is required.
"""

import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import numpy as np
import cv2

from main import annotate_frame, parse_args, run_demo
from src.gesture.classifier import GestureClassifier
from src.gesture.features import extract_features
from src.gesture.labels import GestureLabel
from src.vision.camera import Camera, CameraConfig
from src.vision.drawing import FrameDiagnostics, diagnostic_lines, draw_status, hand_bounds
from src.vision.hand_detector import HandDetector


def palm_landmarks(width, height):
    """Encode the same projected hand with x/y/z in MediaPipe units."""
    points = [(0, 0, 0), (-.2, -.15, 0), (-.4, -.3, 0),
              (-.6, -.45, 0), (-.8, -.6, 0)]
    for x, base_y in [(-.25, -.7), (0, -.8), (.25, -.7), (.5, -.6)]:
        points.extend((x, base_y - step, -.1 * step) for step in (0, .5, .8, 1.1))
    return tuple(SimpleNamespace(x=.5 + .12*x, y=.7 + .12*y*width/height, z=.12*z)
                 for x, y, z in points)


class GeometryTests(unittest.TestCase):
    def test_same_hand_has_same_features_and_label_across_aspect_ratios(self):
        baseline = None
        for width, height in [(640, 480), (1280, 720), (1920, 1080)]:
            with self.subTest(resolution=(width, height)):
                features = extract_features(palm_landmarks(width, height),
                                            frame_size=(width, height))
                self.assertEqual(GestureClassifier().classify(features).label, GestureLabel.OPEN_PALM)
                if baseline is not None:
                    for name in features.finger_angles:
                        self.assertAlmostEqual(features.finger_angles[name], baseline.finger_angles[name], delta=1e-5)
                        np.testing.assert_allclose(features.direction_vectors[name], baseline.direction_vectors[name])
                    np.testing.assert_allclose(list(features.normalized_distances.values()),
                                               list(baseline.normalized_distances.values()))
                baseline = features

    def test_depth_is_scaled_by_image_width_like_x(self):
        features = extract_features(palm_landmarks(1280, 720), frame_size=(1280, 720))
        np.testing.assert_allclose(features.points[8] - features.points[5],
                                   [0, -1.1*.12*1280, -.11*.12*1280])

    def test_nonfinite_landmarks_produce_unknown(self):
        for value in (float('nan'), float('inf')):
            points = list(palm_landmarks(640, 480))
            points[8] = SimpleNamespace(x=value, y=0, z=0)
            features = extract_features(points, frame_size=(640, 480))
            self.assertEqual(GestureClassifier().classify(features).label, GestureLabel.UNKNOWN)

    def test_zero_frame_dimension_is_rejected(self):
        with self.assertRaises(ValueError):
            extract_features(palm_landmarks(640, 480), frame_size=(640, 0))


class DiagnosticTests(unittest.TestCase):
    def test_status_text_is_larger_bolder_and_stays_inside_640p_width(self):
        frame = np.zeros((480, 640, 3), np.uint8)
        diagnostics = FrameDiagnostics((1920, 1080), 1, hand_size=(25, 45))
        with patch('src.vision.drawing.cv2.putText', wraps=cv2.putText) as text:
            draw_status(frame, 'point_right', 1.0, 30.0, diagnostics)
        previous_bottom = 0
        for call in text.call_args_list:
            _, line, (x, y), font, scale, _, thickness, _ = call.args
            (width, height), baseline = cv2.getTextSize(line, font, scale, thickness)
            self.assertGreaterEqual(scale, .9)
            self.assertGreaterEqual(thickness, 2)
            self.assertLessEqual(x + width, 640 - 8)
            self.assertGreater(y - height, previous_bottom)
            self.assertLess(y + baseline, 480)
            previous_bottom = y + baseline

    def test_no_hand_is_distinct_from_unclassified_hand(self):
        missing = diagnostic_lines(FrameDiagnostics((1920, 1080), 1), (640, 480))
        unknown = diagnostic_lines(FrameDiagnostics((1920, 1080), 1, hand_size=(80, 120)), (640, 480))
        self.assertIn('Hand: NOT DETECTED', missing)
        self.assertIn('Hand: DETECTED | landmark span: 80x120 px', unknown)
        self.assertIn('Capture: 640x480 | requested: 1920x1080', missing)
        self.assertTrue(any('not applied' in line for line in missing))

    def test_small_hand_warning_is_configurable_and_not_a_quality_probability(self):
        small = FrameDiagnostics((1280, 720), 1, hand_size=(25, 45), small_hand_pixels=64)
        self.assertTrue(any('SMALL HAND' in line for line in diagnostic_lines(small, (1280, 720))))
        small.small_hand_pixels = 20
        self.assertFalse(any('SMALL HAND' in line for line in diagnostic_lines(small, (1280, 720))))

    def test_landmark_bounds_are_clipped_to_visible_image(self):
        points = [SimpleNamespace(x=-.1, y=.2), SimpleNamespace(x=.5, y=1.2)]
        self.assertEqual(hand_bounds(points, (100, 100)), (0, 20, 50, 99))


class ConfigurationTests(unittest.TestCase):
    def test_full_model_and_720p_are_defaults_and_old_settings_remain_selectable(self):
        args = parse_args([])
        self.assertEqual((args.width, args.height, args.model_complexity), (1280, 720, 1))
        args = parse_args(['--width', '640', '--height', '480', '--model-complexity', '0'])
        self.assertEqual((args.width, args.height, args.model_complexity), (640, 480, 0))

    def test_invalid_settings_are_rejected_before_camera_access(self):
        for args in (['--width', '0'], ['--height', '-1'], ['--camera-index', '-1'],
                     ['--model-complexity', '2'], ['--small-hand-pixels', '0']):
            with self.subTest(args=args), patch('sys.stderr'):
                with self.assertRaises(SystemExit):
                    parse_args(args)

    def test_camera_returns_native_frames_when_resolution_request_is_ignored(self):
        with patch('src.vision.camera.cv2.VideoCapture') as capture:
            frame = np.zeros((480, 640, 3), dtype=np.uint8)
            capture.return_value.read.return_value = (True, frame)
            with Camera(CameraConfig(width=1920, height=1080)) as camera:
                ok, actual = camera.read()
            self.assertTrue(ok)
            self.assertIs(actual, frame)
            capture.return_value.release.assert_called_once()

    def test_full_model_selection_reaches_mediapipe(self):
        with patch('src.vision.hand_detector.mp.solutions.hands.Hands') as hands:
            with HandDetector(model_complexity=1):
                self.assertEqual(hands.call_args.kwargs['model_complexity'], 1)
            hands.return_value.close.assert_called_once()


class PipelineTests(unittest.TestCase):
    def test_losing_hand_clears_pixel_size_and_returns_unknown_immediately(self):
        diagnostics = FrameDiagnostics((1280, 720), 1, hand_size=(200, 300), geometry_valid=False)
        detector = Mock()
        detector.detect.return_value = []
        result = annotate_frame(np.zeros((720, 1280, 3), np.uint8), detector,
                                GestureClassifier(), diagnostics)
        self.assertEqual(result, ('unknown', 0.0))
        self.assertIsNone(diagnostics.hand_size)
        self.assertTrue(diagnostics.geometry_valid)

    def test_pipeline_uses_actual_resolution_and_classifies_before_drawing(self):
        frame = np.zeros((480, 640, 3), np.uint8)
        hand = SimpleNamespace(landmarks=palm_landmarks(640, 480))
        detector = Mock()
        detector.detect.return_value = [hand]
        diagnostics = FrameDiagnostics((1920, 1080), 1)
        with patch('main.draw_hand') as drawing:
            result = annotate_frame(frame, detector, GestureClassifier(), diagnostics)
        self.assertEqual(result[0], 'open_palm')
        self.assertIsNotNone(diagnostics.hand_size)
        drawing.assert_called_once_with(frame, hand)

    def test_invalid_landmarks_do_not_reach_opencv_drawing(self):
        points = list(palm_landmarks(640, 480))
        points[8] = SimpleNamespace(x=float('nan'), y=0, z=0)
        detector = Mock()
        detector.detect.return_value = [SimpleNamespace(landmarks=points)]
        diagnostics = FrameDiagnostics((640, 480), 1)
        with patch('main.draw_hand') as drawing:
            result = annotate_frame(np.zeros((480, 640, 3), np.uint8), detector,
                                    GestureClassifier(), diagnostics)
        self.assertEqual(result, ('unknown', 0.0))
        self.assertFalse(diagnostics.geometry_valid)
        drawing.assert_not_called()
        self.assertTrue(any('INVALID GEOMETRY' in line
                            for line in diagnostic_lines(diagnostics, (640, 480))))

    def test_camera_and_detector_are_released_on_frame_read_failure(self):
        with patch('main.Camera') as camera, patch('main.HandDetector') as detector, \
                patch('main.cv2.destroyAllWindows') as destroy:
            camera.return_value.__enter__.return_value.read.return_value = (False, None)
            with self.assertRaises(RuntimeError):
                run_demo(parse_args([]))
            camera.return_value.__exit__.assert_called_once()
            detector.return_value.__exit__.assert_called_once()
            destroy.assert_called_once()


if __name__ == '__main__':
    unittest.main()
