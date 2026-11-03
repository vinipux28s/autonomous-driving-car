# Autonomous vehicle simulator

## Purpose

Implement the user's autonomous vehicle specification: a 3 m square local
simulation, calibrated synthetic camera, OpenCV perception, behavior tree, and
Raspberry Pi motor/camera adapters. Acceptance is measured through deterministic
pixel-based navigation and mission scenarios.

## Stack and operating context

Python 3.10+, NumPy, OpenCV. Desktop OpenCV diagnostics and headless CLI; Raspberry
Pi 4 with optional Picamera2 and gpiozero. All control and computation are local.
No web application or cloud service is part of this implementation.

## Constraints

The user specifies 20 cm lanes, 2 cm white markings on black, a 16 cm wheel track,
120 degree diagonal camera FOV, 25 degree downward pitch, and 12 cm mounting height.
Mission object heights are 8 cm (lamp), 2.5 cm (barrier), and 4.5 cm (pedestrian).
Emergency stop precedes barrier wait, missing-lane hold, and PID lane following.

## Implementation assumptions

Wheel radius, maximum RPM, PID gains, toy colors, chassis length, and dry,
slip-free instantaneous motor response are calibration assumptions because the
specification supplies no values. They are documented in README.md. The viewport
is diagnostic instrumentation for an operator; headless JSONL provides machine
readable state. Arbitrary real pedestrian recognition is outside what the supplied
toy dimensions alone can establish and requires field-specific data/calibration.
