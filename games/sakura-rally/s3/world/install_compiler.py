#!/usr/bin/env python3
"""Install the experimental S3 world compiler into a fresh prepared project.

This creates no APK and does not modify this repository's pinned upstream. Run
only in a disposable project; the generated world is still under development.
"""
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
root = Path(sys.argv[1]).resolve()
compiler = root / 'tools/mapgen/mapgen.py'
if not (root / 'mobile/ci').is_dir() or not compiler.is_file():
    raise SystemExit('Expected a fresh prepared upstream project')


def edit(path, changes):
    text = path.read_text()
    for old, new in changes:
        if text.count(old) != 1:
            raise ValueError(f'{path}: expected one occurrence: {old[:100]!r}')
        text = text.replace(old, new)
    path.write_text(text)


world = root / 'tools/mapgen/maps/world.py'
if 'snow_world import extend' in world.read_text():
    raise SystemExit('Already installed; use a fresh project')
for name in ('snow_world.py', 'snow_roads.py', 'snow_card.py'):
    shutil.copyfile(HERE / name, root / 'tools/mapgen/maps' / name)
with world.open('a') as f:
    f.write('\n# Opt-in experimental S3 compiler extension.\nfrom maps.snow_world import extend\nextend(__import__(__name__, fromlist=["WORLD"]))\n')
