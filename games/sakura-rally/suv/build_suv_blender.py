#!/usr/bin/env python3
"""Komorebi experimental crossover. Uses Sakura Rally's MIT car_kit and body helpers.

Run: python build_suv_blender.py /path/to/pinned-sakura-rally
Requires Blender Python (bpy) 4.2 and its included glTF exporter. Upstream kit:
SummerEngine/sakura-rally, MIT, commit 4c2da60c79922a2028752221225577f504aeca46.
The SUV silhouette, cabin dimensions and trim layout are original work.
"""
import math
import os
import sys
from pathlib import Path

if len(sys.argv) != 2:
    raise SystemExit('Usage: python build_suv_blender.py <upstream-project>')
upstream = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(upstream / 'tools/blender'))
import bpy
import bmesh
from mathutils import Vector
import car_kit as kit
# Upstream script calls main unconditionally; load its helpers without exporting
# its original car or requiring the original author's platform-specific font.
import types
base = types.ModuleType('build_car_hayate_helpers')
source = (upstream / 'tools/blender/build_car_hayate.py').read_text()
if not source.rstrip().endswith('main()'):
    raise RuntimeError('Unexpected upstream builder entry point')
base.__file__ = str(upstream / 'tools/blender/build_car_hayate.py')
exec(compile(source.rstrip()[:-len('main()')], base.__file__, 'exec'), base.__dict__)

# Smooth, taller crossover body; front +Y in Blender becomes front -Z in Godot.
base.ZTOP = kit.Curve([(-2.02,.82),(-1.98,.91),(-1.85,.98),(-1.4,1.02),
                       (-.65,1.02),(.2,1.01),(.8,.98),(1.25,.94),
                       (1.6,.89),(1.85,.83),(1.98,.76),(2.01,.70)])
base.CROWN = kit.Curve([(-2.02,.055),(0,.055),(2.01,.06)])
base.WB = kit.Curve([(-2.02,.75),(-1.8,.83),(-.8,.87),(.8,.87),(1.8,.81),(2.01,.73)])
base.KPLAN = kit.Curve([(-2.02,.82),(-1.98,.9),(-1.86,.97),(-1.7,1),
                        (1.65,1),(1.83,.97),(1.96,.88),(2.01,.8)])
base.FLARE_WHEEL = .065
base.Z_CREASE = .69
# A longer enclosed rear cabin avoids the previous pickup-like rear deck.
# The top ring sweeps inward at the back and back from the windscreen,
# forming a raked crossover cabin instead of an upright wagon box.
base.GH_RING0 = [(0.0,.94),(.40,.92),(.66,.83),(.78,.67),(.80,.25),
                 (.80,-.37),(.79,-1.00),(.75,-1.63),(.66,-1.84),(.40,-1.91),(0,-1.93)]
base.GH_RING1 = [(0,-.06),(.36,-.07),(.55,-.11),(.61,-.20),(.63,-.35),
                 (.63,-.59),(.61,-.94),(.56,-1.28),(.48,-1.39),(.30,-1.44),(0,-1.45)]
base.GH_Z1 = 1.49
base.GH_Z2 = 1.53
base.ROOF_YC = -.77

def body_section(y):
    """New rounded crossover section, independent of the original sports car.

    Eleven contour points from hood centre to sill, then wheel-well underside.
    The widest part is a soft shoulder, with lower doors tucked inward.
    """
    top=base.ZTOP(y)
    width=base.WB(y)*base.KPLAN(y)
    arch=max(math.exp(-((y-1.27)/.48)**2),math.exp(-((y+1.28)/.48)**2))
    flare=.065*arch
    low=max(base.Z_SILL,base.arch_z(y,base.ARCH_R))
    low=min(low,top-.16)
    shoulder=top-.095
    middle=max(low+.045,top-.29)
    return [(0,top),(.40*width,top-.008),(.73*width,top-.035),
            (.90*width,shoulder),(width+.25*flare,shoulder-.065),
            (width+.65*flare,middle),(width+flare,low+.045),
            (width-.015+flare,low+.012),(width-.075+flare,low),
            (base.WELL_X,low),(base.WELL_X,base.Z_FLOOR),(0,base.Z_FLOOR)]


