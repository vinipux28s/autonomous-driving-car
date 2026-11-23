"""Geometric safeguard sampling, not a stress or fatigue simulation."""
import math
import numpy as np


def contains_points(mesh, points):
    """Vertical-ray parity with deduplicated edge hits; no spatial-index dependency."""
    triangles = mesh.triangles
    a, b, c = triangles[:,0], triangles[:,1], triangles[:,2]
    denominator = (b[:,1]-c[:,1])*(a[:,0]-c[:,0]) + (c[:,0]-b[:,0])*(a[:,1]-c[:,1])
    valid = abs(denominator) > 1e-10
    a, b, c, denominator = a[valid], b[valid], c[valid], denominator[valid]
    results = []
    for point in points:
        if np.any(point < mesh.bounds[0]) or np.any(point > mesh.bounds[1]):
            results.append(False)
            continue
        x, y, z = np.asarray(point) + [0.000013,0.000019,0]
        u = ((b[:,1]-c[:,1])*(x-c[:,0]) + (c[:,0]-b[:,0])*(y-c[:,1]))/denominator
        v = ((c[:,1]-a[:,1])*(x-c[:,0]) + (a[:,0]-c[:,0])*(y-c[:,1]))/denominator
        hits = (u>=-1e-9) & (v>=-1e-9) & (u+v<=1+1e-9)
        heights = u*a[:,2] + v*b[:,2] + (1-u-v)*c[:,2]
        heights = np.sort(heights[hits & (heights>z+1e-7)])
        count = 0 if not len(heights) else 1+np.count_nonzero(np.diff(heights)>1e-6)
        results.append(bool(count%2))
    return np.asarray(results,dtype=bool)


