include <params.scad>
// Practical test prototype. Z=0 is nominal tire contact; all dimensions mm.
// Photo-based pack/converter/connector envelopes REQUIRE physical fit checks.
render_mode="full_assembly"; show_labels=false;
plate_w=104; plate_l=176; ground_clearance=8; deck_gap=35;
wheelbase=130; track_width=130;
bottom_z=ground_clearance; deck_z=bottom_z+plate_h; top_z=deck_z+deck_gap;
axle_z=wheel_d/2; motor_x=plate_w/2-n20_height/2;
motor_seat=axle_z-n20_thickness/2; motor_wall=3; motor_wall_top=motor_seat+4;
cap_bottom=23.5; cap_top=30; cap_bolt_y=12.5;
support_x=46; support_y=82; pcb_h=1.6;
battery_z=deck_z; battery_fit=0.5; gate_x=47; gate_y=46.5;
pi_x=-12; pi_y=22; pi_z=top_z+plate_h+pi4_boss_h;
pi_hole_offset=-pi4_l/2+3.5+pi4_hole_y/2;
buck_y=-53; buck_base_z=top_z+plate_h+3; buck_z=buck_base_z+3+8;
driver_x=39; driver_y=8; driver_base_z=top_z+plate_h+6; driver_z=driver_base_z+3+4;
camera_y=57; hinge_z=88; camera_lift=16; camera_tilt=25; eps=0.02;
assert(plate_w+26==track_width);
assert(wheelbase-wheel_d>=bat_w+6,"Battery side exit too narrow");
assert(top_z-battery_z>=bat_h+8,"Insufficient pack/strap roof clearance");
assert(motor_seat>deck_z+3,"Motor bed too thin above deck");
assert(xl4015_hole_x>=40 && xl4015_hole_x<=62);
assert(xl4015_hole_y>=28 && xl4015_hole_y<=44);
module rect(w,l,r=2) { hull() for(x=[-1,1],y=[-1,1]) translate([x*(w/2-r),y*(l/2-r)]) circle(r=r); }
module box(w,l,h,z=0,r=2) { translate([0,0,z]) linear_extrude(h) rect(w,l,r); }
module hole(d,h) { translate([0,0,-eps]) cylinder(d=d,h=h+2*eps); }
module grid(px,py) { for(x=[-1,1],y=[-1,1]) translate([x*px/2,y*py/2]) children(); }
module hex_pocket(af,h) { cylinder(d=af/cos(30),h=h,$fn=6); }
module outline() { rect(plate_w,plate_l,corner_r); }
module motor_places() {
 for(s=[-1,1],f=[-1,1]) translate([s*motor_x,f*wheelbase/2,0])
  if(s<0) mirror([1,0,0]) children(); else children();
}
module mounts() { for(x=[-1,1],y=[-1,1]) translate([x*support_x,y*support_y,0]) children(); }
module strap_anchor() { difference() { cube([4,24,9]); translate([-eps,2,2]) cube([4+2*eps,20,3.5]); } }
module bottom_sheet_profile() { union() {
 rect(104,90,3); // Continuous battery floor, not slotted bridges.
 difference() { outline(); offset(delta=-8) outline(); }
 for(f=[-1,1]) translate([0,f*65]) square([104,34],center=true);
 mounts() circle(d=12);
} }
module motor_cutouts() {
 translate([n20_height/2-eps,0,axle_z]) rotate([0,90,0]) cylinder(d=6,h=2+2*eps);
 for(y=[-1,1]) translate([0,y*cap_bolt_y,bottom_z]) {
  hole(3.3,30); translate([0,0,-eps]) hex_pocket(5.8,5.1+eps);
 }
 // Short printable bridges, >=2.8 mm roof above each tie passage.
 for(x=[-7,7]) translate([x-1.8,-20,10.5]) cube([3.6,40,3]);
}
module motor_cradle() { difference() {
 union() {
  translate([-n20_height/2,-n20_width/2-motor_wall,bottom_z]) cube([n20_height,n20_width+2*motor_wall,motor_seat-bottom_z]);
  // Sidewalls end below the crown so the ties clamp the motor itself.
  for(y=[-1,1]) translate([-n20_height/2,y>0?n20_width/2:-n20_width/2-motor_wall,motor_seat-eps]) cube([n20_height,motor_wall,motor_wall_top-motor_seat+eps]);
  translate([n20_height/2,-n20_width/2-motor_wall,motor_seat-eps]) cube([2,n20_width+2*motor_wall,n20_thickness+eps]);
  // Lower rear corners stop axial motion while terminals remain exposed.
  for(y=[-1,1]) translate([-n20_height/2-2,y>0?4:-6.15,motor_seat-eps]) cube([2.1,2.15,2.7]);
  for(y=[-1,1]) translate([0,y*cap_bolt_y,bottom_z]) cylinder(d=9,h=cap_bottom-1-bottom_z);
 }
 motor_cutouts();
} }
module bottom_plate() { difference() {
 union() {
  translate([0,0,bottom_z]) linear_extrude(plate_h) bottom_sheet_profile();
  motor_places() motor_cradle();
  for(y=[-1,1]) translate([0,y*43,deck_z]) box(100,3,4,0,1);
  translate([-51,0,deck_z]) box(2,82,5,0,0.8);
  for(y=[-22,22]) translate([-52,y-12,deck_z]) strap_anchor();
 }
 // Apply after the union: otherwise the sheet fills the nut/tie passages.
 motor_places() motor_cutouts();
 mounts() {
  translate([0,0,bottom_z]) hole(3.3,plate_h);
  translate([0,0,bottom_z-eps]) cylinder(d=6.2,h=2.5+eps);
 }
 for(y=[-1,1]) translate([gate_x,y*gate_y,bottom_z]) { hole(3.3,plate_h); translate([0,0,-eps]) hex_pocket(5.8,2.6+eps); }
} }
module battery_gate() { difference() {
 union() {
  translate([51,0,deck_z]) box(4,91,7,0,1);
  for(y=[-1,1]) translate([gate_x,y*gate_y,deck_z]) cylinder(d=10,h=7);
  for(y=[-22,22]) translate([49,y-12,deck_z]) strap_anchor();
 }
 for(y=[-1,1]) translate([gate_x,y*gate_y,deck_z]) hole(3.3,12);
} }
module pi_holes() { translate([pi_x,pi_y+pi_hole_offset,0]) grid(pi4_hole_x,pi4_hole_y) children(); }
module buck_mounts() { translate([0,buck_y,0]) grid(76,52) children(); }
module driver_mounts() { for(y=[-1,1]) translate([driver_x,driver_y+y*17,0]) children(); }
module camera_mounts() { for(x=[-1,1]) translate([x*47,camera_y,0]) children(); }
module top_plate() { difference() {
 union() {
  translate([0,0,top_z]) linear_extrude(plate_h) union() {
   difference() { outline(); offset(delta=-8) outline(); }
   for(y=[pi_y+pi_hole_offset-pi4_hole_y/2,pi_y+pi_hole_offset+pi4_hole_y/2,-81,-25,60]) translate([0,y]) square([plate_w,8],center=true);
   for(x=[pi_x-pi4_hole_x/2,pi_x+pi4_hole_x/2,driver_x]) translate([x,9]) square([8,112],center=true);
   buck_mounts() circle(d=10); driver_mounts() circle(d=10.4); camera_mounts() circle(d=11);
  }
  // Ribs above the deck leave its underside flat and battery removal unobstructed.
  translate([0,0,top_z+plate_h]) linear_extrude(5) difference() { outline(); offset(delta=-3) outline(); camera_mounts() rect(11,9,1); }
  pi_holes() translate([0,0,top_z+plate_h-eps]) cylinder(d=8,h=pi4_boss_h+eps);
  buck_mounts() translate([0,0,top_z+plate_h-eps]) cylinder(d=10,h=3+eps);
  driver_mounts() translate([0,0,top_z+plate_h-eps]) cylinder(d=10,h=6+eps);
 }
 mounts() translate([0,0,top_z]) hole(3.3,plate_h+6);
 pi_holes() translate([0,0,top_z]) hole(pi4_hole_d,12);
 buck_mounts() translate([0,0,top_z]) hole(3.3,12);
 driver_mounts() translate([0,0,top_z]) hole(2.3,12);
 camera_mounts() translate([0,0,top_z]) hole(3.3,12);
} }
module motor_cap() { difference() {
 hull() for(y=[-1,1]) translate([0,y*cap_bolt_y,cap_bottom]) cylinder(d=8,h=cap_top-cap_bottom);
 // Chamfered roof locates upper corners; tighten across the remaining ear gap.
 rotate([90,0,90]) linear_extrude(12,center=true) polygon([[-6.6,cap_bottom-1],[6.6,cap_bottom-1],[6,26.5],[-6,26.5]]);
 for(y=[-1,1]) translate([0,y*cap_bolt_y,cap_bottom]) hole(3.3,10);
} }
module motor_caps() { motor_places() motor_cap(); }
module buck_carrier() { translate([0,buck_y,buck_base_z]) difference() {
 box(86,62,3,0,3);
 translate([0,0,-eps]) box(42,18,3+2*eps,0,2);
 grid(76,52) hole(3.3,3);
 // X slots accept M3 washers. Set Y pitch from the actual board before printing.
 for(x=[-1,1],y=[-1,1]) translate([x*26.5,y*xl4015_hole_y/2,-eps]) linear_extrude(3+2*eps) rect(16,3.5,1.7);
} }
module driver_carrier() { translate([driver_x,driver_y,driver_base_z]) difference() {
 union() {
  box(28,40,3,0,2);
  for(y=[-1,1]) translate([14,y*14,0]) cylinder(d=8,h=3);
  for(y=[-1,1]) translate([0,y*10.4,3-eps]) box(23,2,4+eps,0,0.6);
  for(x=[-1,1]) translate([x*12,0,3-eps]) box(2,22,5+eps,0,0.5);
 }
 translate([0,0,-eps]) box(18,17,3+2*eps,0,1);
 for(y=[-1,1]) translate([0,y*17,0]) hole(2.3,3);
 for(y=[-1,1]) translate([14,y*14,0]) { hole(2.3,10); translate([0,0,-eps]) hex_pocket(4.3,1.8+eps); }
} }
module driver_retainer() { translate([driver_x,driver_y,driver_z+pcb_h]) difference() {
 union() {
  // Open center and header sides; safe edge contact must be checked on the board.
  for(y=[-1,1]) translate([4,y*10.7,0]) box(26,2.2,2,0,0.6);
  translate([15,0,0]) box(3,30,2,0,0.7);
  for(y=[-1,1]) translate([14,y*14,0]) cylinder(d=6,h=2);
 }
 for(y=[-1,1]) translate([14,y*14,0]) hole(2.3,2);
} }
module camera_mast() { difference() {
 union() {
  for(x=[-1,1]) {
   translate([x*47,camera_y,top_z+plate_h]) box(10,8,7,0,1);
   translate([x*47-4,camera_y-4,top_z+plate_h+3]) cube([8,8,hinge_z-3-(top_z+plate_h+3)]);
  }
  translate([-51,camera_y-4,hinge_z-8]) cube([102,8,3.5]);
  for(x=[-1,1]) translate([x*18-2,camera_y-4,hinge_z-8]) cube([4,8,14]);
 }
 camera_mounts() translate([0,0,top_z+plate_h]) hole(3.3,8);
 translate([0,camera_y,hinge_z]) rotate([0,90,0]) cylinder(d=3.3,h=48,center=true);
} }
module camera_transform() { translate([0,camera_y,hinge_z]) rotate([-camera_tilt,0,0]) children(); }
module camera_carrier() { camera_transform() difference() {
 union() {
  rotate([0,90,0]) cylinder(d=7.2,h=31,center=true);
  translate([-3,-1.5,0]) cube([6,3,camera_lift]);
  translate([-14.5,-1.5,camera_lift-15]) cube([29,3,30]);
  for(x=[-1,1],z=[-1,1]) translate([x*imx219_hole_x/2,1.5,camera_lift+z*imx219_hole_y/2]) rotate([-90,0,0]) cylinder(d=5,h=2.5);
 }
 rotate([0,90,0]) cylinder(d=3.3,h=33,center=true);
 for(x=[-1,1],z=[-1,1]) translate([x*imx219_hole_x/2,0,camera_lift+z*imx219_hole_y/2]) rotate([90,0,0]) cylinder(d=imx219_hole_d,h=12,center=true);
 translate([-8,-3,camera_lift-5]) cube([16,8,17]);
} }
module board(w,l,h=pcb_h) { box(w,l,h,0,0.3); }
module screw(length,head=6,head_h=2.4,shaft=3) {
 cylinder(d=head,h=head_h); translate([0,0,-length]) cylinder(d=shaft,h=length);
}
module tie_segment(a,b) { hull() for(p=[a,b]) translate(p) cube([3.2,0.7,0.7],center=true); }
module motor_ties() { for(x=[-7,7]) {
 path=[[x,-10,12],[x,10,12],[x,10,20.8],[x,6,26.85],[x,-6,26.85],[x,-10,20.8],[x,-10,12]];
 for(i=[0:len(path)-2]) tie_segment(path[i],path[i+1]);
} }
module pack_and_straps(shift=0) { translate([shift,0,0]) {
 color("#2b557c") translate([0,0,battery_z]) box(bat_l,bat_w,bat_h,0,2);
 if(shift==0) color("#e1a83d") for(y=[-22,22]) {
  translate([0,y,battery_z+bat_h]) box(96,20,1,0,1);
  for(x=[-1,1]) translate([x*48,y,deck_z+1]) box(1,20,bat_h,0,0.3);
 }
} }
module rolling_hardware() {
 motor_places() {
  color("#b6bac2") translate([0,0,axle_z]) cube([26,12,10],center=true);
  color("#d5a84f") translate([n20_height/2,0,axle_z]) rotate([0,90,0]) cylinder(d=3,h=n20_shaft_len);
  color("#333b43") motor_ties();
  color("#65717b") for(y=[-1,1]) translate([0,y*cap_bolt_y,cap_top]) screw(20);
 }
 for(s=[-1,1],f=[-1,1]) translate([s*track_width/2,f*wheelbase/2,axle_z]) rotate([0,90,0]) {
  color("#282d33") difference() { cylinder(d=wheel_d,h=wheel_w,center=true); cylinder(d=18,h=wheel_w+1,center=true); }
  color("#d5dbe0") difference() { cylinder(d=18,h=wheel_w-1,center=true); cylinder(d=3,h=wheel_w+1,center=true); }
 }
}
module deck_hardware(service=false) {
 color("#d6cbb2") mounts() translate([0,0,deck_z]) difference() { cylinder(d=5.5/cos(30),h=deck_gap,$fn=6); hole(3,deck_gap); }
 color("#65717b") mounts() {
  translate([0,0,bottom_z+2.5]) rotate([180,0,0]) screw(8);
  translate([0,0,top_z+plate_h]) screw(8);
 }
 if(!service) color("#65717b") for(y=[-1,1]) translate([gate_x,y*gate_y,deck_z+7]) screw(10);
}
module electronics() {
 color("#2d855d") translate([pi_x,pi_y,pi_z]) board(pi4_w,pi4_l);
 color("#aeb9bf") translate([pi_x,pi_y+pi4_l/2-9,pi_z+pcb_h+8]) cube([56,18,16],center=true);
 color("#424c55") translate([pi_x,pi_y,pi_z+pcb_h]) box(18,18,12,0,1);
 color("#47606c",0.35) translate([pi_x,pi_y+pi4_l/2+11,pi_z+10]) cube([56,22,20],center=true);
 color("#65717b") pi_holes() translate([0,0,pi_z+pcb_h]) screw(16,5,1.7,2.5);
 color("#2b795a") translate([0,buck_y,buck_z]) difference() { board(xl4015_l,xl4015_w); grid(xl4015_hole_x,xl4015_hole_y) hole(3.3,pcb_h); }
 color("#d6cbb2") translate([0,buck_y,buck_base_z+3]) grid(xl4015_hole_x,xl4015_hole_y) cylinder(d=6,h=8);
 color("#437eb2") for(x=[-1,1]) translate([x*29,buck_y,buck_z+pcb_h]) box(12,18,10,0,0.5);
 color("#404950") translate([0,buck_y,buck_z+pcb_h]) box(30,28,20,0,1);
 color("#64596a") translate([-26,buck_y-14,buck_z-4]) box(8,7,4,0,0.3);
 color("#47606c",0.35) for(x=[-1,1]) translate([x*41,buck_y,buck_z+6]) cube([12,24,16],center=true);
 color("#65717b") {
  buck_mounts() translate([0,0,buck_base_z+3]) screw(16);
  translate([0,buck_y,buck_base_z]) grid(xl4015_hole_x,xl4015_hole_y) rotate([180,0,0]) screw(6);
  translate([0,buck_y,buck_z+pcb_h]) grid(xl4015_hole_x,xl4015_hole_y) screw(6);
 }
 color("#b04c48") translate([driver_x,driver_y,driver_z]) board(tb6612_w,tb6612_l);
 color("#343d46") for(x=[-1,1]) translate([driver_x+x*9,driver_y,driver_z+pcb_h]) box(3,18,15,0,0.4);
 color("#47606c",0.35) translate([driver_x+5,driver_y,driver_z+12]) cube([32,30,24],center=true);
 color("#65717b") {
  driver_mounts() translate([0,0,driver_base_z+3]) screw(15,4,1.5,2);
  for(y=[-1,1]) translate([driver_x+14,driver_y+y*14,driver_z+pcb_h+2]) screw(12,4,1.5,2);
 }
 color("#53616c") camera_mounts() translate([0,0,top_z+plate_h+7]) screw(16);
 color("#53616c") translate([23,camera_y,hinge_z]) rotate([0,90,0]) screw(45);
 camera_transform() {
  color("#2d855d") translate([0,4,camera_lift]) rotate([-90,0,0]) board(imx219_w,imx219_l);
  color("#252c35") translate([0,5.6,camera_lift]) rotate([-90,0,0]) cylinder(d=12,h=imx219_lens_depth);
 }
 color("#bd5751") translate([41,49,25]) cube([12,8,8],center=true);
}
module plastic_only() { bottom_plate(); top_plate(); motor_caps(); battery_gate(); buck_carrier(); driver_carrier(); driver_retainer(); camera_mast(); camera_carrier(); }
module assembly(service=false,exploded=false) {
 color("#c8d4da") bottom_plate();
 color("#e9ac48") translate([0,0,exploded?12:0]) motor_caps();
 color("#e9ac48") translate([service?112:0,0,exploded?8:0]) battery_gate();
 rolling_hardware(); deck_hardware(service); pack_and_straps(service?108:0);
 translate([0,0,exploded?65:0]) {
  color("#657e8b") top_plate(); color("#b6cbd3") buck_carrier();
  color("#d5a251") driver_carrier(); color("#e9ac48") driver_retainer();
  color("#657e8b") camera_mast(); color("#e9ac48") camera_carrier(); electronics();
 }
}
module motor_fit_base() { difference() {
 union() { translate([0,0,bottom_z]) box(34,37,plate_h,0,2); motor_cradle(); }
 motor_cutouts();
} }
module battery_fit_gauge() { difference() {
 box(bat_l+2*battery_fit+6,bat_w+2*battery_fit+6,5,0,2);
 translate([0,0,-eps]) box(bat_l+2*battery_fit,bat_w+2*battery_fit,5+2*eps,0,1);
} }
function cam_point(p)=[p[0],camera_y+p[1]*cos(camera_tilt)+p[2]*sin(camera_tilt),hinge_z-p[1]*sin(camera_tilt)+p[2]*cos(camera_tilt)];
camera_corners=concat([for(x=[-12.5,12.5],y=[4,5.6],z=[camera_lift-12,camera_lift+12]) cam_point([x,y,z])], [for(x=[-6,6],y=[5.6,23.6],z=[camera_lift-6,camera_lift+6]) cam_point([x,y,z])]);
camera_min=[for(i=[0:2]) min([for(p=camera_corners) p[i]])];
camera_max=[for(i=[0:2]) max([for(p=camera_corners) p[i]])];
component_positions=concat([
 ["battery",[0,0,battery_z+bat_h/2]], ["pi4",[pi_x,pi_y,pi_z+5]],
 ["buck",[0,buck_y,buck_z+7]], ["camera",cam_point([0,9,camera_lift])],
 ["driver_center",[driver_x,driver_y,driver_z+5]], ["fasteners",[0,0,35]], ["wiring_straps",[0,0,35]]
],[for(x=[-1,1],y=[-1,1]) [str("standoff_",x,"_",y),[x*support_x,y*support_y,deck_z+deck_gap/2]]],
 [for(x=[-1,1],y=[-1,1]) [str("motor_",x,"_",y),[x*motor_x,y*wheelbase/2,axle_z]]],
 [for(x=[-1,1],y=[-1,1]) [str("wheel_",x,"_",y),[x*track_width/2,y*wheelbase/2,axle_z]]]);