def shell():
    # Denser longitudinal stations provide smooth fenders and hood transitions.
    stations=sorted(set(base.body_stations()+[-2.02+4.03*i/80 for i in range(81)]),reverse=True)
    rings=[]
    for y in stations:
        prof=body_section(y)
        right=[Vector((x,y,z)) for x,z in prof]
        left=[Vector((-x,y,z)) for x,z in reversed(prof[1:-1])]
        rings.append(right+left)
    bm=bmesh.new()
    def material_for(_a,j):
        edge=j if j <= 10 else 21-j
        return 'Trim' if edge >= 8 else 'Paint'
    kit.loft(bm,rings,closed=True,cap_start=True,cap_end=True,mat_fn=material_for,cap_mat='Paint')
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    return bm

def cabin():
    # New cabin loft: lower ring conforms to the rebuilt shell, upper ring
    # sweeps down at the rear and rises gently through the centre of the roof.
    def height_on_shell(x,y):
        profile=body_section(y)
        x=abs(x)
        for (x0,z0),(x1,z1) in zip(profile[:4],profile[1:4]):
            if x <= x1:
                t=max(0,min(1,(x-x0)/max(x1-x0,1e-6)))
                return z0+(z1-z0)*t
        return profile[3][1]
    r0=[Vector((x,y,height_on_shell(x,y)-.025)) for x,y in kit.mirror_loop(base.GH_RING0)]
    r1=[]
    for x,y in kit.mirror_loop(base.GH_RING1):
        z=1.49-.075*max(0,min(1,(-y-1.0)/.48))-.035*max(0,min(1,(y+.32)/.26))
        r1.append(Vector((x,y,z)))
    windows=[(17.,23.,.04,.04), (3.,5.,.045,.025), (5.,6.,.025,.035),
             (6.,7.,.035,.065), (7.,13.,.055,.055),
             (13.,14.,.065,.035), (14.,15.,.035,.025), (15.,17.,.025,.045)]
    def roof_ring(pts):
        return [Vector((p.x*.88, -.75+(p.y+.75)*.94, p.z+.035)) for p in pts]
    gh=kit.Greenhouse(r0,r1,windows,base.GH_ROWS,roof_ring,scale1=.8)
    return gh.build(lambda a,w: 'Glass' if w >= 0 and a in base.GLASS_BANDS else 'Paint',
                    'Paint',Vector((0,-.45,1.05)))

def decaled_shape(bm, projector, width, height, cx, z, mat, label, front=True):
    # Projection follows the rounded shell rather than floating in front of it.
    verts, faces = kit.fan_mesh(kit.rounded_rect(width,height,min(height*.3,.035),3),rings=2)
    y=3.0 if front else -3.0
    direction=Vector((0,-1,0)) if front else Vector((0,1,0))
    projector.decal(bm,verts,faces,lambda u,v: Vector((cx+u,y,z+v)),direction,.005,mat,label)

