#!/usr/bin/env python3
"""Generate the original fictional Hanami SUV prototype (metres, Godot Y-up).

Requires numpy and trimesh. No third-party car meshes or trademarks are used.
Nodes and dimensions follow Sakura Rally's vehicle contract.
"""
from pathlib import Path
import math
import numpy as np
import trimesh
from trimesh.visual.material import PBRMaterial

OUT = Path(__file__).with_name('hanami_suv.glb')
scene = trimesh.Scene(base_frame='world')
materials = {
    'Paint': ('#e8e1da', .35, .20), 'Trim': ('#202733', .75, .05),
    'Glass': ('#253b4b', .20, .2), 'Bright': ('#d2dbe1', .25, .75),
    'Rubber': ('#16191e', .9, .0), 'Rim': ('#a8b4bc', .3, .72),
    'HeadLight': ('#e6f4ff', .2, .25), 'TailLight': ('#b12838', .3, .1),
}
def rgba(hexcol):
    return [int(hexcol[i:i+2], 16) for i in (1,3,5)] + [255]
def material(name):
    c, rough, metal = materials[name]
    return PBRMaterial(name=name, baseColorFactor=rgba(c), metallicFactor=metal, roughnessFactor=rough, doubleSided=True)
def add(name, mesh, mat, parent='Body', transform=None):
    mesh.visual = trimesh.visual.TextureVisuals(material=material(mat))
    scene.add_geometry(mesh, node_name=name, geom_name=name+'_mesh', parent_node_name=parent,
                       transform=np.eye(4) if transform is None else transform)
def transform(x=0,y=0,z=0):
    t=np.eye(4); t[:3,3] = [x,y,z]; return t
# Empty parent transforms keep body lean and wheel pivot contracts intact.
scene.graph.update(frame_from='world', frame_to='Body', matrix=np.eye(4))
def box(name, size, center, mat='Trim', parent='Body'):
    add(name, trimesh.creation.box(extents=size), mat, parent, transform(*center))
def mesh(name, vertices, faces, mat):
    add(name, trimesh.Trimesh(vertices=vertices, faces=faces, process=False), mat)
def panel(name, points, mat):
    mesh(name, points, [[0,1,2],[0,2,3]], mat)
def bar_between(name, start, end, radius, mat):
    start, end = np.array(start, dtype=float), np.array(end, dtype=float)
    delta = end - start
    tube = trimesh.creation.cylinder(radius=radius, height=float(np.linalg.norm(delta)), sections=10)
    tube.apply_transform(trimesh.geometry.align_vectors([0, 0, 1], delta))
    add(name, tube, mat, transform=transform(*((start + end) / 2)))

# The body is lofted through many cross sections: a rounded nose, broad shoulders,
# a subtly arched bonnet and a tapered tail.  Cut the body side up around the
# tyre positions rather than hiding the wheels behind an unbroken box.
profile = [(-2.12,.61,.68),(-2.03,.72,.76),(-1.88,.80,.84),(-1.55,.86,.92),
           (-1.15,.89,.98),(-.68,.89,1.00),(.15,.89,1.01),(.90,.88,1.00),
           (1.48,.86,.96),(1.83,.81,.88),(2.02,.73,.80),(2.10,.65,.73)]
zs = sorted(set([v[0] for v in profile] + [round(-2.12+i*4.22/72,5) for i in range(73)]))
verts=[]
for z in zs:
    w=float(np.interp(z,[r[0] for r in profile],[r[1] for r in profile]))
    top=float(np.interp(z,[r[0] for r in profile],[r[2] for r in profile]))
    # The front and rear tyre wells leave a 0.39m opening around the 0.33m tyre.
    bottom=.30
    for axle in (-1.27,1.28):
        d=abs(z-axle)
        if d < .385:
            bottom=max(bottom,.33+math.sqrt(max(0,.385**2-d**2)))
    bottom=min(bottom,top-.12)
    verts += [[-w*.90,bottom,z],[-w,bottom+.025,z],[-w,top-.13,z],
              [-w*.90,top-.025,z],[-w*.62,top,z],[0,top+.016,z],
              [w*.62,top,z],[w*.90,top-.025,z],[w,top-.13,z],
              [w,bottom+.025,z],[w*.90,bottom,z]]
faces=[]
n=11
for i in range(len(zs)-1):
    for j in range(n-1):
        a=i*n+j;b=a+1;c=(i+1)*n+j+1;d=(i+1)*n+j
        faces += [[a,b,c],[a,c,d]]
mesh('SculptedCoachwork',verts,faces,'Paint')
# Roof line, steep raked windscreen, wide dark glazing and rounded rear pillar.
# Cabin surfaces are separately modelled so the glass cannot z-fight with paint.
front_low_z=-.86
front_top_z=-.30
rear_low_z=1.55
rear_top_z=1.12
panel('Windscreen',[[-.70,1.025,front_low_z],[.70,1.025,front_low_z],
                    [.565,1.48,front_top_z],[-.565,1.48,front_top_z]],'Glass')
panel('TailGlass',[[.69,1.02,rear_low_z],[-.69,1.02,rear_low_z],
                   [-.55,1.43,rear_top_z],[.55,1.43,rear_top_z]],'Glass')
# Roof is slightly crowned and tapers toward the rear.
mesh('Roof',[[-.60,1.49,-.30],[0,1.53,-.30],[.60,1.49,-.30],
             [-.59,1.44,1.12],[0,1.48,1.12],[.59,1.44,1.12]],
            [[0,1,4],[0,4,3],[1,2,5],[1,5,4]],'Paint')
