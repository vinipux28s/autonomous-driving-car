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

## Frame providers and Raspberry Pi

`FrameProvider` exposes `read() -> BGR ndarray | None` and `close()`. `None` means
EOF or capture failure and stops motor output. Providers are interchangeable:

```sh
python -m autocar --mode video --source recording.avi
python -m autocar --mode camera --source 0
python -m autocar --mode csi
```

Recorded video and USB capture are resized to the configured dimensions. Source
frames should have the same aspect ratio and camera calibration. Video processing
is paced to the configured control rate, rather than preserving arbitrary input
file timestamps. Monitor mode computes PWM without accessing GPIO.

For a Raspberry Pi OS installation, use OS packages for Picamera2 and OpenCV when
available. A virtual environment with `--system-site-packages` can use those
camera packages. Install the local package with `--no-deps` when OpenCV/NumPy are
already provided by the OS, and install gpiozero for motor/sensor operation.

```sh
python -m pip install -e ".[hardware]"
python -m autocar --mode csi --hardware --config config.example.json
```

Picamera2 is an optional OS-level dependency and is imported only in CSI mode.
The `RGB888` format produces OpenCV-compatible BGR arrays, as described in the
[official Picamera2 format table](https://github.com/raspberrypi/picamera2/blob/main/picamera2/request.py).

`--hardware` is accepted only with a live `camera` or `csi` source, and explicitly
routes commands to two TB6612FNG boards. Simulation and recorded video cannot drive hardware.
The default wiring uses BCM numbering:

| TB6612FNG / sensor connection | BCM GPIO |
| --- | --- |
| Driver 1: AIN1 / AIN2 / PWMA (front left) | 5 / 6 / 12 |
| Driver 1: BIN1 / BIN2 / PWMB (rear left) | 16 / 20 / 18 |
| Driver 2: AIN1 / AIN2 / PWMA (front right) | 21 / 26 / 13 |
| Driver 2: BIN1 / BIN2 / PWMB (rear right) | 19 / 25 / 17 |
| Shared STBY on both boards | 22 |
| Ultrasonic trigger / echo | 23 / 24 |

`TB6612FNG.drive(left, right)` applies each side's speed to both of its wheels.
`drive_4wd(fl, rl, fr, rr)` controls the four wheels independently. Speeds use
`[-255, 255]`, mapped to gpiozero PWM duty cycles `[0, 1]`. The named channel
attributes are `front_left`, `rear_left`, `front_right`, and `rear_right`.
The driver uses software-capable `PWMOutputDevice` outputs on all four PWM pins,
including GPIO 17, at 1000 Hz by default (`pwm_frequency` in the constructor).
This mapping does not use PCA9685 or I2C.

The adapter disables shared standby before changing direction, starts disabled,
and drives standby low when all wheels stop. Commands, watchdog stops, and
cleanup use the same lock. The watchdog waits for the command's 250 ms deadline,
rather than polling at intervals beyond that timeout; OS scheduling can add
latency, so this is not a hardware-real-time guarantee. It zeros all four PWM
outputs and directions if updates stop. `close()` stops all wheels, joins the
watchdog, and releases all 13 GPIO devices; repeated calls are safe. Allocation
failures release pins already acquired. A watchdog thread can stop motors while
capture is blocked. Process termination or power loss still requires an external
STBY pull-down / physical stop arrangement; software cleanup cannot handle SIGKILL.
Use the motor supply, common ground, driver current capacity, and sensor voltage
interface appropriate to the actual chassis. The
[gpiozero DistanceSensor documentation](https://gpiozero.readthedocs.io/en/stable/api_input.html#distancesensor-hc-sr04)
describes echo level shifting and distance measurement. No echo is treated as
unknown range so classification stays enabled.

`config.example.json` contains calibration values and all pin assignments. Start
with wheel radius / RPM and camera calibration, then tune gains at a low speed.
The assumed 3.25 cm wheel radius, 110 RPM, 0.16 m/s cruise speed, and PID gains
are implementation defaults, not measurements from a supplied physical chassis.
Unknown settings, conflicting pins, invalid PWM, and invalid timesteps are rejected.
`--pedestrian-template target.png` optionally enables local grayscale template
matching inside the proximity gate; provide a nonconstant target template taken
with the physical camera. Template matching has limited scale/pose robustness.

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
interaction and presentation check. Performance varies with machine load. Raspberry Pi 4
throughput, physical camera exposure/calibration, braking distance, sensor
behavior, and motor polarity still require on-device verification.

Implementation references: [OpenCV perspective transformation](https://docs.opencv.org/4.13.0/da/d54/group__imgproc__transform.html),
[HSV thresholding](https://docs.opencv.org/4.13.0/da/d97/tutorial_threshold_inRange.html),
and [video capture](https://docs.opencv.org/4.13.0/dd/d43/tutorial_py_video_display.html).
The task's numbered citation markers were not accompanied by source documents;
physical dimensions here follow the supplied specification directly.
