# Wired chassis test prototype

Revision practical-prototype-2, validated v010. Overall nominal vehicle
149 × 176 × 116.73 mm; 4 mm decks; 8 mm minimum nominal fitted clearance.
Physical fit and driving tests remain pending.

[Labels and wiring](preview.png) · [Perspective](renders/perspective.png) ·
[Clean assembly](preview-clean.png) ·
[Harness without decks](renders/wiring.png) · [Lower chassis](renders/lower.png) ·
[Exploded view](renders/exploded.png)

## Changes

- Fixed battery lips/ribs and TWO recessed 300 × 3 mm zip ties. No removable gate.
- Single-block 3S holder envelope, 11.1 V nominal / 12.6 V fully charged.
- Raspberry Pi 5 with representative cooler, ports and 40-pin GPIO.
- 34 routed insulated wire runs, header plugs, switch, star/branch splices,
  and the camera ribbon. Floating text names components. Preview objects never
  enter printable STL exports. The red disconnect placeholder is removed.
- Motor front stops have open 7 mm shaft reliefs for vertical insertion and
  shaft rotation. Motor caps use M3×20; driver carrier uses M2×15 and retainer M2×12.
  Wheel attachment is unchanged. The retainer leaves full driver header rows free.

## Open and print

Open source/chassis.scad and press F5 once to load the design. Labels and pointers
use fixed chassis coordinates; orbit, pan and zoom need no preview refresh.
Text rotates with the model, so some views show its back or hide it behind parts.
show_labels, show_wiring and show_keepouts control preview
layers. render_mode="wiring_only" exposes the complete harness without decks.
The electrical map is a proposed one-driver map: verify the real breakout's
silkscreen and Pi pin orientation. Controller code was deliberately untouched.

Use print/ for parts already rotated and translated onto Z=0. Eight production
STL groups represent eleven physical pieces, plus three fit coupons. Camera
parts still require slicer support inspection. Print the motor base/cap and
battery footprint gauge first, then trial both electronics carriers with cables.
The printable parts are identical to v008: no reprint is needed for this update.
When upgrading the earlier v003 design, use the revised bottom plate, motor fit
base and driver retainer. Motor tie tunnels are 3.6 × 3 mm, two per motor.

Follow [assembly instructions, fasteners and pending physical checks](source/README.md).
Motor nuts seat against their pocket roofs. Battery ties must remain within the
underside grooves. Pack/converter/header/switch/accessory dimensions are fit
hypotheses until checked on the actual hardware.

## Validation

35 digital checks, 13 Python regression tests and the camera-invariance
regression passed. The regression also detects the v009 label bug. All eleven exported
STL files (production groups plus coupons) remain closed solids after print
orientation, preserve volume, and sit on Z=0. The sampled harness checks include
printed parts, tires, PCB envelopes, the cooler and converter underside resistor.
See [report](validation/validation_report.md) and [netlist](validation/wiring-netlist.json).
A separate sampled route diagnostic found no wire overlaps deeper than 0.45 mm
outside 9 mm neighborhoods of intentional shared electrical joins. These are
sampled geometry checks, not exhaustive interference or electrical certification.

Physical fit, retention, loaded clearance, stiffness, cable strain relief, current
and temperature tests remain pending. PWM limits/ramping/frequency are recorded
as intended future software behavior; they do not establish driver current safety.

[assembly-stl/](assembly-stl/) retains validation coordinates. source/ contains the
exact validated CAD/configuration and scripts. manifest.json hashes packaged
files. The [official rules archive](rules/iro-vienna-2026-27/index.html) and local
PDF reading copies are included. The previous chassis-prototype package is kept
as the earlier revision; use this package for the current design.
