# Technical Decisions

This document records important technical decisions made during the development of the Autonomous Hand Gesture Quadcopter project.

Each decision includes:

- Context
- Decision
- Reason
- Alternatives
- Trade-offs
- Future Review

---

# TD-001 — Use MediaPipe Hands for Initial Hand Perception

## Context

The first development stage requires real-time hand detection and hand landmark extraction.

The system should initially run on a normal laptop CPU and later migrate to an onboard embedded computing platform.

The goal of Phase 1 is to validate the complete visual perception pipeline with minimum training cost.

## Decision

Use MediaPipe Hands as the initial hand perception solution.

## Reasons

MediaPipe provides:

- 21 hand landmarks
- handedness information
- real-time performance
- CPU-friendly inference
- no custom dataset requirement
- no model training requirement

The landmark representation is directly suitable for gesture classification.

## Alternatives Considered

### YOLO

Advantages:

- strong object detection capability
- mature ecosystem
- easy custom training

Disadvantages for Phase 1:

- standard detection models only provide bounding boxes
- additional landmark or gesture classification model would still be required
- requires more training and deployment effort

### Custom CNN

Advantages:

- fully customizable
- potentially good gesture classification performance

Disadvantages:

- requires dataset collection
- requires training
- lower interpretability
- unnecessary complexity for the initial MVP

## Trade-off

MediaPipe provides fast development and explainable landmarks, but may be less flexible than a fully custom perception model.

## Future Review

Reevaluate after Phase 2 or Phase 7 when more complex gestures or challenging environments are introduced.

---

# TD-002 — Use Rule-Based Gesture Classification First

## Context

The initial gesture set contains only a small number of static gestures:

- open palm
- fist
- thumb up
- thumb down
- point left
- point right

The hand landmarks already provide structured geometric information.

## Decision

Implement the first gesture classifier using geometric rules based on landmarks.

## Features

Possible features include:

- finger extension state
- joint angle
- fingertip direction
- landmark distance
- relative landmark position
- normalized direction vectors

## Reasons

Advantages:

- easy to understand
- easy to debug
- no training required
- highly explainable
- suitable for a small static gesture set

## Alternatives

### MLP

Could classify the 21×3 landmark vector.

### SVM

Suitable for relatively small feature spaces.

### Random Forest

Provides nonlinear decision boundaries and feature importance.

## Trade-off

Rule-based methods may have weaker generalization across users, viewing angles and hand shapes.

## Future Review

After collecting real-world gesture data, compare the rule-based baseline against machine-learning classifiers.

---

# TD-003 — Separate Perception from Decision Making

## Context

Visual recognition results can contain noise and occasional false classifications.

Direct mapping such as:

```text
gesture -> motor action
```

would create safety and reliability problems.

## Decision

Separate the architecture into:

```text
Perception
    ↓
Temporal Filtering
    ↓
Decision State Machine
    ↓
Command Mapping
    ↓
Safety Layer
    ↓
Flight Interface
```

## Reasons

This separation:

- reduces coupling
- improves safety
- enables independent testing
- prevents visual errors from immediately affecting flight
- makes future algorithm replacement easier

## Trade-off

Adds more software modules and slightly increases system complexity.

However, this complexity is justified by safety requirements.

---

# TD-004 — Add Temporal Filtering Before Flight Command Generation

## Context

Gesture recognition operates frame by frame.

A sequence may look like:

```text
open_palm
open_palm
fist
open_palm
open_palm
```

If every result directly generates a command, one incorrect frame may trigger dangerous behavior.

## Decision

Introduce a temporal filtering layer before decision making.

## Candidate Methods

- sliding-window majority voting
- consecutive-frame confirmation
- confidence threshold
- debounce
- command cooldown

## Reasons

Temporal filtering reduces:

- prediction jitter
- accidental triggering
- unstable state transitions

## Trade-off

Filtering introduces additional latency.

The window size must therefore balance:

- responsiveness
- stability

