#!/usr/bin/env python3
"""Apply a winter-look experiment ONLY to a separately prepared project.

This changes the existing Hanami world, not its route geometry or vehicle physics.
It must not be run against the live release checkout.
"""
from pathlib import Path
import shutil
import sys

if len(sys.argv) != 2:
    raise SystemExit('Usage: install.py <separate prepared project>')
root = Path(sys.argv[1])
if not (root / 'scripts/world/map_world.gd').is_file() or not (root / 'mobile/ci').is_dir():
    raise SystemExit('Not a prepared Sakura Rally project')

def replace(path, old, new):
    p = root / path
    data = p.read_text(encoding='utf-8')
    if data.count(old) != 1:
        raise SystemExit(f'Unexpected {path}: anchor count {data.count(old)}')
    p.write_text(data.replace(old, new), encoding='utf-8')

# Fence the scratch project off from both the store package and desktop saves.
replace('project.godot', 'config/name="Hanami Drift"', 'config/name="Hanami Winter Test"')
presets = root / 'export_presets.cfg'
text = presets.read_text(encoding='utf-8')
package = 'package/unique_name="com.rishidev.hanamidrift"'
if text.count(package) != 2:
    raise SystemExit('Expected the two prepared Android presets')
presets.write_text(text.replace(package, 'package/unique_name="com.rishidev.hanamidriftwintertest"')
                   .replace('package/name="Hanami Drift"', 'package/name="Hanami Winter Test"'), encoding='utf-8')

# Snow is a visual recolour, not an icy surface or a claim of changed physics.
replace('shaders/terrain.gdshader', '\tALBEDO = c;', '''\t// Experimental snow cover, preserving broad natural terrain variation.
\tfloat shade = clamp(dot(COLOR.rgb, vec3(0.299, 0.587, 0.114)), 0.0, 1.0);
\tc = mix(vec3(0.42, 0.50, 0.57), vec3(0.72, 0.79, 0.85), 0.50 + shade * 0.38);
\tc *= 0.96 + (g2.b - 0.5) * 0.05;
\tALBEDO = c;''')
replace('shaders/road.gdshader', '\tALBEDO = c;', '''\t// Snow collects at the verge and lightly dusts the carriageway.
\tfloat snow_edge = lot_mode ? 0.32 : smoothstep(half_width_m * 0.68, half_width_m * 1.08, alat);
\tfloat snow_grain = clamp(0.72 + (gm.b - 0.5) * 0.18, 0.0, 1.0);
\tc = mix(c, vec3(0.82, 0.89, 0.93) * snow_grain, 0.18 + 0.76 * snow_edge);
\tALBEDO = c;''')
replace('shaders/backdrop.gdshader', '\tALBEDO = COLOR.rgb * (1.0 - t);', '\tALBEDO = mix(COLOR.rgb, vec3(0.75, 0.83, 0.89), 0.72) * (1.0 - t);')
# Tint tree foliage only. Branches and non-vegetation props retain their material.
replace('scripts/world/map_world.gd', '\t\t\tvar mat_name := src.resource_name\n\t\t\tvar color := base.albedo_color if base else Color.WHITE', '''\t\t\tvar mat_name := src.resource_name
\t\t\tvar color := base.albedo_color if base else Color.WHITE
\t\t\tvar lower_name := mat_name.to_lower()
\t\t\tif (cat == "tree" or cat == "trees" or name_.contains("tree") or name_.contains("sakura")) and (lower_name.contains("leaf") or lower_name.contains("foliage") or lower_name.contains("blossom") or lower_name.contains("petal")):
\t\t\t\tcolor = Color("dce8ee")''')
replace('scripts/world/map_world.gd', '\t\t\tvar o := ToonMaterials.opts_for_name(mat_name, has_vc)', """\t\t\tvar o := ToonMaterials.opts_for_name(mat_name, has_vc)
\t\t\tif cat == \"tree\" and lower_name.contains(\"blossom\"):
\t\t\t\to[\"vertex_color\"] = false""")
# Replace all seasonal lighting with the same cold preset in this isolated build.
replace('scripts/world/atmosphere.gd', 'func _apply(p: Dictionary) -> void:\n\tpreset = p', '''func _apply(p: Dictionary) -> void:
\tp = p.duplicate(true)
\tp["sun_color"] = Color("e6efff")
\tp["ambient_color"] = Color("afc6db")
\tp["sky_top"] = Color("627f9f")
\tp["sky_mid"] = Color("b5c8d6")
\tp["sky_haze"] = Color("dbe4e9")
\tp["sky_ground"] = Color("c8d8df")
\tp["sky_sun"] = Color("f0f7ff")
\tp["fog_color"] = Color("cedde5")
\tp["shade_tint"] = Color("98acc4")
\tp["rim_color"] = Color("eaf4ff")
\tp["cloud_lit"] = Color("eff7ff")
\tp["cloud_shade"] = Color("abbfd2")
\tp["cloud_deep"] = Color("8fa5ba")
\tp["grade"]["warmth"] = -0.02
\tpreset = p''')
# Existing camera-following seasonal particles become small pale snowflakes.
replace('scripts/world/sky_rig.gd', '\tvar gt := GradientTexture1D.new()', '''\tfor i in ramp.get_point_count():
\t\tramp.set_color(i, Color("edf7ff"))
\tvar gt := GradientTexture1D.new()''')
replace('scripts/world/sky_rig.gd', '\tquad.size = Vector2(0.2, 0.2) if autumn else (Vector2(0.07, 0.07) if summer else Vector2(0.11, 0.11))', '\tquad.size = Vector2(0.065, 0.065)')
replace('scripts/world/sky_rig.gd', '\tmat.set_shader_parameter("tex", LEAF_TEX if autumn else PETAL_TEX)', '\tmat.set_shader_parameter("tex", PETAL_TEX)')
replace('scripts/world/sky_rig.gd', '\tpm.gravity = Vector3(0.35, -0.9 if autumn else (0.02 if summer else -0.55), 0.2)', '\tpm.gravity = Vector3(0.15, -0.55, 0.08)')
shutil.copy2(Path(__file__).with_name('winter_preview.gd'), root / 'mobile/ci/winter_preview.gd')
print('Winter visual experiment installed in separate project. Road and driving physics unchanged.')
