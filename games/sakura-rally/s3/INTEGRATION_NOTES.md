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

## Integrated experimental compiler (current branch)

`world/install_compiler.py` applies an **opt-in** S3 extension to a fresh
prepared upstream + `ghost/install.py --prepared-base` project. It does not
modify the original checkout or produce a release. Run the upstream
`tools/mapgen/mapgen.py` afterwards with numpy and Pillow. The generated world
contains the S3 loop, a drivable branch with two native junction aprons and
barrier gates, snow-coloured terrain and mountains, six owner-prop types,
corner markers/rails, a locally blended twilight look and an experimental
Free Roam-only stage card. The generated world pack is deliberately not checked
in. The card is not offered for race/time trial while medal targets, race AI,
barrier behaviour and timing have not been validated. This does **not** yet add
an S3 campaign leg or a timed Momiji-to-S3 liaison route.

Local compiler run produced 6 snow checkpoints, four houses, seven lanterns,
two signs, one snowman and 2,034 pine instances; the corridor survey reported
zero rigid obstacles in its measured road corridors. The resulting map is
63.6 MB binary plus 2.7 MB JSON. These are build statistics, not mobile
performance results. The generated pack and terrain are changed for the whole
world, so the earlier byte-identity foundation check is not a regression test
of this new world. Check S1/S2 in the rebuilt game as well as S3.

The first Godot headless CI check on the integrated pack passed Ghost's probe
and completed bot laps on all three loop routes. This checks compilation and
basic physics only; it is not visual approval, a human lap, full menu/touch
coverage or Android hardware validation. The twilight blend currently uses a
position approximation while the legacy three-channel shader grid treats
winter as autumn; snow particles and winter-specific road shading are not yet
implemented. Foliage batches and the owner's multi-part GLBs need mobile
profiling. Completion and private Android delivery remain pending.

A first staged software-Vulkan view in the real MapWorld was inspected: the
mountains and snow road are present, but the opening village was too sparse and
the stock pink checkpoint arch was out of place. The next iteration adds a
more continuous village and hand-composed roadside pines/lanterns and omits
that S3-only arch. These changes still need fresh in-game visual review; they
are not a claim of finished art or owner approval.

Four staged software-rendered views from CI run 49051721465 were inspected.
They show the actual full-game world and Sakura, but not the full UI or a human
lap. The village and hills are visible; the road margins remain too open and
the scene reads brighter than the requested early-night mood. A subsequent
unreviewed iteration increases near-road forest and softens the twilight light.
The increased foliage must be profiled on mobile; neither iteration should be
represented as an approved or finished map.

CI run 49052086866 tested the denser-forest iteration: the headless Sakura bot
finished Hanami (112.82 s), Momiji (99.55 s) and S3 (48.34 s), each reporting
zero impacts or resets. Four staged, low-resolution software-Vulkan views were
inspected: roadside trees are denser and the colours cooler, but the village,
landmarks, winter effects and lighting still need more work. These are staged
views, not UI, touch, real-device or driving approval. The 48.34 s bot result is
not a medal target. The test does not cover the Momiji branch as a campaign leg.
