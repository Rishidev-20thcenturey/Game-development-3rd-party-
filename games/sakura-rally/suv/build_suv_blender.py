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
base.ZTOP = kit.Curve([(-2.02,.83),(-1.98,.90),(-1.85,.94),(-1.4,.97),
                       (-.65,.99),(.2,1.0),(.8,.99),(1.25,.94),
                       (1.6,.90),(1.9,.84),(2.01,.76)])
base.CROWN = kit.Curve([(-2.02,.03),(0,.035),(2.01,.03)])
base.WB = kit.Curve([(-2.02,.83),(-.8,.86),(.8,.86),(2.01,.81)])
base.FLARE_WHEEL = .055
base.Z_CREASE = .67
base.GH_RING0 = [(0.0,.76),(.40,.74),(.66,.68),(.78,.58),(.80,.20),
                 (.80,-.35),(.80,-.90),(.785,-1.36),(.70,-1.57),(.42,-1.66),(0,-1.68)]
base.GH_RING1 = [(0,.03),(.36,.02),(.56,-.015),(.625,-.08),(.635,-.25),
                 (.64,-.48),(.64,-.76),(.63,-1.02),(.56,-1.12),(.36,-1.16),(0,-1.17)]
base.GH_Z1 = 1.47
base.GH_Z2 = 1.51
base.ROOF_YC = -.52

def shell():
    rings=[]
    for y in base.body_stations():
        prof=base.section(y)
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
    r0,r1=base.gh_rings()
    gh=kit.Greenhouse(r0,r1,base.WINDOWS,base.GH_ROWS,base.roof_ring,scale1=.8)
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
           ('Rim','#aeb8c2',.28,.6,None,0),('HeadLight','#f7f8ff',.18,0,'#eef4ff',1.4),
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
        for y in (.12,-.80):
            kit.add_box(parts,(.022,.16,.032),(side*.867,y,.78),'Chrome')
        # Low profile roof rails and rear spoiler are separate original trim details.
        kit.add_box(parts,(.035,1.25,.035),(side*.47,-.48,1.52),'Trim')
    kit.add_box(parts,(1.15,.09,.08),(0,1.99,.30),'Trim')
    kit.add_box(parts,(1.22,.10,.11),(0,-2.01,.35),'Trim')
    detail=kit.finalize(parts,'Details',bevel_angle=50,bevel_width=.004,bevel_segments=2)
    deco=bmesh.new()
    # Fictional fascia: wide, dark grille; slender lamps; no real-world badges.
    decaled_shape(deco,projector,1.15,.29,0,.56,'Trim','front grille')
    for side in (-1,1):
        decaled_shape(deco,projector,.29,.070,side*.64,.78,'HeadLight','front lamp')
        decaled_shape(deco,projector,.34,.085,side*.55,.78,'TailLight','rear lamp',False)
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
