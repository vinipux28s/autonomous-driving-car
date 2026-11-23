# Practical chassis test prototype

Revision `practical-prototype-2`, 23 November 2026. This replaces the physically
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
| Battery retention | Fixed locating lips and two recessed 300 × 3 mm zip ties; no gate |
| Motor retention | Raised bed, side locators, front/rear stops, removable screw cap, two independent tie tunnels |
| Converter | Removable 86 × 62 mm carrier, nominal 70 × 50 mm board, 8 mm underside spacer gap |
| Holeless driver | Edge-supported removable carrier and open screw retainer, free header space |
| Pi | Pi 5 on four 6 mm printed supports; representative cooler and GPIO header |
| Camera | Separate mast, pivot carrier, initial 25° downward tilt |

Coordinates: X width, +Y forward, Z=0 nominal tire contact. Lower deck is Z=8–12;
upper deck Z=47–51. Battery occupies Z=12–37. Four side lips and fore/aft ribs
locate the whole holder. Two 300 × 3 mm zip ties use end slots and 1.2 mm-deep
underside grooves: the lower runs sit above Z=8, leaving 2.8 mm floor over the
grooves. Tighten the ties against the holder; keep their heads away from wiring.
Cut the two ties for removal. There is no removable gate or gate hardware.
A quick side-withdrawal requirement no longer governs this revision.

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
uncalibrated phone measurements prevent guaranteed dimensions. The user now specifies three cells in series: 11.1 V nominal and 12.6 V fully charged. The preview deliberately treats the holder as a single block. Actual cell current capability and protection remain unverified.

Converter footprint, actual hole pitches and tallest underside protrusion must
be checked against the carrier before printing the decks. X slots accept an
initial 60 mm hole pitch; Y starts at 40 mm and is parametrized. Current guarded
pitch range is X=40–62 and Y=28–44 mm; this is not a guarantee that every board in
that range fits its component layout. Use 7 mm OD washers across the 3.5 mm slots.
The 8 mm gap clears the modeled 4 mm protrusion without contact. Do not place
conductive protrusions against hardware or plastic.

The driver retainer overlaps only the short PCB edges; its central pads contact the short edges, with offset arms outside the full eight-pin headers. Check actual solder, components, wires
and edge bearing surfaces before tightening. Carrier dimensions must follow the
actual PCB if the nominal 20.32 mm square is inaccurate.

Motor body/shaft and wheel-hub dimensions remain nominal. Wheel attachment is accepted by the user and is not redesigned. The wheel-side stop now has a 7 mm U-shaped relief open at the top, allowing the body/shaft to drop vertically into the cradle with the cap removed. The exported geometry is checked against a 5 mm rotating/insertion envelope; fit the actual bearing boss on the coupon. Nominal stop-to-tire
clearance is 1.5 mm per side. Clamp ears have a tightening gap; snug them evenly
until the motor body is captured. Each motor has two real 3.6 × 3.0 mm
through-tunnels under its bed for 2.5–3.0 mm-wide ties; these are cut through the
complete lower-deck union. Tie width must fit the printed sample.
Ties contact the motor crown because sidewalls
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
| `buck_carrier` | 1 | Flat base down; test board/spacers before decks |
| `driver_carrier`, `driver_retainer` | 1 each | Flat bases down; test actual board/headers before decks |
| `camera_mast` | 1 | Lay its broad rear face flat; inspect foot/bolt-hole supports |
| `camera_carrier` | 1 | Undo its 25° assembly tilt, then lay broad back face flat; inspect pivot supports |

The battery gauge checks footprint only; it cannot confirm holder height, wires,
tie path or removal clearance. Fit samples must use the same material,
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

The **driver carrier** is the support under the TB6612 circuit board; its two
M2×15 screws attach it to the upper deck. The **driver retainer** is the small
edge clamp above that board; its two M2×12 screws prevent the holeless PCB
lifting out. Neither part holds a wheel motor. Each **motor cap** clamps one
N20 into its chassis-integrated cradle with two M3×20 screws and two additional
ties. There is one cap per motor, with no separate motor carrier or retainer.

