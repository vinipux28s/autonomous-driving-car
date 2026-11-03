include <params.scad>

// X = width, Y = length (front = +Y), Z = height above tire contact plane.
// Individual part modes keep assembly coordinates; use slicer "drop to bed".
render_mode = "full_assembly";
show_labels = true;

// Editable layout choices, never manufacturer dimensions.
plate_w = 77;
plate_l = 176;
ground_clearance = 2;
// User-approved printed support height; params.scad remains frozen.
deck_gap = 25;
wheelbase = 75;
track_width = 101;
bottom_z = ground_clearance;
deck_z = bottom_z + plate_h;
top_z = deck_z + deck_gap;
axle_z = wheel_d / 2;
motor_x = plate_w / 2 - n20_height / 2;
mount_h = 2;
pcb_h = 1.6; // Mockup assumption, not a verified hardware constant.
camera_y = 64;
carrier_wall = 2.2;
carrier_pivot_d = 7.2;
battery_angle = 90;
battery_drop = 0; // Pack rests above the strengthened outer rails.
battery_end_clearance = 5.0;
battery_z = deck_z-battery_drop;
bottom_border = 5.0;
mount_cross_w = 4.5;
pi_bridge_w = 7.0;
pi_boss_d = 6.5;
camera_lift = 10;
hinge_z = top_z + plate_h + 6;
camera_z = hinge_z + camera_lift;
camera_face_y = camera_y + carrier_pivot_d/2 + tolerance + pcb_h;
pi_z = top_z + 0.5; // Recessed seat; printed support thickness remains pi4_boss_h.
pi_hole_y_offset = -pi4_l / 2 + 3.5 + pi4_hole_y / 2;
support_x = plate_w / 2 - 6.5;
support_y = plate_l / 2 - 10;
eps = 0.05;

assert(plate_w > 2 * corner_r && plate_l > 2 * corner_r);
assert(wheelbase > wheel_d && track_width > wheel_w);
assert(plate_w < track_width - wheel_w);
assert(axle_z - n20_thickness / 2 > deck_z);

// Rounded cutouts retain their specified outer width and length.
module rounded_slot(w,l,r=1.5) {
    hull() for(x=[-1,1],y=[-1,1])
        translate([x*(w/2-r),y*(l/2-r)]) circle(r=r);
}

module plate_outline() {
    hull() for (x = [-1, 1], y = [-1, 1])
        translate([x * (plate_w/2-corner_r), y * (plate_l/2-corner_r)])
            circle(r=corner_r);
}

module plate() { linear_extrude(plate_h) plate_outline(); }

module through_hole(d, h) {
    translate([0,0,-eps]) cylinder(d=d, h=h+2*eps);
}

module hole_grid(px, py) {
    for (x=[-1,1], y=[-1,1]) translate([x*px/2,y*py/2,0]) children();
}

module pcb_mount(px, py, hole_d) {
    difference() {
        hole_grid(px,py) cylinder(d=6.5, h=plate_h+mount_h);
        hole_grid(px,py) through_hole(hole_d, plate_h+mount_h);
    }
}

module motor_cradle() {
    // Open at both shaft ends and at the top; retain each motor with a zip tie.
    wall = 2.4; // Mandatory minimum; motor cavities retain frozen dimensions.
    difference() {
        translate([-n20_height/2,-n20_width/2-wall,0])
            cube([n20_height,n20_width+2*wall,axle_z+n20_thickness/2-bottom_z]);
        translate([-n20_height/2-eps,-n20_width/2,
                   axle_z-n20_thickness/2-bottom_z])
            cube([n20_height+2*eps,n20_width,n20_thickness+eps]);
        // Solid motor bed: route retention ties outside the pedestal.

    }
}

// Load paths stay solid; the surrounding sheet becomes open pockets.
module battery_floor_outline() {
    difference() {
        for(s=[-1,1]) translate([s*(bat_w/2-5),0]) rounded_slot(10.5,plate_w,1.5);
        for(s=[-1,1]) translate([s*(bat_w/2-5),0]) rounded_slot(2,30,1);
    }
}

