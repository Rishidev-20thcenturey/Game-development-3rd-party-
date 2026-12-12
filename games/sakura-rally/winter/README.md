# Winter road experiment

This is a **visual pass over the existing Hanami world**, not a new route, an ice simulation or a store build. Terrain, road shoulders, the distant backdrop, some foliage, light, sky and seasonal particles change. The road geometry, tyre grip, cars and race tuning do not. Signs, some greenery and season labels still look like spring, and snow can be very bright.

On a **fresh disposable** copy of the upstream pinned in `../build.env`, run `../prepare.py <copy>` once, then `python3 install.py <copy>` from here. This changes the copy’s project name to **Hanami Winter Test** and both Android presets to `com.rishidev.hanamidriftwintertest`. Neither experiment is installed by the regular overlay. Never apply this on top of a release project.

- `winter_preview.gd` goes into the copy’s `mobile/ci` directory for staging a road still. The [earlier winter check](https://github.com/Rishidev-20thcenturey/Game-development-3rd-party-/actions/runs/48486183133) also ran a headless Sakura lap. A staged still and a bot lap are not a player test.
- The [Ghost evaluation](../ghost/README.md) adds a third car **only** when installed as a further step, and switches to a different test identity again. Its camera checks and controlled driving captures use the real Main scene. Neither test is permission to distribute a binary, update itch.io or change the original game.
