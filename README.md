# Autonomous Hand Gesture Quadcopter

A fully embedded offline vision-based gesture controlled quadcopter system.

## Current Phase

Phase 1 - Gesture Recognition MVP

## Status

Phase 1 vision MVP implemented and verified with a laptop webcam, with
configurable capture resolution, lite/full hand models, and distance diagnostics.

The 2026-12-06 manual test reported a noticeable increase in usable recognition
distance after the capture/model/geometry update. This is qualitative feedback,
not a measured accuracy or maximum-range benchmark. Camera image detail remains
a suspected limitation; a camera comparison is still needed to confirm it.

This release remains a single-frame, offline vision demo. Temporal filtering,
body-pose-assisted hand localization, and flight-control integration are not implemented.

## Run the Phase 1 demo (Windows / PowerShell)

Use a dedicated environment: other projects (such as PaddlePaddle) may require
a Protobuf version that is incompatible with MediaPipe Hands.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe main.py
```

Run these commands from the repository root. No environment activation is needed.
If the Python launcher is unavailable, use your Python 3.12 executable in the
first command. Select `.venv\Scripts\python.exe` as your editor's
Python interpreter as well. Press Q or Escape to exit the demo.

The pinned MediaPipe version provides the legacy `mp.solutions.hands` API.
Its packet decoding requires Protobuf 4.x; Protobuf 3.20.x does not provide
`message_factory.GetMessageClass`. The requirements also select one GUI-capable
OpenCV distribution and NumPy <2, as required by MediaPipe 0.10.21.

## Compare capture resolution and hand models

The demo now requests 1280x720 capture and the full hand model by default.
The camera may ignore a resolution request: the overlay and startup output show
the actual frame dimensions. Inference uses those actual frames, without
software upscaling. Resizing the preview window does not change inference size.

Compare one setting at a time under the same lighting and camera position:

```powershell
# Original capture/model settings, with corrected geometry and new diagnostics
.\.venv\Scripts\python.exe main.py --width 640 --height 480 --model-complexity 0
# Higher capture resolution, same lite model
.\.venv\Scripts\python.exe main.py --width 1280 --height 720 --model-complexity 0
# Same resolution, full model (also the new default)
.\.venv\Scripts\python.exe main.py --width 1280 --height 720 --model-complexity 1
# Try 1080p if the camera supports it
.\.venv\Scripts\python.exe main.py --width 1920 --height 1080 --model-complexity 1
```

Use `--camera-index 1` to select another camera. Quit each run before starting the
next. Higher resolution/model complexity may reduce FPS and does not guarantee
better recognition at a particular distance. A camera's internal upscaling
cannot be detected from frame dimensions alone.

The overlay shows actual/requested resolution, model, detection time, FPS,
gesture rule score, and the visible landmark bounding-box dimensions in pixels.
The yellow rectangle encloses landmarks; it is not an independent hand detector.
`Hand: NOT DETECTED` means MediaPipe returned no hand. `Hand: DETECTED` with
`Gesture: unknown` means landmarks exist but no gesture rule was accepted.
Invalid/degenerate landmarks are reported separately and yield `unknown`.

`SMALL HAND` is only a diagnostic hint when the landmark box's shorter side is
below 64 pixels. This is not a calibrated quality score, blur measurement, or
classification rejection threshold; a fist naturally has a smaller box than
an open palm. Configure it with `--small-hand-pixels 48`. Hand loss immediately
clears diagnostics and returns `unknown`; no temporal filtering is used.

Feature extraction now requires the **actual** `(width, height)` via
`extract_features(landmarks, frame_size=(width, height))`. It converts x/y to
pixels and scales relative z by image width before computing geometry, then
normalizes distances by palm size. This corrects aspect-ratio distortion but
does not turn the landmarks into metric 3D coordinates.

## Overlay readability

Status lettering is larger and bolder for viewing from farther away, with
automatic word wrapping and an expanded background panel. In
`src/vision/drawing.py`, `TEXT_SCALE = 0.9` controls size,
`TEXT_THICKNESS = 2` controls stroke width, and `TEXT_LINE_SPACING = 36` controls
line spacing. The previous values were 0.55, 1, and 24 respectively.

If you change the scale again, review line spacing and available image height
as well. Enlarging the overlay or preview does not improve captured image detail.

## Regression checks

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

The 16 regression checks need no camera, GUI, or internet connection. They cover
aspect-ratio/depth scaling, invalid geometry, CLI validation, camera fallback,
diagnostic state reset, cleanup, and enlarged text fitting a 640x480 frame.

In the development webcam smoke test, 640x480 and 1280x720 requests were accepted;
a 1920x1080 request returned 1280x720. Both hand models also decoded and
classified a hand sample successfully. These checks verify operation, not
long-distance recognition accuracy. See [DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md)
for the release record and [docs/roadmap.md](docs/roadmap.md) for pending work.
