// Preview harness and its exported netlist. Dimensions are routing hypotheses.
// Header coordinates/order on the photographed breakout MUST match its silkscreen.
// This is a one-driver PROPOSED GPIO map; controller code is intentionally untouched.
logic_pins=[["AIN1",5,29],["AIN2",6,31],["PWMA",12,32],
            ["BIN1",21,40],["BIN2",26,37],["PWMB",13,33],["STBY",22,15]];
logic_colors=["#4ba4e5","#47c6d1","#f1d34c","#62bb72","#a77fd0","#db85bd","#eeeeed"];
power_star=[-14,-55,34]; ground_star=[-14,-66,34];
camera_pi_port=[pi_x+2,pi_y-pi5_l/2+3.5,pi_z+pcb_h+0.5];
function pi_pin(n)=[pi_x+24.5+(n%2==0?1.27:-1.27),
                   pi_y-pi5_l/2+7.62+floor((n-1)/2)*2.54,pi_z+pcb_h+13.5];
power_names=["VM","VCC","GND","AO1","AO2","BO1","BO2","GND2"];
logic_names=["PWMA","AIN2","AIN1","STBY","BIN1","BIN2","PWMB","GNDL"];
function driver_pin(name)=let(p=search([name],power_names)[0],q=search([name],logic_names)[0])
 is_num(p)?[driver_x-9,driver_y+8.89-p*2.54,driver_z+pcb_h+13.5]:
 [driver_x+9,driver_y+8.89-q*2.54,driver_z+pcb_h+13.5];
function unit(v)=v/norm(v);
function corner_before(a,b,c,r)=b-unit(b-a)*min(r,norm(b-a)/3,norm(c-b)/3);
function corner_after(a,b,c,r)=b+unit(c-b)*min(r,norm(b-a)/3,norm(c-b)/3);
function rounded_path(p,r=3,steps=5)=concat([p[0]],
 [for(i=[1:len(p)-2]) each let(a=corner_before(p[i-1],p[i],p[i+1],r),
 b=p[i],c=corner_after(p[i-1],p[i],p[i+1],r))
 [for(j=[0:steps]) let(t=j/steps) (1-t)*(1-t)*a+2*(1-t)*t*b+t*t*c]], [p[len(p)-1]]);
function at_z(p,z)=[p[0],p[1],z];
function motor_terminal(s,f,polarity)=[s*(motor_x-13.75),f*wheelbase/2+polarity*3,axle_z+2];
function motor_node(side,pole)=[side*(pole==0?18:13),-47-(pole==0?0:5),40.5];
function output_name(side,pole)=str(side<0?"AO":"BO",pole+1);
function node_name(side,pole)=str(side<0?"LEFT":"RIGHT",pole==0?"_1":"_2");