module bottom_outline() {
    union() {
        difference() {
            plate_outline();
            offset(delta=-bottom_border) plate_outline();
        }
        rotate(battery_angle) {
            difference() {
                for(s=[-1,1],y=[-20,20]) translate([s*(bat_w/2+4),y])
                    square([12,bat_strap_w+4],center=true);
                square([bat_w+tolerance,bat_l+tolerance],center=true);
            }
        }
        // A central brace joins the battery platform to both outer rails.
        for(s=[-1,1],f=[-1,1]) translate([s*motor_x,f*wheelbase/2])
            square([n20_height,n20_width+4.8],center=true);
        for(y=[-65-xl4015_hole_y/2,-65+xl4015_hole_y/2,
               65-tb6612_hole_pitch/2,65+tb6612_hole_pitch/2])
            translate([0,y]) square([plate_w,mount_cross_w],center=true);
        for(x=[-1,1],y=[-1,1]) hull() {
            translate([x*support_x,y*support_y]) circle(d=8);
            translate([x*(plate_w/2-bottom_border/2),y*support_y]) circle(d=6);
        }
    }
}

module bottom_plate() {
    translate([0,0,bottom_z]) union() {
        translate([0,0,-battery_drop]) rotate([0,0,battery_angle])
            linear_extrude(plate_h) battery_floor_outline();
        // Cut the flat deck in 2D before extrusion, avoiding repeated 3D cuts
        // through already hollow bosses and supports (slow with Windows CGAL).
        linear_extrude(plate_h) difference() {
            bottom_outline();
            for(y=[65-tb6612_hole_pitch/2,65+tb6612_hole_pitch/2]) translate([0,y]) rounded_slot(7,mount_cross_w+2*eps,1);
            for(y=[-65-xl4015_hole_y/2,-65+xl4015_hole_y/2]) translate([0,y]) rounded_slot(38,mount_cross_w+2*eps,1);
            rotate([0,0,battery_angle]) for (s=[-1,1], y=[-20,20]) translate([s*(bat_w/2+6),y])
                square([bat_strap_h,bat_strap_w+tolerance],center=true);
            translate([0,-65]) hole_grid(xl4015_hole_x,xl4015_hole_y)
                circle(d=xl4015_hole_d);
            translate([0,65])
                hole_grid(tb6612_hole_pitch,tb6612_hole_pitch) circle(d=tb6612_hole_d);
            for (x=[-1,1], y=[-1,1]) translate([x*support_x,y*support_y])
                circle(d=3+tolerance);
        }
        for (s=[-1,1], f=[-1,1])
            translate([s*motor_x,f*wheelbase/2,0]) motor_cradle();
        translate([0,-65,0]) pcb_mount(xl4015_hole_x,xl4015_hole_y,xl4015_hole_d);
        translate([0,65,0])
            pcb_mount(tb6612_hole_pitch,tb6612_hole_pitch,tb6612_hole_d);
        for (x=[-1,1], y=[-1,1]) translate([x*support_x,y*support_y,0])
            difference() {
                cylinder(d=8,h=plate_h);
                through_hole(3+tolerance,plate_h);
            }
        // Battery locating lips have +tolerance clearance on the pack width.
        rotate([0,0,battery_angle]) for (s=[-1,1]) translate([s*(bat_w+tolerance+2)/2,0,plate_h/2+2])
            translate([0,0,-(plate_h+4)/2]) linear_extrude(plate_h+4)
                rounded_slot(2,bat_l-battery_end_clearance-2*tolerance,1);
    }
}

module hinge_ear() {
    difference() {
        hull() {
            translate([0,0,plate_h/2]) cube([3,10,plate_h],center=true);
            translate([0,0,6]) rotate([0,90,0]) cylinder(d=10,h=3,center=true);
        }
        translate([0,0,6]) rotate([0,90,0])
            cylinder(d=3+tolerance,h=3+2*eps,center=true);
    }
}

