# Autonomous vehicle simulator

A local Python/OpenCV simulator and behavior tree controller for a 4WD
differential-drive vehicle. The diagnostic window shows the 3 m arena, projected
camera frame, extracted lane boundaries, active behavior, and motor PWM.

```sh
python -m pip install -e .
python -m autocar
```

Python 3.10+ is required. The only simulation dependencies are NumPy and OpenCV;
no cloud service, downloaded model, browser, or GPU is required. The `autocar`
console command is also installed. On Windows, `py` can replace `python`.

![Simulator viewport](docs/viewport.png)

## Operate the simulator

The window runs at a target of 60 frames per second. Use the labeled buttons or
these keyboard shortcuts with the window focused:

| Key | Action |
| --- | --- |
| Space | Pause / resume; pause immediately writes zero motor PWM |
| R | Reset the simulation and controller to the selected scenario |
| L | Instantiate a red lamp ahead, or toggle its red/green state |
| B | Instantiate a closed barrier ahead, or open/close it |
| P | Instantiate a pedestrian ahead, or remove/restore it |
| Esc / Q | Stop and quit |

```sh
python -m autocar --scenario red
python -m autocar --scenario barrier
python -m autocar --scenario pedestrian
python -m autocar --scenario gap
python -m autocar --headless --scenario loop --frames 3000 --telemetry drive.jsonl
python -m autocar --headless --frames 300 --realtime --pwm-stream
python -m autocar --headless --frames 120 --snapshot viewport.png
```

`loop` includes a 20 cm gap. `gap` uses the acceptance criterion's 15 cm gap.
`straight` removes gaps and mission objects for the uninterrupted circuit test;
the course still contains four quarter-circle bends. `red` adds a crosswalk and
an elevated lamp. Mission controls instantiate objects dynamically 19 cm ahead
of the current pose if that object does not already exist.

Headless runs advance deterministic simulation time without pacing unless
`--realtime` is supplied. `--frames 0` means unlimited. `--pwm-stream` emits a
literal `(pwm_left, pwm_right)` tuple each control tick. JSONL telemetry records
time, PWM, behavior, lane error, classification gating, and simulated pose.
Diagnostics and the final timing summary go to stderr, separate from the tuple
stream. Video EOF, window close, Ctrl+C, SIGTERM, and ordinary exceptions close
motor resources. Pause/reset/mission controls apply to simulation as indicated;
live/video sources expose pause and quit only.

## Pipeline and geometry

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
    PWM --> DRIVER[Optional TB6612FNG]
