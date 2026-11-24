# Autonomous driving car — project handoff

Mechanical state captured on **23 November 2026**; controller state updated on **24 November 2026**, Europe/Sofia. This is the document to read after a context reset. It records the implemented design, the user's decisions, unresolved work, and the evidence needed to continue without repeating earlier mistakes.

## 1. Read this first

The project combines a Python/OpenCV autonomous-driving simulator/controller with a printable four-wheel chassis for the **Vienna International Robot Olympiad, Autonomous Robot Driving** category. The original optimized chassis failed in a practical build. Work has therefore concentrated on realistic component fit, motor retention, ground clearance, rigidity, and a complete preview harness.

**The current printable chassis is build `v010`, revision `practical-prototype-2`.** It uses printed motor cradles, screw caps, and zip ties. The latest discussion about metal front brackets and an integral rear motor saddle is a **proposal only**. It has not replaced the current CAD, STLs, validation, or shopping list.

**Digital validation passed; physical acceptance remains pending.** The current electrical plan is Pi 5, three series cells, XL4015, and one TB6612FNG feeding two parallel motors per channel. On 24 November the controller was updated for the one-driver map, explicit Pi 5 lgpio factory, 50% duty limit, 10 kHz PWM, acceleration/deceleration ramps, and reversal delay. Actual Pi timing, motor current, and thermal behavior remain untested; matching GPIO assignments does not certify electrical suitability.

| Need | Current location |
| --- | --- |
| Editable OpenSCAD assembly | [iroc-chassis/chassis.scad](iroc-chassis/chassis.scad) |
| Hardware dimensions and fit allowances | [iroc-chassis/params.scad](iroc-chassis/params.scad) |
| Preview cables, connectors, and proposed electrical map | [iroc-chassis/wiring.scad](iroc-chassis/wiring.scad) |
| Mechanical assembly guide | [iroc-chassis/README.md](iroc-chassis/README.md) |
| Latest validated CAD snapshot and results | [iroc-chassis/builds/practical/latest/](iroc-chassis/builds/practical/latest/) |
| Immutable current history | [iroc-chassis/builds/practical/history/v010/](iroc-chassis/builds/practical/history/v010/) |
| Package to open, inspect, or print | [output/chassis-wired-prototype/START-HERE.md](output/chassis-wired-prototype/START-HERE.md) |
| Complete distributable archive | [output/chassis-wired-prototype.zip](output/chassis-wired-prototype.zip) |
| Already oriented print files | [output/chassis-wired-prototype/print/](output/chassis-wired-prototype/print/) |
| Archived official rules | [rules/iro-vienna-2026-27/index.html](rules/iro-vienna-2026-27/index.html) |
| Python software overview | [README.md](README.md) |

At the beginning of this handoff task, Git was clean on `main`, **one commit ahead of `origin/main`**, at **`b643ada` (`Add`)**. The preceding commits were `0c0af20` (verification evidence), `f5e297c` (CAD validation workspace), and `f1afbd6` (simulator regression suite). Earlier conversation references to uncommitted CAD changes are obsolete. This document itself is a subsequent documentation change; check Git before making assumptions about later edits.

## 2. How to work with the user

- Proceed with authorized work and make concrete, reviewable results. The user became frustrated by repeated questions and explicitly said: **“Stop asking me questions, it is too much.”** Resolve routine choices from the repository and prior decisions.
- The user requested `$grill-me` and `$grilling` to challenge important decisions, including the assistant's own reasoning. Only `grilling` was available in the skill catalog. Apply the intent through internal stress-testing: consider insertion, tolerances, screw engagement, printing, wheel rotation, loads, maintenance, and actual tests. This does not authorize another long questionnaire after the user's later instruction.
- Favor a practical, balanced design over an attractive theoretical optimization. Support important choices with dimensions, manufacturer evidence where applicable, geometry checks, and physical tests. A lower center of mass is desirable, but screws touching the floor and an unusable battery bay are unacceptable.
- Firmware work was initially deferred during the chassis task. On **24 November 2026**, the user explicitly authorized updating the controller for the agreed hardware and limits, then **committing and pushing** the result. Mechanical bracket work is still a proposal.
- The user has resolved wheel-to-shaft attachment and said not to worry about it. Do not reopen that design unnecessarily.
- “Labels” means **literal floating text near components in the OpenSCAD preview**, with an obvious attachment to the component. Source comments alone do not satisfy it.
- The user wants realistic cables and every planned connection in the SCAD preview. Preview wires and text must stay out of printable STLs.
- Treat the battery holder as one block; the user has its internal assembly figured out. The older two-cell jumper construction is superseded.
- Avoid convenience mechanisms that add plastic and printing difficulty without an agreed benefit. The removable battery gate was explicitly rejected.
- Shopping lists must give the **full car requirement regardless of existing inventory**, with Bulgarian item names, quantity, and purpose. Distinguish electronics from mechanical supplies.
- Keep implemented geometry, tentative dimensions, generated illustrations, and future proposals clearly separated. Do not call a sampled geometry pass a physical or electrical certification.

The working checkout is `/mnt/windows/Users/viniw/dev/projects/autonomous-driving-car`. Earlier the user called the project directory `autonomous-vehicle`; that is not the current checkout path. The shell is Bash. No `AGENTS.md` was found during this handoff inspection.

## 3. Why the original chassis was replaced

The user's physical build exposed six problems:

1. Battery dimensions had been neglected, leaving insufficient room for the holder.
2. The converter slot was too small and ignored underside solder joints and protruding components at IN+/IN−/OUT+/OUT−.
3. Ground clearance was too low; even deck-spacing screw heads touched the floor.
4. Motor retention allowed lateral motion. The team had to shim motors above the walls so zip ties would press on the motor rather than bridge over plastic.
5. The actual motor-driver breakout has **no screw holes**.
6. Thin body sections bent and felt fragile.

The practical redesign increases section thickness, gives the battery a continuous floor, creates meaningful motor location and clamping, recesses underside hardware and ties, raises electronics above their underside protrusions, and models occupied space rather than just nominal PCB outlines.

Seven build photographs are in `/home/vinipux28/Downloads/kolichka/`: `IMG_20261123_100950550_MFNR.jpg`, `IMG_20261123_101012489_MFNR.jpg`, and `IMG_9323.jpg` through `IMG_9327.jpg`. They are external to the checkout. They show the holder, broad CC/CV converter, and red holeless driver with vertical headers. Perspective estimates are useful fit hypotheses, not calibrated measurements. Temporary clipboard screenshots elsewhere in the conversation are also not durable engineering inputs.

## 4. Competition and rules archive

The archived event is the **28th International Robot Olympiad 2026/27, Vienna, January 12–16, 2027**. The archive was retrieved on **2026-11-23 at 08:53:48 UTC**. These are dated source contents, not a promise that rules cannot change before the event.

