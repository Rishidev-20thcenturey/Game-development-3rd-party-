# S3 — full-game integration in progress

**Direction correction:** the owner rejected the standalone map and wants a proper third stage in the existing game, comparable to Hanami and Momiji. The old standalone prototype and its image are not an accepted design and must not be presented as the completed S3. Preserve both existing stages, the full game UI, all cars including Ghost, and the original game's handling. S3 needs its own local twilight snow environment and a route, using the supplied props and existing world assets. It must be selectable in the full game; design a connection from Momiji as well. No release is authorized.

## Experimental integrated world

The opt-in compiler work in `world/` now builds a connected S3 loop and
Momiji branch inside the full game's map pack, with local twilight, snow terrain,
owner props and an early Free Roam stage card. It is still incomplete and has
not been visually approved or tested on a phone. See `INTEGRATION_NOTES.md`
for build instructions, checks and limitations. No APK or release is authorized.

## Full-game foundation (13 December 2026)

The Ghost installer now accepts an opt-in `--prepared-base` to add Ghost to a fresh `prepare.py` project **without** the global winter overlay. This leaves the original S1/S2 map pack, shaders, atmosphere, vehicle scripts and stock models byte-identical. It uses the isolated test package `com.rishidev.hanamidrifts3fulltest`; it does not add a stage or export a build. [Run 49047714354](https://github.com/Rishidev-20thcenturey/Game-development-3rd-party-/actions/runs/49047714354) verified Ghost and stock-car selection/materials, and ran clean headless Sakura laps on Hanami (112.82 s) and Momiji (99.55 s). The real `scenes/main.tscn` remains the main scene. These checks are a foundation, **not** a completed S3 or a visual or phone test.

Remaining work includes campaign/liaison flow, validated time trial and race support, local seasonal rendering, performance and real in-game visual checks. Preserve Ghost, not just Sakura. Avoid modifying global season shaders and avoid replacing the two original stages. Re-run the old winter-Ghost checks as a regression when changing the shared installer.

## Rejected standalone prototype (historical only)

**Work in progress, not a completed or phone-tested stage.** This is a distinct open mountain road, not a snow filter on Hanami or Momiji. The first build script creates coarse snow terrain, a road and a twilight sky, and places the owner’s six uploaded props. The existing stages and release export remain untouched. There is no campaign connection, stage selection, production timing, mobile touch UI or barriers yet. The standalone keyboard preview includes a simple ordered-checkpoint timer, not the finished game UI. The terrain has approximate edges and the route needs extensive collision and driving validation.

## Run the separate desktop prototype

On a disposable copy of the upstream project pinned in `../build.env`, first run `python3 ../prepare.py <scratch-project>` from this folder, then `python3 install.py <scratch-project>`. Import with Godot 4.7.2, then launch:

```sh
godot --path <scratch-project> --editor --import
godot --path <scratch-project> -s res://s3/preview.gd
```

This launches a standalone test using the existing Sakura car and keyboard/gamepad actions. It is not the shipped game screen or an Android build. The isolated scene has been run in Godot 4.7.2 on Linux software rendering. The keyboard preview script parses, but has not been exercised by a human; errors and visual shortcomings remain. Do not use against a live project. Restart with a fresh scratch project instead of installing twice.

## Assets and route

The six source GLBs were provided by the owner in repository main commit `6a36e262858b803d0c0af827d8f5b4ddde504e6e`. They are kept together under `assets/`; the lantern includes a separate `Lantern | warm light opening` material. The snowman is scaled down in this blockout. This is a geometry-and-lighting starting point: a soft emissive material and local warm light are used on the village lantern. The capture shows the village, guide posts and sparse snowfall, but the terrain and dressing are early blockout quality.

`blockout.py` generates `s3_road_blockout.glb` and `s3_route_concept.svg` from the 3.78 km road design. `route.json` contains its sampled points for the development world. The GLB is a road-only modelling reference, not the runtime mesh. These are concept files; no playable-route completion is implied. Run `python3 -m unittest -v` here to check the route and GLB container.

## Validation so far (12 December 2026)

[Run 49002195470](https://github.com/Rishidev-20thcenturey/Game-development-3rd-party-/actions/runs/49002195470) imported the isolated scene in Godot, checked road collision at 50 sampled positions, and kept the Sakura resting at the start for 120 physics ticks. A separate headless analog bot reached 3,757.7 m of the 3,777.6 m line in 261.2 simulated seconds, with a reported maximum lateral error of 0.3 m. This is not a human drive, a checkpoint/UI test, a collision audit, or a phone performance test. Three stationary Linux software-rendered frames were inspected; they show a basic blue snow landscape and props, not the quality of a finished map.

## Next steps before a real stage

- Improve the coarse terrain, lighting, forest density, distant winter scenery and prop placement. Inspect the whole route and add collision-enabled guardrails and road landmarks; present guide posts are visual only.
- Validate all prop placements and road collision, surface tags, spawn, recoveries, corners, performance and driveability using the actual cars. Build checkpoints, finish, timing, AI and a proper route definition.
- Integrate a local winter environment into a distinct selectable S3 and design a liaison from Momiji without altering the original two stages. Test UI, saves and mobile touch.
- Profile and test on a physical phone, then seek approval before any release. No live store changes are authorized by this prototype.

## Separate Android owner test — 13 December 2026

[Run 49046356547](https://github.com/Rishidev-20thcenturey/Game-development-3rd-party-/actions/runs/49046356547) built **Hanami S3 Test** (`com.rishidev.hanamidrifts3test`), ARM64, using the temporary test signing key. The encrypted artifact expires 14 December 2026 00:34:58 UTC. The test opens straight into the standalone S3 prototype with the Sakura car and includes left, right, brake, gas and reset buttons. It is not a build of the full game: there is no stage selector, Ghost, campaign link or paid-game data in this test. It cannot replace or update the live app. Do not publish the APK.

The CI runner verified the APK signature, 16 KiB ZIP alignment, app identity, ABI, inclusion of the S3 scene and six props, and decrypted-archive byte equality. APK SHA-256: `da711f515801d02f0df636fd4bc243a128a5fc524e07f1fed1a18ee0e8cb72ee`. The S3 standalone scene was started headlessly; [run 49046577947](https://github.com/Rishidev-20thcenturey/Game-development-3rd-party-/actions/runs/49046577947) sent simultaneous synthetic steering and throttle touches to the same mobile scene and verified release, plus the earlier simulated bot drive. None of those checks is an Android phone, human drive, performance or full game test. The public certificate and one-off build workflow used to transfer this test are retired. Never commit passwords or private keys.
