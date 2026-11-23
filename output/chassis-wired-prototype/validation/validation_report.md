# Chassis validation report

Build: `v010`  
UTC: 2026-11-23T19:33:21.473299+00:00  
Result: **PASS**

## Pass/Fail Checklist

- [x] PASS: Watertight printable STLs, positive volume and consistent winding
- [x] PASS: Each printable part connected; motor_caps contains exactly four clamps
- [x] PASS: Assembled dimensions and position within conservative 180 mm on every axis
- [x] PASS: Fit samples are closed, positive solids within printing envelope

## Metrics

| Metric | Value |
| --- | ---: |
| Plastic mass (solid material estimate) | 208.45 g |
| Payload mass | 413.00 g |
| Total weight (mass) | 621.45 g |
| L/W ratio | 1.000 |
| CoM X / Y / Z (ground datum) | -0.33 / -0.12 / 33.21 mm |
| Z CoM / ratio | Diagnostics only for the practical prototype |
| Assembly width / length / height | 149.00 / 176.00 / 116.73 mm |
| No-load speed ceiling | 0.675 m/s |
| Top straight speed (estimated loaded) | 0.631 m/s |
| 0 to 1 m/s | Unreachable |
| Initial acceleration | 4.196 m/s^2 |
| Pivot scrubbing drag torque | 0.2377 N m |
| Available pivot yaw torque | 0.1695 N m |
| Legacy performance score (not a release criterion) | 34.8143 / 100 |

## Mesh diagnostics

| Mesh | Watertight | Winding | Positive volume | Within envelope |
| --- | --- | --- | --- | --- |
| bottom_plate | True | True | True | True |
| top_plate | True | True | True | True |
| motor_caps | True | True | True | True |
| buck_carrier | True | True | True | True |
| driver_carrier | True | True | True | True |
| driver_retainer | True | True | True | True |
| camera_mast | True | True | True | True |
| camera_carrier | True | True | True | True |
| full_assembly | n/a | n/a | n/a | True |

## Mechanical geometry safeguards

- [x] PASS: 4 mm battery floor away from local recessed tie paths sampled through its thickness
- [x] PASS: Stowed 95 x 80 x 25 mm candidate pack free of printed interference
- [x] PASS: Battery has >=3 mm per end before tire envelopes
- [x] PASS: Battery roof leaves >=8 mm above candidate holder
- [x] PASS: Motor body interiors free, caps tangent rather than intersecting
- [x] PASS: Front and rear positive motor stops sampled present
- [x] PASS: Two 3.6 x 3 mm tie tunnels per motor open through complete assembled bottom union
- [x] PASS: Zip tie tunnel roofs retain >=2.8 mm of bed material
- [x] PASS: Cradle walls below crown, with no tie-bridging plastic at crown
- [x] PASS: All four removable cap roofs present
- [x] PASS: Lower screw heads recessed with >=1.5 mm residual deck section
- [x] PASS: Lowest nominal plastic and non-wheel hardware >=8 mm
- [x] PASS: Front motor stop to inner tire plane >=1 mm
- [x] PASS: Converter has >=8 mm underside gap, broad sampled clear space
- [x] PASS: Converter mounting slots open and M3 washer bearing lands present
- [x] PASS: Holeless driver supported at board edges
- [x] PASS: Driver headers free of carrier and retainer interference
- [x] PASS: Pi occupied envelope and front plug space free of printed interference
- [x] PASS: Sampled nominal camera view rays clear of printed chassis
- [x] PASS: Fixed battery locating lips present
- [x] PASS: Two battery tie routes recessed above underside with >=2.8 mm floor
- [x] PASS: Motor body drops in vertically with cap removed
- [x] PASS: Open shaft relief clears 5 mm rotating envelope throughout insertion
- [x] PASS: Driver uses M2 fasteners and clear 2.3 mm retainer bores
- [x] PASS: All routed wire insulation samples clear exported printed parts
- [x] PASS: Harness samples clear modeled PCBs, Pi cooler and converter underside resistor
- [x] PASS: All motor/power/control wires clear tire rotation envelopes by >=1 mm
- [x] PASS: Camera ribbon sampled clear of printed mast/frame/carrier
- [x] PASS: Battery switch, star distribution, Pi power and seven control nets connected
- [x] PASS: Four motors form two parallel pairs with separate output nets
- [x] PASS: Wiring identifiers unique and seven distinct control GPIOs assigned