def inspect_safeguards(meshes, layout):
    if 'practical_spec' in layout:
        return inspect_practical(meshes, layout)
    if 'mechanical_spec' not in layout:
        return {}
    spec = dict(layout['mechanical_spec'])
    w, length = spec['plate_size_mm']
    bottom, top, thickness = spec['deck_levels_mm']
    motor_x, wheelbase, axle, body_l, body_w, body_h = spec['motor_geometry_mm']
    support_x, support_y = spec['support_xy_mm']
    pi_x, pi_y, pi_offset, pi_seat = spec['pi_geometry_mm']
    bottom_mesh, top_mesh = meshes['bottom_plate'], meshes['top_plate']
    def filled(mesh, points):
        return bool(contains_points(mesh, points).all())
    def ring_points(width,z):
        points=[]
        for side in (-1,1):
            for inset in (0.35,width/2,width-0.2):
                for y in np.linspace(-length/2+10,length/2-10,11):
                    points.append([side*(w/2-inset),y,z])
                for x in np.linspace(-w/2+10,w/2-10,7):
                    points.append([x,side*(length/2-inset),z])
        # Include the rounded corners, sampling just inside the declared width.
        radius=spec['corner_radius_mm']
        for sx in (-1,1):
            for sy in (-1,1):
                for angle in (15,45,75):
                    for inset in (0.35,width-0.2):
                        a=math.radians(angle)
                        points.append([sx*(w/2-radius+(radius-inset)*math.cos(a)),
                                       sy*(length/2-radius+(radius-inset)*math.sin(a)),z])
        return points
    pi_points=[]
    wall_points=[]
    bed_points=[]
    pad_points=[]
    no_post_points=[]
    for sx in (-1,1):
        for sy in (-1,1):
            cx, cy=sx*pi_x/2,pi_offset+sy*pi_y/2
            for radius in (1.9,3.0):
                for angle in np.linspace(0,2*math.pi,12,endpoint=False):
                    pi_points.append([cx+radius*math.cos(angle),cy+radius*math.sin(angle),pi_seat-1.5])
            for x in (pi_x/2+2, (pi_x/2+w/2)/2,w/2-2):
                for dy in (-3.25,0,3.25):
                    pi_points.append([sx*x,cy+dy,pi_seat-1.5])
            mx,my=sx*motor_x,sy*wheelbase/2
            seat=axle-body_h/2
            for dx in (-body_l/2+0.4,0,body_l/2-0.4):
                for direction in (-1,1):
                    for extra in (0.2,2.2):
                        for z in (seat+0.5,axle+body_h/2-0.5):
                            wall_points.append([mx+dx,my+direction*(body_w/2+extra),z])
            for dx in np.linspace(-body_l/2+0.4,body_l/2-0.4,7):
                for dy in np.linspace(-body_w/2+0.4,body_w/2-0.4,5):
                    for z in (bottom+0.5,(bottom+seat)/2,seat-0.4):
                        bed_points.append([mx+dx,my+dy,z])
            for angle in np.linspace(0,2*math.pi,12,endpoint=False):
                for radius in (1.9,3.7):
                    px=sx*support_x+radius*math.cos(angle)
                    py=sy*support_y+radius*math.sin(angle)
                    pad_points.append([px,py,bottom+thickness/2])
                    no_post_points.append([px,py,(bottom+thickness+top)/2])
    pad_holes=[[sx*support_x,sy*support_y,bottom+thickness/2] for sx in (-1,1) for sy in (-1,1)]
    wire_points=[]
    pack_length,pack_width,pack_height,pack_z=spec['battery_geometry_mm']
    for side in (-1,1):
        for dx in (0.2,2.3):
            for y in np.linspace(-pack_width/2+0.3,pack_width/2-0.3,7):
                for z in (pack_z+0.2,pack_z+pack_height/2,pack_z+pack_height-0.2):
                    wire_points.append([side*(pack_length/2+dx),y,z])
    no_wire_collision=not any(contains_points(mesh,wire_points).any() for mesh in meshes.values())
    return {
        'Top outer ring >=4.5 mm, sampled continuous': spec['top_border_mm']>=4.5 and filled(top_mesh,ring_points(4.5,top+thickness/2)),
        'Bottom outer rails >=5 mm, sampled continuous': spec['bottom_border_mm']>=5 and filled(bottom_mesh,ring_points(5,bottom+thickness/2)),
        'Pi bridges >=7 mm and boss OD >=6.5 mm, sampled solid': spec['pi_bridge_width_mm']>=7 and spec['pi_boss_od_mm']>=6.5 and filled(top_mesh,pi_points),
        'Motor sidewalls >=2.4 mm, sampled solid': spec['motor_wall_mm']>=2.4 and filled(bottom_mesh,wall_points),
        'Motor beds solid, no pedestal tunnels or reliefs': spec['solid_motor_beds']==1 and filled(bottom_mesh,bed_points),
        'Battery lead end clearance >=5 mm total, sampled unobstructed': spec['battery_end_clearance_mm']>=5 and no_wire_collision,
        'Flat 8 mm standoff pads, 3 mm thick, 3.3 mm through bores': spec['pad_od_mm']>=8 and abs(spec['pad_h_mm']-thickness)<1e-6 and abs(spec['pad_bore_mm']-3.3)<1e-6 and filled(bottom_mesh,pad_points) and not contains_points(bottom_mesh,pad_holes).any() and not contains_points(bottom_mesh,no_post_points).any(),
    }


def boxes_overlap(center_a, size_a, center_b, size_b, tolerance=0.01):
    """Strict overlap, including objects encountered between service endpoints."""
    return bool(np.all((np.asarray(size_a)+np.asarray(size_b))/2
                       - np.abs(np.asarray(center_a)-np.asarray(center_b)) > tolerance))


