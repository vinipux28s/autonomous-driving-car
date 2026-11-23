# Practical chassis test prototype

Revision `practical-prototype-1`, 23 November 2026. This replaces the physically
unsuitable optimized chassis. The old sources and optimization history remain in
`builds/`; [earlier documentation](docs/legacy-chassis.md) is historical.

This is a **fit-and-load prototype**, with actual CAD exports and digital checks.
Photo estimates are not measurements. Print the small samples before committing
to both decks. Physical fit, stiffness, temperature and driving remain untested.

## Layout and changes

| Item | Test design |
| --- | --- |
| Overall nominal vehicle | 149 mm wide × 176 mm long × approximately 117 mm high |
| Lower/upper deck | 104 × 176 mm, 4 mm sections; 8 mm perimeter rails, raised upper ribs |
| Clearance | 8 mm nominal to lowest fitted non-wheel hardware/plastic; accept only ≥6 mm loaded |
| Wheelbase / wheel-centre track | 130 / 130 mm; existing nominal 43 × 19 mm tires |
| Deck separation | 35 mm clear, using four purchased spacers |
| Battery candidate envelope | 95 transverse × 80 fore/aft × 25 high, on continuous lower floor |
| Battery service | Release two top straps, disconnect, remove right gate, slide whole holder out sideways |
| Motor retention | Raised bed, side locators, front/rear stops, removable screw cap, two independent tie tunnels |
| Converter | Removable 86 × 62 mm carrier, nominal 70 × 50 mm board, 8 mm underside spacer gap |
| Holeless driver | Edge-supported removable carrier and open screw retainer, free header space |
| Pi | Four 6 mm printed supports; front connector clearance above the upper rim |
| Camera | Separate mast, pivot carrier, initial 25° downward tilt |

Coordinates: X width, +Y forward, Z=0 nominal tire contact. Lower deck is Z=8–12;
upper deck Z=47–51. Battery occupies Z=12–37; ten millimetres remain above the
holder for restraint/service. The side opening between tire envelopes is 87 mm,
leaving 3.5 mm at either end of the 80 mm candidate holder. The gate is removable
with the upper deck installed. Disconnect and route leads above the floor,
outside the withdrawal prism. The service render shows the holder and gate
withdrawn; straps have first been removed.

The original 120 mm width assumption conflicted with the current category rules.
The accepted official allowance is **18 × 20 × 25 cm** (unlabeled axes); this test
stays below 180 mm on every axis. [Local rules archive](../rules/iro-vienna-2026-27/index.html)
contains official source links, provenance, offline text and locally generated
PDF reading copies. Check updates before competition.

## Evidence and dimensions that still need fitting

The seven photos in `/home/vinipux28/Downloads/kolichka` show a rigid 18650 holder,
a broad CC/CV converter with underside solder/resistor protrusions, and a red
holeless driver with vertical headers. The holder appears roughly 90 × 70–75 ×
18–22 mm; the larger 95 × 80 × 25 candidate is a fit hypothesis. Perspective and
uncalibrated phone measurements prevent guaranteed dimensions. Cell labels show
3.7 V Li-ion; cell count, pack wiring, current capability and protection are not
established by these photographs.

Converter footprint, actual hole pitches and tallest underside protrusion must
be checked against the carrier before printing the decks. X slots accept an
initial 60 mm hole pitch; Y starts at 40 mm and is parametrized. Current guarded
pitch range is X=40–62 and Y=28–44 mm; this is not a guarantee that every board in
that range fits its component layout. Use 7 mm OD washers across the 3.5 mm slots.
The 8 mm gap clears the modeled 4 mm protrusion without contact. Do not place
conductive protrusions against hardware or plastic.

The driver retainer overlaps only the short PCB edges; its inner edge is 0.6 mm
beyond the nominal 18 mm header length. Check actual solder, components, wires
and edge bearing surfaces before tightening. Carrier dimensions must follow the
actual PCB if the nominal 20.32 mm square is inaccurate.

Motor body/shaft and wheel-hub dimensions remain nominal. The modeled shaft
engagement proxy is 5.8 mm; wheel-hub boss shape is not known. Verify the actual
hub seats securely without contacting the 2 mm front stop. Nominal stop-to-tire
clearance is 1.5 mm per side. Clamp ears have a tightening gap; snug them evenly
until the motor body is captured. Ties contact the motor crown because sidewalls
end approximately 6 mm below it. Clamp retention is not yet load-tested.

## Fit samples and printing

Exported STLs preserve assembly coordinates for mass calculations. **They are
not prearranged on the print bed.** Translate each to the bed and orient it:

