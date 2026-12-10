#!/usr/bin/env python3
"""Opt-in SUV experiment, applied to an already prepared upstream project only."""
from pathlib import Path
import shutil
import sys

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
(project / 'scenes/car/car_komorebi_suv.tscn').write_text(scene, encoding='utf-8')
shutil.copy2(HERE / 'hanami_suv.glb', project / 'assets/models/car/hanami_suv.glb')
shutil.copy2(HERE / 'suv_probe.gd', project / 'suv_probe.gd')
shutil.copy2(HERE / 'suv_preview.gd', project / 'suv_preview.gd')
print('Installed opt-in Komorebi SUV prototype; existing cars and handling are unchanged.')
