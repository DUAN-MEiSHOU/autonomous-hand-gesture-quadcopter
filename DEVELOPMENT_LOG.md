# Development Log

## 2026-06-03

- Project initialized
- Defined system architecture
- Created AGENTS.md
- Started Git setup

## 2026-06-10

- Successfully initialized Git repository
- Connected GitHub remote repository
- Completed first project synchronizationgit add .

## 2026-12-06 — Phase 1 capture, geometry, and readability update

- Completed the laptop webcam vision MVP: frame capture, 21 hand landmarks,
  geometric feature extraction, six static gesture labels plus `unknown`, and visualization.
- Established a project `.venv` with compatible MediaPipe 0.10.21, Protobuf 4.x,
  NumPy 1.x and GUI-capable OpenCV dependencies, avoiding global-package conflicts.
- Added CLI settings for camera index, capture width/height, lite/full hand model,
  and the diagnostic small-hand pixel threshold.
- Default capture/model settings are now 1280x720 and the full model. Original
  640x480/lite settings remain selectable for comparison.
- Geometry uses the actual frame size: x/z are scaled by width, y by height,
  before computing angles, palm-normalized distances and direction vectors.
- Added actual/requested resolution, detection time, landmark bounds and
  small-hand hints; hand loss immediately clears previous hand diagnostics.
- Enlarged overlay text from scale 0.55 to 0.9, stroke 1 to 2 and line spacing
  24 to 36, with word wrapping for narrower frames.

### Validation

- All 16 automated regression checks pass without a camera, GUI or network.
- Webcam smoke tests processed 20 frames per configuration for 640x480/lite,
  1280x720/full and requested 1920x1080/full, with cleanup on completion.
- The tested camera returned 1280x720 when 1920x1080 was requested; the UI reports
  this fallback rather than claiming native 1080p.
- Both lite and full models successfully decoded a hand sample and completed
  feature extraction, classification and drawing. The sample was fetched only
  for development verification; application inference requires no network.
- The user confirmed that the live preview works and reported a noticeably
  longer usable recognition distance in the updated version.

### Limits and follow-up

- No quantitative accuracy, FPS benchmark, or maximum-distance guarantee has
  been established. The manual distance improvement is qualitative.
- Camera sharpness, lighting and hand pixel size are suspected remaining
  constraints; camera limitations have not been isolated in a controlled comparison.
- Slightly bent fingers can still fail the open-palm rule. Gesture rules were
  not relaxed in this release, allowing capture/model changes to be assessed.
- Body pose/hand ROI assistance remains a possible later experiment, not an
  implemented feature. It cannot restore missing detail in the original image.
- Temporal filtering, command mapping and all aircraft-control code remain unimplemented.
