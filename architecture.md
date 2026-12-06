# System Architecture

# 1. Project Architecture Goal

This project aims to build a fully embedded, offline-capable micro quadcopter system with onboard vision-based gesture recognition and autonomous flight control.

The final system should run without:

* external computer
* internet connection
* cloud inference
* remote AI service

All core functions should eventually run onboard the aircraft.

---

# 2. High-Level Architecture

```text
Onboard Camera
      ↓
Image Acquisition
      ↓
Hand Detection
      ↓
Gesture Recognition
      ↓
Temporal Filtering
      ↓
Decision State Machine
      ↓
Command Mapping
      ↓
Safety Layer
      ↓
Flight Controller Communication
      ↓
Flight Controller
      ↓
Quadcopter Motion
```

---

# 3. Module Responsibilities

## 3.1 Image Acquisition Module

Responsible for capturing image frames from the camera.

Input:

* camera stream

Output:

* raw image frame

Phase 1 implementation:

* laptop webcam
* OpenCV video capture

Final implementation:

* onboard camera module

---

## 3.2 Hand Detection Module

Responsible for detecting the human hand and extracting hand landmarks.

Input:

* image frame

Output:

* hand landmarks
* handedness
* detection confidence

Phase 1 implementation:

* MediaPipe Hands

The current default is the full model (`model_complexity=1`); the lite model
remains selectable. The detector contains no gesture classification rules.
The legacy Hands API's handedness score describes Left/Right classification;
it is not a calibrated hand-detection confidence or gesture probability.

Reason:

* fast CPU inference
* no training required
* direct landmark output
* suitable for MVP validation

---

## 3.3 Gesture Recognition Module

Responsible for classifying the current hand gesture.

Input:

* hand landmarks

Output:

* gesture label
* confidence score

Initial gestures:

* open palm
* fist
* thumb up
* thumb down
* point left
* point right
* unknown

Phase 1 implementation:

* rule-based landmark geometry

Future extension:

* machine learning classifier
* sequence-based gesture recognition

---

## 3.4 Temporal Filtering Module

Responsible for reducing unstable frame-by-frame predictions.

Input:

* raw gesture labels over time

Output:

* stable gesture label

Possible methods:

* sliding window voting
* confidence thresholding
* debounce logic
* cooldown timer

Reason:

Single-frame gesture recognition is unstable. Temporal filtering prevents false triggering.

---

## 3.5 Decision State Machine

Responsible for deciding whether a gesture should trigger a system state change.

Input:

* stable gesture label
* current drone state

Output:

* high-level system action

Example states:

```text
IDLE
ARMED
TAKEOFF_READY
HOVERING
GESTURE_CONTROL
LANDING
EMERGENCY_STOP
```

Reason:

The drone should not directly execute every detected gesture. A state machine makes behavior safer and more predictable.

---

## 3.6 Command Mapping Module

Responsible for converting high-level actions into flight commands.

Input:

* decision output

Output:

* flight command

Example mapping:

```text
open_palm  -> TAKEOFF
fist       -> LAND
thumb_up   -> ASCEND
thumb_down -> DESCEND
point_left -> MOVE_LEFT
point_right-> MOVE_RIGHT
```

Important:

This module does not directly spin motors. It only prepares commands for the flight interface.

---

## 3.7 Safety Layer

Responsible for preventing unsafe command execution.

Safety rules:

* never arm automatically on startup
* never take off without explicit confirmation
* never send continuous movement command without timeout
* always support emergency stop
* ignore unstable or low-confidence gestures
* require cooldown between critical commands

Reason:

Drone projects can be dangerous. Safety logic must be designed before real hardware integration.

---

## 3.8 Flight Controller Communication Module

Responsible for communicating with the flight controller.

Input:

* safe flight command

Output:

* protocol packet / serial message

Possible protocols:

* MSP for Betaflight
* MAVLink for PX4 / ArduPilot in future versions

Phase 1:

* not implemented

