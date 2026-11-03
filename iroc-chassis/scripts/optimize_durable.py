"""Exactly ten durability-constrained continuation cycles, v031-v040."""
import json
from pathlib import Path
import shutil
import sys

import optimize_chassis as campaign

ROOT, BUILDS = campaign.ROOT, campaign.BUILDS
STATE = BUILDS / 'optimization_durable_progress.json'
campaign.STATE = STATE
campaign.PROTECTED += ('scripts/mechanical_checks.py',)
campaign.STRATEGIES += [('reserved','prior continuation')] * 10
CHANGES = [
    ('Safety','Apply all perimeter, Pi, solid motor-bed, wiring and flat-pad safeguards, with four modeled 25 mm M3 nylon standoffs'),
    ('A','Remove the unused rear upper crossbar inside the protected perimeter; retain the camera bridge and all mounting lands'),
    ('A','Remove only the redundant front CSI crossbar segments, preserving the open ribbon route and camera support bridge'),
    ('A','Pocket the centers of the lower rear electronics crossbars, keeping 7 mm webs at every buck mounting boss'),
    ('A','Pocket the centers of the lower front electronics crossbars, keeping 7 mm webs at the single driver mounting bosses'),
    ('A','Round the free ends of battery locating lips without touching strap lands, motor beds or perimeter rails'),
    ('D','Add short radiused transition lands at the Pi arm roots while retaining 7 mm bridges and 6.5 mm boss surrounds'),
    ('A','Pocket two 2 mm rounded slots in battery bridge infill, retaining 4.25 mm side webs, full end lands and 3 mm thickness'),
    ('D','Trial 11 mm camera hinge-foot lands to support the entire hinge footprint without changing the pivot or cable aperture'),
    ('A','Trim unused camera carrier infill above the board mounts, preserving a 2.55 mm top web, pivot walls and all mounting surrounds'),
]
campaign.STRATEGIES += CHANGES