for side in (-1,1):
    p=lambda x,y,z:[side*x,y,z]
    # Side windows use a continuous outer envelope; the center pillars are
    # separate trim strips, not boxes protruding from the body.
    panel(f'FrontWindow{side}',[p(.805,1.035,-.72),p(.60,1.455,-.27),
                                p(.595,1.445,.28),p(.83,1.035,.28)],'Glass')
    panel(f'RearWindow{side}',[p(.83,1.035,.34),p(.595,1.445,.34),
                               p(.575,1.405,1.05),p(.80,1.035,1.39)],'Glass')
    panel(f'Pillar{side}',[p(.826,1.027,.28),p(.60,1.46,.28),
                           p(.60,1.46,.34),p(.826,1.027,.34)],'Trim')
    # Frame and glazing seals close the formerly open greenhouse; the seams are
    # subtle dark strips rather than projecting blocks.
    bar_between(f'APillar{side}', p(.80,1.025,-.78), p(.60,1.49,-.30), .032, 'Paint')
    bar_between(f'BPillar{side}', p(.83,1.035,.31), p(.60,1.45,.31), .025, 'Trim')
    bar_between(f'CPillar{side}', p(.80,1.035,1.42), p(.59,1.44,1.10), .036, 'Paint')
    bar_between(f'WindowSill{side}', p(.805,1.03,-.72), p(.80,1.03,1.40), .014, 'Trim')
    bar_between(f'DoorSeamFront{side}', p(.896,.43,-.61), p(.896,.92,-.61), .007, 'Trim')
    bar_between(f'DoorSeamMiddle{side}', p(.896,.43,.31), p(.896,.95,.31), .007, 'Trim')
    bar_between(f'DoorSeamRear{side}', p(.88,.43,1.07), p(.88,.92,1.07), .007, 'Trim')
    # Narrow roof rails and flush door handles.
    box(f'FrontHandle{side}',(.02,.028,.16),(side*.895,.82,-.10),'Bright')
    box(f'RearHandle{side}',(.02,.028,.16),(side*.895,.82,.72),'Bright')
    box(f'RoofRail{side}',(.035,.025,1.35),(side*.46,1.525,.40),'Trim')
    box(f'MirrorStem{side}',(.12,.045,.08),(side*.87,1.07,-.64),'Trim')
    box(f'MirrorCap{side}',(.18,.085,.16),(side*.93,1.10,-.64),'Paint')
    # Dark wheel-arch flares, flush along the body side, distinct from tyres.
    for axle,tag in [(-1.27,'F'),(1.28,'R')]:
        arc_verts=[]
        for i in range(25):
            angle=math.pi*i/24
            for radius in (.355,.398):
                arc_verts.append([side*.895,.33+radius*math.sin(angle),axle+radius*math.cos(angle)])
        arc_faces=[]
        for i in range(24):
            a=2*i;arc_faces += [[a,a+1,a+3],[a,a+3,a+2]]
        mesh(f'Arch_{tag}_{side}',arc_verts,arc_faces,'Trim')
    box(f'LowerSill{side}',(.03,.11,1.70),(side*.885,.37,0),'Trim')
# Sculpted fictional front fascia: dark grille within a slim bright surround,
# and narrow, angled lamps that sit against the front rather than floating bars.
panel('FrontGrille',[[-.57,.71,-2.16],[.57,.71,-2.16],
                     [.44,.43,-2.16],[-.44,.43,-2.16]],'Trim')
for y in (.49,.54,.59,.64):
    box(f'GrilleBar{y}',(.82,.009,.008),(0,y,-2.18),'Bright')
for side in (-1,1):
    p=lambda x,y,z:[side*x,y,z]
    panel(f'HeadLamp{side}',[p(.57,.76,-2.095),p(.76,.82,-2.025),
                             p(.75,.77,-2.035),p(.58,.70,-2.10)],'HeadLight')
    panel(f'TailLamp{side}',[p(.43,.77,2.115),p(.72,.79,2.065),
                             p(.72,.71,2.075),p(.43,.70,2.12)],'TailLight')
box('FrontSkid',(1.1,.07,.06),(0,.30,-2.12),'Trim')
box('RearBumper',(1.24,.12,.075),(0,.39,2.075),'Trim')
box('RearPlate',(.30,.10,.012),(0,.61,2.11),'Bright')
# Wheels around local X with origins on physics wheel centres; 10 visible spokes.
rot=trimesh.transformations.rotation_matrix(math.pi/2,[0,1,0])
for suffix,x,z in [('FL',-.78,-1.27),('FR',.78,-1.27),('RL',-.78,1.28),('RR',.78,1.28)]:
    node='Wheel_'+suffix
    scene.graph.update(frame_from='world',frame_to=node,matrix=transform(x,.33,z))
    tyre=trimesh.creation.cylinder(radius=.33,height=.24,sections=32); tyre.apply_transform(rot)
    add('Tyre_'+suffix,tyre,'Rubber',node)
    rim=trimesh.creation.cylinder(radius=.245,height=.255,sections=32); rim.apply_transform(rot)
    add('Rim_'+suffix,rim,'Rim',node)
    # Dark center and simple machined spokes on the outward-facing side.
    out=(-1 if x<0 else 1)*.131
    cap=trimesh.creation.cylinder(radius=.065,height=.012,sections=20); cap.apply_transform(rot)
    add('Hub_'+suffix,cap,'Trim',node,transform(out,0,0))
    for k in range(10):
        a=k*math.tau/10
        t=transform(out,.135*math.cos(a),.135*math.sin(a))
        t[:3,:3]=trimesh.transformations.rotation_matrix(a,[1,0,0])[:3,:3]
        add(f'Spoke_{suffix}_{k}',trimesh.creation.box(extents=[.015,.16,.022]),'Bright',node,t)
scene.export(OUT)
print(f'Wrote {OUT} ({OUT.stat().st_size:,} bytes), {len(scene.geometry)} mesh parts')
