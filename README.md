# Autonomous Driving Car — IROC Vienna 2026/27

[![Python 3.12](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](pyproject.toml)
[![OpenCV 4](https://img.shields.io/badge/Vision-OpenCV%204-5C3EE8?logo=opencv&logoColor=white)](autocar/perception.py)
[![Raspberry Pi 5](https://img.shields.io/badge/Compute-Raspberry%20Pi%205-A22846?logo=raspberrypi&logoColor=white)](autocar/hardware.py)
[![CAD v009/v010](https://img.shields.io/badge/CAD%20Checks-35%2F35%20PASS-22c55e)](iroc-chassis/builds/practical/latest/validation_report.md)
[![Tests](https://img.shields.io/badge/Unit%20Tests-31%2F31%20PASS-22c55e)](reports/pi5-tests.txt)
[![Acceptance](https://img.shields.io/badge/Acceptance-7%2F7%20PASS-22c55e)](reports/pi5-verification.json)

A complete **4WD differential-drive autonomous robot platform** engineered for the **28th International Robot Olympiad (IROC Vienna 2026/27 — Autonomous Robot Driving)**. The project pairs a print-ready two-tier PETG mechanical chassis (`v009` / `v010`, `149 × 176 × 116.7 mm`) with a deterministic local Python/OpenCV perception pipeline, reactive priority behavior tree, calibrated metric simulator, and Raspberry Pi 5 `lgpio` motor controller.

> **React Landing Page (`web/`):** Run `cd web && npm install && npm run dev` to launch the interactive bubble-poster showcase built with React, TypeScript, Vite, and 21st.dev design craft (or open the static offline fallback [`docs/showcase/index.html`](docs/showcase/index.html)).

![Assembled v009 Autonomous Driving Car Hero](docs/showcase/photos/hero-3q-front.png)

---

## Ultimate Demo

Full autonomous run combining all IROC mission behaviors in sequence (**Blockbar Wait → 15 cm Lane Gap Hold → Crosswalk Red/Green Traffic Light → Sudden LEGO Pedestrian Emergency Stop → Curve Tracking & Finish**), synchronized live with the real `autocar` OpenCV vision & behavior-tree telemetry:

![Ultimate Demo Preview](docs/showcase/videos/ultimate-demo-preview.gif)

| Deliverable | Format | Description |
| --- | --- | --- |
| [**Ultimate Project Showcase**](docs/showcase/videos/ultimate-demo-showcase.mp4) | 1920×1080 · 30 fps H.264 + AAC | Handheld phone footage synced with live `autocar` OpenCV Vision HUD & telemetry |
| [**Raw Handheld Phone Cut**](docs/showcase/videos/ultimate-demo-phone.mp4) | 1920×1080 · 30 fps H.264 + AAC | Pure handheld smartphone edit with original motor/servo audio and zero overlays (built by `assemble_i2v_demo.py`) |
| [**Live Simulator Capture**](docs/showcase/videos/simulator-full-mission.mp4) | 1160×820 · 60 fps H.264 | Direct 60 FPS recording of `autocar` running all four missions with zero lane violations |
| [**Google Flow (Veo 3) Demo Kit**](docs/showcase/i2v-kit/PROMPTS.md) | Frames + Prompts + FFmpeg script | Numbered Start/End frames (`i2v-kit/frames/`) & camera-locked prompts + audio-preserving [`scripts/assemble_i2v_demo.py`](scripts/assemble_i2v_demo.py) |

---

## Hardware & Mechanical Gallery (`chassis-wired-prototype-v009`)

Designed in parametric OpenSCAD (`iroc-chassis/chassis.scad`), validated across **35 digital mechanical/routing checks** and **13 CAD regression tests**, and packaged as **8 watertight production STL files (11 physical parts)** plus 3 printer fit coupons.

| Side Profile (`8 mm` clearance, `25°` camera pitch) | Top-Down Layout (`Pi 5`, `TB6612`, `XL4015`, `IMX219`) |
| :---: | :---: |
| ![Side Profile](docs/showcase/photos/studio-side.png) | ![Top-Down Layout](docs/showcase/photos/studio-top.png) |

| Front Mast, IMX219-120 & TB6612FNG Wiring | Exploded Mechanical Assembly (CAD `v009`) |
| :---: | :---: |
| ![Camera and Pi 5 Close-Up](docs/showcase/photos/closeup-camera-pi.png) | ![Exploded CAD Assembly](output/chassis-wired-prototype-v009/renders/exploded.png) |

---

## IROC Mission Showcase

| 1. Start Blockbar Wait (Clause 3.4.3 / 5.2) | 2. Crosswalk Red Light Stop (Clause 3.4.1 / 5.1.3.1) |
| :---: | :---: |
| ![Blockbar Wait](docs/showcase/missions/mission-01-barrier.png) | ![Red Traffic Light Stop](docs/showcase/missions/mission-02-traffic-light.png) |

| 3. Green Signal Release (Clause 3.4.1) | 4. Sudden Mission — LEGO Pedestrian Stop (Clause 3.4.2) |
| :---: | :---: |
| ![Green Light Go](docs/showcase/missions/mission-02b-traffic-light-green.png) | ![LEGO Pedestrian Emergency Stop](docs/showcase/missions/mission-03-pedestrian.png) |

| 5. 15 cm Lane Discontinuity Hold (Clause 3.3.3) | 6. Real-Time OpenCV Diagnostic Viewport |
| :---: | :---: |
| ![15 cm Gap Crossing](docs/showcase/missions/mission-04-gap-curve.png) | ![Simulator Viewport](docs/viewport.png) |

---

## IROC Vienna 2026/27 Compliance Matrix

![IROC Mechanical Envelope Compliance](docs/showcase/diagrams/iroc-envelope.svg)

| IROC Clause | Official Requirement | Implemented Solution | Verification |
| --- | --- | --- | --- |
| **2.2.1.1** | Robot envelope ≤ `180 × 200 × 250 mm` | **`149 × 176 × 116.73 mm`** (fits `<180 mm` on every axis) | CAD envelope check PASS |
| **2.2.3.1** | Main control must use an onboard camera | **Waveshare IMX219-120** (`25°` pitch down, Picamera2 `RGB888`) | Projection & FOV unit tests PASS |
| **2.2.5.1** | Independent onboard power source | **3S 18650 pack** (`11.1 V` nom / `12.6 V` max) + XL4015 `5.1 V` buck | Harness & clearance checks PASS |
| **3.2.1** | Surface tolerance up to `2°` slope / `3 mm` gaps | **`8.0 mm` nominal ground clearance**, recessed underside ties/heads | Clearance & geometry checks PASS |
| **3.3.2–3.3.4** | `2 cm` white lanes, `20 cm` spacing, `15–20 cm` gap | Bird-view quadratic lane-center fit + `MissingLaneHold` (`1.6 s` cap) | `7.47 mm` max offset, `0` wheels out |
| **3.4.1 / 5.1.3.1** | `3×3 cm` RGB lamp at `8 cm` height before crosswalk | Dual-band HSV red/green detector; red latches until green clears | Stops cleanly before crosswalk |
| **3.4.2 / 5.1.3.3** | Sudden pedestrian (`~4.5 cm` human model) | `<20 cm` proximity-gated contour/template classifier → Emergency Stop | Stops at `19.9 cm`, 3-frame clear release |
| **3.4.3 / 5.2** | `20 cm` blockbar at `2.5 cm` height at start | Asymmetric Top/Bottom ROI (`0..143` / `144..239`) → `BarrierWait` | Holds at start, launches after open |

---

## System Architecture & Electrical Pinout

![Electrical Architecture and GPIO Pinout](docs/showcase/diagrams/wiring-pinout.svg)

```mermaid
flowchart LR
    PWM[Motor PWM tuple] --> SIM[Exact differential-drive integration]
    SIM --> CAMERA[Metric pinhole camera projection]
    CAMERA --> FRAMES[FrameProvider: BGR frames]
    VIDEO[Recorded video / USB / CSI camera] --> FRAMES
    FRAMES --> VISION[HSV signals + Canny / white road markings]
    VISION --> BIRD[Perspective transform / lane-center fit]
    BIRD --> TREE[Priority behavior tree / PID]
    RANGE[Ultrasonic / synthetic proximity] --> VISION
    TREE --> PWM
    PWM --> DRIVER[TB6612FNG via Pi 5 lgpio]
```

### Priority Behavior Tree (`autocar/behavior.py`)

Ticked deterministically once per camera frame using **pixels and proximity only** (no ground-truth pose leakage):
1. **Emergency stop** — Red signal or `<20 cm` classified pedestrian outputs `(0, 0)` with immediate coast. Red stays latched until visible green clears it; pedestrian requires 3 consecutive clear observations.
2. **Barrier wait** — Closed blockbar holds `(0, 0)` until 3 consecutive open/clear observations.
3. **Missing lane hold** — Holds last reliable `(pwm_left, pwm_right)` command across `15–20 cm` line discontinuities (up to `1.6 s` safety cutoff) and requires 3 consecutive reliable frames (`confidence ≥ 0.55`) to return to PID.
4. **PID lane follower** — Differential steering on bird-view center error with synchronized saturation scaling capped at `50%` duty (`±127`).

### Raspberry Pi 5 Motor & Power Safety (`autocar/hardware.py`)

Only **one TB6612FNG** board is active (Channel A drives front-left & rear-left N20 motors in parallel; Channel B drives the right pair with mirrored polarity).

| Driver Signal | BCM GPIO | Physical Pin | Hardware Limit / Setting | Value |
| --- | ---: | ---: | --- | --- |
| `AIN1` / `AIN2` / `PWMA` | `5` / `6` / `12` | `29` / `31` / `32` | `motor_max_pwm` (3S ceiling) | `0.50` (`127/255`) |
| `BIN1` / `BIN2` / `PWMB` | `21` / `26` / `13` | `40` / `37` / `33` | `motor_pwm_frequency` (`lgpio`) | `10,000 Hz` |
| `STBY` | `22` | `15` | `motor_acceleration_s` | `0.20 s` soft-start |
| `VCC` / `GND` | `3.3 V` / `GND` | `1` / `6, 9` | `motor_deceleration_s` | `0.375 s` ramp |
| Optional HC-SR04 `TRIG` / `ECHO` | `23` / `24` | `16` / `18` | `motor_reverse_pause_s` / `watchdog` | `0.25 s` / `0.25 s` |

---

## Verified Performance & Real Telemetry

![Real autocar Full-Mission Telemetry](docs/showcase/charts/telemetry-run.png)

| Verification Suite | Scope | Result | Evidence |
| --- | --- | --- | --- |
| Software Unit Tests | Kinematics, projection, HSV/ROI, behavior priority, GPIO doubles, watchdog | **31 / 31 PASS** | [`reports/pi5-tests.txt`](reports/pi5-tests.txt) |
| Acceptance Runner (`--verify`) | 8 m circuit, 160 s (`25.6 m`) multi-lap loop, 15 cm gap, missions, FPS benchmark | **7 / 7 PASS** (`260 FPS`) | [`reports/pi5-verification.json`](reports/pi5-verification.json) |
| Full-Mission Showcase Run | Continuous 4-mission IROC run (`33.8 s`, `4.17 m`) | **`7.47 mm` max offset · `0` wheels out** | [`docs/showcase/telemetry/mission-events.json`](docs/showcase/telemetry/mission-events.json) |
| Mechanical CAD Validation (`v009`/`v010`) | Clearance, motor cradles, tie tunnels, camera rays, 34 routed wires, watertight STLs | **35 / 35 checks · 13 / 13 tests PASS** | [`iroc-chassis/builds/practical/latest/validation_report.md`](iroc-chassis/builds/practical/latest/validation_report.md) |

> **Scope note:** Software verification, telemetry charts, and CAD checks are real deterministic measurements from this repository. Hardware renders and showcase videos visualize the validated `v009` design executing the verified `autocar` control pipeline; physical bench calibration (actual wheel RPM, lens undistortion, sustained 3S stall current/thermals) should be performed when bringing up printed hardware.

---

## Quickstart & Commands

### Local Desktop Simulation (Python 3.10+, NumPy, OpenCV)

```bash
python -m pip install -e .
python -m autocar                       # Interactive 60 FPS simulator (Space/R/L/B/P/Q)
python -m autocar --scenario red        # Crosswalk + elevated traffic light
python -m autocar --scenario barrier    # Blockbar gate scenario
python -m autocar --scenario pedestrian # Sudden pedestrian scenario
python -m autocar --scenario gap        # 15 cm lane discontinuity test
```

### Verification & Showcase Reproduction

```bash
python -m unittest discover -s tests -v
python -m autocar --verify
python -m unittest discover -s iroc-chassis/scripts -p test_validation.py

# Regenerate the full-mission video, telemetry charts, and Ultimate Demo suite
python scripts/run_showcase_mission.py
python scripts/generate_charts_and_diagrams.py
python scripts/render_ultimate_demo.py
```

### Raspberry Pi 5 Hardware Deployment

```bash
sudo apt install python3-venv python3-picamera2 python3-gpiozero python3-lgpio gpiod
python3 -m venv --system-site-packages .venv
. .venv/bin/activate
python -m pip install -e ".[hardware]"
python -m autocar --mode csi --hardware --config config.example.json
```

---

## Repository Map

| Path | Contents |
| --- | --- |
| [`autocar/`](autocar/) | Perception, metric pinhole camera, behavior tree, differential-drive physics, Pi 5 `lgpio` driver |
| [`iroc-chassis/`](iroc-chassis/) | Editable OpenSCAD CAD (`chassis.scad`, `params.scad`, `wiring.scad`) and validation suite |
| [`output/chassis-wired-prototype-v009/`](output/chassis-wired-prototype-v009/START-HERE.md) | Print-ready oriented STLs (`print/`), renders, netlist, and validation bundle |
| [`docs/showcase/`](docs/showcase/index.html) | Interactive showcase HTML, hardware/mission photography, Ultimate Demo videos, charts, diagrams & I2V kit |
| [`rules/iro-vienna-2026-27/`](rules/iro-vienna-2026-27/index.html) | Archived official IROC Vienna 2026/27 Autonomous Robot Driving & General rules |
| [`reports/`](reports/README.md) | Recorded unit-test logs and acceptance verification JSON reports |