The category's archived clause **2.2.1.1** gives robot size **18 cm × 20 cm × 25 cm**, without labeling the axes. The current design conservatively stays below **180 mm on every axis**, avoiding a guessed orientation of that allowance. The initial 120 mm width assumption was superseded after the user accepted the official allowance. Do not reintroduce 120 mm as a current competition constraint.

Other archived provisions relevant to design and preparation:

- Arena tolerance includes a slope up to **2° ±10%** and surface irregularities/gaps up to **3 mm ±10%**. A perfectly flat track cannot be assumed.
- Lane spacing is **20 cm**; lane discontinuity location and length can be announced on competition day.
- Missions include lights, barriers, stop/sudden missions, lane discontinuities, and speed limits. Senior provisions also include fake objects and varied object angles. The user's Junior/Senior division has not been established here.
- Clause 2.3 allows autonomous operation and describes external computation, while 2.3.1 prohibits robot/external-device communication after practice ends. Read the full wording rather than inferring permission for an offboard competition controller.
- Clause 2.3.2 restricts pre-existing competition materials/programming files on laptops and explicitly identifies pre-written code as cheating. The repository is a development tool; the archive does not establish permission to bring this code into competition under those conditions.
- Clause 5.7.2 restricts repairs/alterations and spare parts/tools/batteries while waiting to compete. The spare driver is development inventory, not a statement that pit repairs are allowed at every stage.

Local contents:

- `rules/iro-vienna-2026-27/`: offline category/general HTML and TXT, raw source HTML, notices, and a SHA-256 provenance manifest.
- `output/pdf/iro-vienna-2026-27/autonomous-driving-en.pdf` and `general-rules-en.pdf`: eight-page **locally generated reading copies** each. Official Google Docs PDF/text export returned HTTP 401, so public preview/mobile HTML was archived and printed locally. Do not describe these as original official PDF exports. Cite original clause numbers rather than local PDF pagination.

Official links recorded in the archive:

