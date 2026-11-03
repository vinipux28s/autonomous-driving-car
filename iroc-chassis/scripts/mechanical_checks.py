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
