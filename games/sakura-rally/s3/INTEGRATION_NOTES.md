# S3 full-game integration — working notes

This is groundwork, **not a playable S3**. The old standalone prototype in this
folder was rejected; it is not the intended stage or a visual reference.

## Recovered foundation

The handoff and Ghost, winter, and S3 work were recovered from the previous S3
branch, without changing branches. `full_game_checks.sh` was run against the
pinned upstream with `--prepared-base`: the existing world pack, road/terrain
and backdrop shaders, atmosphere, stock vehicle scripts, car scenes and stock
models passed its byte checks. It keeps `scenes/main.tscn` and uses the isolated
`com.rishidev.hanamidrifts3fulltest` ID. This check does not validate rendering,
menu flow, driving, an Android build, or an S3 map. No APK was produced.

## Source assets: offline geometry audit

Run `python s3/audit_assets.py` from `games/sakura-rally` with numpy and trimesh
installed. Scene-space bounds are in metres (glTF convention); values include
node transforms. Triangle counts are per placed model, including mesh instances.
They are not measurements of Godot draw calls or GPU performance.

| Model | Size X × Y × Z (m) | Mesh instances | Triangles |
| --- | --- | ---: | ---: |
| Mountain house | 4.800 × 3.921 × 4.449 | 12 | 2,874 |
| Broad pine | 2.636 × 3.493 × 2.314 | 6 | 1,220 |
| Tall pine | 2.032 × 4.622 × 1.864 | 6 | 1,060 |
| Stone lantern | 0.820 × 1.670 × 0.820 | 6 | 1,012 |
| Signboard | 3.382 × 2.546 × 0.572 | 8 | 678 |
| Snowman | 2.928 × 3.871 × 1.772 | 6 | 35,712 |

All six have a scene-space bottom at y=0 in this audit. Test orientation,
materials, contact with slopes and scale in Godot before placing them. In
particular the snowman needs contextual downscaling and is expensive to scatter;
keep it sparse until a mobile budget is measured. Avoid a separate dynamic light
per lantern; evaluate restrained emissive surfaces and limited lights in context.

## Integration constraints found in the actual compiler

The generated `assets/maps/world/map.json` and `map.bin` are consumed by the
real `map_world.gd`. `tools/mapgen/maps/world.py` places Hanami and Momiji via
region frames, builds their loop roads and a forked liaison, and computes
regional seasonal blending; `mapgen.py` compiles the combined terrain, roads,
props, collision and route data. S3 therefore needs coordinated compiler and
runtime work, not a replacement main scene or global winter shader. Expanding
the world grid may increase memory and compilation cost: measure it before
choosing the extent. Preserve the original route definitions and validate their
appearance and drives after any combined-world rebuild; the byte-preservation
check above only applies to the untouched foundation, not a new world pack.

Next: design and implement a Momiji-to-S3 fork and distinct region in the world
compiler, add a local season/atmosphere transition and real stage/menu/session
integration, then inspect actual in-game frames and run full driving and mobile
checks. No finish times, visual approval, real-device performance or seamless
connection have been established yet.

## Native S3 road work

`world/snow_roads.py` now authors a distinct S3 loop and a Momiji-to-S3
liaison in the existing world coordinate system, using the pinned game's road
and tangent-fork builders. `world/check_roads.py <prepared-project>` runs a
geometry-only survey, including accidental crossings outside fork areas. Latest
local result: S3 loop 1,880.5 m, max grade 12.4%, min smoothed radius 68.3 m;
liaison 923.0 m, max grade 5.3%, min smoothed radius 30.5 m. Both native
junction finders locate their forks. This road source is **not yet plugged into
the world compiler** and these figures are not bot or driving results. Terrain,
actual generated junction aprons and collision, seasonal transition, dressing,
stage selection and session logic remain to be implemented and tested.
