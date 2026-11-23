"""Checkpointed continuation: exactly v021-v030 with one TB6612 board."""

import json
from pathlib import Path
import sys

import optimize_chassis as campaign

ROOT, BUILDS = campaign.ROOT, campaign.BUILDS
STATE = BUILDS / "optimization_single_driver_progress.json"
campaign.STATE = STATE
campaign.STRATEGIES += [
    ("Hardware", "Replace the two TB6612 mounts and mockups with one central driver_center board and reduce the fixed payload to 183 g"),
    ("B", "Shorten the printed deck supports to the approved 25 mm gap, keeping params.scad and the motor axle height unchanged"),
    ("A", "Replace lower-deck sheet infill with a connected perimeter frame, battery floor and strap lands, motor seats and electronics mounting crossbars"),
    ("A", "Replace upper-deck sheet infill with a connected mounting frame, Pi support arms, camera bridge and deck-support lands"),
    ("C", "Rotate the battery cradle and shorten the wheelbase toward 75 mm, updating all pack geometry and envelopes together"),
    ("A", "Slim the lower perimeter to 3.2 mm and electronics crossbars to 4.5 mm, retaining the existing mounting bosses and support lands"),
    ("A", "Open rounded through-windows in the motor pedestals, retaining 2 mm end posts, approximately 2.85 mm motor support floors and all motor-fit dimensions"),
    ("B", "Recess the Pi support seat by 5.5 mm using the open board bay, retaining 3 mm printed support thickness and 0.85 mm clearance above the motor cradles"),
    ("A", "Replace the battery floor with two 10.5 mm bridges recessed by 0.6 mm, preserving 3 mm bridge thickness, closed strap lands and 1.4 mm modeled ground clearance"),
    ("A", "Refine upper frame webs and the camera carrier while retaining 3 mm decks, and add camera-board spacers to clear the pivot envelope"),
]


