#!/usr/bin/env python3
"""Apply Ghost only to a fresh mobile + winter scratch project; never change the source."""
import shutil
import sys
from pathlib import Path

from fit_model import fit

HERE = Path(__file__).resolve().parent
MODEL = 'assets/models/car/ghost_test.glb'
TEST_ID = 'com.rishidev.hanamidriftghosttest'


def install(project, source, *, prepared_base=False):
    # The original winter evaluation stays the default. The opt-in prepared base
    # lets the S3 integration keep spring and autumn unchanged while retaining Ghost.
    if not (project / 'mobile/ci').is_dir() or (project / MODEL).exists():
        raise ValueError('Use a NEW disposable prepared project')
    winter_marker = (project / 'mobile/ci/winter_preview.gd').is_file()
    if prepared_base and winter_marker:
        raise ValueError('Prepared-base integration cannot use the global winter overlay')
    if not prepared_base and not winter_marker:
        raise ValueError('Run winter/install.py first for the original Ghost winter test')
    model = fit(source)
    files = {}

    def patch(rel, old, new, count=1):
        path = project / rel
        if path not in files:
            files[path] = path.read_text(encoding='utf-8')
        if files[path].count(old) != count:
            raise ValueError(f'Unexpected {rel}: expected {count} match(es) for {old!r}')
        files[path] = files[path].replace(old, new)

    # Both export presets must be isolated, even if exporting without our CI workflow.
    cfg = 'export_presets.cfg'
    base_id = 'com.rishidev.hanamidrift' if prepared_base else 'com.rishidev.hanamidriftwintertest'
    base_name = 'Hanami Drift' if prepared_base else 'Hanami Winter Test'
    result_id = 'com.rishidev.hanamidrifts3fulltest' if prepared_base else TEST_ID
    result_name = 'Hanami S3 Integration' if prepared_base else 'Hanami Ghost Test'
    patch(cfg, f'package/unique_name="{base_id}"', f'package/unique_name="{result_id}"', 2)
    patch(cfg, f'package/name="{base_name}"', f'package/name="{result_name}"', 2)
    patch(cfg, 'version/name="1.0.0"', 'version/name="1.0.0-ghost.2"', 2)
    patch(cfg, 'version/code=1\n', 'version/code=2\n', 2)
    patch('project.godot', f'config/name="{base_name}"', f'config/name="{result_name}"')

    game = 'scripts/autoload/game.gd'
    anchor = ']\n\n## The campaign: one continuous drive'
    entry = '''\t{
\t\t"id": "ghost_test",
\t\t"name": "Ghost Test",
\t\t"name_jp": "テスト",
\t\t"tagline": "Winter test · Fixed black and white finish",
\t\t"spec": "Sakura chassis · Turbo AWD · Test model",
\t\t"scene": "res://scenes/car/car_ghost_test.tscn",
\t\t"stats": {"speed": 0.79, "acceleration": 0.83, "grip": 0.88, "drift": 0.81},
\t},
'''
    if prepared_base:
        entry = entry.replace('Winter test · Fixed black and white finish', 'Fixed black and white finish · Test model')
    patch(game, anchor, entry + anchor)
    anchor = 'func car_colors() -> Dictionary:\n'
    patch(game, anchor, anchor + '''\tif get_setting("car_id") == "ghost_test":
\t\treturn {"name": "Ghost", "primary": Color("161b24"), "secondary": Color("e4ebf4")}
''')
    # The original car scene, handling, CarVisuals and car models stay untouched.
    base = (project / 'scenes/car/car.tscn').read_text(encoding='utf-8')
    anchor = '[node name="Visuals" type="Node3D" parent="."]\nscript = ExtResource("2_vis")'
    if base.count(anchor) != 1:
        raise ValueError('Unexpected car scene')
    files[project / 'scenes/car/car_ghost_test.tscn'] = base.replace(anchor, anchor + f'\nmodel_path = "res://{MODEL}"')
    anchor = '\tif visuals == null or visuals.model == null:\n\t\treturn lights\n'
    patch('scripts/fx/car_look.gd', anchor, anchor + f'''\tif visuals.model_path == "res://{MODEL}":
\t\treturn preload("res://ghost/ghost_look.gd").apply(visuals)
''')
    anchor = '\tgame.settings_changed.connect(_sync_car)\n'
    patch('scripts/ui/screens/garage_panel.gd', anchor, anchor + '''\tvar views := preload("res://ghost/showroom.gd").new()
\tcol.add_child(views)
\tviews.bind(self, livery)
\t_sections.append(views)
''')
    # The hub's translucent paper gradient and foreground pink UI petals
    # obscure the car even after the materials are fixed. Keep them elsewhere.
    anchor = 'func _process(delta: float) -> void:\n\tif not visible:\n\t\treturn\n'
    patch('scripts/ui/screens/title_screen.gd', anchor, anchor + '''\tvar inspect: bool = view == "garage" and str(UIApi.setting("car_id")) == "ghost_test"
\t_scrim.visible = not inspect
\t_petals.visible = not inspect
''')
    # While arriving/leaving, the stock wide/follow camera owns the shot.
    anchor = '\t_garage_t += delta\n'
    patch('scripts/camera/cine_camera.gd', anchor, anchor + '''\tif not garage_wide and car.scene_file_path == "res://scenes/car/car_ghost_test.tscn":
\t\tvar views := get_tree().get_first_node_in_group(&"ghost_views")
\t\tif views != null and views.is_visible_in_tree():
\t\t\tviews.frame(self, delta)
\t\t\treturn
''')

    # Reuse the upstream offscreen renderer, rendering only Ghost in CI. The
    # first thumbnail also fills the normal car selector's missing image slot.
    tool = 'tools/build/car_thumbs.gd'
    anchor = '\t\tawait _render(id, str(car["scene"]), game.CAR_COLORS[0])'
    patch(tool, anchor, '''\t\tif id == "ghost_test":
\t\t\tvar angles := preload("res://ghost/showroom.gd").YAW
\t\t\tfor i in angles.size():
\t\t\t\tawait _render(id if i == 0 else id + str(i), str(car["scene"]), game.CAR_COLORS[0], angles[i])
\t\t\tcontinue
''' + anchor)
    patch(tool, 'livery: Dictionary) -> void:', 'livery: Dictionary, yaw: float = VIEW_YAW) -> void:')
    patch(tool, 'deg_to_rad(VIEW_YAW)', 'deg_to_rad(yaw)')

    notices = project / 'mobile/THIRD_PARTY_NOTICES.md'
    files[notices] = notices.read_text(encoding='utf-8').rstrip() + '\n\n' + (HERE / 'NOTICE.md').read_text(encoding='utf-8')
    (project / 'ghost').mkdir()
    for path in (HERE / 'runtime').iterdir():
        if path.suffix in ('.gd', '.gdshader'):
            shutil.copyfile(path, project / 'ghost' / path.name)
    for name in ('ghost_probe.gd', 'ghost_capture.gd'):
        shutil.copyfile(HERE / name, project / 'mobile/ci' / name)
    (project / MODEL).write_bytes(model)
    for path, text in files.items():
        path.write_text(text, encoding='utf-8')
    print(f'Ghost isolated test: {result_id}, {len(model):,} byte adapted GLB')


if __name__ == '__main__':
    if len(sys.argv) not in (3, 4) or (len(sys.argv) == 4 and sys.argv[3] != '--prepared-base'):
        sys.exit('usage: install.py <separate-prepared-project> <user-ghost.glb> [--prepared-base]')
    install(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), prepared_base=len(sys.argv) == 4)
