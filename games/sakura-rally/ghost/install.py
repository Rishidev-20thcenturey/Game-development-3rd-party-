#!/usr/bin/env python3
"""Adapt the supplied GLB in an isolated prepared winter test copy; never modify source."""
import json, shutil, struct, sys
from pathlib import Path
if len(sys.argv) != 3:
    raise SystemExit('Usage: install.py <prepared-project> <user-ghost.glb>')
project, source = Path(sys.argv[1]), Path(sys.argv[2])
data = source.read_bytes()
magic, version, length = struct.unpack_from('<4sII', data)
if magic != b'glTF' or version != 2 or length != len(data):
    raise SystemExit('Invalid GLB')
n, kind = struct.unpack_from('<I4s', data, 12)
if kind != b'JSON':
    raise SystemExit('GLB JSON chunk missing')
doc = json.loads(data[20:20+n])
nodes = doc['nodes']
byname = {x.get('name'): i for i, x in enumerate(nodes)}
for old,new in [('FL wheel pivot','Wheel_FL'),('FR wheel pivot','Wheel_FR'),
                ('RL wheel pivot','Wheel_RL'),('RR wheel pivot','Wheel_RR'),('BodyParts_1','Body')]:
    if old not in byname or new in byname:
        raise SystemExit(f'Unexpected GLB node: {old}')
    nodes[byname[old]]['name'] = new
# GLB's nose is +Z. Rotate to Godot front -Z, scale wheelbase to the existing
# raycast chassis and centre its axles. This is a visual fit, not bespoke physics.
scene = doc['scenes'][doc.get('scene', 0)]
wrapper = len(nodes)
nodes.append({'name': 'GhostFit', 'children': scene['nodes'], 'translation':[0,0,0.096],
              'rotation':[0,1,0,0], 'scale':[.90,.90,.90]})
scene['nodes'] = [wrapper]
js=json.dumps(doc,separators=(',',':'),ensure_ascii=False).encode('utf-8')
js+=b' '*((-len(js))%4)
rest=data[20+n:]
out=struct.pack('<4sII',b'glTF',2,20+len(js)+len(rest))+struct.pack('<I4s',len(js),b'JSON')+js+rest
model=project/'assets/models/car/ghost_test.glb'
model.write_bytes(out)
game=project/'scripts/autoload/game.gd'
text=game.read_text(encoding='utf-8')
anchor=']\n\n## The campaign: one continuous drive'
if text.count(anchor)!=1 or '"ghost_test"' in text:
    raise SystemExit('Unexpected car catalogue')
entry='''\t{
\t\t"id": "ghost_test",
\t\t"name": "Ghost Test",
\t\t"name_jp": "テスト",
\t\t"tagline": "Private evaluation model",
\t\t"spec": "Experimental visual fit · original rally handling",
\t\t"scene": "res://scenes/car/car_ghost_test.tscn",
\t\t"stats": {"speed": 0.8, "acceleration": 0.8, "grip": 0.8, "drift": 0.8},
\t},
'''
game.write_text(text.replace(anchor,entry+anchor),encoding='utf-8')
base=(project/'scenes/car/car.tscn').read_text(encoding='utf-8')
anchor='[node name="Visuals" type="Node3D" parent="."]\nscript = ExtResource("2_vis")'
if base.count(anchor)!=1:
    raise SystemExit('Unexpected car scene')
(project/'scenes/car/car_ghost_test.tscn').write_text(base.replace(anchor,anchor+'\nmodel_path = "res://assets/models/car/ghost_test.glb"'),encoding='utf-8')
shutil.copy2(Path(__file__).with_name('ghost_probe.gd'),project/'ghost_probe.gd')
print('Ghost prototype installed: visual only; original physics and original model remain untouched.')