def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    specs=[('Paint','#e4e5e8',.26,.15,None,0),('Paint2','#c4cbd4',.32,.10,None,0),
           ('Trim','#202834',.65,.04,None,0),('Chrome','#aab5c0',.25,.65,None,0),
           ('Glass','#283b50',.15,.08,None,0),('Rubber','#202126',.85,0,None,0),
           ('Rim','#404955',.28,.6,None,0),('HeadLight','#f7f8ff',.18,0,'#eef4ff',1.4),
           ('TailLight','#ae2435',.25,0,'#ff2030',1.2),('Decal_White','#f2f1ea',.4,0,None,0),
           ('Number','#25252b',.5,0,None,0),('Accent','#d29b42',.4,0,None,0)]
    kit.build_materials(specs)
    body=kit.finalize(shell(),'Body',bevel_angle=25,bevel_width=.009,bevel_segments=2,bevel_skip_mats=('Trim',))
    bm_copy=bmesh.new(); bm_copy.from_mesh(body.data)
    projector=kit.Projector(bm_copy)
    glass=cabin()
    kit.bevel_sharp_edges(glass,24,.009,2)
    kit.recess_glass(glass,.009,.006)
    greenhouse=kit.finalize(glass,'Cabin',recalc=False)
    parts=bmesh.new()
    # Rounded mirrors and wheel-well liners reuse the original game's MIT helpers.
    base.build_mirrors(parts)
    base.build_well_liners(parts)
    for side in (-1,1):
        for y in (.12,-.70):
            kit.add_box(parts,(.045,.13,.025),(side*.89,y,.83),'Paint')
        # Low profile roof rails and rear spoiler are separate original trim details.
        kit.add_box(parts,(.035,1.25,.035),(side*.47,-.70,1.54),'Trim')
    detail=kit.finalize(parts,'Details',bevel_angle=50,bevel_width=.004,bevel_segments=2)
    deco=bmesh.new()
    # Fictional fascia: wide, dark grille; slender lamps; no real-world badges.
    # Broad, tapered shield grille with a slim metallic surround, rather than
    # the previous plain rectangular opening. No manufacturer's badge.
    def grille(scale, material, offset):
        outline=[(.62,.14),(.57,-.04),(.46,-.19),(.28,-.23),
                 (-.28,-.23),(-.46,-.19),(-.57,-.04),(-.62,.14)]
        verts, faces=kit.fan_mesh([(x*scale,z*scale) for x,z in outline],rings=3)
        projector.decal(deco,verts,faces,lambda u,v: Vector((u,3,.58+v)),
                        Vector((0,-1,0)),offset,material,'shield grille')
    grille(1.04,'Chrome',.006)
    grille(.96,'Trim',.013)
    for side in (-1,1):
        decaled_shape(deco,projector,.34,.085,side*.55,.78,'TailLight','rear lamp',False)
    # Shaped light housings and lower air intakes are surface projected so they
    # follow the nose rather than floating in front of it.
    def front_poly(points, material, offset=.017, label='front detail'):
        cx=sum(p[0] for p in points)/len(points)
        cz=sum(p[1] for p in points)/len(points)
        v,f=kit.fan_mesh([(x-cx,z-cz) for x,z in points],rings=2)
        projector.decal(deco,v,f,lambda u,v: Vector((cx+u,3,cz+v)),
                        Vector((0,-1,0)),offset,material,label)
    for side in (-1,1):
        def mirrored(points):
            return [(side*x,z) for x,z in points]
        front_poly(mirrored([(.39,.735),(.68,.755),(.70,.79),(.41,.80)]),'Trim',.018,'lamp surround')
        front_poly(mirrored([(.41,.753),(.67,.77),(.67,.782),(.42,.785)]),'HeadLight',.025,'slim lamp')
        front_poly(mirrored([(.48,.31),(.68,.32),(.66,.38),(.49,.39)]),'Trim',.018,'lower intake')
    # Fine horizontal grille bars; short enough to remain inside the shield.
    for z,w in ((.49,.72),(.54,.88),(.59,.98),(.64,1.04)):
        front_poly([(-w/2,z-.004),(w/2,z-.004),(w/2,z+.004),(-w/2,z+.004)],
                   'Chrome',.021,'grille bar')
    def side_ribbon(side, keys, material, label):
        v,f=kit.strip_mesh(keys,samples=24,across=2)
        projector.decal(deco,v,f,lambda u,v: Vector((side*1.4,u,v)),
                        Vector((-side,0,0)),.008,material,label)
    for side in (-1,1):
        # Door cut lines and handles make the four-door proportions legible.
        for y in (.55,-.45):
            side_ribbon(side,[(y,.91,.009),(y-.025,.70,.009),(y-.025,.46,.009)],'Trim','door seam')
        for y in (.12,-.70):
            side_ribbon(side,[(y-.06,.84,.016),(y+.06,.84,.016)],'Chrome','handle')
        side_ribbon(side,[(-.78,.38,.045),(-.35,.38,.045),(.40,.38,.045),(.78,.38,.045)],'Trim','rocker')
        # Crossover wheel-arch cladding follows the raised edge of each arch.
        for axle in (-1.28,1.27):
            keys=[]
            for deg in (18,42,66,90,114,138,162):
                angle=math.radians(deg)
                keys.append((axle+.445*math.cos(angle),.31+.445*math.sin(angle),.035))
            side_ribbon(side,keys,'Trim','wheel arch cladding')
    decaled_shape(deco,projector,.37,.10,0,.60,'Decal_White','rear plate',False)
    # Only finalize after projected meshes exist (the kit requires at least one face).
    trim=kit.finalize(deco,'Fascia',recalc=False)
    body=kit.join_objects(body,(greenhouse,detail,trim),'Body')
    objs=[body]
    for key,center in kit.WHEELS.items():
        objs.append(kit.build_wheel('Wheel_'+key,center,1 if center.x > 0 else -1,spokes=base.spokes_ten))
    for key,center in kit.WHEELS.items():
        objs.append(kit.build_caliper('Caliper_'+key,center,1 if center.x > 0 else -1))
    bm_copy.free()
    out=Path(__file__).with_name('hanami_suv.glb')
    kit.report(objs,'komorebi')
    kit.export(objs,str(out))
    print('Built',out)

build()
# Standalone bpy can crash during interpreter teardown after a successful export.
# Exit only after the exporter completed and output streams are flushed.
sys.stdout.flush()
sys.stderr.flush()
os._exit(0)