## Future Evaluation

Measure:

- command activation latency
- false trigger rate
- stable recognition rate

under different window sizes.

---

# TD-005 — Use a Finite State Machine for High-Level Behaviour

## Context

The same gesture should not always trigger the same action.

For example:

a movement gesture should not be accepted while the drone is disarmed.

## Decision

Use a Finite State Machine (FSM) to manage system behaviour.

Candidate states:

```text
IDLE
READY
ARMED
HOVERING
GESTURE_CONTROL
LANDING
EMERGENCY
```

## Reasons

FSM provides:

- explicit state transitions
- predictable behaviour
- simpler safety validation
- easier debugging
- easier unit testing

## Alternative

Large nested if/else logic.

Rejected because it becomes difficult to maintain as functionality grows.

---

# TD-006 — Use DIY Open Flight Platform Instead of Closed Consumer Drone SDK

## Context

The project is intended to demonstrate:

- computer vision
- embedded systems
- robotics
- control algorithms
- flight-system integration

Closed consumer drone SDKs expose primarily high-level commands and restrict access to lower-level flight behaviour.

## Decision

Use a DIY micro quadcopter with an open flight-controller ecosystem.

Initial target:

- F405-class flight controller
- Betaflight-compatible hardware

## Reasons

DIY hardware provides access to:

- flight controller configuration
- communication protocols
- PID parameters
- sensor data
- hardware integration
- ESC and motor configuration

This provides significantly more engineering and algorithm exploration than a closed SDK.

## Trade-off

DIY systems require more work in:

- assembly
- debugging
- safety
- tuning
- hardware integration

---

# TD-007 — Betaflight First, PX4/ArduPilot as Possible Future Platforms

## Context

The project starts with a small DIY quadcopter.

The first objective is reliable manual and gesture-based control rather than full autonomous navigation.

## Decision

Use Betaflight as the initial flight-control platform.

## Reasons

Betaflight is suitable for:

- small quadcopters
- mature F4/F7 flight controllers
- high-rate attitude control
- strong community support
- straightforward hardware setup

## Alternative

### PX4

Advantages:

- advanced autonomous robotics architecture
- MAVLink ecosystem
- mission planning
- position and navigation control

Disadvantages for the initial phase:

- more complex setup
- larger hardware/software requirements

### ArduPilot

Advantages:

- mature autonomous flight capabilities
- broad hardware support

Disadvantages:

- unnecessary complexity for the first small-quad prototype

## Future Review

PX4 may be considered if the project expands toward:

- autonomous navigation
- waypoint missions
- SLAM
- advanced robotics research

---

# TD-008 — Use MSP Initially for Flight Controller Communication

## Context

The onboard computing module needs to communicate with a Betaflight flight controller.

## Decision

Use MSP (MultiWii Serial Protocol) as the initial communication interface.

## Reasons

MSP integrates naturally with Betaflight and supports communication through serial interfaces.

Possible use cases include:

- telemetry
- status information
- RC/control-related data
- configuration information

## Alternative

MAVLink.

MAVLink is significantly more powerful for autonomous UAV systems but is more naturally associated with PX4 and ArduPilot.

## Trade-off

MSP is appropriate for the current platform but provides less autonomous-system abstraction than MAVLink.

---

# TD-009 — Keep Low-Level Stabilization Inside the Flight Controller

## Context

A DIY quadcopter requires high-frequency real-time attitude stabilization.

The onboard vision computer operates at a much lower and less deterministic frequency.

## Decision

Do not directly control individual motors from the vision application.

The flight controller remains responsible for:

- IMU processing
- attitude estimation
- rate control
- attitude control
- PID loops
- motor mixing
- ESC output

The vision system produces higher-level motion commands.

## Reasons

This architecture provides:

- safer operation
- real-time control
- hardware abstraction
- clearer module boundaries

It also allows the project to focus on perception-to-control integration rather than rebuilding an entire flight controller from scratch.

---