// Each record: name, electrical source, destination, insulated OD, color, path.
wire_definitions=concat([
 ["BAT_POS","BAT+","SW_IN",2.2,"#d74b40",[[-10,-40.8,26],[-10,-47,28],[-7,-58,28],[-7,-68,18]]],
 ["SW_POS","SW_OUT","STAR+",2.2,"#d74b40",[[7,-68,18],[7,-60,25],[0,-55,34],power_star]],
 ["BAT_GND","BAT-","STAR_GND",2.2,"#333a42",[[-16,-40.8,26],[-21,-45,30],[-22,-58,34],ground_star]],
 ["BUCK_IN_POS","STAR+","BUCK_IN+",2.2,"#d74b40",[power_star,[-15,-56.5,43],[-15,-56.5,60],[-40,-56.5,60],[-40,-56.5,71.6],[-35,-56.5,71.6]]],
 ["BUCK_IN_GND","STAR_GND","BUCK_IN-",2.2,"#333a42",[ground_star,[-7,-60,43],[-7,-49.5,43],[-7,-49.5,60],[-43,-49.5,60],[-43,-49.5,71.6],[-35,-49.5,71.6]]],
 ["DRIVER_VM","STAR+","VM",1.8,"#d74b40",[power_star,[0,-49,40],[22,-38,44.8],[22,16.89,44.8],[22,16.89,83],at_z(driver_pin("VM"),84),driver_pin("VM")]],
 ["DRIVER_GND","STAR_GND","GND",1.8,"#333a42",[ground_star,[0,-57,39],[19.5,-38,44.8],[19.5,11.81,44.8],[19.5,11.81,83],at_z(driver_pin("GND"),84),driver_pin("GND")]],
 ["BUCK_OUT_GND","BUCK_OUT-","STAR_GND",2.2,"#333a42",[[35,-49.5,71.6],[42,-49.5,71.6],[42,-49.5,60],[7,-49.5,60],[7,-49.5,43],[10,-66,35],ground_star]],
 ["PI_3V3","PI_1","VCC",1.0,"#ae71cb",[pi_pin(1),at_z(pi_pin(1),80),[20,-13,82],[24,14.35,84],at_z(driver_pin("VCC"),84),driver_pin("VCC")]]
],
 [for(n=[2,4]) [str("PI_5V_",n),"BUCK_OUT+",str("PI_",n),1.8,"#e89b38",
 [[35,-56.5,71.6],[41,-56.5,73],[43,-45,83],[22,-31-(n-2)*1.3,85],[18.5,pi_pin(n)[1],81],at_z(pi_pin(n),77),pi_pin(n)]]],
 [for(n=[6,9]) [str("PI_GND_",n),"STAR_GND",str("PI_",n),1.8,"#333a42",
 [ground_star,[-2,-59,38],[18,-38,43],[19,pi_pin(n)[1]-2,43],[19,pi_pin(n)[1]-2,76],at_z(pi_pin(n),77),pi_pin(n)]]],
 [for(i=[0:len(logic_pins)-1]) let(pin=pi_pin(logic_pins[i][2]),dest=driver_pin(logic_pins[i][0]))
 [logic_pins[i][0],str("PI_",logic_pins[i][2]),logic_pins[i][0],1.0,logic_colors[i],
 [pin,at_z(pin,80+i*1.3),[20,pin[1],88+i*1.3],[38,dest[1],88+i*1.3],at_z(dest,84),dest]]],
 [for(s=[-1,1],p=[0,1]) let(port=driver_pin(output_name(s,p)),node=motor_node(s,p))
 [str(output_name(s,p),"_TRUNK"),output_name(s,p),node_name(s,p),1.5,s<0?"#e3c44d":"#60b690",
 [port,at_z(port,83),[22,port[1],83],[22,port[1],40.2+p*1.8],[s*(26+p*3),-31,40.2+p*1.8],[node[0],node[1],40.5]]]],
 [for(s=[-1,1],p=[0,1],f=[-1,1]) let(node=motor_node(s,p),term=motor_terminal(s,f,s<0?(p==0?-1:1):(p==0?1:-1)))
 [str(node_name(s,p),f<0?"_REAR":"_FRONT"),node_name(s,p),str("MOTOR_",s,"_",f,"_",p),1.5,
 p==1?"#e5dfcc":s<0?"#e3c44d":"#60b690",
 f>0?[node,[s*(19+p*4),-35,42+p*1.3],[s*(19+p*4),42,42+p*1.3],[s*22,54+p*3,32],term]:
 [node,[s*(19+p*3),-56,32+p*2],[s*22,term[1],27],term]]]
);
wire_runs=[for(w=wire_definitions) [w[0],w[1],w[2],w[3],w[4],rounded_path(w[5])]];
camera_ribbon_path=rounded_path([camera_pi_port+[0,0,2],camera_pi_port+[0,0,18],[-8,-10,91],
 [0,10,110],[0,43,115],[0,58,112],cam_point([0,3.8,22])],6,8);

module insulated_wire(path,d,col) {
 color(col) for(i=[0:len(path)-2]) hull() {
  translate(path[i]) sphere(d=d,$fn=12);
  translate(path[i+1]) sphere(d=d,$fn=12);
 }
}
module header_plug(point) {
 color("#333b44") translate([point[0],point[1],point[2]-7]) box(2.35,2.35,7,0,0.2);
}
module wiring() {
 // Existing inline switch represented by an insulated housing on the rear floor.
 color("#323a44") translate([0,-75,13]) box(22,14,14,0,1.5);
 color("#61717d") translate([0,-75,27]) rotate([8,0,0]) box(17,10,3,0,1);
 // Separate insulated positive and ground star splices, no exposed copper.
 for(p=[power_star,ground_star]) color("#3d464e") translate(p) rotate([0,90,0]) cylinder(d=5,h=10,center=true,$fn=16);
 for(s=[-1,1],p=[0,1]) color("#3d464e") translate(motor_node(s,p)) rotate([0,90,0]) cylinder(d=3.5,h=6,center=true,$fn=12);
 for(w=wire_runs) insulated_wire(w[5],w[3],w[4]);
 for(n=concat([1,2,4,6,9],[for(p=logic_pins) p[2]])) header_plug(pi_pin(n));
 for(name=concat(["VM","VCC","GND","AO1","AO2","BO1","BO2"],[for(p=logic_pins) p[0]])) header_plug(driver_pin(name));
 // Flat camera FPC, widening from the Pi's 22-pin end to the 15-pin camera end.
 color("#c9b58c") for(i=[0:len(camera_ribbon_path)-2]) hull() for(j=[i,i+1])
  translate(camera_ribbon_path[j]) cube([11.5+3.5*j/(len(camera_ribbon_path)-1),0.35,0.35],center=true);
 color("#445e8c") translate(camera_ribbon_path[0]) cube([11.5,2,1],center=true);
}