def candidate(source, cycle):
    replace=campaign.replace_once
    if cycle==31:
        source=replace(source,'bottom_border = 3.2;','bottom_border = 5.0;')
        source=replace(source,'battery_drop = 0.6;','battery_drop = 0; // Pack rests above the strengthened outer rails.\nbattery_end_clearance = 5.0;')
        source=replace(source,'mount_cross_w = 4.5;','mount_cross_w = 4.5;\npi_bridge_w = 7.0;\npi_boss_d = 6.5;')
        source=replace(source,'offset(delta=-2.4) plate_outline();','offset(delta=-4.5) plate_outline();')
        source=replace(source,'wall = 1.6; // Four nominal 0.4 mm extrusion widths.','wall = 2.4; // Mandatory minimum; motor cavities retain frozen dimensions.')
        start=source.index('        // Crosswise tie tunnel;')
        end=source.index('\n    }\n}',start)
        source=source[:start]+'        // Solid motor bed: route retention ties outside the pedestal.\n'+source[end:]
        source=replace(source,'square([n20_height,n20_width+3.2]','square([n20_height,n20_width+4.8]')
        source=replace(source,'cylinder(d=8,h=plate_h+deck_gap);','cylinder(d=8,h=plate_h);')
        source=replace(source,'through_hole(3+tolerance,plate_h+deck_gap);','through_hole(3+tolerance,plate_h);')
        source=replace(source,'cube([2,50+tolerance,plate_h+4]','cube([2,bat_l-battery_end_clearance-2*tolerance,plate_h+4]')
        source=replace(source,'cylinder(d=6.5,h=seat-low);','cylinder(d=pi_boss_d,h=seat-low);')
        source=replace(source,'cube([plate_w/2-pi4_hole_x/2+eps,4,plate_h]','cube([plate_w/2-pi4_hole_x/2+eps,pi_bridge_w,plate_h]')
        source=replace(source,'cube([6,4,plate_h-low]','cube([6,pi_bridge_w,plate_h-low]')
        source=replace(source,'module hardware() {','''module hardware() {
    // Purchased M3 nylon hex couplers, 25 mm long, 5.5 mm across flats.
    for(x=[-1,1],y=[-1,1]) color("#e0d6ae")
        translate([x*support_x,y*support_y,deck_z]) difference() {
            cylinder(d=5.5/cos(30),h=deck_gap,$fn=6);
            through_hole(3+tolerance,deck_gap);
        }''')
        source=replace(source,'component_positions = concat([','''component_positions = concat([for(x=[-1,1],y=[-1,1])
    [str("standoff_",x,"_",y),[x*support_x,y*support_y,deck_z+deck_gap/2]]], [''')
        source=replace(source,'hardware_envelopes = concat([','''hardware_envelopes = concat([for(x=[-1,1],y=[-1,1])
    [str("standoff_",x,"_",y),[x*support_x,y*support_y,deck_z+deck_gap/2],
     [5.5/cos(30),5.5/cos(30),deck_gap]]], [''')
        source=replace(source,'echo("IROC_META", [','''// Dimensions are also sampled against each exported printable STL.
assert(bottom_border>=5 && pi_bridge_w>=7 && pi_boss_d>=6.5 && battery_end_clearance>=5);
mechanical_spec = [
    ["top_border_mm",4.5], ["bottom_border_mm",bottom_border],
    ["pi_bridge_width_mm",pi_bridge_w], ["pi_boss_od_mm",pi_boss_d],
    ["motor_wall_mm",2.4], ["solid_motor_beds",1],
    ["battery_end_clearance_mm",battery_end_clearance],
    ["pad_od_mm",8], ["pad_h_mm",plate_h], ["pad_bore_mm",3+tolerance],
    ["plate_size_mm",[plate_w,plate_l]], ["corner_radius_mm",corner_r],
    ["deck_levels_mm",[bottom_z,top_z,plate_h]],
    ["motor_geometry_mm",[motor_x,wheelbase,axle_z,n20_height,n20_width,n20_thickness]],
    ["support_xy_mm",[support_x,support_y]],
    ["pi_geometry_mm",[pi4_hole_x,pi4_hole_y,pi_hole_y_offset,pi_z]],
    ["battery_geometry_mm",[bat_l,bat_w,bat_h,battery_z]]
];
echo("IROC_META", [
    ["mechanical_spec",mechanical_spec],''')
        return source
    if cycle==32:
        return replace(source,'for(y=[-49,49]) translate([0,y]) square([plate_w,3.5],center=true);','translate([0,49]) square([plate_w,3.5],center=true);')
    if cycle==33:
        return replace(source,'translate([0,49]) square([plate_w,3.5],center=true);','// Open CSI bay; the protected perimeter carries the deck loads.')
    if cycle in (34,35):
        # Actual pocket extents are selected after inspecting the preceding cycle.
        marker='            bottom_outline();'
        yvalues='[-65-xl4015_hole_y/2,-65+xl4015_hole_y/2]' if cycle==34 else '[65-tb6612_hole_pitch/2,65+tb6612_hole_pitch/2]'
        width=38 if cycle==34 else 7
        return replace(source,marker,marker+f'\n            for(y={yvalues}) translate([0,y]) rounded_slot({width},mount_cross_w+2*eps,1);')
    if cycle==36:
        return replace(source,'cube([2,bat_l-battery_end_clearance-2*tolerance,plate_h+4],center=true);',
                       'translate([0,0,-(plate_h+4)/2]) linear_extrude(plate_h+4)\n                rounded_slot(2,bat_l-battery_end_clearance-2*tolerance,1);')
    if cycle==37:
        marker='                translate([s*(plate_w/2-3),y,(plate_h-low)/2])'
        return replace(source,marker,'''                for(g=[-1,1]) translate([s*(plate_w/2-5),y+g*(pi_bridge_w/2-1),plate_h/2])
                    cylinder(r=2,h=plate_h,center=true);
'''+marker)
    if cycle==38:
        return replace(source,'    for(s=[-1,1]) translate([s*(bat_w/2-5),0]) rounded_slot(10.5,plate_w,1.5);',
                       '''    difference() {
        for(s=[-1,1]) translate([s*(bat_w/2-5),0]) rounded_slot(10.5,plate_w,1.5);
        for(s=[-1,1]) translate([s*(bat_w/2-5),0]) rounded_slot(2,30,1);
    }''')
    if cycle==39:
        marker='        translate([0,camera_y]) square([plate_w,5],center=true);'
        return replace(source,marker,marker+'''
        for(s=[-1,1]) translate([s*(imx219_w/2+5+tolerance),camera_y]) circle(d=11);''')
    if cycle==40:
        return replace(source,'translate([0,0,camera_lift+3]) cube([16+tolerance,4,16+tolerance],center=true);',
                       'translate([0,0,camera_lift+3.65]) cube([16+tolerance,4,17.6],center=true);')
    raise ValueError(f'Cycle {cycle} must be chosen after inspection of the preceding build')


campaign.candidate=candidate


def initialize():
    if STATE.exists():
        return json.loads(STATE.read_text(encoding='utf-8'))
    state=json.loads((BUILDS/'optimization_single_driver_progress.json').read_text())
    assert len(state['rows'])==30 and state['pending'] is None
    archive=BUILDS/'before-durability-optimal'
    if not archive.exists():
        shutil.copytree(BUILDS/'optimal',archive)
    baseline=json.loads((BUILDS/'history/v030/validation.json').read_text())
    state.update({'start_cycle':31,'end_cycle':40,'eligibility_reset_cycle':31,
                  'initial_score':baseline['physics']['performance_score'],
                  'initial_mass_g':baseline['physics']['total_mass_g'],
                  'initial_com_z_mm':baseline['physics']['com_mm'][2],
                  'frozen_sha256':{name:campaign.sha(ROOT/name) for name in campaign.PROTECTED}})
    campaign.save(state)
    return state