def inspect_practical(meshes, layout):
    """Sample exported plastic and conservative hardware boxes, not a load solver."""
    spec = dict(layout['practical_spec'])
    width, length = spec['plate_size_mm']
    bottom, deck, top, thickness = spec['deck_levels_mm']
    px, py, ph, pz = spec['pack_mm']
    mx, wb, axle, ml, mw, mh, seat, wall_top = spec['motor_geometry_mm']
    sx, sy = spec['support_xy_mm']
    by, base_z, board_z, hx, hy = spec['buck_mm']
    dx, dy, dz = spec['driver_mm']
    pix, piy, piz, _ = spec['pi_mm']

    def grid(low, high, counts):
        return np.array(np.meshgrid(*(np.linspace(a, b, n) for a, b, n in zip(low, high, counts)), indexing='ij')).reshape(3, -1).T
    def clear(points, names=None):
        return not any(contains_points(meshes[n], points).any() for n in (names or meshes))
    def filled(name, points):
        return bool(contains_points(meshes[name], points).all())

    floor = [[x,y,z] for x in (-40,0,40) for y in (-32,0,32)
             for z in (bottom+.3, deck-.3)]
    static = grid([-px/2+.15,-py/2+.15,pz+.15], [px/2-.15,py/2-.15,pz+ph-.15], [13,13,5])
    tunnel=[]; roof=[]; stops=[]; cavity=[]; crown=[]; cap_roof=[]
    for sign in (-1,1):
        for front in (-1,1):
            cx,cy=sign*mx,front*wb/2
            for u in (-7,7):
                # Probe nearly the full 3.6 x 3 mm tunnel section along the
                # complete passage, including its entry/exit through the sheet.
                for offset in (-1.7,0,1.7):
                    for y in np.linspace(-19.9,19.9,41):
                        for z in (10.6,12,13.4):
                            tunnel.append([cx+sign*(u+offset),cy+y,z])
                roof.append([cx+sign*u,cy,14.5])
                for y in (-7.5,7.5): crown.append([cx+sign*u,cy+y,26.3])
            for y in (-4,4): stops.append([cx+sign*(ml/2+1),cy+y,seat+1.1])
            for y in (-5,5): stops.append([cx-sign*(ml/2+1),cy+y,seat+1.2])
            cap_roof.append([cx,cy,29.5])
            cavity.extend(grid([cx-12.8,cy-5.8,axle-4.8],[cx+12.8,cy+5.8,axle+4.8],[5,5,4]))

    recess_clear=[]; recess_roof=[]
    for x in (-sx,sx):
        for y in (-sy,sy):
            recess_clear.append([x+2.3,y,bottom+1])
            recess_roof.append([x+2.3,y,bottom+3.3])
    buck_under = grid([-34,by-24,base_z+3+.25],[34,by+24,board_z-.25],[9,9,3])
    slot=[]; washer_lands=[]
    for x in (-hx/2,hx/2):
        for y in (-hy/2,hy/2):
            slot.append([x,by+y,base_z+1.5])
            for offset in (-3,3): washer_lands.append([x,by+y+offset,base_z+1.5])
    headers=np.concatenate([grid([dx+x-1.3,dy-10.2,dz+pcb_offset],[dx+x+1.3,dy+10.2,dz+16.3],[3,7,4])
                            for x in (-9,9) for pcb_offset in (1.9,)])
    board_support=[[dx+x,dy+y,dz-.2] for x in (-5,5) for y in (-10,10)]
    pi_space=grid([pix-27.7,piy-42.2,piz+.2],[pix+27.7,piy+42.2,piz+19.8],[11,17,4])
    plug_space=grid([pix-27.7,piy+42.6,piz+.3],[pix+27.7,piy+64.3,piz+19.7],[11,7,4])
    hardware_min=min(center[2]-size[2]/2 for name,center,size in layout['hardware_envelopes_mm'] if not name.startswith('wheel_'))
    plastic_min=min(float(m.bounds[0,2]) for m in meshes.values())

    # Nominal 120 degree diagonal, 4:3 camera. Sample the forward view from the
    # modeled lens face; this cannot verify real focus, crop, FOV or recognition.
    origin=np.array(spec['camera_origin_mm']); tilt=math.radians(spec['camera_tilt_deg'])
    forward=np.array([0,math.cos(tilt),-math.sin(tilt)])
    up=np.array([0,math.sin(tilt),math.cos(tilt)])
    rays=[]
    for h in (-1,-.5,0,.5,1):
        for v in (-1,-.5,0,.5,1):
            direction=forward+np.array([h*math.tan(math.pi/3)*.8,0,0])+v*math.tan(math.pi/3)*.6*up
            for distance in np.linspace(1,140,50):
                point=origin+direction*distance
                if point[2]>=0:rays.append(point)

    result = {
        '4 mm battery floor away from local recessed tie paths sampled through its thickness': thickness>=4 and filled('bottom_plate',floor),
        'Stowed 95 x 80 x 25 mm candidate pack free of printed interference': clear(static),
        'Battery has >=3 mm per end before tire envelopes': (wb-layout['wheel_diameter_mm']-py)/2>=3,
        'Battery roof leaves >=8 mm above candidate holder': top-(pz+ph)>=8,
        'Motor body interiors free, caps tangent rather than intersecting': clear(cavity),
        'Front and rear positive motor stops sampled present': filled('bottom_plate',stops),
        'Two 3.6 x 3 mm tie tunnels per motor open through complete assembled bottom union': clear(tunnel,['bottom_plate']),
        'Zip tie tunnel roofs retain >=2.8 mm of bed material': seat-13.5>=2.8 and filled('bottom_plate',roof),
        'Cradle walls below crown, with no tie-bridging plastic at crown': wall_top<=axle+5-4 and clear(crown,['bottom_plate']),
        'All four removable cap roofs present': filled('motor_caps',cap_roof),
        'Lower screw heads recessed with >=1.5 mm residual deck section': thickness-2.5>=1.5 and clear(recess_clear,['bottom_plate']) and filled('bottom_plate',recess_roof),
        'Lowest nominal plastic and non-wheel hardware >=8 mm': min(plastic_min,hardware_min)>=7.99,
        'Front motor stop to inner tire plane >=1 mm': layout['track_width_mm']/2-9.5-(width/2+2)>=1,
        'Converter has >=8 mm underside gap, broad sampled clear space': board_z-(base_z+3)>=8 and clear(buck_under),
        'Converter mounting slots open and M3 washer bearing lands present': clear(slot,['buck_carrier']) and filled('buck_carrier',washer_lands),
        'Holeless driver supported at board edges': filled('driver_carrier',board_support),
        'Driver headers free of carrier and retainer interference': clear(headers),
        'Pi occupied envelope and front plug space free of printed interference': clear(pi_space) and clear(plug_space),
        'Sampled nominal camera view rays clear of printed chassis': clear(rays),
    }

    # With caps removed, check the motor body and shaft moving down from above.
    insertion=[]; shaft=[]
    for side in (-1,1):
        for end in (-1,1):
            cx,cy=side*mx,end*wb/2
            for lift in (0,1,2,3,4,6,8):
                insertion.extend(grid([cx-12.8,cy-5.8,axle-4.8+lift],
                                      [cx+12.8,cy+5.8,axle+4.8+lift],[3,3,3]))
                for t in (0.5,1.0,1.8):
                    for angle in np.linspace(0,2*math.pi,12,endpoint=False):
                        shaft.append([cx+side*(ml/2+t),cy+2.5*math.cos(angle),
                                      axle+lift+2.5*math.sin(angle)])
    tie_open=[[x,y,bottom+.6] for x in (-49,0,49) for y in (-22,22)]
    tie_roof=[[x,y,bottom+2] for x in (-30,0,30) for y in (-22,22)]
    lips=[[x,y,deck+2] for x in (-50.5,50.5) for y in (-34,34)]
    driver_bores=[[dx+14,dy+y,dz+2.6] for y in (-14,14)]
    result.update({
        'Fixed battery locating lips present':filled('bottom_plate',lips),
        'Two battery tie routes recessed above underside with >=2.8 mm floor':clear(tie_open,['bottom_plate']) and filled('bottom_plate',tie_roof) and thickness-1.2>=2.8,
        'Motor body drops in vertically with cap removed':clear(insertion,['bottom_plate']),
        'Open shaft relief clears 5 mm rotating envelope throughout insertion':spec['shaft_relief_d_mm']>=7 and clear(shaft,['bottom_plate']),
        'Driver uses M2 fasteners and clear 2.3 mm retainer bores':spec['driver_fastener_d_mm']==2 and clear(driver_bores,['driver_retainer']),
    })
    if layout.get('wiring'):
        result.update(inspect_wiring(meshes,layout))
    return result


