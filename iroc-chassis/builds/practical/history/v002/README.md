# IROC chassis workspace

Windows OpenSCAD geometry and a local mesh/physics validation pipeline, isolated
from the vehicle controller. Python 3.10+ and OpenSCAD 2021.01+ are required.

```powershell
cd C:\Users\viniw\dev\projects\autonomous-driving-car\iroc-chassis
python -m pip install -r requirements.txt
python scripts/validate_chassis.py
```

OpenSCAD is found on PATH or at `C:\Program Files\OpenSCAD\openscad.exe`.
Install it with `winget install --id OpenSCAD.OpenSCAD -e` if absent.
The runner prefers the adjacent `openscad.com` console wrapper on Windows,
as recommended by the [OpenSCAD CLI manual](https://files.openscad.org/documentation/manual/Using_OpenSCAD_in_a_command_line_environment.html).
PNG export needs a working Windows OpenGL driver, but no GUI interaction.

```powershell
# Optional executable override or isolated experiment output:
python scripts/validate_chassis.py --openscad "C:\Program Files\OpenSCAD\openscad.exe"
python scripts/validate_chassis.py --builds-dir "$env:TEMP\iroc-experiment"
# Focused regression checks; no motor or GPIO access:
python -m unittest discover -s scripts -p "test_*.py" -v
```

## Source boundaries

- `params.scad`: frozen task-supplied hardware constants. Windows read-only
  attribute and `params.sha256` guard against accidental edits. The validator
  never writes this file. Do not override its constants in geometry or CLI flags.
- `chassis.scad`: editable layout and geometry. `render_mode` selects
  `full_assembly`, `plastic_only`, `bottom_plate`, `top_plate`, or `camera_carrier`.
  `show_labels=false` removes floating assembly tags. Hardware fit cutouts use
  the supplied 0.3 mm allowance; real hardware mockups use nominal sizes.
- `hardware.json`: editable, explicitly assumed motor, friction and payload
  calibration. It never changes manufacturer dimensions. Its component masses
  add up to the current 187 g payload, including one fitted TB6612 board
  and four estimated 1 g nylon deck standoffs.
- `scripts/physics_engine.py`: pure mass/kinematic calculations.
- `scripts/validate_chassis.py`: compilation, inspection, reports and archiving.
- `builds/`: generated local versions, excluded from Git. Source versioning uses
  the surrounding repository; no nested Git repository is initialized.

## Geometry and assembly

Coordinates are millimeters: X width, +Y forward, Z up from the tire contact
plane. Limits are 120 X x 180 Y x 140 Z, not a minimum required vehicle height.
The decks are 77 x 176 x 3 mm with 8 mm corner radii. The lower deck starts at
Z=2 mm; the flush battery bridges also start at Z=2 mm. The upper deck has the
explicitly approved 25 mm clear gap above the main lower frame. `params.scad`
retains its original 35 mm design default; `deck_gap` controls the shortened
printed supports. The optimized wheelbase is 75 mm and wheel-center track is
101 mm (L/W=0.7426);
the 19 mm wheels make the overall width 120 mm. Hardware constants determine
cradles and mounting holes.

The bottom part includes four solid-bed N20 cradles with 2.4 mm sidewalls, battery
locating lips and four strap slots, XL4015 and one central TB6612 mount, and four
flat 8 mm standoff pads. The battery is transverse, resting on two flush
3 mm thick bridges. The upper part has recessed 3 mm Pi supports on 7 mm wide
bridges, a 4.5 mm perimeter, an open CSI route, and two M3 hinge ears. The carrier attaches with an M3 pivot bolt;
the camera attaches through its four M2 holes. Pi mounting holes use the
3.5 mm board-edge offset from the official drawing, not a centered 58 mm pattern.

Part exports retain assembly coordinates to preserve mass properties. Drop and
orient them on the slicer bed before printing; the camera carrier should be
laid flat. Hinges and the recessed upper frame need slicer
support/orientation planning. The 2 mm modeled ground clearance needs a physical
track check. The cradles use separate zip ties, the battery uses Velcro, and
fasteners/wiring are not generated parts.
Mockups approximate boards, connectors, tires and lens envelopes; they are not
supplier STEP models. No component collision or structural solver is included.
Fit, ground clearance and wheel-hub engagement require a measured prototype.

## Validation and history

Each run reserves the next numeric `builds/history/vXYZ/` directory and compiles
its captured sources. Existing history is never overwritten. Each complete
version includes three part STLs, three colored assembly PNG views,
source/config/script snapshots, logs,
`validation.json`, `validation_report.md`, and `score.txt`. The report ends with
an empty `## AI Changes Summary` section.

`builds/latest/` gets the most recent complete evaluation, including constraint
failures. `builds/optimal/` gets the highest unrounded score among passing builds.
A tie retains the old optimal. Changes to constants/model/calibration are flagged
because scores may no longer be comparable; the higher-score rule still applies.
History retains prior results. Missing, corrupt or nonfinite baseline scores are
treated as absent. Failed checklist items never replace an optimal build.

The validator checks watertightness, winding and positive volume on every part
STL, and checks both size and position limits. Full-vehicle bounds combine those
mesh bounds with hardware envelopes emitted by OpenSCAD using the mockup layout
and nominal dimensions. This avoids a slow, unnecessary Boolean union of touching
hardware and plastic solids. The hardware bounds are not another STL integrity
check. Negatively shifted parts cannot evade the envelope test. Text tags are excluded.
PNG files are decoded and checked for dimensions and nonblank content.

Exit codes: `0` all required checks pass; `1` complete evaluation with a failed
constraint; `2` tool/configuration/compilation/invalid-solid error. Operational
failures retain their partial history directory with `failure.txt` and logs,
and preserve previous latest/optimal snapshots. A lock prevents simultaneous
runs in the same builds folder. After a hard process crash, remove the empty
`builds/.validation-lock/` only after confirming no validator is running.

## Physics model

Plastic mass uses mesh volume / 1000 x 1.24 g/cm^3 for solid PLA. Actual infill,
material and unmodeled hardware can change mass significantly. CoM combines
the sum of the three part mesh mass properties and payload component point masses, with positions emitted
directly by OpenSCAD to prevent layout duplication in Python. Within-component
mass distribution, PCB thickness and connector envelopes are approximations.
Parts must be assembled without interpenetration; collisions are not checked.

`hardware.json` starts with an assumed 300 RPM motor, 0.02 N m stall torque,
0.75 drive efficiency and surface friction coefficients. These parameters are
not supplied in the task; measure your selected gearing and regulated voltage.
The 187 g payload includes the four motors, wheels, electronics and four
estimated 1 g nylon deck standoffs.
Only one TB6612 board is installed; the second purchased board is a spare.
Channel A feeds both left motors and channel B both right motors. Driver current
limits are not modeled by the existing four-motor kinematics.
The Pi/battery/board mass split is an estimate, not a set of measured weights.

Straight speed uses a linear torque-speed curve and rolling drag. Acceleration
analytically integrates that curve with a tire traction cap. If 1 m/s is above
the estimated terminal speed, acceleration time is `null` in JSON and
`Unreachable` in Markdown. A 43 mm wheel at 300 RPM cannot reach 1 m/s.
Pivot scrubbing torque is lateral_mu x mass_kg x g x wheelbase_m / 2, assuming
four equally loaded contacts; this is a quasi-static estimate, not a tire solver.

Score weights are mass 35%, CoM 40%, ratio 25%, with the exact normalization
printed in every report. Required physics checks are Z CoM <=25 mm and
0.60<=L/W<=0.85; L/W>1 also produces a scrubbing warning. Speed and pivot torque
warnings do not fail those task-specified checks. All metrics describe this
model, not a physical hardware certification.

## Hardware provenance

All assignments requested in `params.scad` are retained exactly, including
N20 **26.0 mm nominal body length plus 0.3 mm clearance**, excluding its shaft.
The word "verified" in the supplied header describes the task's specification;
independent verification of every supplied value is not established.

- [Raspberry Pi official hardware documentation](https://www.raspberrypi.com/documentation/computers/sbcs.html)
  provides the 85 x 56 mm Pi 4 outline and links its mechanical drawings.
  The [official Pi 4 drawing](https://datasheets.raspberrypi.com/rpi4/raspberry-pi-4-mechanical-drawing.pdf)
  gives the mounting pattern and board-edge offsets.
- [Waveshare IMX219-120 documentation](https://www.waveshare.com/wiki/IMX219-120_Camera)
  confirms the 25 x 24 mm PCB, four mounting holes and 120 degree diagonal FOV.
  It does not establish the supplied 18 mm lens protrusion or all hole dimensions.
- [Pololu's N20-form-factor family documentation](https://www.pololu.com/category/60/micro-metal-gearmotors)
  confirms a 10 x 12 mm cross section and 3 mm D-shaft for that family, but gives
  a 9 mm shaft and variant-dependent body lengths. It is not a manufacturer
  specification for the unspecified GA12-N20 listing. The supplied 9.3 mm shaft
  and 26 mm body are preserved rather than substituted from another variant.
- No exact manufacturer listing/drawing was supplied for the SAMIORE breakout,
  K346 wheel, XL4015 board variant, or LiPo pack. Their supplied outlines, hole
  pitches, lens depth and pack size remain task assumptions pending measurement.
  A chip part number alone does not establish a breakout board's mounting pattern.

The hardware file is intentionally frozen despite these verification gaps.
An intentional hardware revision must be measured/documented, have its read-only
attribute cleared, and receive an explicitly reviewed new checksum.

## Twenty-cycle optimization campaign

The campaign's [summary](builds/optimization_summary.md) records all 20 design
changes, measured scores, rejected candidates and the three most impactful
retained improvements. Each version under `builds/history/v001` through `v020`
contains newly generated STLs, PNGs and reports, with rationale appended only
under `AI Changes Summary`. The earlier setup builds are preserved in the
separate `builds/before-optimization-*` directory.

`scripts/optimize_chassis.py` checkpoints completed runs in
`builds/optimization_progress.json`. `python scripts/optimize_chassis.py 20`
resumes an incomplete campaign; a completed checkpoint performs no additional
validations. The driver compares each candidate with its retained parent and
restores that parent before the next trial after a score regression. Hardware
constants, physics code, calibration and the validator are hash-checked before
and after each validation. The final working `chassis.scad` matches the optimal
validated source.

The [single-driver continuation](builds/optimization_single_driver_summary.md)
records the ten additional versions v021-v030, the 183 g payload correction,
approved 25 mm deck gap, target checks and publication recovery for v021.
`python scripts/optimize_single_driver.py 30` resumes its separate checkpoint;
after completion it creates no additional validation runs. The source in
`builds/before-durability-optimal/` preserves that campaign's highest-scoring design;
`builds/optimal/` now selects only builds meeting the new mechanical floors.

## Durability campaign v031-v040

The mandatory floors are a 4.5 mm upper ring, 5 mm lower rails, 7 mm Pi bridges
with 6.5 mm boss surrounds, and unrelieved solid motor beds with 2.4 mm sidewalls.
The battery rests at the main lower-deck surface; both ends reserve 2.5 mm for
leads (5 mm total). Four flat 8 mm pads with 3.3 mm bores replace the printed
vertical posts. Assemble with four purchased 25 mm M3 nylon hex standoffs, 5.5 mm
across flats. Their estimated mass is included at 1 g each: payload is now 187 g;
weigh the actual parts, and recalculate if substituting heavier brass hardware.
Retention ties route outside the solid motor pedestals; there are no tunnels
beneath the motor seats. Both main plates remain 3 mm thick.

Every new validation includes mechanical geometry checks against exported STL
samples, in addition to the original four checklist items. These checks reject
an undersized ring/bridge/wall, missing motor-bed material, obstructed battery
lead space or printed support post. They do not replace a load, fatigue, layer
adhesion or physical cable-insertion test. Only builds meeting these new floors
can replace the durability optimal; v030 remains in history and in
`builds/before-durability-optimal` even though it scored higher.

`python scripts/optimize_durable.py 40` resumes the ten-cycle checkpoint without
repeating completed validation calls. See `builds/optimization_durable_summary.md`
for final measurements and the physical prototype checks still required. The
[artifact audit](builds/optimization_durable_audit.json) independently checks all
40 archived versions without running OpenSCAD or reserving another version.
