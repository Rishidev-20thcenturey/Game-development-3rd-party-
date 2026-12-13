# Hanami Drift — next-chat handoff: build the real S3 snow map

**Owner's request:** Make a proper, beautiful third-stage snow map **inside the existing Hanami Drift game**, with the quality, detail and driving experience of S1 Hanami Pass and S2 Momiji Valley. Use the owner's snow props and suitable existing game meshes. Keep the full game, normal UI, touch controls and all existing cars, including the repaired BMW M4 Ghost. S3 should have a selectable stage and a connection from the existing world/Momiji, with its own darker twilight / early-night atmosphere, soft muted snow and warm lantern light. Do not simply recolour Hanami or make another standalone demo.

## Read this first: the trust issue

We misunderstood the owner twice. First we built a sparse standalone S3 prototype with a plain blue landscape. Then, after the owner asked to build it, we supplied an Android APK that opened directly into that prototype with Sakura, rather than the full game. The owner **explicitly rejected the preview and standalone approach** and was upset. It was not what they asked for. Do not present it, its APK, or its images as the new S3 or as a finished result. Do not say S3 is done or claim that a bot lap or a green CI badge means it is visually acceptable. Rebuild the experience using the actual game and inspect actual in-game frames before presenting it. Communicate progress accurately and don't make the owner repeat this correction.

## Current state and what has actually been completed