- [Category page](https://iroc.kr/?act=dispBoardContent&document_srl=10216&l=en&listStyle=viewer&mid=category)
- [Autonomous Robot Driving rules](https://docs.google.com/document/d/1uxiB72WEpFbHkzZQksr88WdkL51kHqnFrmSHAhGjOno/preview)
- [General rules](https://docs.google.com/document/d/1oQbM-h5IJh-t8w7jMUUZmxVa-xPSDncGuTP6Llc_qeY/preview)

No organizer was contacted on the user's behalf. Recheck official updates when competition preparation resumes; do not silently settle ambiguous participation or communication rules.

## 5. Hardware plan and what is actually known

| Component | Current plan | Remaining uncertainty |
| --- | --- | --- |
| Computer | **Raspberry Pi 5**, one | Actual cooler/accessories and power wiring ratings |
| Camera | IMX219-120, one; nominal 25 × 24 mm board | Exact lens envelope, cable, optical calibration |
| Motors | Four GA12/N20-type geared DC motors, nominal **6 V** | Actual body/boss dimensions, RPM, torque, resistance, stall current, face threads |
| Wheels | Four K346-type tires, nominal **43 × 19 mm**, 3 mm D shaft | Actual tire/hub offsets; attachment already handled by user |
| Motor driver | One holeless TB6612FNG breakout active; second identical board is spare | Exact pin order, component envelope, current/thermal capability with paired motors |
| Converter | XL4015 CC/CV buck, adjusted to 5.0–5.1 V | Actual footprint, pitches, underside height, sustained Pi 5 load and temperature |
| Battery | Holder with **three 18650 cells in series** | Exact populated holder/lead envelope, weight, cell current capability and protection |
| Switch | Inline rocker on battery positive before distribution | Actual body and wire strain relief |

The user described cells as 3.7 V, 3000 mAh each. Three in series gives **11.1 V nominal, 12.6 V fully charged, and 3 Ah nominal pack capacity**, not 9 Ah. The older plan of two cells and a jumper across an empty third slot is obsolete. MP1584 was an initial idea; XL4015 is the selected converter. The earlier concern that an XL4015's specified 8 V minimum input was unsuitable across a 2S discharge prompted the move to 3S.

The photos suggested a holder around 90 × 70–75 × 18–22 mm. CAD deliberately reserves the larger **95 × 80 × 25 mm** envelope. Do not shrink this to a photo estimate without measuring the populated holder, lead exits, and restraints.

Manufacturer references already used in the project/discussion include the [Pi 5 mechanical drawing](https://datasheets.raspberrypi.com/rpi5/raspberry-pi-5-mechanical-drawing.pdf), [Waveshare IMX219-120 page](https://www.waveshare.com/wiki/IMX219-120_Camera), and [Toshiba TB6612FNG datasheet](https://toshiba.semicon-storage.com/info/TB6612FNG_datasheet_en_20141001.pdf?did=10660&prodName=TB6612FNG). A chip datasheet does not establish an arbitrary breakout's header order or the specifications of the actual N20 motors.

## 6. Current mechanical design

All CAD dimensions here are millimeters. **X is width, +Y is forward, and Z=0 is the nominal tire contact plane.**

| Geometry | Current nominal value |
| --- | --- |
| Overall assembly, excluding text | **149 W × 176 L × 116.73 H** |
| Main deck outlines | 104 × 176; local mounts extend slightly beyond the basic outline |
| Deck sections | **4 mm** |
| Lower deck | Z=8–12 |
| Upper deck | Z=47–51 |
| Clear separation between decks | **35 mm**, four purchased M3 spacers |
| Nominal minimum non-wheel clearance | **8 mm**; accept only **≥6 mm loaded** |
| Wheelbase / wheel-center track | **130 / 130 mm** |
| Tires | 43 diameter × 19 wide |
| Motor body centers | X=±38.85, Y=±65; shaft axis Z=21.5 |
| Battery envelope | 95 across X × 80 along Y × 25 high, Z=12–37 |
| Stiffening | Lower perimeter rails 8 mm high; raised upper ribs; continuous battery floor |

The 0.3 mm fit allowance in `params.scad` is added to nominal motor body dimensions: the modeled body envelope is approximately **26.3 × 12.3 × 10.3 mm**, with a nominal 3 mm D shaft 9.3 mm long. This is a printer fit hypothesis, not a universal N20 standard.

### Battery

Four short side lips and fore/aft ribs locate the holder. **Two 300 × 3 mm zip ties** restrain it vertically. Side lips sit approximately at X=±50.5, Y=±34; front/rear ribs at Y=±43. Tie routes are at Y=±22 through slots around X=±49.

Underside tie grooves are 1.2 mm deep in the 4 mm floor, leaving 2.8 mm plastic. The nominal 0.8 mm tie sits within the recess, above the Z=8 underside datum. Tie heads and trimmed tails must stay above the floor and away from tires/wires. Removal means cutting and replacing the two ties. There is **no removable battery gate**, no gate hardware, and no requirement for quick sideways withdrawal.

The nominal pack-to-tire clearance at each fore/aft end is about 3.5 mm. Battery top Z=37 leaves 10 mm to the upper deck underside. The old visual concern about battery/wheel interference is addressed by these nominal envelopes and digital checks; the actual populated holder still needs a fit trial.

### Motors: the implemented cradle and cap

Each motor has an integral raised bed, low side locators, a wheel-side front stop, small terminal-side rear corner stops, one removable printed top cap, **two M3×20 screws**, captive nuts, and **two independent zip ties**.

The bed raises the motor so ties press on the motor crown. Sidewalls finish approximately 6 mm below that crown. The rear stops close the remaining axial escape direction while leaving terminals accessible. Three walls and a cap alone would leave the open direction dependent on friction; positive stops are deliberate.

The wheel-side stop has a **7 mm U-shaped shaft relief open at the top**. With the cap removed, the motor and shaft drop into the cradle vertically. An earlier closed-hole arrangement would have obstructed that insertion. Checks sample a 5 mm rotating/insertion envelope over 8 mm of insertion travel. The nominal front-stop-to-tire clearance is **1.5 mm**. Actual bearing boss and hub geometry need the coupon trial.

Each motor's two tie passages are **3.6 mm wide × 3.0 mm high**, near local X=±7, cut through the complete final bottom-plate union. This matters: subtracting a slot from an early subpart would allow a later union to fill it back in. Use 2.5–3.0 mm-wide ties and check bridge sag on the coupon.

Motor nuts must seat **against the roofs of their 5.1 mm-high pockets**, not flush with the underside. Hold each nut up while starting the screw; this gives M3×20 engagement without hardware projecting below the floor. Tighten caps evenly, preserving the intended clamping gap. Printed tolerances and creep remain physically untested.

### Converter and gray columns

The XL4015 candidate PCB is **70 × 50 mm**, with initial mounting pitches 60 × 40. Its removable carrier is **86 × 62 × 3 mm**, positioned at Z=54–57, leaving a 3 mm gap above the upper deck.

Four **purchased 8 mm M3 female/female spacers** support the board, whose underside is at Z=65. These are the gray columns the user asked about. They provide electrical/mechanical clearance for the converter's underside solder and component protrusions; they are not extra printed parts. The model includes a representative 4 mm underside protrusion, cleared by the 8 mm gap.

Carrier slots are 3.5 mm wide with 16 mm longitudinal extent. Use **7 mm OD M3 washers** to bridge them. The guarded parameter range is X pitch 40–62 and Y pitch 28–44, which does not guarantee every board's component layout fits. Leads pass through a central 42 × 18 window and outward below the board. Measure the actual PCB before relying on this carrier.

### Driver carrier, driver retainer, and motor caps are different parts

- **`driver_carrier`** supports the holeless **TB6612 circuit board** at its edges and locates it horizontally. Two **M2×15** screws attach the carrier to the upper deck.
- **`driver_retainer`** prevents that circuit board lifting out. Two **M2×12** screws engage captive nuts. Small pads bear on short PCB edges; arms jog outside the full eight-pin headers, keeping connectors free.
- **`motor_caps`** hold the four **N20 motors**, using **M3×20**, two per motor. There is no separate removable motor carrier or motor retainer beyond each cap and its chassis-integrated cradle.

The earlier M2/M3 ambiguity is resolved in source: driver bores are **2.3 mm for M2**, while motor clamp bores are **3.3 mm for M3**. Never substitute those sizes indiscriminately. The nominal driver board is 20.32 mm square; its center is around X=39, Y=8, with board underside Z=64.

The user's request for motor-driver zip-tie holes occurred alongside their acknowledged confusion between drivers and motors. The implemented tie passages are for the **N20 motors**. The **PCB carrier does not have a separate dedicated zip-tie restraint**; it uses the edge retainer. Do not claim otherwise.

### Raspberry Pi 5

The assembly now models a Pi 5, nominal 85 × 56 mm, on four printed **6 mm supports**, with the 49 × 58 mounting pattern and four **M2.5×16** screws/nuts. The board is centered near X=−12, Y=22, underside Z=57. Ports, GPIO, and a representative 28 × 28 × 14 cooler are included for occupied-space checks. Actual cooler and connector accessories can differ.

### Camera mast, pivot, and previously printed carrier

The separate mast has feet around X=±47, Y=57, secured through the upper deck with **two M3×16 screws**, washers, and nuts below. It is not held by the Pi or converter. The foot thickness is 7 mm over a 4 mm deck.

The pivot axis is at Z=88. A **31 mm-long carrier barrel** fits between mast ears with a **32 mm inner gap**; thin internal washers take up the gap. An **M3×45 horizontal bolt**, external washers, and nut clamp the pivot. The PCB attaches to the carrier with **four M2×10** screws/nuts. Starting camera tilt is 25° downward.

The user already printed a camera carrier, but its exact source revision is uncertain:

- A carrier from the **first practical build v003** has the same geometry as the current carrier and can be reused if printed correctly.
- The **original pre-practical carrier differs**: 32 mm barrel rather than 31, 2.2 mm backplate rather than 3, and camera offset 10 rather than 16. At the current tilt it intersects the new mast crossbar; it needs replacement for the current arrangement.

The geometry comparison used module contents, bounds, volume, and vertex positions. CGAL can reorder faces, so raw triangle ordering alone is not evidence that the part changed. Do not promise reuse without identifying which carrier was printed.

## 7. What to print

Use the **`print/` directory of the current wired package**, which contains parts rotated and translated to Z=0. Raw `assembly-stl/` exports retain assembly coordinates for validation/mass calculations and are not arranged on the print bed.

| Production STL | Print-file copies | Physical parts | Orientation |
| --- | ---: | ---: | --- |
| `bottom_plate.stl` | 1 | 1 | Underside down |
| `top_plate.stl` | 1 | 1 | Underside down, ribs up |
| `motor_caps.stl` | **1** | **4** | Flat cap roofs down; arrange the four bodies |
| `buck_carrier.stl` | 1 | 1 | Flat base down |
| `driver_carrier.stl` | 1 | 1 | Flat base down |
| `driver_retainer.stl` | 1 | 1 | Flat base down |
| `camera_mast.stl` | 1 | 1 | Broad rear face down; inspect foot/hole supports |
| `camera_carrier.stl` | 1 | 1 | Broad back down after undoing assembly tilt; inspect pivot supports |
| **Total** | **8 production files** | **11 physical pieces** | |

Print **one each** of `motor_fit_base.stl`, `motor_fit_cap.stl`, and `battery_fit_gauge.stl` first. The gauge has a **96 × 81 mm opening** for the 95 × 80 footprint; it cannot establish height, lead exits, tie paths, or complete assembly clearance.

Suggested starting process: PETG, 0.4 mm nozzle, 0.20 mm layers, five perimeter walls, six solid top/bottom layers, 35% gyroid infill, and solid modifiers at motor seats, nut pockets, bosses, and cap roofs. These settings have not been strength-tested. Use the same printer/material/calibration for coupons and final parts. Reject obstructed tie bridges; change parameters instead of cutting away locating walls or tightening a warped deck flat.

The print transformations are recorded in `print/orientations.json`; caps use a 180° X rotation, mast 90°, and camera carrier 115° to undo the assembly tilt and lay its back down. Slicer inspection remains necessary.

**v008, v009, and v010 have identical printable STLs. Moving from v008 to v010 needs no reprint.** The label correction changed preview geometry only. Compared with the earlier v003 practical design, the bottom plate, motor fit base, and driver retainer changed. The old removable battery gate is no longer a production part.

## 8. Mechanical shopping list for v010

This is the full fitted requirement, without subtracting what the team already owns. It excludes electronics, battery, motors, wheels, and printed parts. It applies to the **implemented cap/cradle design**, not the proposed metal brackets.

| Наименование | Необходимо количество | Предназначение |
| --- | ---: | --- |
| Винт M3×6 с ниска цилиндрична глава | 8 бр. | По два на всеки от четирите 8 mm дистанционера на XL4015 |
| Винт M3×8 с ниска цилиндрична глава | 8 бр. | Горна и долна плоча към четирите 35 mm дистанционера |
| Винт M3×16 | 6 бр. | 4 за носача на преобразувателя; 2 за стойката на камерата |
| Винт M3×20 | 8 бр. | По два за всяка от четирите капачки на моторите |
| Винт M3×45 | 1 бр. | Хоризонтална ос и затягане на наклона на камерата |
| Винт M2×10 | 4 бр. | Платката на камерата към държача |
| Винт M2×12 | 2 бр. | Горния фиксатор на TB6612 към носача му |
| Винт M2×15 | 2 бр. | Носача на TB6612 към горната плоча |
| Винт M2,5×16 | 4 бр. | Raspberry Pi 5 към отпечатаните опори |
| Обикновена шестостенна гайка M3 | 15 бр. | 8 за мотори, 4 за носача на XL4015, 2 за стойката на камерата, 1 за оста |
| Обикновена шестостенна гайка M2 | 8 бр. | 4 за камерата, 2 за носача на TB6612, 2 за фиксатора му |
| Обикновена шестостенна гайка M2,5 | 4 бр. | Закрепване на Raspberry Pi 5 |
| Плоска шайба M3, отвор ≈3,2 mm, външен диаметър 7 mm, дебелина 0,5 mm | 10 бр. | 4 за прорезите на XL4015, 2 под гайките на стойката на камерата, 4 за оста на камерата |
| Найлонов дистанционер M3, женска–женска резба, дължина 35 mm | 4 бр. | Разстояние между долната и горната плоча |
| Дистанционер M3, женска–женска резба, дължина 8 mm | 4 бр. | Повдигане на платката XL4015 над носача |
| Кабелна превръзка 100×2,5 mm | 8 бр. | По две допълнителни превръзки за всеки мотор |
| Кабелна превръзка 300×3 mm | 2 бр. | Закрепване на батерийния държач |
| Малки кабелни превръзки за окабеляване | 1 пакет | Прихващане и разтоварване на кабелите; точният брой се определя при монтажа |
| Комплект термосвиваем шлаух, диаметри 2–8 mm | 1 комплект | Изолация на спойки и разклонения |

Totals: **43 screws, 27 nuts, 10 flat washers, eight purchased spacers, and ten structural zip ties**, plus harness ties and heat-shrink. The four pivot washers comprise two internal 0.5 mm washers filling the 1 mm barrel/ear gap and two external washers under the head/nut. This washer allocation is an assembly recommendation; not every washer is explicitly represented as a separate CAD object.

Fastener purchasing details matter:

- M3×6 and M3×8 low heads: maximum **6 mm diameter × 2.4 mm height**. Do not substitute countersunk heads just because they look lower.
- The lower deck head recess is 2.5 mm deep, leaving 1.5 mm section. A lower M3×8 enters its 35 mm spacer about **6.5 mm**; buy at least approximately 7 mm usable female thread depth. Upper engagement is about 4 mm.
- Converter lower head plus washer must total **≤2.9 mm** in the 3 mm carrier/deck gap. An M3×6 engages approximately **2.5 mm** through the 3 mm carrier plus 0.5 mm washer. The upper screw engages about **4.4 mm** through the 1.6 mm board. Opposing screws must not bottom out or collide inside a short spacer.
- Use ordinary hex nuts that match the pockets. Thick locknuts are not automatic substitutes. Seat motor nuts at pocket roofs as described above.
- Trial actual head, nut, washer, and thread dimensions on coupons. There is no finalized bracket purchase or gearbox-face screw specification yet.

## 9. Power and wiring represented in the preview

The preview has **34 routed insulated wire segments**, plugs/headers, eight distribution/branch splice locations, the inline switch, and a camera ribbon. The eight splice locations are two power stars, four motor output branches, and two Pi power splits. Rounded cable paths, connector bodies, a representative cooler, and underside converter protrusions make routing more realistic than straight pin-to-pin lines.

### Power paths

1. Battery positive → inline main switch → positive star.
2. Positive star → XL4015 IN+ and TB6612 **VM**, both at 3S battery voltage.
3. Battery negative → common ground star → XL4015 IN−, driver GND, and Pi ground. Buck OUT− also joins that common ground.
4. Buck OUT+ at 5.0–5.1 V → Pi positive split → physical GPIO-header pins **2 and 4**.
5. Ground trunk → Pi ground split → physical pins **6 and 9**.
6. Pi **3.3 V physical pin 1** → driver **VCC** for logic supply.

These are GPIO-header power connections, not a modeled USB-PD negotiation. Actual wire, contact, splice, converter, and protection ratings need to be established for the real load.

### Motor connections

**Channel A, AO1/AO2:** front-left and rear-left motors in parallel. **Channel B, BO1/BO2:** front-right and rear-right in parallel, with terminal polarity reversed relative to the mirrored left mounting so both sides drive the intended direction. AO2/BO2 are H-bridge outputs; they are **not common ground**.

### Proposed one-driver control map

| Driver signal | BCM GPIO | Physical Pi header pin |
| --- | ---: | ---: |
| AIN1 | 5 | 29 |
| AIN2 | 6 | 31 |
| PWMA | 12 | 32 |
| BIN1 | 21 | 40 |
| BIN2 | 26 | 37 |
| PWMB | 13 | 33 |
| STBY | 22 | 15 |

The driver breakout's **actual silkscreen and header orientation must be verified**. The preview's pin-order model is a hypothesis for the photographed board; the TB6612 part number alone does not prove it. Exported net data is in `iroc-chassis/builds/practical/latest/wiring-netlist.json`.

Nominal preview insulation diameters are 2.2 mm for power trunks, 1.8 mm for Pi branches, 1.5 mm for motor leads, and 1.0 mm for logic. These are geometric diameters, **not conductor gauges or current ratings**. The camera FPC tapers from a representative 11.5 to 15 mm width for the Pi 5/module adapter arrangement; exact cable and connector fit still need checking.

The battery is one block. No individual cells, former third-slot jumper, or removable red disconnect block remain in the current preview. Transparent boxes, when enabled, are **connector/access clearance envelopes**. They are not printed enclosures or extra hardware.

### Electrical/software requirements and current implementation

The user selected these intended future behaviors: approximately 50% motor PWM ceiling at full 3S, 15–20 kHz PWM, 150–250 ms acceleration ramps, 200–300 ms pause before reversal, and power cutoff when stuck. Earlier requests also describe a 350–400 ms stop ramp and coasting; the user asked not to change stop behavior during chassis work.

The 24 November software update implements the 50% cap, 200 ms acceleration, 375 ms ordinary deceleration, 250 ms reversal neutral time, and 250 ms command watchdog. The Pi 5 lgpio backend is limited to **10 kHz**, not the originally proposed 15–20 kHz. Hazard/pause/EOF/cleanup stops coast immediately. Mechanical stall detection remains unimplemented because no validated wheel/current/vision feedback criterion exists. These features are **not proof of driver/motor safety**. At 12.6 V, 50% duty gives a simple 6.3 V time average, while current depends on winding resistance/inductance, back-EMF, load, switching behavior, and stall conditions. At 20 kHz the period is 50 microseconds; at 50% duty the ON time is 25 microseconds. Neither a claim that soft-start halves current nor a claim of zero driver risk has been established. Two parallel stalled motors may exceed a channel's thermal/current capability. The cited 1.2 A continuous / 3.2 A peak figures are chip limits under stated conditions, not a measured guarantee for this breakout and load.

The user also supplied Pi 5 non-PD/GPIO power configuration notes: `usb_max_current_enable=1` in `/boot/firmware/config.txt` and `PSU_MAX_CURRENT=5000` in bootloader EEPROM. Official Pi power documentation was checked during the controller update, but the application does **not** edit boot files or EEPROM. These settings declare supply capacity; they do not establish an XL4015 module's sustained output or GPIO connector capacity.

The adapter now explicitly selects `gpiozero.pins.lgpio.LGPIOFactory`, with optional `gpio_chip` override for RP1 numbering differences. Actual timing/jitter have not been tested on RP1. `lgpio.tx_pwm` documents a 10 kHz ceiling; requesting 15–20 kHz fails configuration validation rather than silently falling back. No selected fuse/BMS/current-monitor design was added to the chassis as an established requirement; actual protection remains unresolved.

## 10. Latest motor-bracket discussion

The user supplied images of small metal right-angle brackets and a much larger cylindrical encoder motor/wheel kit. Those are examples of a mounting approach, **not confirmation that the team's N20 motors have been replaced**.

The suggested alternative is:

1. A **motor-specific metal front L bracket**, screwed into suitable gearbox-face mounting holes.
2. At least two separated chassis fasteners for that bracket, preventing it swiveling around one screw.
3. A **rear saddle printed integrally with the bottom plate**, supporting the motor body at the correct height and locating it with low lips.
4. One backup zip tie through an above-floor passage at the rear saddle.

In that arrangement, the front bracket supplies the main positive restraint; the rear saddle supports the cantilevered body and resists rocking; the tie holds the body against the support. It could replace the current separate printed cap. The rear support would be part of the chassis print, **not a loose block requiring its own screws or glue**.

This recommendation is conditional on the **actual gearbox face** having suitable threads and the bracket matching its hole pattern, shaft/boss clearance, and permitted screw penetration. Generic furniture angles and a hole around the shaft do not by themselves secure a motor. Comparable Pololu micro gearmotors document M1.6 face holes; that does not establish the threads, pitch, or safe engagement of these motors. References from the discussion: [Pololu gearmotor drawing](https://www.pololu.com/file/0J1487/pololu-micro-metal-gearmotors_rev-6-0.pdf) and [motor-specific brackets](https://www.pololu.com/category/161/brackets-for-micro-metal-gearmotors).

An AI-generated assembled/exploded illustration was produced at `/home/vinipux28/.codex/generated_images/01a20749-b681-77d2-8b1e-14b965e83cb8/exec-79e3e626-d056-4006-adf1-783e08b31b70.png`. It is outside the repository and is only explanatory. The exploded view made the rear support look separate; the subsequent explanation corrected that: it would be integral. Do not derive dimensions, hardware counts, or manufacturing geometry from that image.

**Current status:** recommendation discussed, no bracket CAD implemented, no physical bracket test, no bracket BOM selected. The last recommendation was to test one compatible motor/bracket/saddle assembly for body play, wheel clearance, and loosening before duplicating it four times. If the actual gearbox cannot accept a proper bracket, retain the current cradle/cap/ties. A future request to implement the bracket requires measuring that interface and regenerating the affected CAD, coupons, checks, print files, and shopping list.

## 11. OpenSCAD preview and label regression

Open `iroc-chassis/chassis.scad` or the packaged `source/chassis.scad` and press **F5 once to load the updated design**. Defaults are `show_labels=true`, `show_wiring=true`, `show_keepouts=false`.

Render modes include `full_assembly`, `plastic_only`, individual production-part names, `exploded`, `lower_assembly`, `wiring_only`, and the three coupon names. `wiring_only` removes decks to expose the harness. Preview wiring, component models, labels, and clearance boxes are gated by `$preview` and do not enter production STLs.

The user repeatedly reported labels appearing misplaced or moving away when orbiting. The failure history matters:

- Earlier camera-facing labels were offset from their real anchors, producing parallax.
- v009 projected annotations onto a camera plane. Static exports could align, but OpenSCAD captured `$vpr/$vpt/$vpd` at F5. Orbiting an already compiled preview then separated labels from parts. Passing static projection samples did not prove correct live behavior.
- **v010 removed camera-dependent projection.** Text and leaders now use ordinary fixed model coordinates with a fixed orientation (`label_rotation=[65,0,145]`). The complete labeled model stays attached under orbit, pan, and zoom without another F5.

The tradeoff is normal 3D text behavior: some angles show the text edge-on, from behind, or behind a component. The current solution does not promise text always facing the camera. Do not reintroduce camera projection as a fix or tell the user to recompile after every orbit.

`iroc-chassis/scripts/check_annotations.py` tests the actual SCAD across three viewport rotations, pans, and zoom distances. A wrapper assigns the viewport special variables **before the include** and enables `$preview`; command-line `-D` alone was too late for the old captured-variable bug. The test requires labels to exist and the **complete exported preview CSG to be byte-identical** in all cases. It passes v010 and was confirmed to reject v009. The expected OpenSCAD warning about view-all/autocenter being disabled by `$vp*` is allowed; unrelated warnings fail.

The rules archive's earlier design-hook complaint about flat type hierarchy was fixed by stronger heading sizes (h1 2rem, h2 1.5rem, body 1rem). No ignore/suppression was added. This does not call for redesigning the rules page during chassis work.

## 12. CAD validation, estimates, and versioning

Latest report: [validation_report.md](iroc-chassis/builds/practical/latest/validation_report.md). Machine-readable details: [validation.json](iroc-chassis/builds/practical/latest/validation.json). Build timestamp: **2026-11-23T19:33:21.473299+00:00**.

Recorded v010 results:

- **35 digital checks passed**: four primary integrity/envelope checks and 31 mechanical/routing checks.
- **13 CAD Python regression tests passed**.
- Camera-invariance regression passed and detected the previous v009 bug.
- Eight production STL groups and three coupon exports are watertight positive solids with consistent winding. Every production part is one connected component except `motor_caps`, which intentionally contains four.
- Oriented print files preserve volume, remain closed, and sit at Z=0.

The mechanical checks include sampled battery floor/lips/tie recesses; motor insertion, stops, caps, shaft relief, and tie passages; screw-head clearance; converter underside/slot support; driver edge/header clearance; Pi envelope; nominal camera rays; wire insulation samples against plastic, tires, selected PCB/cooler/component envelopes; ribbon samples; and logical completeness/uniqueness of the wiring map. This is **sampled geometry**, not exhaustive interference detection, structural simulation, current analysis, or a physical fit test.

A separate sampled route diagnostic found no wire overlaps deeper than 0.45 mm outside 9 mm neighborhoods of intentional common joins. It was an additional diagnostic, not a general manufacturing guarantee or a permanently integrated harness solver.

### Estimates are deliberately uncalibrated

`iroc-chassis/hardware.json` records assumed masses and motor/friction inputs. Solid-PETG density is 1.27 g/cm³. Latest estimates are **208.45 g plastic**, **413 g payload**, **621.45 g total**, with center of mass approximately **(−0.33, −0.12, 33.21) mm** relative to the ground datum. A 35% infill setting does not imply 35% of solid mass because shells, floors, ribs, and modifiers remain.

Assumed masses include battery 220 g (sensitivity range 140–260), Pi 46, buck 28, four motors 9 each, four wheels 5 each, driver 2, camera 5, fasteners 28, wiring/ties 24, and four deck spacers 1 each. Actual weighing must replace them.

The inherited physics model assumes 300 RPM, 0.02 N·m stall torque per motor, 0.75 drivetrain efficiency, and longitudinal/lateral/rolling friction coefficients 0.8/0.6/0.03. It predicts a 0.675 m/s no-load ceiling, 0.631 m/s loaded straight speed, and stationary pivot drag about 0.2377 N·m against 0.1695 N·m available yaw torque. These are not measured performance. Start with rolling turns; do not promise stationary pivoting or 1 m/s.

Old goals of ≤25 mm center-of-mass height, 75 g plastic, and 0.60–0.85 wheelbase/track ratio are **diagnostics rather than current acceptance constraints**. The current ratio is 1.0. The inherited performance score is 34.8143/100 and can favor an older less practical design. `builds/practical/optimal/` may therefore contain an older build; **use practical/latest for current work**. The legacy report's “L/W” metric refers to this wheelbase/track design ratio, not the outer deck's length/width.

### Export provenance

The first full wired export attempt v006 was interrupted externally during a PNG render and remained incomplete. A subsequent completed export supplied the matching-source meshes. Later v008–v010 preview-only changes reused verified identical STL exports while regenerating PNGs and rerunning geometry checks. `export-provenance.json` records reuse. Its wording “physical checks rerun” refers to the digital mechanical safeguards; **no physical bench tests occurred**.

Do not claim every later build freshly ran every expensive CGAL export when identical meshes were reused. Do not copy a cached mesh after changing any geometry that affects it. Preserve source hashes and provenance.

### Reproducible commands

Run from the repository root with the existing environment:

```bash
.venv/bin/python -m unittest discover -s iroc-chassis/scripts -p test_validation.py
.venv/bin/python iroc-chassis/scripts/check_annotations.py
.venv/bin/python iroc-chassis/scripts/validate_chassis.py
```

The full validator writes a new version under `iroc-chassis/builds/practical/` by default. It snapshots sources/configuration/scripts, exports meshes/coupons, obtains occupied envelopes, validates, estimates physics, renders views, and maintains history/latest/score-based optimal. PNG rendering requires a working graphics/display setup for the installed OpenSCAD; do not mistake display failures for a geometry result.

`params.sha256` protects reviewed fit constants. The recorded current SHA-256 for `params.scad` is `b0fde0b1d1f6e742ee09081268965f719de77042ae86044280d0dd74b1da9e3a`. After an intentional parameter change, review it and update the checksum deliberately; do not bypass the guard merely to make a command pass.

CAD dependencies are in `iroc-chassis/requirements.txt`: NumPy, trimesh, and Pillow. The recorded v010 tools were OpenSCAD **2021.01**, Python **3.12.16**, NumPy **2.5.5**, trimesh **4.12.2**, and Pillow **12.3.0**. Connected components are calculated without adding scipy/networkx; do not depend on optional trimesh connectivity backends appearing by accident.

## 13. Packages, history, and source precedence

Editable files in `iroc-chassis/` are the working sources. The validated `latest/`, immutable `history/v010/`, and package `source/` are snapshots. Before modifying a snapshot, determine whether the actual intention is to change the authoritative source and rebuild.

Current package layout:

| Directory/file | Purpose |
| --- | --- |
| `source/` | Exact CAD, dimensions, wiring, scripts, assembly notes, and assumptions |
| `assembly-stl/` | Validated meshes in vehicle coordinates |
| `print/` and `orientations.json` | Rotated/translated production parts and coupons |
| `renders/`, `preview.png`, `preview-clean.png` | Inspection views; labels/wires versus clean assembly |
| `validation/` | Reports, logs, netlist, assumptions, and export provenance |
| `rules/`, `output/pdf/` | Archived rules and derived reading copies |
| `manifest.json` | Package file hashes, revision, validation build |

Older files intentionally remain:

- `output/chassis-wired-prototype-v008/` and `-v009/`, plus their ZIPs: previous wired snapshots.
- `output/chassis-prototype/` and ZIP: earlier practical v003 with the now-rejected gate.
- `output/chassis-labels/`: older annotation experiment.
- `iroc-chassis/builds/before-practical-redesign/`: original design backup.
- `iroc-chassis/builds/before-wired-revision/`: pre-wired practical backup.
- `iroc-chassis/builds/latest/` and `builds/optimal/`: legacy optimization outputs, **not the current practical release**.
- `iroc-chassis/docs/legacy-chassis.md`: historical documentation.

Temporary helpers used for previous final packaging/rendering included `/tmp/iroc-validate-final.py`, `/tmp/iroc-render-final-views.py`, `/tmp/package-iroc-wired.py`, and `/tmp/iroc-check-routing.py`. They are not durable repository entry points. Do not require their existence after a reset. The standard validator and annotation regression are checked in; the final package refresh/orientation workflow is not yet a single maintained repository command.

For a future release, regenerate from current sources, preserve source/export provenance, update oriented meshes and `orientations.json`, copy current reports/netlist/renderings, refresh package hashes, and test ZIP integrity. Preserve prior releases. Verify that the ZIP and expanded package describe the same build. A documentation-only task does not require creating v011 or rerendering unchanged CAD.

## 14. Python simulator and controller

This is a local Python application with a native OpenCV diagnostic window, not a web service. Package name/version: `autonomous-driving-car` **0.1.0**, Python ≥3.10. Runtime dependencies are NumPy ≥1.24,<3 and OpenCV ≥4.8,<5; optional hardware dependency is `gpiozero` ≥2,<3. The console entry point is `autocar = autocar.app:main`.

| File | Responsibility |
| --- | --- |
| `autocar/app.py` | Runtime, CLI, source selection, pacing, telemetry, cleanup |
| `autocar/world.py` | Modular arena, mission objects, vehicle/kinematics |
| `autocar/camera.py` | Frame-provider protocol, synthetic projection, video/camera/Picamera2 sources |
| `autocar/perception.py` | HSV masks, lane extraction/fits, geometry, gated candidate classification |
| `autocar/behavior.py` | Priority behavior tree, latches, missing-lane hold, PID |
| `autocar/hardware.py` | Two-channel TB6612 backend, MotorRamp, explicit Pi 5 lgpio factory, optional ultrasonic, watchdog, cleanup |
| `autocar/config.py` | Frozen validated configuration and camera calibration inputs |
| `autocar/view.py` | Native diagnostic viewport; runtime colors in `PALETTE` use OpenCV BGR |
| `autocar/validation.py` | Deterministic driving/mission acceptance and rendering benchmark |
| `tests/test_system.py`, `tests/test_hardware.py` | Software and deterministic motor-safety regression suites |
| `reports/` | Recorded verification evidence |

`PRODUCT.md` and the root `README.md` now describe Pi 5, one driver, ramps, the 50% limit, and the supported 10 kHz PWM frequency. Older validated CAD/package snapshots may still say controller work was deferred; that was their historical state, not the current Python implementation. `DESIGN.md` concerns the native software UI, not the mechanical model.

### Simulation and behavior

The arena is 3 × 3 m with 20 cm lanes and 2 cm markings. Default camera frames are 320 × 240 at a 60 Hz target. The diagnostic viewport is approximately 1160 × 820.

Perception performs inexpensive color/presence work each tick and gates more expensive candidate checks near the **strictly less than 0.20 m** proximity threshold. Unknown range is treated conservatively. Toy/template/color pedestrian recognition is not general real-world person recognition.

Behavior priority is **EmergencyStop → BarrierWait → MissingLaneHold → PIDLaneFollower**. Red latches a stop until green; pedestrian and barrier latches require three consecutive clear observations. Missing-lane behavior holds the last valid nonzero drive tuple for up to **1.6 s**, then stops. Recovery requires three reliable lane frames. PID defaults include cruise speed 0.16 m/s and gains kp=12.5, ki=0.15, kd=0.25, with minimum lane confidence 0.55.

Partial markings once caused a bad extrapolated steering correction before a gap; the hold then preserved that wrong command. The fix requires adequate forward support/confidence and consecutive reliable recovery frames. Restart an already running simulator to load changed code.

### Software geometry and physical profile

| Quantity | Software default | Current CAD/planning model |
| --- | --- | --- |
| Wheel diameter | **65 mm** (`wheel_radius=0.0325 m`) | **43 mm** |
| Wheel-center track | **160 mm** | **130 mm** |
| Maximum wheel RPM | **110** | Unmeasured model input **300** |
| Camera height | **120 mm** | Current camera assembly differs; measure optical center |
| Camera pitch | 25° | Starting 25° |

`config.example.json` now provides **0.0215 m wheel radius, 0.13 m track, and 0.10 m/s cruise** for the physical chassis. Its retained 110 RPM and 0.12 m camera height still need measurement. Bare `Config()` retains the legacy simulation geometry in the table, so historical runs remain comparable. Both profiles use the new duty cap.

`Config` defaults derive equal-axis focal length from 120° diagonal FOV when explicit horizontal/vertical calibration is absent. `config.example.json` supplies 95° horizontal and 70° vertical FOV. Neither nominal lens labeling nor a simulation image establishes actual calibration. Do not silently copy unmeasured CAD model values into software as if calibrated.

### Current Pi 5 motor backend

The active backend implements **one TB6612FNG, two channels**: `left=(5,6,12)`, `right=(21,26,13)`, and `standby=22` in BCM numbering. Each channel feeds its physical motor pair in parallel. The old `front_left/rear_left/front_right/rear_right` configuration keys and `drive_4wd` API are removed; old JSON fails validation. The 24 November update intentionally breaks that obsolete interface.

`Config` contains `motor_max_pwm=.50`, `motor_pwm_frequency=10000`, `motor_acceleration_s=.20`, `motor_deceleration_s=.375`, `motor_reverse_pause_s=.25`, and `motor_watchdog_s=.25`. The behavior tree preserves the left/right ratio while saturating to `floor(255*cap)` (127 by default). The hardware adapter independently clamps signed input targets to the configured duty cap, which cannot be raised beyond 50%. It clamps rather than multiplying every command by 0.5.

`MotorRamp` applies elapsed-time slew and reversal protection independently per side. A 100 Hz worker updates GPIO without blocking vision. Ordinary `drive(0,0)` ramps down; `stop()` immediately coasts. Runtime hazards, lane-loss timeout, pause, EOF, and shutdown use immediate stops. Reversal ramps to zero, waits 250 ms, then starts the opposite direction. An explicit stop preserves the last powered direction and neutral timestamp, so stop-then-reverse cannot bypass the delay. A delayed worker limits the next ramp step.

With one side idle and the other running, the idle channel has IN1=IN2=LOW and PWM=HIGH for high impedance, per Toshiba's truth table. This idle PWM-high state is not powered motor duty. With both idle, shared STBY is LOW. GPIO faults latch a worker failure, attempt immediate standby, and surface to the command caller. The command watchdog also stops immediately; a late command refresh first clears stale output rather than resuming at the old duty.

The adapter creates an explicit `LGPIOFactory`, passes it to all seven outputs, closes pins before its owned factory, and accepts `gpio_chip` for RP1 numbering differences. Check `gpiodetect` for pinctrl-rp1 if automatic selection fails (recent kernels commonly use 0, older images 4). `lgpio` provides software-timed PWM up to **10 kHz**; a 15–20 kHz backend has not been implemented. No automatic fallback to legacy RPi.GPIO or pigpio occurs.

`ultrasonic_enabled=false` is the default because the current physical harness does not include that sensor. When enabled, trigger 23 and echo 24 use an explicit lgpio factory too; level shifting is still required for a 5 V echo. Without a sensor, unknown range keeps visual classification enabled.

`driver.applied_duty` exposes signed ramped duty. Runtime PWM diagnostics/telemetry are requested capped commands, not measured speeds. The watchdog detects missing commands, not a mechanical stall while commands continue. Tests use GPIO doubles; real current, thermal suitability, timing and the electrical STBY fail-safe still require bench work. Hardware output is accepted only in live camera/CSI modes.

### Useful software commands

From the repository root:

```bash
.venv/bin/python -m autocar
.venv/bin/python -m autocar --headless --scenario loop --frames 3000 --telemetry drive.jsonl
.venv/bin/python -m autocar --headless --frames 120 --snapshot viewport.png
.venv/bin/python -m autocar --headless --frames 300 --realtime --pwm-stream
.venv/bin/python -m autocar --mode video --source recording.avi
.venv/bin/python -m autocar --mode camera --source 0
.venv/bin/python -m autocar --mode csi
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m autocar --verify
```

Scenarios: `loop`, `straight`, `red`, `gap`, `barrier`, `pedestrian`. Use `--config config.example.json` for explicit calibration/pins. A normal editable install is `python -m pip install -e .`; the local `.venv` already exists, so inspect it before reinstalling dependencies. Picamera2 and Pi hardware availability are separate from the development host environment.

Window controls: Space pauses/resumes with zero output while paused; R resets simulation; L toggles light; B toggles barrier; P triggers pedestrian; Escape/Q stops and quits. Mission controls are simulation facilities, with objects placed ahead of the car; live/video modes do not turn those controls into physical actuators.

### Recorded software evidence

The **24 November 2026** controller update passed **31 unit tests** and **all seven acceptance cases** on Linux x86-64 / Python 3.12.16 / OpenCV 4.14.0. The 160 s default course covered 25.597 m with four reacquisitions and 7.55 mm maximum center offset; render capacity was 260.1 FPS, p95 4.297 ms. See [the current report](reports/pi5-verification.json), [unit-test log](reports/pi5-tests.txt), and [evidence guide](reports/README.md). These validate capped simulator commands and the adapter with GPIO doubles, not real Pi timing/current, physical motor ramps, or stall detection. The following table preserves the earlier historical results.

Read [reports/README.md](reports/README.md) with the JSON reports. These are development-host results, not Pi 5 or physical-car tests.

| Run | Recorded outcome |
| --- | --- |
| 2026-10-18 initial, Windows 11 / Python 3.14 / OpenCV 4.13 | 13 tests; all seven acceptance/throughput cases passed. Uninterrupted circuit 8.0003 m, max center offset 7.49 mm. Default gap circuit 8.0002 m, max offset 17.09 mm. |
| Initial rendering | 94.0 FPS mean capacity; p95 12.932 ms against 16.667 ms budget. Native interaction run presented 158 frames at 59.99 FPS. |
| 2026-10-21 gap fix, Windows 11 / Python 3.14 / OpenCV 4.14 | **16 tests passed**. 160 s default course, 25.6008 m, four gap reacquisitions, max center offset 7.55 mm; 15 cm gap had 74 constant nonzero hold ticks. All six navigation/mission cases passed. |
| Latest recorded render benchmark | **Failed**: 32.7 FPS mean capacity, p95 39.254 ms. Another simulator window was running; load was not isolated. Full verification correctly returned failure. |

The original departure was frame 3009, **50.17 simulated seconds**, just beyond the older 50 s acceptance run. Do not shorten validation back below that regression. That October run remains a failure; the later November run passed all seven checks. Current source tests and physical timing must be rerun when their relevant code changes; these historical figures are not freshly measured in the handoff task.

## 15. Pending physical acceptance and next work

The following are **prototype acceptance checks**, not completed tests or additional competition rules:

1. **Measure actual interfaces.** Populated battery envelope and lead exits; converter footprint, holes and tallest underside part; driver PCB/headers/edge bearing surfaces; motor body/boss; wheel clearance. For a bracket revision, additionally identify face threads, pattern, allowable engagement, and the exact bracket.
2. **Print the motor base/cap and battery gauge first.** Assemble the motor coupon with actual nuts, screws, and both ties. It must insert vertically, sit flat, contact appropriate locators, and leave terminals/shaft free. Inspect bridge sag and clamping preload.
3. **Check restraint.** Apply a measured 5 N to the motor body in each horizontal direction without loading the shaft. Reject detectable free play or more than 0.2 mm permanent movement. This is an initial handling check; measured drive loads can demand more.
4. **Trial electronics carriers with wires attached.** Verify underside electrical clearance, headers, washers, screw engagement, and edge-only driver contact before committing to the decks.
5. **Assemble and check ground clearance under actual load.** A 6 mm gauge must pass beneath all non-wheel parts, heads, tie runs and tails. Roll over a 3.3 mm seam and 2.2° transition without grounding, rubbing or wheel unloading. These values include the archived tolerance margin.
6. **Check rigidity and creep.** Record loaded deflection, handling behavior, and any permanent deformation. Repeat motor restraint checks after 24 hours; reject cracks, loose nuts, and clamp relaxation. No numerical structural stiffness limit or FEA result exists.
7. **Progress through controlled driving tests.** Verify polarity with wheels clear, then slow rolling turns, current and temperature, clearance, cable strain relief, and fastener retention. Avoid prolonged stalls. Run at least a full competition-duration trial before release.
8. **Measure and calibrate.** Replace assumed component weights, motor characteristics, camera geometry, and software wheel dimensions with actual data before trusting performance estimates.

The immediate conversation before this handoff was a request for the assistant's suggested motor securing approach. The answer favored the **conditional front bracket + integral rear saddle + backup tie** arrangement described above. The user has not subsequently instructed a bracket CAD implementation. Do not assume that a recommendation automatically replaced the current build.

For the next explicit mechanical implementation request, make the smallest change that solves the accepted problem, challenge it internally, and carry it through sources, affected coupons, validation, oriented exports, package, and BOM. Keep the driver-PCB retainer distinct from motor mounting. Preserve the fixed-coordinate label solution and the two battery ties. The 24 November firmware update is separately authorized; it does not authorize the bracket redesign or changes to validated CAD snapshots.

## 16. Reset checklist

Before continuing after a reset:

1. Read sections 1, 2, 10, and 15, then inspect `git status` and the user's latest message.
2. Open the current editable CAD and `output/chassis-wired-prototype/START-HERE.md`; confirm whether a newer build now supersedes v010.
3. Distinguish actual measurements and completed physical tests from the planning inputs above. Update this document when new evidence arrives.
4. Use `iroc-chassis/README.md` and current sources for mechanics, the archived originals for rule wording, and software source for actual controller behavior. Old README hardware prose, optimizer scores, and generated illustrations are weaker evidence.
5. Make only the work the user has asked for. Do not rebuild unchanged CAD, purchase parts, contact others, or commit/publish merely because this document describes possible next steps. The explicit 24 November request does authorize committing and pushing that controller update.

The 24 November controller update changes Python/configuration/tests and current documentation. CAD, meshes, the archived wiring preview, and the pending status of physical tests remain unchanged. Practical build outputs are tracked through the corrected `iroc-chassis/.gitignore`; legacy build outputs remain ignored.
