# Practical chassis — test print package

149 × 176 × 116.73 mm nominal overall, 4 mm decks, 8 mm nominal lowest
non-wheel clearance. The complete battery holder withdraws to the right with
the upper deck fixed. This package contains the validated v003 CAD revision.

[Assembly preview](preview.png) · [Lower chassis](renders/lower.png) ·
[Battery withdrawal](renders/battery_service.png) · [Exploded view](renders/exploded.png)

## Print the fit samples first

Use the `print/` directory. Files are rotated and translated onto Z=0 and checked
again for closed solids and unchanged volume. Arrange them on your own build
plate. The camera carrier and mast still need slicer support inspection;
orientation alone does not establish printability. Four motor caps are included
in `motor_caps.stl` as separate bodies.

1. `motor_fit_base.stl` + `motor_fit_cap.stl`: fit one actual motor, two M3 cap
   bolts/nuts and two ties. Check nut roof seating and clamp action.
2. `battery_fit_gauge.stl`: footprint check only, not holder height or wiring.
3. Trial `buck_carrier.stl`, `driver_carrier.stl` and `driver_retainer.stl`
   with the actual connected electronics before committing to the full decks.

Follow the [assembly, BOM, print settings and physical checks](source/README.md).
Photo-based pack/converter dimensions remain fit hypotheses. Do not print all
parts before the actual samples establish these dimensions.

## What passed / what remains

All 25 digital checks passed: mesh integrity/connected pieces, nominal size,
three fit samples, and 21 selected geometric safeguards including the complete
battery withdrawal path. Twelve Python regression tests passed separately.
See the [validation report](validation/validation_report.md).

Physical tests have NOT been performed. Actual fit, loaded clearance, stiffness,
creep, motor retention, wiring, electrical current and thermal behavior remain
pending. The inherited unmeasured motor/friction model predicts insufficient
stationary pivot torque; test rolling turns and actual current/temperature.
Solid PETG plus assumed payload estimates approximately 617 g, with a 33 mm
CoM height. Actual slicer mass and measured hardware masses will differ.

## Editable sources and provenance

`source/chassis.scad` opens the complete colored assembly in OpenSCAD.
`source/params.scad` holds fit hypotheses and nominal hardware dimensions;
`source/params.sha256` records that revision. `assembly-stl/` preserves assembly
coordinates used in validation. `print/orientations.json` records print rotations.
`manifest.json` hashes packaged files. [Official rules archive](rules/iro-vienna-2026-27/index.html)
includes source links and offline copies. PDFs are locally produced reading
copies of the official public documents.

Rules-index design-hook triage: fixed the flat hierarchy using 2 rem H1,
1.5 rem H2 and 1 rem body text. No findings suppressed or left standing.
