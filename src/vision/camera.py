"""OpenCV webcam capture for the Phase 1 vision MVP."""

from __future__ import annotations

from dataclasses import dataclass

import cv2


@dataclass
class CameraConfig:
    """Configuration for a laptop webcam."""

    device_index: int = 0
    width: int = 1280
    height: int = 720


class Camera:
    """Small wrapper around ``cv2.VideoCapture``.

    Usage::

        camera = Camera()
        camera.open()
        ok, frame = camera.read()
        camera.release()
    """

    def __init__(self, config: CameraConfig | None = None) -> None:
        self.config = config or CameraConfig()
        self._capture: cv2.VideoCapture | None = None

    def open(self) -> None:
        self._capture = cv2.VideoCapture(self.config.device_index)
        self._capture.set(cv2.CAP_PROP_FRAME_WIDTH, self.config.width)
        self._capture.set(cv2.CAP_PROP_FRAME_HEIGHT, self.config.height)
        if not self._capture.isOpened():
            self.release()
            raise RuntimeError(f"Unable to open camera {self.config.device_index}")

    def read(self):
        if self._capture is None:
            raise RuntimeError("Camera is not open")
        return self._capture.read()

    def release(self) -> None:
        if self._capture is not None:
            self._capture.release()
            self._capture = None

    def __enter__(self) -> "Camera":
        self.open()
        return self

    def __exit__(self, *args) -> None:
        self.release()