hardware_envelopes=concat([
 ["battery",[0,0,battery_z+bat_h/2],[bat_l,bat_w,bat_h]],
 ["pi4",[pi_x,pi_y,pi_z+10],[56,85,20]],
 ["pi_plug_space",[pi_x,pi_y+pi4_l/2+11,pi_z+10],[56,22,20]],
 ["buck",[0,buck_y,buck_z+8.8],[70,50,25.6]],
 ["buck_wire_space",[0,buck_y,buck_z+6],[94,24,16]],
 ["driver_center",[driver_x+5,driver_y,driver_z+12],[32,30,24]],
 ["camera",(camera_min+camera_max)/2,camera_max-camera_min],
 ["battery_disconnect",[41,49,25],[12,8,8]],
 ["lower_fastener_heads",[0,0,9.3],[98,170,2.4]],
 ["lower_tie_runs",[0,0,11.65],[100,158,0.7]]
],[for(x=[-1,1],y=[-1,1]) [str("wheel_",x,"_",y),[x*track_width/2,y*wheelbase/2,axle_z],[wheel_w,wheel_d,wheel_d]]],
 [for(x=[-1,1],y=[-1,1]) [str("motor_",x,"_",y),[x*motor_x,y*wheelbase/2,axle_z],[26,12,10]]],
 [for(x=[-1,1],y=[-1,1]) [str("standoff_",x,"_",y),[x*support_x,y*support_y,deck_z+deck_gap/2],[6.36,6.36,deck_gap]]]);
