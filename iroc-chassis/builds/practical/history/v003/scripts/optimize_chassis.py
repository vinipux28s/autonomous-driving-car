"""Run the requested 20-cycle CAD campaign; checkpoints prevent duplicate runs."""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
BUILDS = ROOT / "builds"
STATE = BUILDS / "optimization_progress.json"
PROTECTED = ("params.scad", "params.sha256", "hardware.json",
             "scripts/physics_engine.py", "scripts/validate_chassis.py")
STRATEGIES = [
    ("A", "Widen the three upper-deck ventilation pockets to 38 mm and lengthen them to 18 mm, retaining the 3 mm deck and Pi mounting rails"),
    ("B", "Lower the complete deck stack by 0.5 mm through ground clearance, keeping the 35 mm deck gap and wheel axle height unchanged"),
    ("C", "Increase wheel-center track to 101 mm to use the 120 mm outer-width allowance and increase available pivot yaw torque"),
    ("D", "Trial 2 mm internal corner radii on the three upper-deck pockets to reduce sharp corners without changing their outer envelopes"),
    ("A", "Expand the rear upper-deck pocket to 48 by 28 mm while preserving deck-support and Pi mounting lands"),
    ("B", "Lower the deck stack by another 0.5 mm to 2 mm ground clearance while retaining all frozen plate and support dimensions"),
    ("C", "Shorten wheelbase to 83.5 mm, reducing pivot scrubbing while leaving positive battery-to-motor clearance"),
    ("D", "Trial an inboard triangular buttress on each motor pedestal without altering the motor cavities or zip-tie tunnels"),
    ("A", "Reduce N20 cradle outer walls from 2 to 1.6 mm, retaining the complete tolerance-expanded motor cavities and support floors"),
    ("B", "Lower the buck and driver PCB mounts from 3 to 2 mm, updating their mockups and mass positions together; solder clearance needs a physical fit check"),
    ("A", "Add a rounded 48 by 12 mm front upper-deck pocket between the camera assembly and the outer support lands"),
    ("D", "Trial triangular rear gussets on the camera hinge ears, preserving the M3 pivot bore and bracket clearances"),
    ("A", "Add two rounded side-front upper-deck pockets clear of the CSI path, camera ears and support holes"),
    ("B", "Lower the camera board and carrier frame by 2 mm relative to the pivot, retaining the frozen PCB outline and mounting pattern"),
    ("C", "Trial a transverse battery cradle and 76 mm wheelbase, rotating the pack, locating lips, strap slots and hardware envelope consistently"),
    ("A", "Expand the CSI aperture to 30 by 10 mm to remove high-deck material while preserving the ribbon route and hinge lands"),
    ("B", "Lower the camera frame by a further 2 mm, leaving 1 mm carrier-to-deck clearance and retaining the pivot and camera hole patterns"),
    ("D", "Chamfer motor-cradle outer vertical corners by 0.8 mm, preserving at least 0.8 mm of the corner wall and all internal fit dimensions"),
    ("A", "Add two rounded 6 by 60 mm full-depth lower-deck side pockets outside the battery floor, strap lands and motor pedestals"),
    ("A", "Refine the three upper-deck pockets to 39 by 22 mm on 28 mm centers and extend the rear pocket to 32 mm, retaining Pi boss lands and cross webs"),
]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replace_once(source, old, new):
    if source.count(old) != 1:
        raise ValueError(f"Expected one occurrence of {old!r}, found {source.count(old)}")
    return source.replace(old, new, 1)


def rounded_helper(source):
    if "module rounded_slot(" in source:
        return source
    helper = """// Rounded cutouts retain their specified outer width and length.
module rounded_slot(w,l,r=1.5) {
    hull() for(x=[-1,1],y=[-1,1])
        translate([x*(w/2-r),y*(l/2-r)]) circle(r=r);
}

"""
    return replace_once(source, "module plate_outline() {", helper + "module plate_outline() {")


