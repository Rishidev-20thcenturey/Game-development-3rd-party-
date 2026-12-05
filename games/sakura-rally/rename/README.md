# Name on the 3D models

Upstream Sakura Rally has its name as real geometry on four models. This build is published as
**HANAMI DRIFT**, so `rename_models.py` re-letters them. It cuts out the old letters and puts the new
name in the same spot: same line centre, cap height (within 4%), extrusion depth, reading side and
vertex colours. The letters are made from Dela Gothic One (OFL, the game's own title font).

| model | old | new |
|---|---|---|
| `props/banner_fence.glb` (crowd fences along the stages) | SAKURA RALLY | HANAMI DRIFT |
| `props/start_arch.glb` (both faces) | SAKURA RALLY | HANAMI DRIFT |
| `props/garage_workshop.glb` (sign + banner) | SAKURA RALLY WORKS / SAKURA RALLY | HANAMI DRIFT WORKS / HANAMI DRIFT |
| `car/rally_car.glb` (windscreen strip decal) | SAKURA RALLY | HANAMI DRIFT |

Everything else in those files is unchanged byte for byte: other primitives, nodes and materials.
All four pass the Khronos glTF validator with no errors or warnings. The car is still called
"Sakura" (the car's name, not the game's).

`prepare.py` copies `models/` over the upstream files, after checking each upstream file's
SHA-256 against `models/manifest.json`. To regenerate (needs `numpy fonttools mapbox-earcut`):

    python3 rename_models.py <upstream checkout> models --preview /tmp/preview

The on-screen name (title, loading screen, campaign ending, app label) is patched in
`prepare.py` (`NAME_PATCHES`).