def candidate(source, cycle):
    replace = campaign.replace_once
    if cycle == 21:
        source = replace(source, "for (s=[-1,1]) translate([s*17,65])", "translate([0,65])")
        source = replace(source, "for (s=[-1,1]) translate([s*17,65,0])", "translate([0,65,0])")
        old = '''    for (s=[-1,1]) {
        color("#7c4d91") translate([s*17,65,deck_z+mount_h])
            board(tb6612_w,tb6612_l,tb6612_hole_pitch,tb6612_hole_pitch,2);
        color("#30323a") translate([s*17-3,62,deck_z+mount_h+pcb_h]) cube([6,6,2]);
        tag("TB6612",[s*17,65,deck_z+mount_h+5]);
    }'''
        new = '''    // One dual-channel board: A drives both left motors, B both right motors.
    color("#7c4d91") translate([0,65,deck_z+mount_h])
        board(tb6612_w,tb6612_l,tb6612_hole_pitch,tb6612_hole_pitch,2);
    color("#30323a") translate([-3,62,deck_z+mount_h+pcb_h]) cube([6,6,2]);
    tag("TB6612",[0,65,deck_z+mount_h+5]);'''
        source = replace(source, old, new)
        source = replace(source, '''    ["driver_left",[-17,65,deck_z+mount_h+2]],
    ["driver_right",[17,65,deck_z+mount_h+2]]''', '''    ["driver_center",[0,65,deck_z+mount_h+2]]''')
        source = replace(source, '''    ["driver_left",[-17,65,deck_z+mount_h+(pcb_h+2)/2],[tb6612_w,tb6612_l,pcb_h+2]],
    ["driver_right",[17,65,deck_z+mount_h+(pcb_h+2)/2],[tb6612_w,tb6612_l,pcb_h+2]]''', '''    ["driver_center",[0,65,deck_z+mount_h+(pcb_h+2)/2],[tb6612_w,tb6612_l,pcb_h+2]]''')
        return source
    if cycle == 22:
        assert source.count("standoff_h") == 3
        source = source.replace("standoff_h", "deck_gap")
        source = replace(source, "ground_clearance = 2;", "ground_clearance = 2;\n// User-approved printed support height; params.scad remains frozen.\ndeck_gap = 25;")
        return replace(source, '["wheel_diameter_mm",wheel_d]', '["deck_gap_mm",deck_gap], ["wheel_diameter_mm",wheel_d]')
    if cycle == 23:
        source = replace(source, "camera_y = 64;", "camera_y = 64;\nbattery_angle = 0;\nbottom_border = 4;\nmount_cross_w = 6;")
        outline = '''// Load paths stay solid; the surrounding sheet becomes open pockets.
module battery_floor_outline() {
    square([bat_w+tolerance,bat_l+tolerance],center=true);
}

module bottom_outline() {
    union() {
        difference() {
            plate_outline();
            offset(delta=-bottom_border) plate_outline();
        }
        rotate(battery_angle) {
            battery_floor_outline();
            for(s=[-1,1],y=[-20,20]) translate([s*(bat_w/2+4),y])
                square([12,bat_strap_w+4],center=true);
        }
        // A central brace joins the battery platform to both outer rails.
        square([plate_w,5],center=true);
        for(s=[-1,1],f=[-1,1]) translate([s*motor_x,f*wheelbase/2])
            square([n20_height,n20_width+3.2],center=true);
        for(y=[-65-xl4015_hole_y/2,-65+xl4015_hole_y/2,
               65-tb6612_hole_pitch/2,65+tb6612_hole_pitch/2])
            translate([0,y]) square([plate_w,mount_cross_w],center=true);
        for(x=[-1,1],y=[-1,1]) hull() {
            translate([x*support_x,y*support_y]) circle(d=8);
            translate([x*(plate_w/2-bottom_border/2),y*support_y]) circle(d=6);
        }
    }
}

'''
        source = replace(source, "module bottom_plate() {", outline + "module bottom_plate() {")
        source = replace(source, "            plate_outline();\n            for (s=[-1,1], y=[-20,20])", "            bottom_outline();\n            rotate([0,0,battery_angle]) for (s=[-1,1], y=[-20,20])")
        source = replace(source, "            for(s=[-1,1]) translate([s*31,0]) rounded_slot(6+tolerance,60+tolerance);\n", "")
        return replace(source, "for (s=[-1,1]) translate([s*(bat_w+tolerance+2)/2", "rotate([0,0,battery_angle]) for (s=[-1,1]) translate([s*(bat_w+tolerance+2)/2")
    if cycle == 24:
        start, end = source.index("module top_plate() {"), source.index("module camera_carrier() {")
        frame = '''// The Pi bay stays open so its supports can later be recessed safely.
module pi_supports() {
    low = min(0,pi_z-top_z-pi4_boss_h);
    seat = pi_z-top_z;
    translate([0,0,low]) difference() {
        union() {
            translate([0,pi_hole_y_offset,0]) hole_grid(pi4_hole_x,pi4_hole_y)
                cylinder(d=6.5,h=seat-low);
            for(s=[-1,1],f=[-1,1]) {
                y = pi_hole_y_offset+f*pi4_hole_y/2;
                translate([s*(pi4_hole_x/2+(plate_w/2-pi4_hole_x/2)/2),y,plate_h/2])
                    cube([plate_w/2-pi4_hole_x/2+eps,5,plate_h],center=true);
                translate([s*(plate_w/2-3),y,(plate_h-low)/2])
                    cube([6,5,plate_h-low],center=true);
            }
        }
        translate([0,pi_hole_y_offset,0]) hole_grid(pi4_hole_x,pi4_hole_y)
            through_hole(pi4_hole_d,max(plate_h,seat-low));
    }
}

module top_frame_outline() {
    union() {
        difference() {
            plate_outline();
            offset(delta=-3) plate_outline();
        }
        for(y=[-49,49]) translate([0,y]) square([plate_w,5],center=true);
        translate([0,camera_y]) square([plate_w,8],center=true);
        for(x=[-1,1],y=[-1,1]) hull() {
            translate([x*support_x,y*support_y]) circle(d=8);
            translate([x*(plate_w/2-1.5),y*support_y]) circle(d=5);
        }
    }
}

module top_plate() {
    translate([0,0,top_z]) union() {
        linear_extrude(plate_h) difference() {
            top_frame_outline();
            for(x=[-1,1],y=[-1,1]) translate([x*support_x,y*support_y])
                circle(d=3+tolerance);
            translate([0,49]) rounded_slot(30+tolerance,10+tolerance);
        }
        pi_supports();
        for(s=[-1,1]) translate([s*(imx219_w/2+5+tolerance),camera_y,plate_h])
            hinge_ear();
    }
}

'''
        return source[:start] + frame + source[end:]
    if cycle == 25:
        source = replace(source, "battery_angle = 0;", "battery_angle = 90;")
        source = replace(source, "wheelbase = 83.5;", "wheelbase = 75;")
        source = replace(source, "cube([2,bat_l+tolerance,plate_h+4]", "cube([2,50+tolerance,plate_h+4]")
        source = replace(source, 'color("#5273a6") translate(', 'color("#5273a6") rotate([0,0,battery_angle]) translate(')
        return replace(source, '["battery",[0,0,deck_z+bat_h/2],[bat_w,bat_l,bat_h]]', '["battery",[0,0,deck_z+bat_h/2],[bat_l,bat_w,bat_h]]')
    if cycle == 26:
        source = replace(source, "bottom_border = 4;", "bottom_border = 3.2;")
        return replace(source, "mount_cross_w = 6;", "mount_cross_w = 4.5;")
    if cycle == 27:
        old = '''        translate([-n20_height/2+3,-n20_width/2+2,plate_h+6])
            cube([n20_height-6,n20_width-4,3]);'''
        new = '''        translate([0,0,plate_h+5]) rotate([90,0,0])
            linear_extrude(n20_width+2*wall+2*eps,center=true)
                rounded_slot(n20_height-4,7,1);'''
        return replace(source, old, new)
    if cycle == 28:
        return replace(source, "pi_z = top_z + plate_h + pi4_boss_h;", "pi_z = top_z + 0.5; // Recessed seat; printed support thickness remains pi4_boss_h.")
    if cycle == 29:
        source = replace(source, "battery_angle = 90;", "battery_angle = 90;\nbattery_drop = 0.6;\nbattery_z = deck_z-battery_drop;")
        source = replace(source, "    square([bat_w+tolerance,bat_l+tolerance],center=true);", "    for(s=[-1,1]) translate([s*(bat_w/2-5),0]) rounded_slot(10.5,plate_w,1.5);")
        source = replace(source, '''            battery_floor_outline();
            for(s=[-1,1],y=[-20,20]) translate([s*(bat_w/2+4),y])
                square([12,bat_strap_w+4],center=true);''', '''            difference() {
                for(s=[-1,1],y=[-20,20]) translate([s*(bat_w/2+4),y])
                    square([12,bat_strap_w+4],center=true);
                square([bat_w+tolerance,bat_l+tolerance],center=true);
            }''')
        source = replace(source, "        square([plate_w,5],center=true);\n", "")
        source = replace(source, "    translate([0,0,bottom_z]) union() {", "    translate([0,0,bottom_z]) union() {\n        translate([0,0,-battery_drop]) rotate([0,0,battery_angle])\n            linear_extrude(plate_h) battery_floor_outline();")
        source = replace(source, "translate([-bat_w/2,-bat_l/2,deck_z])", "translate([-bat_w/2,-bat_l/2,battery_z])")
        source = replace(source, '[0,-7,deck_z+bat_h+1]', '[0,-7,battery_z+bat_h+1]')
        assert source.count("deck_z+bat_h/2") == 2
        return source.replace("deck_z+bat_h/2", "battery_z+bat_h/2")
    if cycle == 30:
        source = replace(source, "camera_y = 64;", "camera_y = 64;\ncarrier_wall = 2.2;\ncarrier_pivot_d = 7.2;")
        source = replace(source, "camera_face_y = camera_y + 1.5 + tolerance + pcb_h;", "camera_face_y = camera_y + carrier_pivot_d/2 + tolerance + pcb_h;")
        source = replace(source, "offset(delta=-3) plate_outline();", "offset(delta=-2.4) plate_outline();")
        source = replace(source, "for(y=[-49,49]) translate([0,y]) square([plate_w,5]", "for(y=[-49,49]) translate([0,y]) square([plate_w,3.5]")
        source = replace(source, "translate([0,camera_y]) square([plate_w,8]", "translate([0,camera_y]) square([plate_w,5]")
        source = replace(source, "cube([plate_w/2-pi4_hole_x/2+eps,5,plate_h]", "cube([plate_w/2-pi4_hole_x/2+eps,4,plate_h]")
        source = replace(source, "cube([6,5,plate_h-low]", "cube([6,4,plate_h-low]")
        source = replace(source, "cube([imx219_w+6,3,imx219_l+6]", "cube([imx219_w+4,carrier_wall,imx219_l+6]")
        source = replace(source, "cylinder(d=8,h=imx219_w+7", "cylinder(d=carrier_pivot_d,h=imx219_w+7")
        source = replace(source, "cube([imx219_w+6,3,6],center=true);", "cube([imx219_w+4,carrier_wall,6],center=true);\n            for(x=[-1,1],z=[-1,1])\n                translate([x*imx219_hole_x/2,carrier_wall/2,camera_lift+z*imx219_hole_y/2])\n                    rotate([-90,0,0]) cylinder(d=5,h=carrier_pivot_d/2+tolerance-carrier_wall/2);")
        source = replace(source, "cylinder(d=imx219_hole_d,h=4,center=true);", "cylinder(d=imx219_hole_d,h=10,center=true);")
        return replace(source, "translate([0,0,camera_lift]) cube([15+tolerance,4,8+tolerance],center=true);", "translate([0,0,camera_lift+3]) cube([16+tolerance,4,16+tolerance],center=true);")
    raise ValueError(f"Candidate {cycle} must be selected after reviewing its predecessor")