def candidate(source, cycle):
    edit = lambda old, new: replace_once(source, old, new)
    if cycle == 1:
        return edit("[36+tolerance,16+tolerance,plate_h+2*eps]", "[38+tolerance,18+tolerance,plate_h+2*eps]")
    if cycle == 2:
        return edit("ground_clearance = 3;", "ground_clearance = 2.5;")
    if cycle == 3:
        return edit("track_width = 100;", "track_width = 101;")
    if cycle == 4:
        source = rounded_helper(source)
        return replace_once(source,
            "for (y=[-24,0,24]) translate([0,y,plate_h/2])\n            cube([38+tolerance,18+tolerance,plate_h+2*eps],center=true);",
            "for (y=[-24,0,24]) translate([0,y,-eps])\n            linear_extrude(plate_h+2*eps) rounded_slot(38+tolerance,18+tolerance,2);")
    if cycle == 5:
        return edit("[44+tolerance,22+tolerance,plate_h+2*eps]", "[48+tolerance,28+tolerance,plate_h+2*eps]")
    if cycle == 6:
        return edit("ground_clearance = 2.5;", "ground_clearance = 2;")
    if cycle == 7:
        return edit("wheelbase = 84;", "wheelbase = 83.5;")
    if cycle == 8:
        source = replace_once(source, "module motor_cradle() {", """module cradle_gusset() {
    translate([-n20_height/2-3,0,plate_h-eps]) rotate([90,0,0])
        linear_extrude(3,center=true) polygon([[0,0],[5,0],[3,7]]);
}

module motor_cradle() {""")
        anchor = "                translate([s*motor_x,f*wheelbase/2,0]) motor_cradle();"
        # Accommodate the source's existing indentation without changing geometry.
        anchor = next(line for line in source.splitlines() if "translate([s*motor_x,f*wheelbase/2,0]) motor_cradle();" in line)
        return replace_once(source, anchor, anchor + "\n        for (s=[-1,1], f=[-1,1])\n            translate([s*motor_x,f*wheelbase/2,0]) scale([s,1,1]) cradle_gusset();")
    if cycle == 9:
        start, end = source.index("module motor_cradle() {"), source.index("module bottom_plate() {")
        cradle = source[start:end]
        cradle = replace_once(cradle, "    difference() {", "    wall = 1.6; // Four nominal 0.4 mm extrusion widths.\n    difference() {")
        for old, new in (("-n20_width/2-2,0", "-n20_width/2-wall,0"),
                         ("n20_width+4,axle_z", "n20_width+2*wall,axle_z"),
                         ("-n20_width/2-2-eps", "-n20_width/2-wall-eps"),
                         ("n20_width+4+2*eps", "n20_width+2*wall+2*eps")):
            cradle = replace_once(cradle, old, new)
        return source[:start] + cradle + source[end:]
    if cycle == 10:
        return edit("mount_h = 3;", "mount_h = 2;")
    if cycle == 11:
        source = rounded_helper(source)
        return replace_once(source, "        // CSI ribbon slot,", "        translate([0,79,-eps]) linear_extrude(plate_h+2*eps)\n            rounded_slot(48+tolerance,12+tolerance);\n        // CSI ribbon slot,")
    if cycle == 12:
        old = """        hull() {
            translate([0,0,plate_h/2]) cube([3,10,plate_h],center=true);
            translate([0,0,6]) rotate([0,90,0]) cylinder(d=10,h=3,center=true);
        }"""
        new = """        union() {
            hull() {
                translate([0,0,plate_h/2]) cube([3,10,plate_h],center=true);
                translate([0,0,6]) rotate([0,90,0]) cylinder(d=10,h=3,center=true);
            }
            rotate([90,0,90]) linear_extrude(3,center=true)
                polygon([[-8,0],[-4,0],[-4,6]]);
        }"""
        return edit(old, new)
    if cycle == 13:
        source = rounded_helper(source)
        return replace_once(source, "        // CSI ribbon slot,", "        for(s=[-1,1]) translate([s*28,55,-eps]) linear_extrude(plate_h+2*eps)\n            rounded_slot(8+tolerance,12+tolerance);\n        // CSI ribbon slot,")
    if cycle == 14:
        source = replace_once(source, "camera_y = 64;", "camera_y = 64;\ncamera_lift = 12;")
        source = replace_once(source, "camera_z = hinge_z + 14;", "camera_z = hinge_z + camera_lift;")
        if source.count("translate([0,0,14])") != 2:
            raise ValueError("Unexpected camera frame definition")
        source = source.replace("translate([0,0,14])", "translate([0,0,camera_lift])")
        return replace_once(source, "14+z*imx219_hole_y/2", "camera_lift+z*imx219_hole_y/2")
    if cycle == 15:
        source = replace_once(source, "camera_y = 64;", "camera_y = 64;\nbattery_angle = 90;")
        source = replace_once(source, "wheelbase = 83.5;", "wheelbase = 76;")
        source = replace_once(source, "for (s=[-1,1], y=[-20,20])", "rotate([0,0,battery_angle]) for (s=[-1,1], y=[-20,20])")
        source = replace_once(source, "for (s=[-1,1]) translate([s*(bat_w+tolerance+2)/2", "rotate([0,0,battery_angle]) for (s=[-1,1]) translate([s*(bat_w+tolerance+2)/2")
        source = replace_once(source, 'color("#5273a6") translate(', 'color("#5273a6") rotate([0,0,battery_angle]) translate(')
        return replace_once(source, '["battery",[0,0,deck_z+bat_h/2],[bat_w,bat_l,bat_h]]', '["battery",[0,0,deck_z+bat_h/2],[bat_l,bat_w,bat_h]]')
    if cycle == 16:
        return edit("[16+tolerance,3+tolerance,plate_h+2*eps]", "[30+tolerance,10+tolerance,plate_h+2*eps]")
    if cycle == 17:
        return edit("camera_lift = 12;", "camera_lift = 10;")
    if cycle == 18:
        anchor = "            cube([n20_height-6,n20_width-4,3]);"
        return edit(anchor, anchor + """
        // Chamfer only outer corners; retain the tolerance-expanded motor seat.
        for(x=[-1,1],y=[-1,1]) scale([x,y,1])
            translate([n20_height/2,(n20_width+2*wall)/2,-eps])
                linear_extrude(axle_z+n20_thickness/2-bottom_z+2*eps)
                    polygon([[0.05,0.05],[-0.85,0.05],[0.05,-0.85]]);""")
    if cycle == 19:
        source = rounded_helper(source)
        return replace_once(source, "            translate([0,-65]) hole_grid", "            for(s=[-1,1]) translate([s*31,0]) rounded_slot(6+tolerance,60+tolerance);\n            translate([0,-65]) hole_grid")
    if cycle == 20:
        source = replace_once(source, "[38+tolerance,18+tolerance,plate_h+2*eps]", "[39+tolerance,22+tolerance,plate_h+2*eps]")
        source = replace_once(source, "for (y=[-24,0,24])", "for (y=[-28,0,28])")
        return replace_once(source, "[48+tolerance,28+tolerance,plate_h+2*eps]", "[48+tolerance,32+tolerance,plate_h+2*eps]")
    raise ValueError("Only campaign cycles 1-20 are supported")


