# Ghost Test 2 · isolated winter evaluation

This is an **opt-in visual model on the Sakura chassis**, not a new vehicle simulation or a store update. It uses the same Hanami roads, tyre friction, driveline, collision hull, stats, race rules and stock car models. The winter pass changes the world’s appearance, not the physics. `prepare.py` alone **never installs either experiment**.

**Owner test only.** The supplied `bmw_m4_ghost_repaired.glb` (17,680,660 bytes, SHA-256 `d3b5e32aee87494b18032e30c4b43c33ca1a88bcc98a42c5d87f94ca1fa5e5b1`) was uploaded on **public main** at `a30e73b167aa535aef4a75fde1d4c77af16dda1a`. The source stays unmodified. The embedded credit and the [upstream mirror’s README](https://github.com/coopercodes/bmwGLB/tree/09d92c7cecafb5a4b56122ba2fb24245c122f56e) both identify SRT Performance and CC BY 4.0. See [the test attribution](NOTICE.md), also appended to the test copy’s third-party notices. Not a verification of the entire Sketchfab/adaptation chain, textures, music, vehicle design, trademarks or commercial rights. BMW and tyre branding remain. Do not distribute or update itch.io.

## Using the Android test

- App **Hanami Ghost Test** · `com.rishidev.hanamidriftghosttest` · ARM64 · `1.0.0-ghost.2` (code 2). This is neither `com.rishidev.hanamidrift` nor `com.rishidev.hanamidriftwintertest`. The temporary evaluation key is **not** a production or update key. If Android reports a signing conflict, preserve any desired test data, then uninstall **only the earlier Ghost Test**. This removes its saves. Never uninstall the main game to install this test.
- The owner archive has two layers: extract the downloaded ZIP, then open `HanamiGhostTest-v2.7z` in a 7z-capable extractor with the password sent separately. It contains `HanamiGhostTest-v2-arm64.apk` and `TEST-NOTICES.txt`. Check the APK digest before opening the APK on the device. Keep passwords, signing keys, APKs and review screenshots out of version control.
- Open **Garage**, choose the third card (**Ghost Test**) and let it drive into the bay. Orbit, Front, White, Black and Rear are *views*, not paint presets. The car always has one split finish. Switching back to Sakura or Hayate restores the normal paint picker and the previous stock colour.
- **Back → Time Attack → Free Roam → Hanami Pass** for a drive. Try braking from the chase view and steering at low speed. A proper device check still needs cold start, the five views at the screen’s native aspect ratio, handling, long drives, frame pacing, heat and memory pressure. Some vegetation, UI, signs and season labels remain spring-themed.

## What failed, and what changed

1. The [baseline](https://github.com/Rishidev-20thcenturey/Game-development-3rd-party-/actions/runs/48942526866) reproduced the phone’s white wheels in Main’s garage. The GLB importer bound dark 512² rim, 1024² tyre and 512² grille maps to materials with **white multipliers**. `CarLook.apply` rebuilt them using the multipliers and name-based presets alone. It dropped the maps and made the lamp covers and glass opaque. Removing just those overrides at the same camera restored texture detail. The livery sweep did not cause the white tyres; it looks for `paint` names, not `Ghost Black` / `Ghost White`.
2. The scratch installer diverts only `ghost_test.glb` to `runtime/ghost_look.gd`. Reads come from the imported mesh, never a previous override. The split paint uses Godot’s imported colour, metallic, roughness and coat values plus a view-dependent sky highlight. Map samplers are colour textures (`source_color`); the smoked covers and glass stay transparent. The alloy highlights use local spoke normals, not a white repaint. Front LEDs and the red brake strip under the covers have separate per-car materials. This is emissive lighting, **not** a new headlight beam simulation.
3. `fit_model.py` accepts only this exact input. It rebases mesh data into chassis space (nose −Z), preserves panel sides, UV seams and normals, aligns all four rolling hubs and tyres to the suspension and gives the calipers separate non-spinning nodes. It welds duplicates, combines static parts by material and reuses identical images. A closed shadow-only hull and four tyres replace the perforated shell shadows. One soft ground patch follows the suspension only with all wheels in contact.
4. Only the parked Ghost gets the new camera. It no longer sits behind the title overlay or offers ineffective livery chips. The five thumbnails are generated from the same model, not stock or AI images. Both Android presets and the project name are distinct from the live app in the disposable copy.

## Reproducing the checks without exporting an APK

Run from this repository root on a disposable Ubuntu host with Python 3, `curl`, `unzip`, `xvfb-run`, Mesa Vulkan/OpenGL and the pinned input. The helper fetches and verifies the Godot 4.7.2 Linux editor and fetches the pinned upstream named in `../build.env`. Use a new scratch directory each time. It may install Xvfb/Mesa via apt if missing. Use a clean test user or separate XDG data directory to avoid reusing saved settings.

```sh
export RUNNER_TEMP="$(mktemp -d)"
export XDG_DATA_HOME="$RUNNER_TEMP/data"
helper=games/sakura-rally/ghost/ci.sh
bash "$helper" prepare    # fresh upstream → prepare.py → winter/install.py → ghost/install.py → import
bash "$helper" probe      # imported surfaces, stock finishes, wheels, switching, controls, bot lap
bash "$helper" thumbs     # render the Ghost thumbnails, re-import
bash "$helper" capture mobile
bash "$helper" capture gl_compatibility --garage-only
```

Inspect `$RUNNER_TEMP/shots` manually. Renders use `scenes/main.tscn`, Low and `--touch`. `match` recreates the old camera; `bonnet` and `tail` are UI-free diagnostic angles. `wheel*` are body-mounted close-ups with actual simulated throttle and steering. `drive` / `brake` are chase shots. For `bridge` / `bend` the same car is handed to the route follower; the latter uses a diagnostic camera. The separate timed lap is headless. The [read-only branch checks](https://github.com/Rishidev-20thcenturey/Game-development-3rd-party-/actions/runs/48945135049) also compare stock car, map, main and vehicle file checksums and check frame counts. They do not upload frames or grade their appearance. Neither Godot software rendering nor an Android virtual device measures phone performance. `mobile/ci` and `tools` are excluded from the APK. Do not commit test captures, keys or packages.

## Measurements and review · 12 December 2026

[Render check, revision `9fe2b5a`](https://github.com/Rishidev-20thcenturey/Game-development-3rd-party-/actions/runs/48943788810) used the Mobile and Compatibility renderers on Linux software drivers (llvmpipe), 1440×900, Low 0.75. All 20 resulting frames were inspected. Both paths show black rubber, individual spokes, brake detail, dark grille slats, see-through tinted windows, front lamp internals, the split roof and red rear strips. Front is black on the viewer’s left, rear on the right. The camera leaves the bumpers clear of the selector. Compared with the supplied Blender/studio references the winter light is cooler, reflections are softer and the glass is darker. OpenGL also pushes some whites brighter than Mobile.

- In Main’s Free Roam, simulated touches moved the car **25.55 m forward** before braking. The front-right wheel crops show the rim turning relative to the caliper, then steering (sampled 34.6°). All four tyre meshes were within 1 mm of their simulated contact planes at the sampled instants. Chase shots show the rear strips brighten under braking. The route follower then drove through the 150 m and 224 m samples. A separate **headless** Hanami lap took 112.82 s with no resets, impacts or recorded off-road time. These are not human laps or collision validation.
- Fitted GLB: 9,887,188 bytes, 273,903 vertices, 36 draw surfaces, still **164,267 triangles** vs Sakura 20,471 and Hayate 18,300. No additional triangle decimation during fitting. The Khronos glTF validator reported no issues on the adapted input. Eight distinct albedo images (3,407,888 base pixels) serve 21 surfaces. Mipmapped RGB8 software readback: **13,631,544 bytes** (~13 MiB); full RGBA8 would be ~17.3 MiB. Neither is a measurement of phone VRAM.
- Hiding just `Visuals` in the matched shot changed 224 visible draws to 187 and 80 shadow draws to 75. Incremental work in that view: **37 visible draws / 163,235 triangles**, plus **5 shadow draws / 7,760 triangles**. The previous detailed shadow meshes cost 98,796 incremental shadow triangles. This saves shadow work, not the roughly 8× stock visible geometry. If device testing is slow, profile first; consider a lower-detail racing mesh, keeping the full model for the garage.

## What was checked in the Android package

[Encrypted export `48946005163`](https://github.com/Rishidev-20thcenturey/Game-development-3rd-party-/actions/runs/48946005163) is the owner test, not a GitHub Release. It checks the signature, 16 KiB ZIP alignment, app ID, version, label, ABI and permissions; the map, props, driver, three car entries, Ghost materials, five thumbnails and notices; and absence of the review certificate, original GLB and Ghost test drivers. A byte comparison after decrypting and extracting the archive checks it against the signed APK on the runner. The download has one-day retention. Earlier attempts used other throwaway keys; do not mix them up or try to install one over another.

The eight packaged model textures are WebP-encoded RGB8 mip chains (5 × 512², 2 × 1024², 1 × 4²). Their CTEX payloads total 1,496,774 bytes before ZIP compression. That is the disk representation; they are **not** ETC2/ASTC GPU blocks.


The delivered APK SHA-256 is `86da01043d3115f747eed296652662cf9335ce58259fcfd5916db1a01f454b8f`. On an Android 14 emulator with ARM translation it installed and showed a Godot splash, then a dark screen; the title did not appear in 260 seconds. Earlier and later Vulkan emulator attempts reported presentation error 5. A separate x86_64 GLES diagnostic failed shader uniform limits. Neither the Android garage nor gameplay was verified, and no physical phone was tested. The successful Linux captures are not Android captures. See the handover for run links and limitations.
