#!/usr/bin/env bash
# Disposable workspace only. No signing, upload or production release.
set -euo pipefail
here=$(dirname "$(realpath "$0")")
source "$here/../build.env"
project="$RUNNER_TEMP/ghost-project"
export PATH="$RUNNER_TEMP:$PATH"
export GHOST_SHOTS="$RUNNER_TEMP/shots"

prepare() {
    mkdir "$project"
    local version="$GODOT_VERSION-$GODOT_FLAVOR"
    local archive="$RUNNER_TEMP/godot.zip"
    curl -fsSL --retry 3 "https://github.com/godotengine/godot/releases/download/$version/Godot_v${version}_linux.x86_64.zip" -o "$archive"
    echo "cadd3204e728a35d3f13adb7fd0d7902636b79f6b95c40c265eb73b6c35329e4  $archive" | sha256sum -c -
    unzip -q "$archive" -d "$RUNNER_TEMP"
    mv "$RUNNER_TEMP/Godot_v${version}_linux.x86_64" "$RUNNER_TEMP/godot"
    chmod +x "$RUNNER_TEMP/godot"
    rm "$archive"
    curl -fsSL --retry 3 "https://codeload.github.com/$UPSTREAM_REPO/tar.gz/$UPSTREAM_SHA" |
        tar xz -C "$project" --strip-components=1 --exclude='*/docs/renders/*' --exclude='*/tools/audio/cache/*'
    python3 "$here/../prepare.py" "$project"
    # Compare against the ordinary mobile overlay, not unbranded upstream.
    (cd "$project" && sha256sum scripts/vehicle/*.gd scripts/main.gd scenes/car/*.tscn \
        assets/models/car/*.glb assets/maps/world/map.{json,bin}) > "$RUNNER_TEMP/stock.sha256"
    python3 "$here/../winter/install.py" "$project"
    python3 "$here/install.py" "$project" "$here/../../../bmw_m4_ghost_repaired.glb"
    (cd "$project" && sha256sum -c "$RUNNER_TEMP/stock.sha256")
    run import godot --headless --path "$project" --import
}

run() {
    local name=$1 rc=0 start=$SECONDS log="$RUNNER_TEMP/$1.log"
    shift
    timeout 600 "$@" > "$log" 2>&1 || rc=$?
    echo "$name $((SECONDS - start))s"
    if ((rc)) || grep -qE 'SCRIPT ERROR|SHADER ERROR|Parse Error|Failed to load script|Compile Error|^ERROR: GHOST' "$log"; then
        tail -50 "$log"
        echo "::error title=$name ($rc)::$(grep -A3 -E 'ERROR|Parse Error|Failed to load|Compile Error' "$log" | head -25 | tr '\n' ' ' | cut -c1-2200)"
        echo "::error title=last output::$(tail -12 "$log" | tr '\n' ' ' | cut -c1-1500)"
        exit 1
    fi
    if grep -q '^GHOST:' "$log"; then
        echo "::notice title=$name::$(grep '^GHOST:' "$log" | tr '\n' '|')"
    fi
}

probe() {
    local base=(godot --headless --path "$project" --audio-driver Dummy --fixed-fps 30 --quit-after 3500)
    run probe "${base[@]}" -s res://mobile/ci/ghost_probe.gd
    grep 'GHOST PROBE: PASS' "$RUNNER_TEMP/probe.log"
    run controls "${base[@]}" -s res://mobile/ci/ghost_capture.gd -- --touch
    grep 'GHOST: CAPTURE PASS' "$RUNNER_TEMP/controls.log"
    run lap godot --headless --fixed-fps 120 --path "$project" -s res://tools/physics/map_drive.gd -- route=hanami car=ghost_test bot=analog
    grep '^LAP .*car=ghost_test .*finished=true .*resets=0 impacts=0 .*off=0\.0s/0\.0m' "$RUNNER_TEMP/lap.log"
    echo "::notice title=Analog lap::$(grep '^LAP ' "$RUNNER_TEMP/lap.log")"
}

software() {
    if ! command -v xvfb-run || ! ls /usr/share/vulkan/icd.d/lvp*; then
        sudo apt-get update -qq
        sudo apt-get install -y -qq mesa-vulkan-drivers xvfb > /dev/null
    fi
}

thumbs() {
    software
    run thumbs xvfb-run -a godot --audio-driver Dummy --path "$project" --rendering-method mobile --fixed-fps 30 \
        -s res://tools/build/car_thumbs.gd -- ghost_test
    test "$(find "$project/assets/ui/cars" -name 'ghost_test*.png' | wc -l)" -eq 5
    run reimport godot --headless --path "$project" --import
    find "$project/.godot/imported" -name 'ghost*' -printf '%f %k KiB\n' | sort
}

capture() {
    local method=${1:-mobile}
    shift || true
    run "$method" xvfb-run -a -s '-screen 0 1600x1000x24' godot --audio-driver Dummy --path "$project" \
        --rendering-method "$method" --disable-render-loop --fixed-fps 24 --resolution 1440x900 \
        -s res://mobile/ci/ghost_capture.gd -- --touch "$@"
    grep -F "GHOST: $method / " "$RUNNER_TEMP/$method.log"
    grep 'GHOST: CAPTURE PASS' "$RUNNER_TEMP/$method.log"
    local expected=15
    if [[ " $* " == *' --garage-only '* ]]; then expected=5; fi
    test "$(grep -c '^GHOST: shot ' "$RUNNER_TEMP/$method.log")" -eq "$expected"
    ls -lah "$GHOST_SHOTS"
}

case "$1" in
    prepare) prepare ;;
    probe) probe ;;
    thumbs) thumbs ;;
    capture) shift; capture "$@" ;;
    *) echo 'usage: ci.sh <prepare|probe|thumbs|capture>' >&2; exit 1 ;;
esac