The small terminal-side corner stops close the remaining axial escape direction
of the motor. Keep these alongside the wheel-side stop and two side locators;
three walls plus a top cap alone would leave retention in the open direction
relying on friction. The rear stops leave the electrical terminals exposed.
Actual slip/preload still requires the fit and load tests below.

Proposed hardware below assumes conventional metric nuts. Check actual head,
nut and thread dimensions on the coupons. Lengths are measured under the head.
Use flat washers where described and tighten against real bearing surfaces.
No screw or tie tail may project below Z=8 in the nominal assembly.

| Use | Hardware |
| --- | --- |
| Deck spacing | 4 × 35 mm M3 female/female nylon spacers; 8 × M3×8 screws |
| Motor caps | 8 × M3×20 screws, 8 × M3 nuts; 8 ties, 2.5–3.0 mm wide |
| Battery retention | 2 × 300 mm long, 3 mm wide zip ties; no gate screws |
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
engages it without projecting below the floor. Test on the sample.

Converter spacers must be threaded female/female, not plain sleeves. The lower
M3×6 engages approximately 3 mm minus washer thickness. Lower head plus washer
must total ≤2.9 mm to fit the 3 mm deck/carrier gap (head ≤2.4, washer ≤0.5 mm).
The spacer attaches to the carrier first; then fasten the carrier to the deck.
Upper M3×6 has approximately 4.4 mm engagement through the 1.6 mm board. All
nominal spacers must accept these thread depths without bottoming out.

Assemble/fit the motors, spacers, locating lips and battery ties on the lower deck first. Check
all four wheels freely rotate, then install the upper deck and carriers. Keep
motor terminals accessible behind the stops. Route ties through the enclosed
passages above the floor; trim/position heads and tails above the floor and away
from tires. Battery ties go over the holder and through the recessed underside paths; no tie material may protrude beneath the lower surface. Secure harnesses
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
   and ties. Trial the converter and driver carriers with connected wiring.
   Verify standoff electrical clearance and edge-only driver retention.
3. After assembly, weigh the actual vehicle and update `hardware.json`. On a flat
   surface with the real battery, a 6 mm gauge must pass below all non-wheel
   parts, screws and restraints. Roll manually over a 3.3 mm seam and a 2.2°
   transition without grounding, tire rubbing or wheel unloading. These values
   cover the rule's stated 3 mm/2° plus 10% tolerances in a simple bench test.
4. Fit the holder against the fixed lips and tighten two ties. Confirm both lower
   runs are wholly inside their recesses and heads do not rub wiring. Cut the ties
   for removal; inspect holder insulation and replace ties each time.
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
208 g plastic / 621 g complete at the assumed 220 g battery mass; 35% infill is
not the same as 35% of solid mass. The slicer and actual scale must settle this.
The previous 25 mm CoM, 75 g plastic and 0.60–0.85 wheelbase/track goals are no
longer hard acceptance limits; diagnostic warnings remain visible.

## Realistic preview harness and floating text

Open `chassis.scad` and press F5. `show_wiring=true` displays the complete harness;
`show_labels=true` displays literal floating component names with short anchor pointers.
F5 refreshes label orientation and attachment after changing the camera view.
Captions use short pointers to fixed component anchors; a common annotation
plane keeps them readable. Perspective compensation preserves the projected
attachment instead of the former 80 mm camera offset. For View > Orthogonal,
set `label_perspective=false` and press F5; the default is perspective. Optional
`show_keepouts=true` displays transparent connector clearances. Wiring and text
are preview-only and never enter printable STLs. `render_mode="wiring_only"`
shows the hardware and harness without decks; `lower_assembly` shows the revised
battery ties and motor retention. Existing oriented exports must be regenerated
for the changed bottom plate, motor coupon and driver retainer.