def save(state):
    temp = STATE.with_suffix(".tmp")
    temp.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    temp.replace(STATE)


def check_frozen(state):
    for name, expected in state["frozen_sha256"].items():
        if sha(ROOT / name) != expected:
            raise ValueError(f"Frozen campaign input changed: {name}")


def initialize():
    if STATE.exists():
        return json.loads(STATE.read_text(encoding="utf-8"))
    if (BUILDS / "history").exists():
        raise ValueError("Preserve the previous history before initializing this campaign")
    baseline = json.loads((BUILDS / "latest/validation.json").read_text(encoding="utf-8"))
    baseline_source = BUILDS / "optimization_baseline.scad"
    baseline_source.write_bytes((ROOT / "chassis.scad").read_bytes())
    state = {"started_utc": datetime.now(timezone.utc).isoformat(),
             "initial_score": baseline["physics"]["performance_score"],
             "initial_mass_g": baseline["physics"]["total_mass_g"],
             "initial_com_z_mm": baseline["physics"]["com_mm"][2],
             "frozen_sha256": {name: sha(ROOT / name) for name in PROTECTED},
             "incumbent": "baseline", "incumbent_score": baseline["physics"]["performance_score"],
             "incumbent_source": str(baseline_source), "rows": [], "pending": None}
    save(state)
    return state