// The Pi bay stays open so its supports can later be recessed safely.
module pi_supports() {
    low = min(0,pi_z-top_z-pi4_boss_h);
    seat = pi_z-top_z;
    translate([0,0,low]) difference() {
        union() {
            translate([0,pi_hole_y_offset,0]) hole_grid(pi4_hole_x,pi4_hole_y)
                cylinder(d=pi_boss_d,h=seat-low);
            for(s=[-1,1],f=[-1,1]) {
                y = pi_hole_y_offset+f*pi4_hole_y/2;
                translate([s*(pi4_hole_x/2+(plate_w/2-pi4_hole_x/2)/2),y,plate_h/2])
                    cube([plate_w/2-pi4_hole_x/2+eps,pi_bridge_w,plate_h],center=true);
                translate([s*(plate_w/2-3),y,(plate_h-low)/2])
                    cube([6,pi_bridge_w,plate_h-low],center=true);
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
            offset(delta=-4.5) plate_outline();
        }
        // Open CSI bay; the protected perimeter carries the deck loads.
        translate([0,camera_y]) square([plate_w,5],center=true);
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

module camera_carrier() {
    // Vertical carrier pivots on a separate M3 bolt through the two deck ears.
    translate([0,camera_y,hinge_z]) difference() {
        union() {
            translate([0,0,camera_lift]) cube([imx219_w+4,carrier_wall,imx219_l+6],center=true);
            rotate([0,90,0]) cylinder(d=carrier_pivot_d,h=imx219_w+7,center=true);
            translate([0,0,2]) cube([imx219_w+4,carrier_wall,6],center=true);
            for(x=[-1,1],z=[-1,1])
                translate([x*imx219_hole_x/2,carrier_wall/2,camera_lift+z*imx219_hole_y/2])
                    rotate([-90,0,0]) cylinder(d=5,h=carrier_pivot_d/2+tolerance-carrier_wall/2);
        }
        rotate([0,90,0]) cylinder(d=3+tolerance,h=imx219_w+8,center=true);
        for (x=[-1,1], z=[-1,1])
            translate([x*imx219_hole_x/2,0,camera_lift+z*imx219_hole_y/2])
                rotate([90,0,0]) cylinder(d=imx219_hole_d,h=10,center=true);
        translate([0,0,camera_lift+3.65]) cube([16+tolerance,4,17.6],center=true);
    }
}

module plastic_only() {
    bottom_plate();
    top_plate();
    camera_carrier();
}

module tag(label,p) {
    if (show_labels) color("#25374b") translate(p)
        linear_extrude(0.3) text(label,size=3.3,halign="center");
}

module board(w,l,px,py,hd) {
    difference() {
        translate([-w/2,-l/2,0]) cube([w,l,pcb_h]);
        hole_grid(px,py) through_hole(hd,pcb_h);
    }
}

module d_shaft(d,h) {
    intersection() {
        cylinder(d=d,h=h,center=true);
        translate([-d/2,-d/2,-h/2]) cube([d,d*0.85,h]);
    }
}

module hardware() {
    // Purchased M3 nylon hex couplers, 25 mm long, 5.5 mm across flats.
    for(x=[-1,1],y=[-1,1]) color("#e0d6ae")
        translate([x*support_x,y*support_y,deck_z]) difference() {
            cylinder(d=5.5/cos(30),h=deck_gap,$fn=6);
            through_hole(3+tolerance,deck_gap);
        }
    for (s=[-1,1], f=[-1,1]) {
        color("#b6b9bd") translate([s*motor_x,f*wheelbase/2,axle_z])
            cube([n20_height-tolerance,n20_width-tolerance,n20_thickness-tolerance],center=true);
        color("#d5aa47") translate([s*(plate_w/2+n20_shaft_len/2),f*wheelbase/2,axle_z])
            rotate([0,90,0]) d_shaft(n20_shaft_d,n20_shaft_len);
        translate([s*track_width/2,f*wheelbase/2,axle_z]) rotate([0,90,0]) {
            color("#282b31") difference() {
                cylinder(d=wheel_d,h=wheel_w,center=true);
                cylinder(d=18,h=wheel_w+eps,center=true);
            }
            color("#e3b550") difference() {
                cylinder(d=18,h=wheel_w-1,center=true);
                d_shaft(wheel_bore_d,wheel_w+eps);
            }
        }
        tag("N20 / K346",[s*48,f*wheelbase/2,46]);
    }
    color("#5273a6") rotate([0,0,battery_angle]) translate([-bat_w/2,-bat_l/2,battery_z]) cube([bat_w,bat_l,bat_h]);
    tag("2S LiPo",[0,-7,battery_z+bat_h+1]);
    color("#247455") translate([0,-65,deck_z+mount_h])
        board(xl4015_l,xl4015_w,xl4015_hole_x,xl4015_hole_y,3);
    color("#555c64") translate([-12,-71,deck_z+mount_h+pcb_h]) cube([24,12,10]);
    tag("XL4015",[0,-65,deck_z+mount_h+12]);
    // One dual-channel board: A drives both left motors, B both right motors.
    color("#7c4d91") translate([0,65,deck_z+mount_h])
        board(tb6612_w,tb6612_l,tb6612_hole_pitch,tb6612_hole_pitch,2);
    color("#30323a") translate([-3,62,deck_z+mount_h+pcb_h]) cube([6,6,2]);
    tag("TB6612",[0,65,deck_z+mount_h+5]);
    color("#20885a") translate([0,0,pi_z]) difference() {
        translate([-pi4_w/2,-pi4_l/2,0]) cube([pi4_w,pi4_l,pcb_h]);
        translate([0,pi_hole_y_offset,0]) hole_grid(pi4_hole_x,pi4_hole_y)
            through_hole(2.8,pcb_h);
    }
    // Simplified connector/processor envelopes, kept above mounting bosses.
    color("#a7adb5") translate([-pi4_w/2,pi4_l/2-18,pi_z+pcb_h]) cube([pi4_w,18,16]);
    color("#41454d") translate([-7,-7,pi_z+pcb_h]) cube([14,14,2]);
    tag("Raspberry Pi 4",[0,3,pi_z+19]);
    color("#226e4c") translate([0,camera_face_y,camera_z]) rotate([90,0,0])
        board(imx219_w,imx219_l,imx219_hole_x,imx219_hole_y,2);
    color("#252a32") translate([0,camera_face_y,camera_z]) rotate([-90,0,0])
        cylinder(d=12,h=imx219_lens_depth);
    tag("IMX219-120",[0,camera_y,camera_z+17]);
}

// Machine-readable positions share the geometry's exact coordinate system.
// Z offsets within mockups are estimates; per-component masses are in hardware.json.
component_positions = concat([for(x=[-1,1],y=[-1,1])
    [str("standoff_",x,"_",y),[x*support_x,y*support_y,deck_z+deck_gap/2]]], [
    ["battery",[0,0,battery_z+bat_h/2]],
    ["pi4",[0,0,pi_z+4]],
    ["buck",[0,-65,deck_z+mount_h+5]],
    ["camera",[0,camera_face_y+imx219_lens_depth/2,camera_z]],
    ["driver_center",[0,65,deck_z+mount_h+2]]
], [for(s=[-1,1],f=[-1,1])
    [str("motor_",s,"_",f),[s*motor_x,f*wheelbase/2,axle_z]]],
   [for(s=[-1,1],f=[-1,1])
    [str("wheel_",s,"_",f),[s*track_width/2,f*wheelbase/2,axle_z]]]);
// Exact outer bounds of the simplified hardware shapes above, excluding tags.
// [name, center XYZ, size XYZ]; no Boolean union is needed for bounds.
hardware_envelopes = concat([for(x=[-1,1],y=[-1,1])
    [str("standoff_",x,"_",y),[x*support_x,y*support_y,deck_z+deck_gap/2],
     [5.5/cos(30),5.5/cos(30),deck_gap]]], [
    ["battery",[0,0,battery_z+bat_h/2],[bat_l,bat_w,bat_h]],
    ["pi4",[0,0,pi_z+(pcb_h+16)/2],[pi4_w,pi4_l,pcb_h+16]],
    ["buck",[0,-65,deck_z+mount_h+(pcb_h+10)/2],[xl4015_l,xl4015_w,pcb_h+10]],
    ["camera",[0,camera_face_y+(imx219_lens_depth-pcb_h)/2,camera_z],
        [imx219_w,imx219_lens_depth+pcb_h,imx219_l]],
    ["driver_center",[0,65,deck_z+mount_h+(pcb_h+2)/2],[tb6612_w,tb6612_l,pcb_h+2]]
], [for(s=[-1,1],f=[-1,1])
    [str("motor_",s,"_",f),[s*motor_x,f*wheelbase/2,axle_z],
        [n20_height-tolerance,n20_width-tolerance,n20_thickness-tolerance]]],
   [for(s=[-1,1],f=[-1,1])
    [str("shaft_",s,"_",f),[s*(plate_w/2+n20_shaft_len/2),f*wheelbase/2,axle_z],
        [n20_shaft_len,n20_shaft_d,n20_shaft_d]]],
   [for(s=[-1,1],f=[-1,1])
    [str("wheel_",s,"_",f),[s*track_width/2,f*wheelbase/2,axle_z],[wheel_w,wheel_d,wheel_d]]]);
// Dimensions are also sampled against each exported printable STL.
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
    ["mechanical_spec",mechanical_spec],
    ["limits_mm",[max_width,max_length,max_height]],
    ["deck_gap_mm",deck_gap], ["wheel_diameter_mm",wheel_d], ["wheelbase_mm",wheelbase],
    ["track_width_mm",track_width], ["component_positions_mm",component_positions],
    ["hardware_envelopes_mm",hardware_envelopes],
    ["motor_body_mm",[n20_height-tolerance,n20_width-tolerance,n20_thickness-tolerance]]
]);

if (render_mode == "full_assembly") {
    color("#d6dce4") bottom_plate();
    color("#8495a9") top_plate();
    color("#d28542") camera_carrier();
    hardware();
} else if (render_mode == "plastic_only") plastic_only();
else if (render_mode == "bottom_plate") bottom_plate();
else if (render_mode == "top_plate") top_plate();
else if (render_mode == "camera_carrier") camera_carrier();
else assert(false,str("Unknown render_mode: ",render_mode));
