# S3 snow mountain — separate development prototype

**Work in progress, not a completed or phone-tested stage.** This is a distinct open mountain road, not a snow filter on Hanami or Momiji. The first build script creates coarse snow terrain, a road and a twilight sky, and places the owner’s six uploaded props. The existing stages and release export remain untouched. There is no campaign connection, stage selection, finish logic, AI, mobile touch UI or barriers yet. The terrain has approximate edges and the route needs extensive collision and driving validation.

## Run the separate desktop prototype

On a disposable copy of the upstream project pinned in `../build.env`, first run `python3 ../prepare.py <scratch-project>` from this folder, then `python3 install.py <scratch-project>`. Import with Godot 4.7.2, then launch:

```sh
godot --path <scratch-project> --editor --import
godot --path <scratch-project> -s res://s3/preview.gd
```

This launches a standalone test using the existing Sakura car and keyboard/gamepad actions. It is not the shipped game screen or an Android build. This first version has not yet been run in Godot; errors and visual shortcomings may remain. Do not use against a live project. Restart with a fresh scratch project instead of installing twice.

## Assets and route

The six source GLBs were provided by the owner in repository main commit `6a36e262858b803d0c0af827d8f5b4ddde504e6e`. They are kept together under `assets/`; the lantern includes a separate `Lantern | warm light opening` material. The snowman is scaled down in this blockout. This is a geometry-and-lighting starting point: a soft emissive material and local warm light are attempted for the village lantern, but neither has been visually verified.

`blockout.py` generates `s3_road_blockout.glb` and `s3_route_concept.svg` from the 3.78 km road design. `route.json` contains its sampled points for the development world. The GLB is a road-only modelling reference, not the runtime mesh. These are concept files; no playable-route completion is implied. Run `python3 -m unittest -v` here to check the route and GLB container.

## Next steps before a real stage

- Run the build in Godot, inspect actual road and model frames and fix terrain seams, lighting and placement. Tune lantern emission and add distant winter scenery, snow particles, guardrails and road landmarks.
- Validate all prop placements and road collision, surface tags, spawn, recoveries, corners, performance and driveability using the actual cars. Build checkpoints, finish, timing, AI and a proper route definition.
- Integrate a local winter environment into a distinct selectable S3 and design a liaison from Momiji without altering the original two stages. Test UI, saves and mobile touch.
- Profile and test on a physical phone, then seek approval before any release. No live store changes are authorized by this prototype.