seasons = root / 'tools/mapgen/lib/seasons.py'
edit(seasons, [
    ('SEASONS = ("spring", "summer", "autumn")', 'SEASONS = ("spring", "summer", "autumn", "winter")'),
    ('return np.stack([spring, summer, autumn], axis=-1)', '''winter = geom.smoothstep(*cfg["winter_start"], t)
    return np.stack([spring * (1.0 - winter), summer * (1.0 - winter),
                     autumn * (1.0 - winter), winter], axis=-1)'''),
    # Runtime shaders still expect RGB: preserve autumn channel for winter until
    # a four-season shader/particle implementation is installed.
    ('q = np.floor(w * 255.0).astype(np.int64)', '''w = np.stack([w[..., 0], w[..., 1], w[..., 2] + w[..., 3]], axis=-1)
    q = np.floor(w * 255.0).astype(np.int64)'''),
])
edit(compiler, [
    ('tint = np.array([[246, 170, 200], [120, 190, 80], [220, 90, 40]], dtype=np.float64)', 'tint = np.array([[246, 170, 200], [120, 190, 80], [220, 90, 40], [195, 211, 222]], dtype=np.float64)'),
    ('region_of_road = {reg["road"]: reg for reg in regions}', 'region_of_road = {reg["road"]: reg for reg in regions}\n    region_of_road["snow_branch"] = region_of_road["snow"]'),
    ('built["branch"] = junction.built_mask(branch, J)', '''built["branch"] = junction.built_mask(branch, J)
    snow_branch = roads["snow_branch"]
    SJ = [junction.find(snow_branch, roads[f["road"]], f["cp"], f["end"], f["road"])
          for f in road_specs["snow_branch"]["forks"]]
    for j in SJ:
        junction.level(snow_branch, roads[j.loop_id], j)
    built["snow_branch"] = junction.built_mask(snow_branch, SJ)'''),
    ('aprons = [junction.apron(branch, roads[j.loop_id], j, verts["branch"][0], verts[j.loop_id][0]) for j in J]', '''aprons = [junction.apron(branch, roads[j.loop_id], j, verts["branch"][0], verts[j.loop_id][0]) for j in J]
    aprons += [junction.apron(snow_branch, roads[j.loop_id], j, verts["snow_branch"][0], verts[j.loop_id][0]) for j in SJ]'''),
    ('for rid in ("hanami", "momiji"):', 'for rid in ("hanami", "momiji", "snow"):') if False else
    ('    h, m = roads["hanami"], roads["momiji"]', '''    rid = "snow"
    road, rs = roads[rid], road_specs[rid]
    start_s = float(road.control_s[rs["start_cp"]] + rs.get("start_offset", 0.0)) % road.length
    ncp = rs.get("checkpoints", 6)
    stage[rid] = {"start_s": start_s,
                  "cp_abs": [(start_s + road.length * k / ncp) % road.length for k in range(1, ncp + 1)],
                  "stop_i": road_index(road, (start_s + world["finish_stop"]) % road.length),
                  "spawn_i": road_index(road, (start_s - rs.get("grid_back", 12.0)) % road.length),
                  "start_i": road_index(road, start_s)}
    h, m = roads["hanami"], roads["momiji"]'''),
    ('cors.append(Corridor(branch, [float(branch.dist[g["branch_i"]]) for g in gates]))', '''cors.append(Corridor(branch, [float(branch.dist[g["branch_i"]]) for g in gates]))
    cors.append(Corridor(roads["snow"], stage["snow"]["cp_abs"]))
    cors.append(Corridor(snow_branch, []))'''),
    ('keep["branch"][~built["branch"]] = True', '''keep["branch"][~built["branch"]] = True
    for j in SJ:
        junction.keep_clear(roads[j.loop_id], snow_branch, j, keep[j.loop_id], keep["snow_branch"])
    keep["snow_branch"][~built["snow_branch"]] = True'''),
    ('rp[region_of_road[rid]["id"]], road_specs[rid].get("roadside"),', '(rp["snow"].for_road(snow_branch, "winter", ter.weights[..., 3]) if rid == "snow_branch" else rp[region_of_road[rid]["id"]]), road_specs[rid].get("roadside"),'),
    ('    for g in gates:\n        del g["branch_i"]', """    for g in gates:
        del g["branch_i"]
    # Gates on the two new fork mouths follow the stock time trial/free-roam rules.
    for k, j in enumerate(SJ):
        gi = j.clear_i + j.step * 14
        gates.append({"id": "snow_link_%d" % k, "route": "", "s": 0.0,
                      "pos": r3(snow_branch.pos[gi]), "yaw": round(yaw_of(snow_branch.fwd[gi]), 4),
                      "width": round(float(2.0 * (snow_branch.half_width[gi] + snow_branch.verge)), 2)})"""),
    ('    # the branch\'s markings and shoulders fade out', '''    for j in SJ:
        skips[j.loop_id].append(junction.loop_skip_quads(roads[j.loop_id], j))
    # the branch's markings and shoulders fade out'''),
    ('    for rid, road in roads.items():\n        emit_road(pack, rid, road, verts[rid][0], verts[rid][1], ter, rgba, built[rid], skips[rid], fade.get(rid))', '''    snow_dc = np.minimum(snow_branch.dist - snow_branch.dist[SJ[0].clear_i], snow_branch.dist[SJ[1].clear_i] - snow_branch.dist)
    fade["snow_branch"] = 1.0 - geom.smoothstep(0.0, 14.0, snow_dc)
    for rid, road in roads.items():
        emit_road(pack, rid, road, verts[rid][0], verts[rid][1], ter, rgba, built[rid], skips[rid], fade.get(rid))'''),
    ('    emit_lots(pack, all_lots, ter, rgba)', '''    for j in SJ:
        emit_apron(pack, j, snow_branch, roads[j.loop_id], verts["snow_branch"][0], verts["snow_branch"][1],
                   verts[j.loop_id][0], ter, rgba)
    emit_lots(pack, all_lots, ter, rgba)'''),
    ('    for rid in ("hanami", "momiji"):\n        road, rs, st = roads[rid], road_specs[rid], stage[rid]', '    for rid in ("hanami", "momiji", "snow"):\n        road, rs, st = roads[rid], road_specs[rid], stage[rid]'),
    ('    lap("preview")', """    from maps.snow_card import write_card
    write_card(REPO, world, roads["snow"], routes["snow"])
    lap("preview")"""),
    ('order=list(seasons.SEASONS)', 'order=list(seasons.SEASONS[:3])'),
    ('"order": list(seasons.SEASONS)', '"order": list(seasons.SEASONS[:3])'),
])
print('Experimental S3 compiler installed; compile and inspect before use.')