def inspect_wiring(meshes,layout):
    """Check exported routed tubes against printed parts; not an electrical solver."""
    wires=layout['wiring']
    def stations(path,spacing=3):
        samples=[]
        for a,b in zip(path,path[1:]):
            a,b=np.asarray(a),np.asarray(b)
            samples.extend(a+(b-a)*t for t in np.linspace(0,1,max(2,int(np.linalg.norm(b-a)/spacing)+1)))
        return np.asarray(samples)
    probes=[]; tyre_clear=True
    for name,source,dest,diameter,col,path in wires:
        points=stations(path);r=diameter/2+.1
        probes.extend(points)
        for offset in ([r,0,0],[-r,0,0],[0,r,0],[0,-r,0],[0,0,r],[0,0,-r]):
            probes.extend(points+offset)
        for side in (-1,1):
            for end in (-1,1):
                centre=np.array([side*layout['track_width_mm']/2,end*layout['wheelbase_mm']/2,21.5])
                near=np.abs(points[:,0]-centre[0])<9.5+r+1
                tyre_clear &= not np.any(near & (np.linalg.norm(points[:,1:]-centre[1:],axis=1)<21.5+r+1))
    points=np.asarray(probes)
    collisions={name:int(contains_points(mesh,points).sum()) for name,mesh in meshes.items()}
    ribbon=stations(layout['camera_ribbon'],1.5)
    ribbon_probes=np.concatenate([ribbon+[x,0,z] for x in (-7.5,0,7.5) for z in (-.2,.2)])
    ribbon_clear=not any(contains_points(m,ribbon_probes).any() for m in meshes.values())
    component_clear=True
    for wire in wires:
        pts=stations(wire[5],1.5)
        radius=wire[3]/2
        for _,centre,size in layout.get('preview_obstacles',[]):
            component_clear &= not np.any(np.all(np.abs(pts-np.asarray(centre)) < np.asarray(size)/2+radius,axis=1))
    for _,centre,size in layout.get('preview_obstacles',[]):
        component_clear &= not np.any(np.all(np.abs(ribbon_probes-np.asarray(centre)) < np.asarray(size)/2,axis=1))
    edges={(w[1],w[2]) for w in wires}
    expected={('BAT+','SW_IN'),('SW_OUT','STAR+'),('BAT-','STAR_GND'),
              ('STAR+','BUCK_IN+'),('STAR_GND','BUCK_IN-'),('STAR+','VM'),
              ('STAR_GND','GND'),('PI_1','VCC'),('BUCK_OUT-','STAR_GND')}
    for pin in (2,4):expected.add(('PI_5V_SPLIT',f'PI_{pin}'))
    expected.add(('BUCK_OUT+','PI_5V_SPLIT'))
    for pin in (6,9):expected.add(('PI_GND_SPLIT',f'PI_{pin}'))
    expected.add(('STAR_GND','PI_GND_SPLIT'))
    for name,bcm,pin in layout['gpio_map']:expected.add((f'PI_{pin}',name))
    parallel=True
    for side,prefix in ((-1,'AO'),(1,'BO')):
        for pole in (0,1):
            node=('LEFT' if side<0 else 'RIGHT')+f'_{pole+1}'
            parallel &= (prefix+str(pole+1),node) in edges
            for end in (-1,1):parallel &= (node,f'MOTOR_{side}_{end}_{pole}') in edges
    return {
        'All routed wire insulation samples clear exported printed parts':not any(collisions.values()),
        'Harness samples clear modeled PCBs, Pi cooler and converter underside resistor':bool(component_clear),
        'All motor/power/control wires clear tire rotation envelopes by >=1 mm':bool(tyre_clear),
        'Camera ribbon sampled clear of printed mast/frame/carrier':ribbon_clear,
        'Battery switch, star distribution, Pi power and seven control nets connected':expected<=edges,
        'Four motors form two parallel pairs with separate output nets':bool(parallel),
        'Wiring identifiers unique and seven distinct control GPIOs assigned':len({w[0] for w in wires})==len(wires) and len({p[1] for p in layout['gpio_map']})==7,
    }