practical_spec=[
 ["plate_size_mm",[plate_w,plate_l]], ["deck_levels_mm",[bottom_z,deck_z,top_z,plate_h]],
 ["pack_mm",[bat_l,bat_w,bat_h,battery_z]], ["battery_exit_roof_mm",top_z],
 ["motor_geometry_mm",[motor_x,wheelbase,axle_z,n20_height,n20_width,n20_thickness,motor_seat,motor_wall_top]],
 ["support_xy_mm",[support_x,support_y]], ["buck_mm",[buck_y,buck_base_z,buck_z,xl4015_hole_x,xl4015_hole_y]],
 ["driver_mm",[driver_x,driver_y,driver_z]], ["pi_mm",[pi_x,pi_y,pi_z,pi_hole_offset]], ["gate_mm",[gate_x,gate_y]],
 ["shaft_engagement_proxy_mm",plate_w/2+n20_shaft_len-(track_width/2-wheel_w/2)],
 ["camera_origin_mm",cam_point([0,5.6+imx219_lens_depth,camera_lift])], ["camera_tilt_deg",camera_tilt],
 ["fit_status","Photo-based candidate envelopes; physical fit and load tests pending"]
];
echo("IROC_META",[
 ["design_revision","practical-prototype-1"], ["practical_spec",practical_spec],
 ["limits_mm",[max_width,max_length,max_height]], ["deck_gap_mm",deck_gap],
 ["wheel_diameter_mm",wheel_d], ["wheelbase_mm",wheelbase], ["track_width_mm",track_width],
 ["component_positions_mm",component_positions], ["hardware_envelopes_mm",hardware_envelopes], ["motor_body_mm",[26,12,10]]
]);
if(render_mode=="full_assembly") assembly();
else if(render_mode=="plastic_only") plastic_only();
else if(render_mode=="bottom_plate") bottom_plate();
else if(render_mode=="top_plate") top_plate();
else if(render_mode=="motor_caps") motor_caps();
else if(render_mode=="battery_gate") battery_gate();
else if(render_mode=="buck_carrier") buck_carrier();
else if(render_mode=="driver_carrier") driver_carrier();
else if(render_mode=="driver_retainer") driver_retainer();
else if(render_mode=="camera_mast") camera_mast();
else if(render_mode=="camera_carrier") camera_carrier();
else if(render_mode=="battery_service") assembly(service=true);
else if(render_mode=="exploded") assembly(exploded=true);
else if(render_mode=="lower_assembly") { color("#c8d4da") bottom_plate(); color("#e9ac48") motor_caps(); color("#e9ac48") battery_gate(); rolling_hardware(); pack_and_straps(); }
else if(render_mode=="motor_fit_base") motor_fit_base();
else if(render_mode=="motor_fit_cap") motor_cap();
else if(render_mode=="battery_fit_gauge") battery_fit_gauge();
else assert(false,str("Unknown render_mode: ",render_mode));