def cycle_run(state, cycle):
    check_frozen(state)
    if state["pending"] is not None:
        raise ValueError("An interrupted cycle needs inspection before resuming; do not duplicate validation")
    versions = list((BUILDS / "history").glob("v[0-9][0-9][0-9]"))
    if len(versions) != len(state["rows"]):
        raise ValueError("History count disagrees with campaign checkpoint")
    # Inspect the actual latest report and optimal score before every candidate.
    previous_report = (BUILDS / "latest/validation_report.md").read_text(encoding="utf-8")
    if "## AI Changes Summary" not in previous_report:
        raise ValueError("Latest report is missing its append-only changes section")
    previous_best = (float((BUILDS / "optimal/score.txt").read_text())
                     if (BUILDS / "optimal/score.txt").exists() else state["incumbent_score"])
    parent = state["incumbent"]
    source = Path(state["incumbent_source"]).read_text(encoding="utf-8")
    modified = candidate(source, cycle)
    if source == modified:
        raise ValueError("Every cycle must make a geometric change")
    (ROOT / "chassis.scad").write_text(modified, encoding="utf-8", newline="\n")
    state["pending"] = cycle
    save(state)
    version = f"v{cycle:03d}"
    strategy, description = STRATEGIES[cycle-1]
    print(f"\nCYCLE {cycle:02d}/{state.get('end_cycle', 20)} [{strategy}] parent={parent}, previous optimal={previous_best:.6f}", flush=True)
    print(description, flush=True)
    command = [sys.executable, "scripts/validate_chassis.py"]
    with (BUILDS / f"optimization-cycle-{cycle:02d}.log").open("w", encoding="utf-8") as log:
        result = subprocess.run(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
    check_frozen(state)
    build = BUILDS / "history" / version
    data_path = build / "validation.json"
    data = json.loads(data_path.read_text(encoding="utf-8")) if data_path.exists() else None
    passed = bool(data and data["passed"] and result.returncode == 0)
    score = data["physics"]["performance_score"] if data else None
    accepted = passed and (cycle == state.get("eligibility_reset_cycle") or score >= state["incumbent_score"] - 1e-10)
    delta = score-state["incumbent_score"] if score is not None else None
    row = {"cycle": cycle, "version": version, "strategy": strategy, "change": description,
           "parent": parent, "parent_score": state["incumbent_score"], "previous_optimal": previous_best,
           "passed": passed, "exit_code": result.returncode, "score": score, "delta_from_parent": delta,
           "accepted": accepted, "promoted": passed and json.loads((BUILDS / "optimal/validation.json").read_text(encoding="utf-8"))["version"] == version,
           "mass_g": data["physics"]["total_mass_g"] if data else None,
           "com_z_mm": data["physics"]["com_mm"][2] if data else None,
           "ratio": data["physics"]["wheelbase_track_ratio"] if data else None}
    if accepted:
        state["incumbent"] = version
        state["incumbent_score"] = score
        state["incumbent_source"] = str(build / "chassis.scad")
    decision = ("Accepted for the next cycle" if accepted else f"Rejected; next cycle restores {parent}")
    metrics = (f"Score {score:.6f}/100 ({delta:+.6f} versus {parent}), mass {row['mass_g']:.2f} g, "
               f"Z CoM {row['com_z_mm']:.3f} mm and L/W {row['ratio']:.4f}" if data else "Compilation/solid inspection failed; score unavailable")
    note = f"\nIteration {cycle:02d}, strategy {strategy}: {description}. {metrics}. {decision}; {'all required checks passed' if passed else 'validation failed'}.\n"
    reports = [build / "validation_report.md"]
    if data:
        reports.append(BUILDS / "latest/validation_report.md")
        optimal = json.loads((BUILDS / "optimal/validation.json").read_text(encoding="utf-8"))
        if optimal["version"] == version:
            reports.append(BUILDS / "optimal/validation_report.md")
    for report in reports:
        before = report.read_text(encoding="utf-8")
        if "## AI Changes Summary" not in before:
            raise ValueError(f"Missing append-only report section: {report}")
        with report.open("a", encoding="utf-8", newline="\n") as handle:
            handle.write(note)
        assert report.read_text(encoding="utf-8").startswith(before)
    state["rows"].append(row)
    state["pending"] = None
    save(state)
    print(json.dumps(row), flush=True)
    if not passed:
        raise RuntimeError(f"Cycle {cycle} failed; inspect history and adjust the next candidate")


def summary(state):
    rows = state["rows"]
    first, last = rows[0], rows[-1]
    best = max((row for row in rows if row["passed"]), key=lambda row: row["score"])
    gain = last["score"]-first["score"]
    lines = ["# Twenty-cycle chassis optimization", "",
             f"Completed validation runs: **{len(rows)}** (`v001` through `v020`).", "",
             f"v001 to v020: **{first['score']:.6f} -> {last['score']:.6f}** "
             f"(**{gain:+.6f} points**, {100*gain/first['score']:+.2f}%).", "",
             f"Pre-campaign baseline: {state['initial_score']:.6f}; best: {best['version']} "
             f"at {best['score']:.6f} ({best['score']-state['initial_score']:+.6f} points).", "",
             "## Three most impactful retained design changes", ""]
    groups = {
        "Upper-deck pocketing around the Pi, camera and rear bay": (5, 11, 13, 16, 20),
        "Lower the deck stack by 1 mm, retaining the 35 mm deck gap": (2, 6),
        "Reduce motor-cradle walls to 1.6 mm without changing motor fit": (9,),
        "Lower the camera frame by 4 mm": (14, 17),
        "Lower the buck and driver PCB mounts by 1 mm": (10,),
        "Pocket the lower-deck side regions": (19,),
        "Chamfer the motor-cradle outer corners": (18,),
        "Shorten the wheelbase to 83.5 mm": (7,),
    }
    contributions = sorted(((name, sum(row["delta_from_parent"] for row in rows
                                      if row["cycle"] in cycles and row["accepted"]))
                            for name, cycles in groups.items()), key=lambda item: item[1], reverse=True)
    for name, contribution in contributions[:3]:
        lines.append(f"- **{name}: +{contribution:.6f} points.**")
    lines += ["", "Contributions sum measured improvements over each retained parent from v002 onward; "
              "they are path-dependent model results, not independent physical tests.", "",
              "## Three strongest individual cycles", ""]
    improvements = sorted((row for row in rows if row["accepted"] and row["delta_from_parent"] > 0),
                          key=lambda row: row["delta_from_parent"], reverse=True)[:3]
    for row in improvements:
        lines.append(f"- **{row['version']} (+{row['delta_from_parent']:.6f} points):** {row['change']}.")
    lines += ["", "## Iterations", "", "| Build | Strategy | Parent | Score | Delta vs parent | Mass g | Z CoM mm | L/W | Decision |",
              "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |"]
    for row in rows:
        lines.append(f"| [{row['version']}](history/{row['version']}/validation_report.md) | {row['strategy']} | "
                     f"{row['parent']} | {row['score']:.6f} | {row['delta_from_parent']:+.6f} | "
                     f"{row['mass_g']:.2f} | {row['com_z_mm']:.3f} | {row['ratio']:.4f} | "
                     f"{'retain' if row['accepted'] else 'revert next cycle'} |")
    lines += ["", "Frozen params.scad, hardware calibration, physics scoring and validator hashes were checked before and after every run. "
              "Each run regenerated all three STL parts and PNG views; rationale was appended below generated statistics in latest, history and promoted optimal reports. "
              "Earlier setup history is preserved in the separate before-optimization directory.", "",
              "Mass and CoM use the existing solid-PLA/185 g payload model. Watertightness is not a structural load or collision test; "
              "2 mm ground clearance, reduced PCB clearance and printed wall strength still need physical verification.", ""]
    (BUILDS / "optimization_summary.md").write_text("\n".join(lines), encoding="utf-8")
    (ROOT / "chassis.scad").write_bytes((BUILDS / "optimal/chassis.scad").read_bytes())


if __name__ == "__main__":
    through = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    if not 1 <= through <= 20:
        raise SystemExit("Pass the final cycle to run, between 1 and 20")
    state = initialize()
    for cycle in range(len(state["rows"])+1, through+1):
        cycle_run(state, cycle)
    if len(state["rows"]) == 20:
        summary(state)