These checks combine CAD dimensions and occupied/clear samples in the exported STLs. They do not simulate loads, layer adhesion, fatigue or cable forces.

Printable integrity is checked on every assembly part STL. Fit coupons are checked separately and excluded from vehicle mass. The full assembly row combines those mesh bounds with CAD-exported hardware envelopes; it is a bounds check, not another STL. Text tags are excluded.

## Physical validation

**PENDING.** Digital PASS covers sampled geometry and nominal envelopes only. It does not establish real component fit, stiffness, clamp holding force, thermal behavior, loaded clearance, electrical capacity or turning performance. Follow the physical-test checklist before a full print or driving release.

## Model assumptions

Practical wired test prototype, Raspberry Pi 5 and 3S (11.1 V nominal / 12.6 V full): all masses and motor/friction values remain UNMEASURED planning inputs. User-selected 3S holder provisionally 220 g (sensitivity range 140-260 g), converter 28 g, fasteners 28 g, wiring and ties 24 g. These are not measured or manufacturer verified. Solid PETG density assumed 1.27 g/cm3; slicer infill changes mass. Four 35 mm nylon female-female M3 deck spacers estimated at 1 g each. One holeless TB6612 board feeds two motors per channel; electrical/current/thermal suitability is NOT validated. Motor torque/RPM/friction inherited as uncalibrated examples. Digital geometry PASS is not physical fitness certification.

Motor: 300 RPM, 0.02 N m per motor, efficiency 0.75. Friction (longitudinal/lateral/rolling): 0.8 / 0.6 / 0.03.

Volume is measured in mm^3, divided by 1000 for cm^3, then multiplied by 1.27 g/cm^3. CoM weights solid-plastic mesh mass properties and each payload mass at its CAD-exported position. Plastic properties sum all assembly part meshes without a Boolean union. The practical safeguards sample selected occupied and clear regions; this is not exhaustive collision detection. X is width, +Y is forward, and Z=0 is the tire contact plane.

Speed uses a linear DC torque-speed curve and rolling resistance. Acceleration integrates that curve with a longitudinal traction cap. Pivot drag assumes four equally loaded tire contacts and Coulomb lateral friction; neither traction estimate models tire deformation, current limits or dynamic load transfer.

Score = 35 * clamp((400 - mass_g) / 215) + 40 * clamp((50 - Z_mm) / 35) + 25 * ratio_quality. ratio_quality is 1 inside [0.60, 0.85], falling linearly to 0 at a distance of 0.40 from that interval. clamp limits each term to [0, 1].

Manufacturer verification scope and sources: [README](README.md#hardware-provenance). This report does not establish exhaustive component clearance, structural strength, printability without supports, electrical compatibility or physical handling.

## Warnings

- Center of mass exceeds 25.0 mm above the ground
- L/W lies outside the 0.60-0.85 target
- 1 m/s is unreachable with this motor/friction configuration
- Estimated pivot scrubbing torque exceeds available yaw torque

## Versioning

Optimal retained: 34.814279 <= previous 35.107198. Hardware constants/model/calibration differ; scores may not be comparable.

`score.txt` stores the unrounded score. Only builds passing every checklist item can become optimal. Ties retain the existing optimal build. Changed constants, physics code or calibration are flagged in the comparison; prior runs remain in history.

## Views

![Isometric assembly](iso.png)

![Top assembly](top.png)

![Side assembly](side.png)

![Lower assembly](lower.png)

![Complete harness](wiring.png)

![Exploded assembly](exploded.png)

PNG views use colored OpenCSG previews; STL diagnostics use CGAL solid exports.

## AI Changes Summary
