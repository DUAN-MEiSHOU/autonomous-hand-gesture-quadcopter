# Autonomous Hand Gesture Quadcopter

A fully embedded offline vision-based gesture controlled quadcopter system.

## Current Phase

Phase 1 - Gesture Recognition MVP

## Status

Phase 1 vision MVP implemented and verified with a laptop webcam.

## Learning Git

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