Future:

* UART communication
* command packet generation
* response parsing

---

## 3.9 Flight Controller

Responsible for low-level stabilization and motor control.

Examples:

* Betaflight
* PX4
* ArduPilot

Responsibilities:

* attitude stabilization
* motor mixing
* PID control
* sensor fusion
* ESC output

Important:

The application layer should not directly control motors.

---

# 4. Phase-Based Architecture Evolution

## Phase 1 — Vision MVP

```text
Frame (actual camera resolution)
  ↓
Hand Landmarks (MediaPipe Hands)
  ↓
Feature Extraction (aspect-corrected geometry)
  ↓
Gesture Classification (single-frame rules)
  ↓
Visualization (gesture, FPS, capture and hand-size diagnostics)
```

No drone control.

Goal:

Validate visual perception pipeline.

Implemented as of 2026-12-06. `main.py` composes `src/vision/camera.py`,
`src/vision/hand_detector.py`, `src/gesture/features.py`,
`src/gesture/classifier.py` and `src/vision/drawing.py`.
`src/gesture/labels.py` defines the canonical gesture labels.

Capture defaults to a requested 1280x720, but the camera may return another
size. No software upscaling is used to claim additional detail. Feature
extraction receives actual `(width, height)`, converts x/z using width and y
using height, and normalizes distances by palm size. The classifier only
consumes extracted features. Visualization is applied after inference.

Display diagnostics distinguish missing hands, invalid geometry and detected
hands whose features do not match a gesture rule. Pixel-size hints do not gate
classification. Larger text and word wrapping improve viewing readability.
Temporal filtering, body-pose/ROI assistance and downstream control stages
remain future work.

---

## Phase 2 — Gesture Engine

```text
Gesture Recognition
  ↓
Temporal Filtering
  ↓
Stable Gesture Output
```

Goal:

Improve gesture stability and reliability.

---

## Phase 3 — Decision Layer

```text
Stable Gesture
  ↓
State Machine
  ↓
Command Mapping
```

Goal:

Convert perception result into safe high-level behavior.

---

## Phase 4 — Communication Layer

```text
Command
  ↓
Safety Layer
  ↓
UART / MSP
  ↓
Flight Controller
```

Goal:

Connect software system to flight controller.

---

## Phase 5 — Hardware Integration

Goal:

Integrate DIY quadcopter hardware and validate command response safely.

---

## Phase 6 — Control Algorithm Optimization

Focus:

* PID tuning
* response smoothing
* rate limiting
* motion stability

---

## Phase 7 — Visual Servoing

```text
Hand Position
  ↓
Image Error
  ↓
Control Correction
  ↓
Drone Motion
```

Goal:

Enable the drone to follow hand position using vision-based feedback.

---

## Phase 8 — Fully Embedded Deployment

Goal:

Deploy the complete system onboard with offline execution.

---

# 5. Design Principles

## 5.1 Safety First

No module should directly arm, take off, or move the drone without passing through the safety layer.

---

## 5.2 Modular Design

Each module should have a single responsibility.

---

## 5.3 Offline First

The final system should not rely on cloud APIs or internet access.

---

## 5.4 Explainable First

Early versions should prefer explainable rule-based methods before complex models.

Reason:

This makes debugging easier and helps build project understanding.

---

## 5.5 Incremental Development

Do not implement drone control before the vision pipeline is stable.

---

# 6. Technical Decision Records

The following decisions are recorded in `docs/technical_decisions.md`:

* Why MediaPipe is selected for Phase 1
* Why YOLO is not selected for Phase 1
* Why rule-based gesture recognition is used first
* Why temporal filtering is needed
* Why state machine is required
* Why flight control must go through a safety layer
* Why Betaflight / MSP is selected initially
* Why PX4 / MAVLink may be considered later
* Why Phase 1 uses an isolated, version-compatible dependency environment
* Why actual-resolution geometry and capture/model comparison precede body-pose assistance