# S3-only models are namespaced to avoid replacing the stock stone lantern.
import json
assets = HERE.parent / 'assets'
props = root / 'assets/models/props'
entries = [
    ('s3_house', 'mountain_house', 'building', [4.8, 3.921, 4.449], {'type': 'box', 'size': [4.5, 3.2, 4.1], 'center': [0, 1.6, 0]}, 3.3),
    ('s3_pine_broad', 'pine_broad', 'tree', [2.636, 3.493, 2.314], {'type': 'cylinder', 'radius': 0.22, 'height': 3.4}, 1.3),
    ('s3_pine_tall', 'pine_tall', 'tree', [2.032, 4.622, 1.864], {'type': 'cylinder', 'radius': 0.22, 'height': 4.5}, 1.05),
    ('s3_lantern', 'stone_lantern', 'roadside', [0.82, 1.67, 0.82], {'type': 'cylinder', 'radius': 0.3, 'height': 1.5}, 0.5),
    ('s3_sign', 'wooden_signboard', 'roadside', [3.382, 2.546, 0.572], {'type': 'box', 'size': [3.2, 2.4, 0.4], 'center': [0, 1.2, 0]}, 1.7),
    ('s3_snowman', 'snowman', 'roadside', [2.928, 3.871, 1.772], {'type': 'none'}, 1.5),
]
manifest_path = props / 'manifest.json'
manifest = json.loads(manifest_path.read_text())
for name, source, category, size, collision, radius in entries:
    shutil.copyfile(assets / (source + '.glb'), props / (name + '.glb'))
    manifest['props'].append({'name': name, 'file': f'res://assets/models/props/{name}.glb',
                              'category': category, 'size': size, 'collision': collision,
                              'footprint_radius': radius, 'seasons': ['winter']})
manifest_path.write_text(json.dumps(manifest, indent=1) + '\n')
shutil.copyfile(HERE / 'snow_props.gd', root / 'mobile' / 'snow_props.gd')
edit(root / 'scripts/world/map_world.gd', [
    ('\tvar root := scene.instantiate()\n\tvar mi := _find_mesh(root)',
     '\tif name_.begins_with("s3_"):\n\t\treturn preload("res://mobile/snow_props.gd").mesh_from_scene(scene)\n\tvar root := scene.instantiate()\n\tvar mi := _find_mesh(root)'),
])