campaign.candidate = candidate


def initialize():
    if STATE.exists():
        return json.loads(STATE.read_text(encoding="utf-8"))
    state = json.loads((BUILDS / "optimization_progress.json").read_text(encoding="utf-8"))
    assert len(state["rows"]) == 20 and state["pending"] is None
    baseline = json.loads((BUILDS / "history/v020/validation.json").read_text(encoding="utf-8"))
    state.update({"start_cycle": 21, "end_cycle": 30,
                  "initial_score": baseline["physics"]["performance_score"],
                  "initial_mass_g": baseline["physics"]["total_mass_g"],
                  "initial_com_z_mm": baseline["physics"]["com_mm"][2],
                  "frozen_sha256": {name: campaign.sha(ROOT/name) for name in campaign.PROTECTED},
                  "approved_deck_gap_mm": 25})
    campaign.save(state)
    return state


def finish(state):
    rows = [row for row in state["rows"] if row["cycle"] >= 21]
    assert len(rows) == 10 and state["pending"] is None
    best = max((row for row in rows if row["passed"]), key=lambda row: row["score"])
    data = json.loads((BUILDS / "optimal/validation.json").read_text(encoding="utf-8"))
    physics = data["physics"]
    assert data["version"] == best["version"]
    gain = best["score"]-state["initial_score"]
    lines = ["# Single-driver chassis optimization: v021-v030", "",
             f"Exactly **10** new validation invocations, preserving v001-v020. Best build: **{best['version']}**.", "",
             f"Score: **{state['initial_score']:.6f} -> {best['score']:.6f}** "
             f"(**{gain:+.6f} points, {100*gain/state['initial_score']:+.2f}%**).", "",
             "Hardware correction: one driver_center board; Channel A is the left motor pair and "
             "Channel B the right motor pair. Payload is 183 g instead of 185 g; all other component "
             "masses and motor/friction assumptions are unchanged. Earlier two-board results remain in history.", "",
             "## Targets", "", "| Target | Measured | Result |", "| --- | ---: | --- |"]
    targets = [
        ("Plastic mass <90 g (completion)", physics["plastic_mass_g"], 90, "g"),
        ("Plastic mass <85 g (priority)", physics["plastic_mass_g"], 85, "g"),
        ("Z CoM <21 mm (completion)", physics["com_mm"][2], 21, "mm"),
        ("Z CoM <20 mm (priority)", physics["com_mm"][2], 20, "mm"),
    ]
    for name, value, threshold, unit in targets:
        lines.append(f"| {name} | {value:.4f} {unit} | {'PASS' if value < threshold else 'NOT REACHED'} |")
    lines += [f"| Score >85 | {best['score']:.6f} | {'PASS' if best['score'] > 85 else 'NOT REACHED'} |",
              f"| Score >72.03 | {best['score']:.6f} | {'PASS' if best['score'] > 72.03 else 'NOT REACHED'} |",
              f"| L/W 0.72-0.75 | {physics['wheelbase_track_ratio']:.6f} | "
              f"{'PASS' if 0.72 <= physics['wheelbase_track_ratio'] <= 0.75 else 'NOT REACHED'} |", "",
              "## Three strongest changes", ""]
    strongest = sorted((row for row in rows if row["accepted"]),
                       key=lambda row: row["delta_from_parent"], reverse=True)[:3]
    for row in strongest:
        lines.append(f"- **{row['version']} ({row['delta_from_parent']:+.6f} points):** {row['change']}.")
    lines += ["", "## All ten cycles", "",
              "| Version | Score | Plastic g | Z CoM mm | L/W | Result |",
              "| --- | ---: | ---: | ---: | ---: | --- |"]
    for row in rows:
        status = "PASS" if row["passed"] else "FAIL"
        if row.get("publication_recovered"):
            status += "; publication recovered"
        lines.append(f"| [{row['version']}](history/{row['version']}/validation_report.md) | "
                     f"{row['score']:.6f} | {row['mass_g']-183:.4f} | {row['com_z_mm']:.4f} | "
                     f"{row['ratio']:.6f} | {status} |")
    lines += ["", "## Validation scope and provenance", "",
              "All ten versions generated three STL exports, three PNG views and automatic reports. "
              "Rationale was appended under AI Changes Summary. params.scad and physics_engine.py "
              "remain unchanged; the actual printed deck gap is 25 mm with explicit user approval. "
              "The first 20-cycle summary remains in optimization_summary.md.", "",
              "v021 completed all four geometry/physics checks but its CLI returned 2 when Windows "
              "blocked renaming the open optimal directory. Its unchanged measured statistics and "
              "exports were retained; publication was completed with a backed-up in-place fallback "
              "without another validation invocation. The original exit code and recovery note remain recorded.", "",
              "The model uses solid PLA and estimated payload point masses. Watertightness and bounds "
              "do not establish physical strength, fastener clearance, driver electrical capacity or track "
              "handling. Recessed battery bridges have 1.4 mm modeled ground clearance and need a "
              "physical track/fit check; the recessed Pi support clears the modeled cradles by 0.85 mm.", ""]
    (BUILDS / "optimization_single_driver_summary.md").write_text("\n".join(lines), encoding="utf-8")
    (ROOT / "chassis.scad").write_bytes((BUILDS / "optimal/chassis.scad").read_bytes())


if __name__ == "__main__":
    through = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    if not 21 <= through <= 30:
        raise SystemExit("Pass a final cycle between 21 and 30")
    state = initialize()
    for cycle in range(len(state["rows"])+1, through+1):
        campaign.cycle_run(state, cycle)
    if len(state["rows"]) == 30:
        finish(state)
