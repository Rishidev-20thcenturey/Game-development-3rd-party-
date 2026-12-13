#!/usr/bin/env bash
# Integration foundation only; does not add S3 or produce a build.
set -euo pipefail
here=$(dirname "$(realpath "$0")")
source "$here/../build.env"
project="$RUNNER_TEMP/s3-full-game"
mkdir "$project"
curl -fsSL --retry 3 "https://codeload.github.com/$UPSTREAM_REPO/tar.gz/$UPSTREAM_SHA" | tar xz -C "$project" --strip-components=1 --exclude='*/docs/renders/*' --exclude='*/tools/audio/cache/*'
python3 "$here/../prepare.py" "$project"
# The original map, seasons, physics, stock scenes and car models must remain byte-identical.
(cd "$project" && sha256sum assets/maps/world/map.{json,bin} shaders/{terrain,road,backdrop}.gdshader scripts/world/{atmosphere,map_world,track}.gd scripts/vehicle/*.gd scenes/car/*.tscn assets/models/car/*.glb) > "$RUNNER_TEMP/s3-stock.sha256"
python3 "$here/../ghost/install.py" "$project" "$here/../../../bmw_m4_ghost_repaired.glb" --prepared-base
(cd "$project" && sha256sum -c "$RUNNER_TEMP/s3-stock.sha256")
test ! -f "$project/mobile/ci/winter_preview.gd"
grep -q 'com.rishidev.hanamidrifts3fulltest' "$project/export_presets.cfg"
# This is still the real Main scene, not the rejected standalone prototype.
grep -q 'run/main_scene="res://scenes/main.tscn"' "$project/project.godot"
printf '%s\n' 'S3 BASE: original routes, lighting, stock cars and physics unchanged; Ghost included; no S3 stage yet.'