# TD-010 — Design for Fully Offline Onboard Deployment

## Context

The final aircraft should operate independently after deployment.

## Decision

The production system must not require:

- cloud AI APIs
- external computers
- internet connectivity
- remote inference

## Final Architecture

```text
Onboard Camera
       ↓
Onboard Compute
       ↓
Vision Inference
       ↓
Gesture / Decision Logic
       ↓
Flight Controller Interface
       ↓
Flight Controller
       ↓
Quadcopter
```

## Reasons

Offline onboard operation provides:

- lower latency
- stronger independence
- better reliability
- improved privacy
- realistic embedded-AI engineering experience

## Trade-off

Onboard computation introduces strict constraints on:

- CPU/GPU performance
- memory
- power consumption
- weight
- heat
- inference latency

These constraints must influence future model selection.

---

# TD-011 — Isolate the Legacy MediaPipe Hands Runtime

## Context

The MVP uses `mp.solutions.hands`. Newer MediaPipe distributions may omit this
API. The development machine also has packages with mutually incompatible
Protobuf requirements, causing runtime failures while decoding hand landmarks.

## Decision

Use a project `.venv` and the compatible dependencies in `requirements.txt`:
MediaPipe 0.10.21, Protobuf >=4.25.8 and <5, NumPy >=1.26 and <2, and one
GUI-capable OpenCV contrib distribution. Constrain indirect dependencies for
repeatable resolution with NumPy 1.x. Do not repair this project by repeatedly
changing unrelated global Python packages.

## Reasons and Trade-offs

This preserves the legacy API, provides `message_factory.GetMessageClass`, and
avoids overlapping OpenCV installations in the project environment. It uses
older compatible components and requires deliberate review before upgrades.
`requirements.txt` is a compatibility specification, not a fully frozen lockfile.

## Alternatives and Future Review

Migrating to MediaPipe Tasks would require model-asset management and an API
adapter. Reevaluate for embedded deployment or a planned dependency upgrade.
Validate runtime changes with `pip check` and a nonempty hand-result decode.

---

# TD-012 — Measure Image Detail Before Adding Body-Pose Assistance

## Context

At arm's length the user observed usable static gesture recognition; farther
away, most gestures became unreliable. Locating a hand does not guarantee
enough source-image detail to distinguish finger poses.

## Decision

- Default to requested 1280x720 capture and the full hand model, retaining CLI
  options for the original resolution and lite model.
- Use actual frame dimensions for geometry. MediaPipe image x/y use separate
  width/height normalization; relative z is scaled approximately like x.
- Display requested/actual resolution, detection latency, FPS and landmark
  pixel bounds, with immediate clearing on hand loss.
- Treat `SMALL HAND` as a configurable display heuristic, not a probability or
  classification rejection threshold. Gesture scores remain rule scores.
- Keep larger, bolder, wrapped diagnostic lettering for distant viewing.
- Defer body-pose-guided hand ROIs until capture/model comparisons justify the
  additional compute and complexity. Preserve the feature/classifier boundary.

## Evidence and Trade-offs

The development webcam accepted 640x480 and 1280x720, but returned 1280x720 for
a 1920x1080 request. Both hand models completed a sample-hand inference.
All 16 regression checks pass. The user reported a noticeable recognition-range
improvement after the combined update; this does not isolate the contribution
of resolution, model choice or geometry correction.

Higher resolution and the full model can cost FPS. Pixel bounds do not measure
sharpness, true physical size or accuracy; a compact fist has smaller bounds
than an open palm. Camera quality remains a suspected limitation, not a proven
sole cause. No calibrated maximum range or accuracy claim is established.

## Alternatives and Future Review

Consider a sharper camera and suitable lighting, measured resolution/model
comparisons, and then pose-assisted hand cropping if localization remains a
bottleneck. Cropping or interpolation cannot reconstruct missing source detail.
Temporal filtering remains a separate future stage, rather than a substitute
for better single-frame image evidence.