| STL | Quantity | Orientation / purpose |
| --- | ---: | --- |
| `motor_fit_base` | 1 first | Flat underside; actual motor bed, stops, tie bridges, bolt/nut pockets |
| `motor_fit_cap` | 1 first | Flat cap roof down; test actual motor and two ties |
| `battery_fit_gauge` | 1 first | Flat ring, 96 × 81 mm opening for the 95 × 80 candidate footprint |
| `bottom_plate` | 1 | Flat underside down |
| `top_plate` | 1 | Flat underside down, ribs upward |
| `motor_caps` | 1 file = 4 caps | Separate/arrange four bodies, flat roofs down |
| `battery_gate` | 1 | Flat foot faces down |
| `buck_carrier` | 1 | Flat base down; test board/spacers before decks |
| `driver_carrier`, `driver_retainer` | 1 each | Flat bases down; test actual board/headers before decks |
| `camera_mast` | 1 | Lay its broad rear face flat; inspect foot/bolt-hole supports |
| `camera_carrier` | 1 | Undo its 25° assembly tilt, then lay broad back face flat; inspect pivot supports |

The battery gauge checks footprint only; it cannot confirm holder height, wires,
strap path or side-service clearance. Fit samples must use the same material,
printer, extrusion calibration and orientation as the corresponding final parts.

Starting process: PETG, 0.4 mm nozzle, 0.20 mm layers, five perimeter walls, six
solid top/bottom layers, 35% gyroid infill. Use solid modifiers at motor seats,
nut pockets, screw bosses and clamp roofs. These are proposed settings, not
validated strength values. Use the filament maker's temperature/cooling profile.
Inspect the 3.6 mm tie bridges on the motor sample; reject sag that blocks ties.
Do not drill away a locating wall to force a fit. Change the corresponding
parameter and re-export if actual hardware differs. Do not rely on screw torque
to flatten a warped deck.

## Fasteners and assembly

Proposed hardware below assumes conventional metric nuts. Check actual head,
nut and thread dimensions on the coupons. Lengths are measured under the head.
Use flat washers where described and tighten against real bearing surfaces.
No screw or tie tail may project below Z=8 in the nominal assembly.

| Use | Hardware |
| --- | --- |
| Deck spacing | 4 × 35 mm M3 female/female nylon spacers; 8 × M3×8 screws |
| Motor caps | 8 × M3×20 screws, 8 × M3 nuts; 8 ties, 2.5–3.0 mm wide |
| Battery gate | 2 × M3×10 screws/nuts; 2 × 20 mm hook-and-loop straps |
| Converter carrier to deck | 4 × M3×16 screws/nuts |
| Converter to carrier | 4 × 8 mm M3 female/female spacers, 8 × M3×6 screws; 4 × 7 mm OD washers under the slots |
| Driver carrier to deck | 2 × M2×15 screws/nuts |
| Driver retainer | 2 × M2×12 screws and captive nuts |
| Pi to printed supports | 4 × M2.5×16 screws/nuts |
| Camera mast to deck | 2 × M3×16 screws/nuts |
| Camera pivot | 1 × M3×45 screw, nut and suitable thin washers |
| Camera PCB | 4 × M2×10 screws/nuts; check lens-side component access |

Deck lower screws require heads no larger than 6 mm diameter × 2.4 mm height.
They seat inside 2.5 mm deep recesses, leaving 1.5 mm deck material. Each lower
M3×8 penetrates its spacer about 6.5 mm: purchase sufficient female thread depth
or select a shorter screw after checking engagement. Upper penetration is 4 mm.

Motor nuts must seat **against the roof of their 5.1 mm pockets**, not flush with
the underside. Hold each nut up while starting the cap screw; the M3×20 then
engages it without projecting below the floor. Test on the sample. Seat gate
nuts similarly against their shallower pocket roofs.

Converter spacers must be threaded female/female, not plain sleeves. The lower
M3×6 engages approximately 3 mm minus washer thickness. Lower head plus washer
must total ≤2.9 mm to fit the 3 mm deck/carrier gap (head ≤2.4, washer ≤0.5 mm).
The spacer attaches to the carrier first; then fasten the carrier to the deck.
Upper M3×6 has approximately 4.4 mm engagement through the 1.6 mm board. All
nominal spacers must accept these thread depths without bottoming out.

Assemble/fit the motors, spacers, gate and straps on the lower deck first. Check
all four wheels freely rotate, then install the upper deck and carriers. Keep
motor terminals accessible behind the stops. Route ties through the enclosed
passages above the floor; trim/position heads and tails above the floor and away
from tires. Straps go over the battery, never under the vehicle. Secure harnesses
to the frame so unplugging the holder does not pull the driver or converter.

## Physical acceptance checks — pending

