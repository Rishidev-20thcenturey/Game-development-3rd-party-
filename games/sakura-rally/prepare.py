#!/usr/bin/env python3
"""Turn a pristine upstream Sakura Rally checkout into the Android/touch build.

    python3 games/sakura-rally/prepare.py <path-to-upstream-checkout>

It changes a few lines of upstream scripts (PATCHES below: the race bot, a menu fix, faster loading) and otherwise only:
  * copies mobile/ (autoload, touch controls, race layer, CI checks) and the launcher icons into
    res://mobile/;
  * adds the `Mobile` autoload and the Android-specific project settings to project.godot. Each
    one is a platform override (`.mobile`), so desktop builds of the same tree are unchanged;
  * writes export_presets.cfg with the version and package from build.env.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

# (section, key, value). Values are written verbatim in Godot's project.godot syntax.
SETTINGS = [
    ("autoload", "Mobile", '"*res://mobile/mobile.gd"'),
    # The app's name (window title; the Android label is package/name in export_presets.cfg).
    ("application", "config/name", '"Hanami Drift"'),
    # Back is handled by mobile.gd (pause / back out / quit from the title hub).
    ("application", "config/quit_on_go_back", "false"),
    ("display", "window/handheld/orientation", "4"),  # sensor landscape
    ("display", "window/size/mode.mobile", "3"),  # fullscreen (immersive)
    ("input_devices", "pointing/emulate_mouse_from_touch", "true"),
    ("input_devices", "pointing/emulate_touch_from_mouse", "false"),
    # Mobile renderer on phones, with the GLES3 Compatibility renderer as fallback where Vulkan
    # is missing. Forward+ stays the desktop renderer.
    ("rendering", "renderer/rendering_method.mobile", '"mobile"'),
    ("rendering", "rendering_device/fallback_to_opengl3", "true"),
    ("rendering", "textures/vram_compression/import_etc2_astc", "true"),
    ("rendering", "lights_and_shadows/directional_shadow/size.mobile", "2048"),
    ("rendering", "anti_aliasing/quality/msaa_3d.mobile", "0"),
    ("rendering", "textures/default_filters/anisotropic_filtering_level.mobile", "2"),
]

# The game's own name on screen. Upstream is "Sakura Rally" (桜ラリー); this build is published as
# HANAMI DRIFT (花見). Internal identifiers (the save file, the default car "Sakura", the 桜 brush
# logo, folder names) stay as they are.
NAME_PATCHES = [
    # title screen: the wordmark and the Japanese name beside it
    ("scripts/ui/screens/title_screen.gd", '\t_wordmark.text = "SAKURA RALLY"\n', '\t_wordmark.text = "HANAMI DRIFT"\n'),
    ("scripts/ui/screens/title_screen.gd", 'UITheme.make_label("桜ラリー", UITheme.FONT_BRUSH',
     'UITheme.make_label("花見", UITheme.FONT_BRUSH'),
    # loading screen label (first load, and every map load after it)
    ("scripts/main.gd", 'set_loading_label("桜", "Sakura Rally")', 'set_loading_label("桜", "Hanami Drift")'),
    ("scripts/ui/ui_root.gd", 'set_loading_label("桜", "Sakura Rally")', 'set_loading_label("桜", "Hanami Drift")'),
    # the campaign's closing title card
    ("scripts/ui/screens/campaign_finale.gd", '\t_end_title.text = "SAKURA RALLY"\n', '\t_end_title.text = "HANAMI DRIFT"\n'),
]

# (file, exact upstream text, replacement). Each must match exactly once, or the build stops.
PATCHES = NAME_PATCHES + [
    # Race mode: the rivals race with race_bot_plus.gd (a RaceBot subclass: attack, slipstream,
    # defence, the player-relative pace, the batched network). See docs/RACE.md.
    ("scripts/main.gd",
     "\t\tvar bot := RaceBot.new()\n",
     '\t\tvar bot: RaceBot = (load("res://mobile/race/race_bot_plus.gd") as GDScript).new()\n'),
    # Upstream bug: Back from Time Attack fades the whole cards row out (leave()), but enter()
    # only fades the cards themselves back in, so the second visit showed no stage cards.
    ("scripts/ui/screens/time_attack_panel.gd",
     "\tUIMotion.layout_now(self)\n\tvar d := delay\n",
     "\tUIMotion.layout_now(self)\n\t_cards_row.modulate.a = 1.0\n\tvar d := delay\n"),
    # Faster loading, same world. Jolt rebuilds a body's whole compound shape on every shape added
    # (and every shape transform set) while the body is in the physics space, so filling a body
    # that is already in the tree costs O(n^2): 220 terrain pieces, about 27k prop colliders in
    # chunk bodies, 903 barrier boxes. Each body is filled first and enters the tree once, in the
    # same place among its siblings.
    ("scripts/world/map_world.gd",
     "\tterrain_body.set_meta(&\"surface\", &\"grass\")\n\tadd_child(terrain_body)\n",
     "\tterrain_body.set_meta(&\"surface\", &\"grass\")\n"),
    ("scripts/world/map_world.gd",
     "\tstats[\"tris_static\"] = tris\n",
     "\tadd_child(terrain_body)\n\tmove_child(terrain_body, terrain_root.get_index() + 1)\n"
     "\tstats[\"tris_static\"] = tris\n"),
    ("scripts/world/map_world.gd",
     "\tprops_root.name = \"Props\"\n\tadd_child(props_root)\n",
     "\tprops_root.name = \"Props\"\n"),
    ("scripts/world/map_world.gd",
     "\tstats[\"instances\"] = total\n",
     "\tadd_child(props_root)\n\tstats[\"instances\"] = total\n"),
    ("scripts/world/map_world.gd",
     "\tbody.set_meta(&\"surface\", &\"tarmac\")\n\tadd_child(body)\n\tfor b in boxes:\n",
     "\tbody.set_meta(&\"surface\", &\"tarmac\")\n\tfor b in boxes:\n"),
    ("scripts/world/map_world.gd",
     "\t\tbody.shape_owner_set_transform(owner_id, Transform3D(Basis(Vector3.UP, b[6]), Vector3(b[0], b[1], b[2])))\n",
     "\t\tbody.shape_owner_set_transform(owner_id, Transform3D(Basis(Vector3.UP, b[6]), Vector3(b[0], b[1], b[2])))\n"
     "\tadd_child(body)\n"),
]


def apply_patches(proj: Path) -> None:
    for rel, old, new in PATCHES:
        f = proj / rel
        text = f.read_text()
        n = text.count(old)
        if n != 1:
            raise SystemExit(f"error: patch for {rel} matches {n} times (expected 1): {old.strip()!r}")
        f.write_text(text.replace(old, new))
        print(f"patched {rel}: {old.strip()!r} -> {new.strip()!r}")


def apply_models(proj: Path) -> None:
    """The models with the name as geometry (fences, start arch, workshop, car), re-lettered by
    rename/rename_models.py; each replaces its upstream file only if that is the one it was made from."""
    src = HERE / "rename" / "models"
    for rel, info in json.loads((src / "manifest.json").read_text()).items():
        dst = proj / rel
        got = hashlib.sha256(dst.read_bytes()).hexdigest()
        if got != info["upstream_sha256"]:
            raise SystemExit(f"error: {rel} is not the upstream model rename_models.py re-lettered "
                             f"({got[:12]}); run rename/rename_models.py again")
        shutil.copyfile(src / rel, dst)
        print(f"re-lettered {rel}")


def read_env() -> dict[str, str]:
    env = {}
    for line in (HERE / "build.env").read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            env[k.strip()] = v.strip()
    return env


def set_setting(text: str, section: str, key: str, value: str) -> str:
    lines = text.split("\n")
    header = f"[{section}]"
    try:
        start = next(i for i, l in enumerate(lines) if l.strip() == header)
    except StopIteration:
        if lines and lines[-1].strip():
            lines.append("")
        lines += [header, "", f"{key}={value}", ""]
        return "\n".join(lines)
    end = next((i for i in range(start + 1, len(lines)) if re.match(r"^\[.+\]\s*$", lines[i])), len(lines))
    for i in range(start + 1, end):
        if lines[i].split("=", 1)[0].strip() == key:
            lines[i] = f"{key}={value}"
            return "\n".join(lines)
    # insert after the last non-blank line of the section
    insert = end
    while insert > start + 1 and not lines[insert - 1].strip():
        insert -= 1
    lines.insert(insert, f"{key}={value}")
    return "\n".join(lines)


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    proj = Path(sys.argv[1]).resolve()
    pg = proj / "project.godot"
    if not pg.is_file():
        print(f"error: {pg} not found", file=sys.stderr)
        return 1
    env = read_env()

    dst = proj / "mobile"
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(HERE / "mobile", dst)
    shutil.copytree(HERE / "android" / "icons", dst / "icons")
    # Keep the CI-only script out of the editor's export by name; it also lives under mobile/ci.
    print(f"copied mobile layer -> {dst}")

    apply_patches(proj)
    apply_models(proj)

    text = pg.read_text()
    for section, key, value in SETTINGS:
        text = set_setting(text, section, key, value)
    pg.write_text(text)
    print(f"patched {pg.name}: {len(SETTINGS)} settings")

    presets = (HERE / "android" / "export_presets.cfg").read_text()
    for k in ("VERSION_NAME", "VERSION_CODE", "PACKAGE"):
        presets = presets.replace(f"@{k}@", env[k])
    # preset.1: the same app for x86_64, used only by CI to run the APK in the Android emulator.
    test = (presets.replace("[preset.0]", "[preset.1]").replace("[preset.0.options]", "[preset.1.options]")
            .replace('name="Android"', 'name="Android x86_64 (emulator test)"')
            .replace("architectures/arm64-v8a=true", "architectures/arm64-v8a=false")
            .replace("architectures/x86_64=false", "architectures/x86_64=true"))
    (proj / "export_presets.cfg").write_text(presets.rstrip() + "\n\n" + test)
    print(f"wrote export_presets.cfg ({env['PACKAGE']} {env['VERSION_NAME']} / {env['VERSION_CODE']})")

    for name in ("LICENSE", "THIRD_PARTY_NOTICES.md"):
        if (HERE / name).exists():
            shutil.copy(HERE / name, dst / name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