`wiring.scad` is the single source of the preview routes and exported netlist.
Each wire has two electrical endpoints, a net name, insulation diameter, color,
and rounded route. Diameters are planning values (power 2.2 mm OD, Pi branches
1.8 mm, motors 1.5 mm, controls 1.0 mm), not certified conductor/contact ratings.
The model includes an enclosed inline rocker, insulated positive/GND star
splices, four motor-output branch splices, header plugs, power and control
wires, and a flexible 22-to-15-pin camera ribbon. The red disconnect placeholder
has been removed. Switch, splice and plug positions are candidate envelopes;
actual component dimensions, strain relief and cable tie-downs require fitting.

The converter input wires pass through the carrier's centre window, then turn
outward below the PCB. Motor branch leads run above the holder through the gap
under the upper deck; none passes through the battery or a tire. Left motors
are parallel on A, right motors on B, with mirrored terminal polarity. Output
returns AO2/BO2 are motor outputs and are NOT connected to common ground.

| Connection | Preview assignment |
| --- | --- |
| Battery positive | Inline switch → positive star → XL4015 IN+ and driver VM |
| Battery negative | GND star → XL4015 IN−, driver GND, Pi GND |
| XL4015 OUT− | GND star; converter is non-isolated |
| XL4015 OUT+ | Two 5 V header contacts, physical Pi pins 2 and 4 |
| Pi power return | Physical GND pins 6 and 9 back to GND star |
| Driver VCC | Pi 3.3 V, physical pin 1 |
| AIN1 / AIN2 / PWMA | BCM 5 / 6 / 12; physical pins 29 / 31 / 32 |
| BIN1 / BIN2 / PWMB | BCM 21 / 26 / 13; physical pins 40 / 37 / 33 |
| STBY | BCM 22, physical pin 15 |
| Camera | Pi 5 22-pin camera port → 15-pin IMX219 ribbon |

The GPIO assignments reuse selected existing front-left/front-right pins, but
are a **proposed one-driver harness map**. Runtime code remains on its old two-
driver mapping at the user's request. Verify physical pin orientation and the
actual breakout silkscreen: the chip number does not establish a breakout's
header order. Header/terminal coordinates are parametrized preview hypotheses.

The user selected a 3S pack feeding VM directly, an XL4015 adjusted to 5.0–5.1 V
for Pi 5, an approximately 50% motor PWM cap, 150–250 ms soft-start, 200–300 ms
reversal pause and 15–20 kHz PWM as intended later controller behavior. No firmware
was changed. No braking/coasting change was made. These measures do not prove
current safety: at 20 kHz the period is 50 microseconds and ON time at 50% duty
is 25 microseconds. Inductance, winding resistance, stalled load and actual PWM
waveform determine current; paired-motor current/temperature tests remain pending.
The representative Pi 5 cooler/ports are approximate; verify the chosen accessory.

## Digital validation and reproducibility

Python 3.10+ and OpenSCAD 2021.01+ are required. From this directory:

```sh
python -m pip install -r requirements.txt
python scripts/validate_chassis.py
python -m unittest discover -s scripts -p 'test_*.py' -v
```

Windows OpenSCAD can be supplied using `--openscad` if absent from PATH. Rendering
needs a working OpenGL display. The runner snapshots source and configuration,
exports eight STL groups (eleven physical parts), three fit samples, and six views,
then records mesh integrity, connected pieces, nominal bounds and selected
clearance samples. The checks include fixed battery lips and recessed tie paths, vertical motor/shaft insertion, consistent M2 driver fasteners, complete logical harness connections, and insulation/ribbon samples against printed parts and tires.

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

- [Pi 5 official mechanical drawing](https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-mechanical-drawing.pdf): board outline and offset mounting pattern.
- [Waveshare IMX219-120 documentation](https://www.waveshare.com/wiki/IMX219-120_Camera): nominal PCB outline and diagonal FOV; exact lens envelope remains assumed.
- [Pololu micro metal gearmotors](https://www.pololu.com/category/60/micro-metal-gearmotors): cross-section/shaft family reference only; not proof of the particular GA12-N20 body length, torque or hub engagement.
- Pack, converter variant, driver layout and underside/connector envelopes derive
  from photographs plus nominal project values and need direct fitting. Chip
  part numbers alone cannot establish a breakout board's mounting dimensions.