These are proposed prototype acceptance criteria, not claims of completed tests
or competition requirements. Record dimensions, photos and results before a full
print or driving release.

1. Fit actual motor, cap, nut and two ties to the sample. The body must sit flat,
   terminals and shaft stay free, and both axial stops must locate the body.
   Apply a measured 5 N to the body in each horizontal direction without loading
   the shaft; reject detectable free play or more than 0.2 mm permanent movement.
   This is an initial handling check, not a substitute for measured drive loads.
2. Fit the complete holder to the footprint gauge; measure its height with leads
   and straps. Trial the converter and driver carriers with connected wiring.
   Verify standoff electrical clearance and edge-only driver retention.
3. After assembly, weigh the actual vehicle and update `hardware.json`. On a flat
   surface with the real battery, a 6 mm gauge must pass below all non-wheel
   parts, screws and restraints. Roll manually over a 3.3 mm seam and a 2.2°
   transition without grounding, tire rubbing or wheel unloading. These values
   cover the rule's stated 3 mm/2° plus 10% tolerances in a simple bench test.
4. Remove/reinstall the complete holder twenty times with the upper deck fixed.
   Require free withdrawal, accessible disconnect/gate screws and no damaged
   insulation, loosened electronics or strap contact with tires.
5. Load with actual hardware, lift by intended frame handling points and compare
   deck shape before/after. Reject cracks, loose nuts or permanent deformation;
   record loaded deflection. Repeat motor restraint checks after 24 hours to
   detect clamp relaxation. No calculated stiffness limit has been established.
6. Progress from wheels-off-floor electrical checks to slow rolling turns. Check
   current, converter/driver temperature, screw retention and tire clearance.
   Run at least a full competition-duration trial before release. Do not hold a
   stalled motor. Electrical protection and two-motors-per-driver-channel current
   compatibility still need verification with the actual motors and voltage.

The inherited unmeasured torque/friction model predicts that stationary pivoting
may exceed available yaw torque. Start with rolling turns and verify the real
motors; this chassis is not certified to pivot. The solid-PETG estimate is roughly
216 g plastic / 617 g complete at the assumed 220 g battery mass; 35% infill is
not the same as 35% of solid mass. The slicer and actual scale must settle this.
The previous 25 mm CoM, 75 g plastic and 0.60–0.85 wheelbase/track goals are no
longer hard acceptance limits; diagnostic warnings remain visible.

## Digital validation and reproducibility

Python 3.10+ and OpenSCAD 2021.01+ are required. From this directory:

```sh
python -m pip install -r requirements.txt
python scripts/validate_chassis.py
python -m unittest discover -s scripts -p 'test_*.py' -v
```

Windows OpenSCAD can be supplied using `--openscad` if absent from PATH. Rendering
needs a working OpenGL display. The runner snapshots source and configuration,
exports nine STL groups (twelve physical parts), three fit samples, and six views,
then records mesh integrity, connected pieces, nominal bounds and selected
clearance samples. A continuous swept battery prism checks the path between
installed and withdrawn positions, including remaining wheels/spacers.

Results are in `builds/practical/history/vXYZ/` and `builds/practical/latest/`;
legacy campaign outputs remain separate. `optimal/` retains the inherited score
mechanism for compatibility; that score is **not** proof of practical superiority.
Exit 0 means digital checks pass, 1 a completed check failure, 2 a tool/mesh error.
Full STL bounds and hardware envelopes must fit 180 mm on each axis. Fit samples
are excluded from vehicle mass. The checks sample selected regions and do not
provide exhaustive interference, stress, fatigue, thermal or wiring analysis.

`params.scad` contains nominal hardware and explicit fit hypotheses. Its revision
checksum prevents accidental edits; intentional measured changes require reviewing
and updating `params.sha256`. `redesign-decisions.json` records the rationale and
physical unknowns. Do not run the old optimization scripts against this revision:
their geometry edits and old scoring objectives target the previous chassis.

## Hardware provenance

- [Pi 4 official mechanical drawing](https://datasheets.raspberrypi.com/rpi4/raspberry-pi-4-mechanical-drawing.pdf): board outline and offset mounting pattern.
- [Waveshare IMX219-120 documentation](https://www.waveshare.com/wiki/IMX219-120_Camera): nominal PCB outline and diagonal FOV; exact lens envelope remains assumed.
- [Pololu micro metal gearmotors](https://www.pololu.com/category/60/micro-metal-gearmotors): cross-section/shaft family reference only; not proof of the particular GA12-N20 body length, torque or hub engagement.
- Pack, converter variant, driver layout and underside/connector envelopes derive
  from photographs plus nominal project values and need direct fitting. Chip
  part numbers alone cannot establish a breakout board's mounting dimensions.