```

All distances use meters, angles radians, and time seconds internally. World
`x` points right, `y` up, and positive heading is counterclockwise. Camera right
is positive image `x`. The road has a black surface, 20 cm of clear lane between
the inner edges of 2 cm white boundaries, and 50 cm centerline curve radii.
The default 3 m square course is composed of `Straight` and `Curve` tiles; gap and
crosswalk surface features are configured by `World`. `World.spawn()` accepts
any number of validated `MissionObject` instances.

For track width `W = 0.16`, wheel radius `r`, and calibrated maximum wheel RPM:

```text
wheel_speed = PWM / 255 * (max_RPM * 2*pi*r / 60)
v = (v_right + v_left) / 2
omega = (v_right - v_left) / W
```

Pose integration uses the exact constant-velocity arc, with the straight-line
limit at zero angular velocity. The simulator advances at `1/60` s per tick.
Both motors on each side share one wheel-speed command. It models ideal
kinematics without inertia, motor deadband, slip, tire width, or collisions.
The displayed chassis has an assumed 8 cm front overhang; lane acceptance checks
the effective left/right wheel contact point centers.

The camera uses height 12 cm, downward pitch 25 degrees, and diagonal FOV
120 degrees at 320 x 240 pixels. Its focal length is
`hypot(width, height) / (2*tan(diagonal_FOV/2))`; the diagonal angle is not reused
as a horizontal FOV. Ground markings are projected through a metric homography.
For the IMX219 Wide preset, `config.example.json` supplies explicit horizontal
95 degree and vertical 70 degree calibration. These produce independent focal
lengths `fx = width/(2*tan(HFOV/2))` and `fy = height/(2*tan(VFOV/2))`, used
consistently by projection, ground homography, and the horizon mask. Set both axis
settings to `null` (or omit both) to use the nominal 120 degree diagonal model.
The advertised diagonal and the approximate axis angles are alternative
calibrations: at 4:3, a rectilinear 120 degree diagonal implies roughly 108.4 by
92.2 degrees; 95 by 70 degrees implies roughly 104.7 degrees diagonal. They
cannot all be imposed on one pinhole model. Measure the rectified stream's
intrinsics for the selected sensor crop; selecting an FOV does not undistort a lens.
Lamp (8 cm), gate beam (2.5 cm), and toy pedestrian (4.5 cm) heights are projected
separately in 3D. The visible footprint truncates the horizon to 90 cm for display.

The disjoint Top ROI occupies rows 0 through 143 and the Bottom ROI rows 144
through 239 at the default resolution. This asymmetric split allows the low gate
beam to enter the Top ROI near the 20 cm trigger distance. It leaves a short
near-field road view, so the lane bird view covers 7–18.5 cm forward and 48 cm
across. The actual image bounds clip its outer corners. This geometry and the
16 cm lookahead are coupled: changing pitch, ROI split, camera height, or lens
requires recalibrating the bird-view rectangle in `Perception` and the lookahead.
The pinhole model assumes a rectified camera; a wide-angle physical lens needs
camera calibration/undistortion before using these coordinates.

Perception receives **only pixels and proximity**, with no vehicle pose or track
centerline. Top ROI HSV checks cover both red hue bands and green. Bottom ROI
Canny edges support a white marking mask, which is transformed to bird view.
Paired boundary runs yield a quadratic lane-center fit; broad crosswalk stripes
are excluded. A fit must span at least 3.5 cm forward, support the lookahead point
within 5 mm, and meet `lane_min_confidence` (default 0.55). Small remnants at gap
edges cannot steer the vehicle through an extrapolated fit.
The PID error is `lane_center - bird_frame_center` in pixels,
converted to meters for gain calculation. Differential mixing preserves turn
direction and scales both sides together at PWM saturation.

The tree is a reactive selector, ticked once per frame:

1. **Emergency stop:** red light or classified toy pedestrian outputs `(0, 0)`.
   Red remains latched until a visible green signal clears it.
2. **Barrier wait:** a closed barrier outputs `(0, 0)` until open/clear evidence.
3. **Missing lane hold:** reuse the last drive tuple from a reliable lane estimate,
   preserving linear and angular velocity through a short gap. Weak lane evidence
   cannot replace that command or reset the timeout. If no previous reliable lane
   exists or loss exceeds 1.6 seconds, stop. Three consecutive reliable frames are
   required to return to PID after a gap or stop.
4. **PID lane follower:** compute and emit bounded differential motor commands.

Cheap HSV presence/absence checks run every tick. Contour candidate classification
and optional template matching run only with distance **below** 20 cm; exactly
20 cm is outside the gate. Missing range data conservatively enables checks,
while explicit infinity means clear range. Pedestrian removal and gate opening
require three clear observations before releasing a latched stop. Cheap absence
evidence permits that release when an obstacle disappears and range becomes clear.
These color/contour heuristics assume the documented toy scene and are sensitive
to lighting and occlusion; they are not a general road-pedestrian detector.

## Frame providers and Raspberry Pi 5

`--mode video --source recording.avi` replays video; `--mode camera --source 0`
opens a USB camera; `--mode csi` uses Picamera2 for the IMX219 on the Pi 5.
The camera uses the Pi 5-compatible 22-to-15-pin cable. Picamera2 `RGB888`
produces OpenCV-compatible BGR arrays ([official format implementation](https://github.com/raspberrypi/picamera2/blob/main/picamera2/request.py)).

On Raspberry Pi OS, install the OS camera/GPIO packages, create a virtual
environment that can see them, and install this project:

```sh
sudo apt install python3-venv python3-picamera2 python3-gpiozero python3-lgpio gpiod
python3 -m venv --system-site-packages .venv
. .venv/bin/activate
python -m pip install -e ".[hardware]"
python -m autocar --mode csi --hardware --config config.example.json
```

`--hardware` requires a live `camera` or `csi` source. Simulation and recorded
video never drive GPIO. GPIO imports remain optional for desktop simulation.
The adapter explicitly uses `gpiozero.pins.lgpio.LGPIOFactory`; it does not fall
back to legacy `RPi.GPIO` or pigpio on Pi 5. `lgpio` uses software-timed PWM.
Check `gpiodetect` for the **pinctrl-rp1** controller: set `gpio_chip` to its
number (commonly 0 on recent kernels, 4 on older images) if factory auto-selection
chooses the wrong device. The example's `null` uses gpiozero's detection.
See the [factory documentation](https://gpiozero.readthedocs.io/en/stable/_modules/gpiozero/pins/lgpio.html).

### One driver and two parallel motor pairs

Only **one TB6612FNG** is active; the second board is a spare. Channel A drives
front-left and rear-left motors in parallel. Channel B drives the right pair;
match the right motor terminal polarity for their mirrored mounting. Verify the
breakout silkscreen rather than assuming all modules have the same header order.

| Driver connection | BCM GPIO | Physical header pin |
| --- | --- | --- |
| AIN1 / AIN2 / PWMA, left pair | 5 / 6 / 12 | 29 / 31 / 32 |
| BIN1 / BIN2 / PWMB, right pair | 21 / 26 / 13 | 40 / 37 / 33 |
| STBY | 22 | 15 |
| VCC / GND | 3.3 V / common ground | 1 / 6 or 9 |
| Optional ultrasonic trigger / echo | 23 / 24 | 16 / 18 |

`pins.left` and `pins.right` replace the old four named channels in JSON.
`drive_4wd` has been removed because parallel motors cannot be controlled
independently. `TB6612FNG.drive(left, right)` still accepts signed `[-255, 255]`
commands. The physical wheels share each channel's output, not four GPIO PWM
channels. Old configuration keys fail validation rather than being ignored.

### 3S motor limits and stops

| Setting | Default | Meaning |
| --- | ---: | --- |
| `motor_max_pwm` | 0.50 | Absolute powered duty limit; may be lowered, cannot exceed 50% |
| `motor_pwm_frequency` | 10000 Hz | Maximum supported by the lgpio PWM API |
| `motor_acceleration_s` | 0.20 s | Zero-to-cap ramp time |
| `motor_deceleration_s` | 0.375 s | Cap-to-zero ordinary ramp time |
| `motor_reverse_pause_s` | 0.25 s | Neutral wait after reaching zero before reversing |
| `motor_watchdog_s` | 0.25 s | Command silence deadline for immediate stop |

The behavior tree scales both sides together at saturation and emits at most
`floor(255 * motor_max_pwm)` (127 by default). The GPIO adapter independently
caps direct callers to 50% duty, including negative/reverse commands. Commands
are **clamped, not multiplied by 0.5**. A background worker ramps both channels;
`drive()` returns without sleeping so vision and hazard detection continue.
A delayed worker limits each ramp step rather than jumping to full output.
`driver.applied_duty` exposes the actual signed ramped duty; PWM diagnostics and
telemetry show the requested capped command, not measured wheel speed.

An ordinary `drive(0, 0)` ramps down. `stop()`, camera EOF, pause, detected hazards,
lane-loss timeout, watchdog expiry, invalid commands, and close immediately
coast; emergency responses do not wait through a 375 ms ramp. Reversal always
ramps to zero and waits 250 ms, including after an immediate stop. If only one
side stops, that channel uses IN1=IN2=LOW and PWM=HIGH for high impedance while
the other side runs. This idle PWM-high state is **not powered motor duty**.
With both sides stopped, shared STBY is LOW and all outputs are reset. PWM LOW
alone would short-brake the motor ([Toshiba truth table](https://toshiba.semicon-storage.com/info/TB6612FNG_datasheet_en_20141001.pdf?did=10660&prodName=TB6612FNG)).

The requested 15–20 kHz cannot be provided by `LGPIOFactory`:
[lgpio `tx_pwm`](https://abyz.me.uk/lg/py_lgpio.html#tx_pwm) specifies a maximum
of **10 kHz**. Configuration rejects higher values rather than silently reducing
them. Reaching 15–20 kHz requires a separately implemented/tested RP1 hardware
PWM backend. Current timing and jitter have not been measured on the Pi.

### Power, proximity, and calibration

Battery is **3S: 11.1 V nominal / 12.6 V full**. Post-switch battery positive feeds
VM and XL4015 IN+; all grounds are common. The XL4015's 5.0–5.1 V output powers
the Pi via physical pins 2/4 with ground returns 6/9; Pi 3.3 V powers driver VCC.
Neither the PWM cap nor soft-start measures/limits current or detects a mechanical
stall. Paired motor stall current and sustained converter/driver temperatures
still require bench tests. The watchdog detects missing commands, not a jammed
wheel while valid commands continue. Software cannot guarantee motor/driver
safety on 3S or handle SIGKILL/power loss; retain an external STBY pull-down and
physical power-off path.

For GPIO/non-PD power, configure the Pi itself only after confirming the supply
and wiring capacity. Official documentation describes `PSU_MAX_CURRENT` in the
bootloader configuration for GPIO supplies and `usb_max_current_enable=1` in
`/boot/firmware/config.txt` to raise the peripheral allowance. These declare
capacity; they do not create it. The application does not edit EEPROM or boot
files. See [Raspberry Pi power configuration](https://www.raspberrypi.com/documentation/computers/configuration.html)
and the [Pi 5 power-delivery note](https://pip-assets.raspberrypi.com/categories/685-app-notes-guides-whitepapers/documents/RP-009856-WP-1-USB%20Power%20delivery%20on%20Raspberry%20Pi%205.pdf).

The preview harness does not include an ultrasonic sensor, so
`ultrasonic_enabled=false` by default. Enable it only with a fitted sensor and
appropriate echo level shifting. Without it, unknown range keeps visual
classification enabled. See [gpiozero DistanceSensor](https://gpiozero.readthedocs.io/en/stable/api_input.html#distancesensor-hc-sr04).

`config.example.json` is the chassis starting profile: **43 mm wheels, 130 mm
track**, and 0.10 m/s cruise. The retained 110 RPM and 120 mm camera height are
uncalibrated starting inputs, not measurements. `Config()` without that file
retains the legacy simulator geometry (65 mm wheels, 160 mm track) so recorded
simulation comparisons remain meaningful; both profiles enforce the new PWM cap.
Measure RPM, camera height/intrinsics, and actual motor polarity, then tune at
low speed. The CAD model's 300 RPM input is also unmeasured and is not silently
copied into firmware. GPIO tests use doubles, not connected hardware.

`--pedestrian-template target.png` enables local grayscale template matching
inside the proximity gate; it has limited scale/pose robustness. Stall detection
from real wheel/vision feedback remains future work.

## Verification

```sh
python -m unittest discover -s tests -v
python -m autocar --verify
```

The unittest suite checks kinematics, camera projection, ROI separation and red
hues, behavior priority, lane-loss timeout, PWM signs/saturation, mission recovery,
video EOF, configuration errors, and GPIO direction/PWM/watchdog cleanup with fake
pins. Regression checks cover partial gap edges, flashing/weak lane evidence, and
the second-lap departure. The acceptance runner additionally exercises an 8 m
closed-loop drive, a 160-second default-course run covering more than three laps,
15 cm gap traversal, mission stop/hold/recovery, and a 300-frame render benchmark.
It returns a nonzero exit status if any acceptance case fails.

`--verify` prints measured results and environment metadata. The rendering budget
test includes physics, frame extraction, perception, behavior selection, and
viewport composition; it excludes OS window presentation. A separate interactive
window timing check measures presentation. `reports/verification.json` records the
initial development host results; `reports/gap-fix-verification.json` records the
latest gap regression run, including its failed rendering budget check with
another simulator window open. `reports/native-interaction.json` records the original window
interaction and presentation check. Performance varies with machine load. Raspberry Pi 5
throughput, physical camera exposure/calibration, braking distance, sensor
behavior, and motor polarity still require on-device verification.

Implementation references: [OpenCV perspective transformation](https://docs.opencv.org/4.13.0/da/d54/group__imgproc__transform.html),
[HSV thresholding](https://docs.opencv.org/4.13.0/da/d97/tutorial_threshold_inRange.html),
and [video capture](https://docs.opencv.org/4.13.0/dd/d43/tutorial_py_video_display.html).
The task's numbered citation markers were not accompanied by source documents;
physical dimensions here follow the supplied specification directly.
