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
    'Lamp': ('#e6f4ff', .2, .25), 'Tail': ('#b12838', .3, .1),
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
# Wide, sculpted, faceted chassis: cross sections at front (-Z) to tail (+Z).
# Per ring: bottom-left, shoulder-left, shoulder-right, bottom-right.
rings=[(-2.12,.72,.40,.69),(-1.92,.82,.30,.83),(-1.37,.87,.27,.94),
       (-.65,.88,.26,1.00),(.55,.88,.26,1.02),(1.42,.86,.27,.96),
       (1.93,.80,.31,.87),(2.08,.73,.41,.76)]
verts=[]
for z,w,b,t in rings:
    verts += [[-w*.94,b,z],[-w,t,z],[w,t,z],[w*.94,b,z]]
faces=[]
for i in range(len(rings)-1):
    for j in range(4):
        a=i*4+j;b=i*4+(j+1)%4;c=(i+1)*4+(j+1)%4;d=(i+1)*4+j
        faces += [[a,b,c],[a,c,d]]
faces += [[0,2,1],[0,3,2],[28,29,30],[28,30,31]]
mesh('Coachwork',verts,faces,'Paint')
# Cabin is a compact crossover greenhouse, with tapered roof and raked pillars.
cabin=[[-.79,.95,-.77],[.79,.95,-.77],[-.59,1.53,-.32],[.59,1.53,-.32],
       [-.78,.99,1.34],[.78,.99,1.34],[-.58,1.49,1.03],[.58,1.49,1.03]]
mesh('CabinShell',cabin,[[0,1,3],[0,3,2],[4,6,7],[4,7,5],[2,3,7],[2,7,6],
                         [0,2,6],[0,6,4],[1,5,7],[1,7,3]],'Paint')
# Glazing inset within shell to leave thick painted A/B/C pillars.
panel('Windscreen',[[-.70,1.00,-.76],[.70,1.00,-.76],[.52,1.48,-.325],[-.52,1.48,-.325]],'Glass')
panel('RearGlass',[[.68,1.04,1.34],[-.68,1.04,1.34],[-.51,1.44,1.035],[.51,1.44,1.035]],'Glass')
for side in (-1,1):
    p=lambda x,y,z:[side*x,y,z]
    panel(f'FrontWindow{side}',[p(.778,1.035,-.64),p(.597,1.465,-.29),p(.59,1.46,.30),p(.78,1.04,.30)],'Glass')
    panel(f'RearWindow{side}',[p(.78,1.04,.37),p(.59,1.46,.37),p(.58,1.435,.96),p(.77,1.055,1.20)],'Glass')
    box(f'Sill{side}',(.045,.14,2.3),(side*.873,.38,.03),'Trim')
    box(f'FrontHandle{side}',(.035,.035,.17),(side*.883,.82,-.12),'Bright')
    box(f'RearHandle{side}',(.035,.035,.17),(side*.883,.84,.72),'Bright')
    box(f'Mirror{side}',(.20,.10,.20),(side*.90,1.05,-.59),'Trim')
    box(f'RoofRail{side}',(.045,.045,1.42),(side*.46,1.55,.36),'Trim')
# Front/rear design has no real-world badges, logos, or exact grille copying.
box('FrontLowerBumper',(1.45,.16,.10),(0,.38,-2.12),'Trim')
box('FrontGrille',(1.02,.22,.055),(0,.64,-2.14),'Trim')
for y in (.58,.64,.70): box(f'GrilleBar{y}',(.90,.012,.012),(0,y,-2.175),'Bright')
for side in (-1,1):
    box(f'HeadLamp{side}',(.43,.105,.065),(side*.61,.76,-2.08),'Lamp')
    box(f'TailLamp{side}',(.42,.10,.06),(side*.57,.79,2.07),'Tail')
    box(f'FrontSkid{side}',(.32,.045,.06),(side*.45,.33,-2.17),'Bright')
box('RearBumper',(1.42,.15,.10),(0,.40,2.08),'Trim')
box('RearPlate',(.35,.12,.018),(0,.66,2.133),'Bright')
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
