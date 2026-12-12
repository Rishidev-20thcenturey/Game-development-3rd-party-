#!/usr/bin/env bash
# Runs in the disposable test workspace; no release, signing, or publishing steps.
set -euo pipefail
here=$(dirname "$(realpath "$0")")
source "$here/../build.env"
project="$RUNNER_TEMP/ghost-project"
mkdir "$project"
version="$GODOT_VERSION-$GODOT_FLAVOR"
curl -fsSL --retry 3 "https://github.com/godotengine/godot/releases/download/$version/Godot_v${version}_linux.x86_64.zip" -o godot.zip
echo 'cadd3204e728a35d3f13adb7fd0d7902636b79f6b95c40c265eb73b6c35329e4  godot.zip' | sha256sum -c -
unzip -q godot.zip
mv "Godot_v${version}_linux.x86_64" "$RUNNER_TEMP/godot"
chmod +x "$RUNNER_TEMP/godot"
export PATH="$RUNNER_TEMP:$PATH"
curl -fsSL --retry 3 "https://codeload.github.com/$UPSTREAM_REPO/tar.gz/$UPSTREAM_SHA" | tar xz -C "$project" --strip-components=1 --exclude='*/docs/renders/*' --exclude='*/tools/audio/cache/*'
python3 "$here/../prepare.py" "$project"
python3 "$here/../winter/install.py" "$project"
python3 "$here/install.py" "$project" bmw_m4_ghost_repaired.glb
cp "$here/ghost_capture.gd" "$project/mobile/ci/"
cd "$RUNNER_TEMP"
run() {
    local name=$1
    shift
    local rc=0 start=$SECONDS
    timeout 540 "$@" > "$name.log" 2>&1 || rc=$?
    echo "::notice title=Time::$name $((SECONDS - start))s"
    if ((rc)) || grep -qE 'SCRIPT ERROR|SHADER ERROR|Parse Error|Failed to load script|Compile Error' "$name.log"; then
        tail -50 "$name.log"
        echo "::error title=$name ($rc)::$(grep -A3 -E 'ERROR|Parse Error|Failed to load|Compile Error' "$name.log" | head -25 | tr '\n' ' ' | cut -c1-2200)"
        echo "::error title=last output::$(tail -12 "$name.log" | tr '\n' ' ' | cut -c1-1500)"
        exit 1
    fi
}
run import godot --headless --path "$project" --import
run probe godot --headless --fixed-fps 60 --path "$project" -s res://ghost_probe.gd
grep 'GHOST PROBE: PASS' probe.log
run lap godot --headless --fixed-fps 120 --path "$project" -s res://tools/physics/map_drive.gd -- route=hanami car=ghost_test bot=analog
grep '^LAP .*car=ghost_test .*finished=true' lap.log
echo "::notice title=Analog lap::$(grep '^LAP ' lap.log)"
if ! command -v xvfb-run || ! ls /usr/share/vulkan/icd.d/lvp*; then
    sudo apt-get update -qq
    sudo apt-get install -y -qq mesa-vulkan-drivers xvfb > /dev/null
fi
export GHOST_SHOTS="$RUNNER_TEMP/shots"
run garage xvfb-run -a -s '-screen 0 1600x1000x24' godot --audio-driver Dummy --path "$project" --rendering-method mobile --disable-render-loop --fixed-fps 15 --resolution 1440x900 -s res://mobile/ci/ghost_capture.gd -- --touch
grep 'GHOST: CAPTURE PASS' garage.log
echo "::notice title=Capture::$(grep -E 'GHOST:|^SRC (Meshes(m8rim|piggrill|windows|headlight)|Ghost)' garage.log | tr '\n' '|')"
ls -lah "$GHOST_SHOTS"