# Full-game test card is deliberately free-roam only: no invented medals, race
# targets or campaign integration before real drive data and validation.
edit(root / 'scripts/autoload/game.gd', [
    (']\n\n## Liveries: primary body paint', '''\t{
\t\t"id": "snow",
\t\t"name": "Snow Stage (WIP)",
\t\t"name_jp": "雪",
\t\t"tagline": "Twilight mountain road · early test",
\t\t"season": "winter",
\t\t"free_roam_only": true,
\t},
]

## Liveries: primary body paint'''),
])
edit(root / 'scripts/ui/screens/time_attack_panel.gd', [
    ('\t_note.text = MODE_NOTES[mode_picker.selected]\n\t_link_focus()',
     '\t_note.text = MODE_NOTES[mode_picker.selected]\n\tfor c in cards:\n\t\tc.visible = not c.map.get("free_roam_only", false) or mode() == "free_roam"\n\t_link_focus()'),
])
edit(root / 'scripts/ui/widgets/map_card.gd', [
    ('\t"summer": "SUMMER  ·  AFTERNOON",', '\t"summer": "SUMMER  ·  AFTERNOON",\n\t"winter": "WINTER  ·  TWILIGHT",'),
])
# The compiled pack retains the original RGB season grid for stock shaders.
# A local winter blend is applied only east of Momiji, independently of that grid.
edit(root / 'scripts/world/atmosphere.gd', [
    ('\t"spring_noon": {', '''\t"winter_twilight": {
\t\t"sun_pitch": -12.0, "sun_yaw": -55.0,
\t\t"sun_color": Color("d7d3d9"), "sun_energy": 0.36,
\t\t"ambient_color": Color("a1b3ce"), "ambient_energy": 0.43, "ambient_sky": 0.35,
\t\t"sky_top": Color("2b3854"), "sky_mid": Color("63748f"), "sky_haze": Color("9caab8"),
\t\t"sky_ground": Color("aab8c5"), "sky_sun": Color("d7c7c1"), "halo": 0.5, "horizon_band": 0.24,
\t\t"fog_color": Color("abbcc9"), "fog_begin": 100.0, "fog_end": 1300.0, "fog_curve": 1.6,
\t\t"fog_sun_scatter": 0.1, "fog_aerial": 0.5, "fog_height": -6.0, "fog_height_density": 0.0,
\t\t"fog_sky_affect": 0.0, "shade_tint": Color("aabbd4"), "rim_color": Color("e8d5bf"),
\t\t"wind": Vector4(0.5, 0.35, 0.8, 0.25), "glow": 0.08, "exposure": 0.87,
\t\t"grade": {"shadow_tint": Color("b5c4dc"), "light_tint": Color("e7e9e8"), "saturation": 0.88,
\t\t\t"lift": 0.035, "warmth": -0.02, "vignette": 0.18, "sun_glow": Color("e3d4c5"), "grain": 0.02},
\t\t"cloud_lit": Color("b7c3d0"), "cloud_shade": Color("8192aa"), "cloud_deep": Color("647891"),
\t},
\t"spring_noon": {'''),
    ('func set_weights(w: Vector3) -> void:\n\tweights = w\n\t_apply(blend(w))', '''func set_weights(w: Vector3, winter: float = 0.0) -> void:
\tweights = w
\tvar look := blend(w)
\tif winter > 0.0:
\t\tvar sources: Array[Dictionary] = [look, PRESETS["winter_twilight"]]
\t\tlook = _mix(sources, [1.0 - winter, winter])
\t_apply(look)'''),
])
edit(root / 'scripts/world/map_world.gd', [
    ('\t\tif r["closed"]:\n\t\t\tsoft_course.build_gates', '\t\tif r["closed"] and id != "snow":\n\t\t\tsoft_course.build_gates'),
    ('var _season_applied := Vector3(-1.0, -1.0, -1.0)', 'var _season_applied := Vector3(-1.0, -1.0, -1.0)\nvar _winter := 0.0\nvar _winter_applied := -1.0'),
    ('\tvar d := (season_weights - _season_applied).abs()', '''\tvar projection := (p.x * 2150.0 + p.z * 440.0) / Vector2(2150.0, 440.0).length()
\tvar winter_target := smoothstep(2700.0, 3050.0, projection)
\t_winter = winter_target if cut else lerpf(_winter, winter_target, 1.0 - exp(-SEASON_RATE * delta))
\tvar d := (season_weights - _season_applied).abs()'''),
    ('if maxf(d.x, maxf(d.y, d.z)) > SEASON_STEP or (cut and d != Vector3.ZERO):', 'if maxf(d.x, maxf(d.y, d.z)) > SEASON_STEP or absf(_winter - _winter_applied) > SEASON_STEP or cut:'),
    ('\t_season_applied = w\n\tatmosphere.set_weights(w)', '\t_season_applied = w\n\t_winter_applied = _winter\n\tatmosphere.set_weights(w, _winter)'),
    ('\t\tsky_rig.set_weights(w)', '\t\tsky_rig.set_weights(w * (1.0 - _winter))'),
])
print('Experimental full-game free-roam card, snow props and local twilight installed.')

edit(root / 'scripts/ui/ui_theme.gd', [
    ('\t\t"summer":\n\t\t\treturn SUMMER', '\t\t"summer":\n\t\t\treturn SUMMER\n\t\t"winter":\n\t\t\treturn Color("6c8fac")'),
])
shutil.copyfile(HERE / 'capture_world.gd', root / 'mobile/ci/s3_capture_world.gd')
