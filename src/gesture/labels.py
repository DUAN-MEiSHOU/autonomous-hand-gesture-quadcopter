"""Canonical labels emitted by the static gesture classifier."""

from enum import Enum


class GestureLabel(str, Enum):
    OPEN_PALM = "open_palm"
    FIST = "fist"
    POINT_LEFT = "point_left"
    POINT_RIGHT = "point_right"
    THUMB_UP = "thumb_up"
    THUMB_DOWN = "thumb_down"
    UNKNOWN = "unknown"