- As of the handoff, branch `arena/3436da35-game-development-3rd-party` is at `91e3afd99045dfe61604f24e1a3b2ba25a7fc0af` (check `git status`, the current branch and log before acting; a new session may have a different branch). The work is committed and pushed. Do not reset, switch branches or merge unrelated history to recover files.
- **There is currently no proper S3 map in the full game.** No S3 stage card, genuine full-game race/session route, Momiji liaison, or accepted S3 environment has been built. Do not deliver the standalone `com.rishidev.hanamidrifts3test` app again.
- Foundation: `games/sakura-rally/ghost/install.py` supports `--prepared-base`, installing Ghost into a fresh `prepare.py` project **without** globally applying the old winter overlay. It uses the distinct test ID `com.rishidev.hanamidrifts3fulltest`, preserving the original `scenes/main.tscn`. This is not an S3 build.
- `games/sakura-rally/s3/full_game_checks.sh` and [full-game check 49047714354](https://github.com/Rishidev-20thcenturey/Game-development-3rd-party-/actions/runs/49047714354) verified the original map pack, terrain/road/backdrop shaders, atmosphere, vehicle scripts, stock models/scenes stayed byte-identical. The Ghost/stock car probe passed; headless Sakura bot laps finished on Hanami in 112.82 s and Momiji in 99.55 s, both with zero impacts/resets. [Ghost winter regression 49047714292](https://github.com/Rishidev-20thcenturey/Game-development-3rd-party-/actions/runs/49047714292) also passed. These are preservation checks, not S3, a visual acceptance or a human test.
- The old `games/sakura-rally/s3/` standalone scripts, road, concept, tests and README history are **rejected experimental work**, not an accepted map design. They can be examined for lessons; don't use their appearance or the S3-only APK as the requested deliverable. Avoid unnecessarily removing existing work without a reason.

## Owner's meshes

The owner made and uploaded improved versions of all six models; they are in `games/sakura-rally/s3/assets/` and came from repository main commit `6a36e262858b803d0c0af827d8f5b4ddde504e6e`:

- `mountain_house.glb` — low-poly Japanese mountain house with snow roof and windows.
- `pine_broad.glb` and `pine_tall.glb` — two snow-covered pine shapes.
- `stone_lantern.glb` — stone lantern with snow cap and a separate material named `Lantern | warm light opening`; use a restrained warm glow.
- `wooden_signboard.glb` — blank sign for stage/direction text.
- `snowman.glb` — existing snowman the owner also supplied.

Use the actual GLBs, inspect their import, bounds, materials, orientation, scale, grounding and instance/collision performance. The snowman is larger than a person in its exported dimensions; size it appropriately in context rather than changing the source blindly. Reuse them thoughtfully as a village/forest/roadside vocabulary, not as a few isolated props on an empty plain. Use existing game scenery, landscape, roads, signs, barriers, foliage, crowd and landmarks as appropriate. Check licence/rights before any eventual public release; the owner supplied these S3 models, but other game assets and brands still require their own review.

## Artistic and gameplay requirements

- A genuinely distinct new snow stage, with composed terrain, believable mountain scenery, snowy vegetation, meaningful landmarks, villages/structures, road dressing and suitable barriers; aim for the visual richness and readability of the existing two stages. Don't just repeat the rejected basic ribbon/flat landscape.
- Twilight / early-night mood: not a bright sunny white map. Cool blue-grey snow and sky, subdued sun, soft warm lanterns and readable road edges/corners. Snow should look like snow, not an over-dark blue empty field. Balance lighting on the actual Android renderer and varied displays.
- Preserve the original S1/S2 and their seasonal look. The old `winter/install.py` is a **global visual recolour** of Hanami; it is useful historical reference, not the correct S3 integration. Plan local snow/atmosphere transitions so S3 does not change S1/S2.
- Preserve real driving/vehicle physics, full stage-selection/menu flow, saves, stock cars and Ghost. The owner previously requested no race retuning or release FPS overlay. Provide a separately selectable S3 and design an actual connection/liaison from Momiji as requested. Do not claim a seamless world or completed campaign integration until implemented and tested.
- Implement/test road and terrain collision, guardrails, checkpoints/finish, session modes, AI route, recovery, mobile touch and appropriate asset placement. Establish time/medal targets from real data rather than inventing them. Test the complete full-game flow, not only a detached scene.
- Capture and inspect actual in-game images from multiple areas and angles, in context of the full game; distinguish staged captures, bot tests, Android emulators and real-phone results. Then make a private isolated full-game Android test for the owner; the user expected a usable build, not just source files. Real hardware/performance and owner visual approval are still required.

## Journey and Ghost context

1. Hanami Drift already has S1 Hanami (spring) and S2 Momiji (autumn) in one connected world. The earlier winter experiment simply changed Hanami's appearance; the owner then asked for a proper distinct S3.
2. The owner provided `bmw_m4_ghost_repaired.glb` on public main at `a30e73b`. In an earlier Android garage screenshot its wheels, grille and tyre materials appeared white. The problem was isolated to generic game material overrides dropping the source maps, not the texture pixels. The repair introduced Ghost-specific material handling, aligned the wheels/calipers and added useful garage inspection cameras, keeping Sakura chassis/physics and original cars intact. See `games/sakura-rally/ghost/README.md` and `NOTICE.md` for details, visual/geometry measurements, credits and limitations.
3. The user later shared an Android garage screenshot of the repaired Ghost and said “Amazing work.” That demonstrates a visible garage view was shared, **not** a verified long driving session, phone performance pass, or approval of S3. Previous emulator attempts had Vulkan/GLES presentation failures; do not represent those as real-phone failures or passes.
4. The owner made the snow props after being asked, shared a Blender screenshot and uploaded the GLBs. The owner explicitly requested dimmer, night-like winter light. Then the rejected standalone prototype and APK caused the correction above. The latest work only established a safe full-game base; no proper S3 has been integrated yet.

## Where to look / how the project is assembled

- `docs/HANDOVER.md` — overall state, prior Ghost work, store/release restrictions and other deferred work. **Correction:** its older Ghost section says no Android garage/phone test was completed; the owner subsequently shared an Android garage screenshot. Treat it as a single observed garage view, not a gameplay/performance test.
- `games/sakura-rally/s3/README.md` — corrected direction, full-game base and clearly labelled history of the rejected prototype. `s3/assets/` holds the six owner props. `s3/full_game_checks.sh` and `.github/workflows/s3-full-game-base.yml` test preservation; neither creates S3.
- `games/sakura-rally/ghost/README.md`, `NOTICE.md`, `install.py`, `fit_model.py`, `runtime/` — repaired Ghost, provenance, optional installers and shaders. Default Ghost installer expects the old winter test; `--prepared-base` is the new full-game foundation. Keep their behaviour separately tested.
- `games/sakura-rally/winter/README.md` and `install.py` — old opt-in, global winter look, **not** the new stage.
- `games/sakura-rally/build.env`, `prepare.py`, `mobile/`, `android/export_presets.cfg` — pinned upstream, Android/touch overlay and export configuration. Upstream is `SummerEngine/sakura-rally` pinned at `4c2da60c79922a2028752221225577f504aeca46`, Godot 4.7.2 stable. The repository contains an overlay, not the complete generated game checkout: prepare a fresh disposable upstream copy before modifying/testing it. Do not assume `/tmp` scratch files or old keys will exist in a new chat.
- In the prepared upstream, investigate `tools/mapgen/mapgen.py`, `tools/mapgen/maps/{world,hanami,momiji}.py`, `tools/mapgen/lib/`, `scripts/world/{map_world,track,atmosphere,sky_rig}.gd`, `scripts/autoload/game.gd`, `scripts/main.gd`, `scripts/ui/screens/time_attack_panel.gd`, and `assets/maps/world/{map.json,map.bin}`. These describe the actual map pack, routes, environment, stage catalogue and flow; respect existing S1/S2 invariants. Generated packs can be large: keep the repo's storage/ignore conventions and don't commit large generated output unnecessarily.
- `docs/STUDIO_PLAYBOOK.md`, `games/sakura-rally/docs/PROJECT_PLAN.md`, `games/sakura-rally/docs/PERFORMANCE.md`, `games/sakura-rally/README.md`, `games/sakura-rally/store/SHOT_REVIEW.md` — historical plans, production practices, performance and media notes. Older publishing or public-APK instructions may be stale; the restrictions below take precedence.

## Release and safety rules

- The paid game is already on itch.io: https://reyzora.itch.io/hanami-drift. Do not change its listing, files or live app, create a public GitHub release, merge into a publishing branch, or publish S3 without explicit owner approval.
- `.github/workflows/sakura-rally-android.yml` can upload plaintext APKs/create public releases on configured branches; **do not run it for this private test**. Inspect trigger and upload behaviour before integration. Use a separate app ID and secure, private transfer for owner-only tests. A throwaway signing key cannot update an earlier test signed with another key; if Android reports conflict, uninstall only the relevant old test app, losing its test saves—never ask the owner to uninstall the paid game.
- Don't store archive passwords, signing keys, private certificates, user reference screenshots or plaintext APKs in Git. Keep the owner informed of artifact expiry and what is or isn't verified. Ask before cancelling CI. Use free tools and preserve existing unrelated work.

## Immediate next steps

1. Inspect the current branch/status and the actual full-game base. Reproduce the full-game preservation checks without global winter. Read the world compiler and real S1/S2 systems before designing the S3 extension.
2. Implement a new stage and connection within that system, using the six GLBs plus appropriate existing assets and a locally controlled twilight/snow environment. Preserve the full game and Ghost throughout.
3. Make repeated real in-game visual inspections and correct composition, snow, lighting, props and road readability. Validate full-game selection and driving, both stock stages, Ghost, collision/checkpoints, bot, touch and performance. Label evidence accurately.
4. Only when the integrated full-game test is actually ready, produce a privately delivered Android build with install instructions and explicit test limitations; seek owner approval before release. Don't say the job is finished while these steps remain open.