def finish(state):
    rows=state['rows'][30:]
    assert len(rows)==10 and state['pending'] is None
    best=max((r for r in rows if r['passed']),key=lambda r:r['score'])
    data=json.loads((BUILDS/'optimal/validation.json').read_text())
    assert data['version']==best['version'] and all(data['mechanical_checks'].values())
    p=data['physics']
    lines=['# Durable chassis campaign v031-v040','',
           'Exactly ten new validator invocations; v001-v030 and the former v030 optimal are preserved.','',
           f"Best eligible build: **{best['version']}**, score **{p['performance_score']:.6f}**, plastic **{p['plastic_mass_g']:.4f} g**, Z CoM **{p['com_mm'][2]:.4f} mm**, L/W **{p['wheelbase_track_ratio']:.6f}**.",'',
           f"v030 scored {state['initial_score']:.6f} but fails the newly required structural floors; it is not eligible for this campaign's optimal.",'',
           '## Mandatory geometry safeguards','',
           'Top perimeter 4.5 mm; bottom rails 5 mm; Pi bridges 7 mm with 6.5 mm boss surrounds; motor walls 2.4 mm; motor beds completely solid with no under-seat relief or tie tunnels; 5 mm total battery lead end clearance; flat 8 mm standoff pads, 3 mm thick, with 3.3 mm bores. Both main plates remain 3 mm thick.','',
           'Four purchased 25 mm M3 nylon hex standoffs replace the printed columns. They are modeled in assembly views, envelopes and mass positions. Payload is 187 g, including an estimated 1 g per standoff; original component masses, motor/friction calibration, physics scoring and params.scad are unchanged. Brass substitutions need weighing and recalculation.','',
           '## Targets','',
           '| Target | Measured | Result |','| --- | ---: | --- |',
           f"| Score >80 | {p['performance_score']:.6f} | {'PASS' if p['performance_score']>80 else 'NOT REACHED'} |",
           f"| Plastic <75 g | {p['plastic_mass_g']:.4f} g | {'PASS' if p['plastic_mass_g']<75 else 'NOT REACHED'} |",
           f"| Z CoM <=25 mm | {p['com_mm'][2]:.4f} mm | {'PASS' if p['com_mm'][2]<=25 else 'FAIL'} |",'',
           '## Ten sequential cycles','',
           '| Version | Score | Plastic g | Z CoM mm | Decision |','| --- | ---: | ---: | ---: | --- |']
    for r in rows:
        lines.append(f"| [{r['version']}](history/{r['version']}/validation_report.md) | {r['score']:.6f} | {r['mass_g']-187:.4f} | {r['com_z_mm']:.4f} | {'retained' if r['accepted'] else 'revert for next cycle'} |")
    lines += ['', '## Most useful changes','',
              '- All mandatory safeguards applied together in v031, with explicit STL geometry checks and eligibility replacing the previous thin-frame optimum.',
              '- Remove unused internal crossbars and pocket unoccupied electronics crossbar centers while preserving the outer rails and every mounting boss.',
              '- Controlled rounded battery bridge slots retain 4.25 mm side webs, full end lands and the 3 mm plate thickness.','',
              '## Verification scope','',
              'Every version runs the original four checks plus seven mechanical geometry checks, using CAD dimensions and occupied/clear samples in actual STLs. A negative control using the old v030 meshes is rejected on six of the seven mechanical criteria. Rationale is appended under AI Changes Summary; automated statistics remain intact.','',
              'This is a geometrically checked prototype design. Physical frame deflection, cable insertion loads, layer adhesion, motor restraint, fastener fit, electrical capacity and competition handling have not been tested. Print the recessed upper support with suitable orientation/supports; use external motor ties and confirm 2 mm modeled ground clearance on the real track. No stress/fatigue solver or physical certification is implied.','']
    (BUILDS/'optimization_durable_summary.md').write_text('\n'.join(lines),encoding='utf-8')
    (ROOT/'chassis.scad').write_bytes((BUILDS/'optimal/chassis.scad').read_bytes())


if __name__=='__main__':
    through=int(sys.argv[1]) if len(sys.argv)>1 else 31
    if not 31<=through<=40:
        raise SystemExit('Choose a final cycle between 31 and 40')
    state=initialize()
    for cycle in range(len(state['rows'])+1,through+1):
        campaign.cycle_run(state,cycle)
    if len(state['rows'])==40:
        finish(state)
