#!/usr/bin/env python3
"""Opt-in SUV experiment, applied to an already prepared upstream project only."""
from pathlib import Path
import shutil
import sys
import re

HERE = Path(__file__).resolve().parent
if len(sys.argv) != 2:
    raise SystemExit('Usage: python3 install.py <prepared-project>')
project = Path(sys.argv[1])
game = project / 'scripts/autoload/game.gd'
base = project / 'scenes/car/car.tscn'
if not game.exists() or not base.exists():
    raise SystemExit('Expected a prepared Sakura Rally project')
text = game.read_text(encoding='utf-8')
anchor = ']\n\n## The campaign: one continuous drive'
entry = '''\t{
\t\t"id": "komorebi_suv",
\t\t"name": "Komorebi",
\t\t"name_jp": "木漏れ日",
\t\t"tagline": "An everyday crossover for mountain roads.",
\t\t"spec": "Prototype · AWD · handling under evaluation",
\t\t"scene": "res://scenes/car/car_komorebi_suv.tscn",
\t\t"stats": {"speed": 0.79, "acceleration": 0.83, "grip": 0.88, "drift": 0.81},
\t},
'''
if text.count(anchor) != 1 or '"komorebi_suv"' in text:
    raise SystemExit('Unexpected or already-patched car catalogue')
game.write_text(text.replace(anchor, entry + anchor), encoding='utf-8')
scene = base.read_text(encoding='utf-8')
anchor = '[node name="Visuals" type="Node3D" parent="."]\nscript = ExtResource("2_vis")'
if scene.count(anchor) != 1:
    raise SystemExit('Unexpected original car scene')
scene = scene.replace(anchor, anchor + '\nmodel_path = "res://assets/models/car/hanami_suv.glb"')
# Isolated experimental collision and suspension: deliberately separate from the
# existing cars. Initial estimates only, not production-ready or telemetry-tuned.
points = [
    (-.69,.35,-2.08),(.69,.35,-2.08),(-.72,.73,-2.08),(.72,.73,-2.08),
    (-.88,.28,-1.50),(.88,.28,-1.50),(-.86,.93,-1.50),(.86,.93,-1.50),
    (-.89,.28,-.65),(.89,.28,-.65),(-.82,1.02,-.65),(.82,1.02,-.65),
    (-.89,.28,.40),(.89,.28,.40),(-.60,1.50,-.30),(.60,1.50,-.30),
    (-.89,.28,1.40),(.89,.28,1.40),(-.59,1.45,1.12),(.59,1.45,1.12),
    (-.72,.32,2.06),(.72,.32,2.06),(-.72,.79,2.06),(.72,.79,2.06),
]
hull = ', '.join(f'{v:g}' for point in points for v in point)
scene, replacements = re.subn(r'points = PackedVector3Array\([^\n]+\)',
                               'points = PackedVector3Array(' + hull + ')', scene, count=1)
if replacements != 1 or scene.count('mass = 1250.0') != 1:
    raise SystemExit('Unexpected original chassis layout')
scene = scene.replace('mass = 1250.0', 'mass = 1500.0', 1)
scene = scene.replace('center_of_mass = Vector3(0, 0.44, -0.1)',
                      'center_of_mass = Vector3(0, 0.50, -0.08)', 1)
scene = scene.replace('inertia = Vector3(1550, 1700, 480)',
                      'inertia = Vector3(1800, 2050, 610)', 1)
scene = scene.replace('script = ExtResource("1_car")',
    'script = ExtResource("1_car")\ncentre_of_mass = Vector3(0, 0.50, -0.08)\n'
    'body_inertia = Vector3(1800, 2050, 610)\nspring_front = 36000.0\n'
    'spring_rear = 36500.0\ndamper_bump = 3000.0\ndamper_rebound = 5500.0', 1)
(project / 'scenes/car/car_komorebi_suv.tscn').write_text(scene, encoding='utf-8')
shutil.copy2(HERE / 'hanami_suv.glb', project / 'assets/models/car/hanami_suv.glb')
shutil.copy2(HERE / 'suv_probe.gd', project / 'suv_probe.gd')
shutil.copy2(HERE / 'suv_preview.gd', project / 'suv_preview.gd')
print('Installed opt-in SUV with experimental collision and suspension; existing cars unchanged.')
