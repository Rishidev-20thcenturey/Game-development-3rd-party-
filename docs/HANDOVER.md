# HANDOVER — Game-development-3rd-party

Last updated: after the itch.io launch and Twelve Fate evaluation request.

Read this first. It is the quick index; the details live in the linked files.

## Studio mission and current priorities

- The owner wants to find, customize and publish **as many suitable games as practical**
  from the [game catalogue](https://github.com/Rishidev-20thcenturey/awesome-opus-5.5-games)
  on storefronts such as itch.io and eventually Google Play. Prefer MIT, Apache 2.0,
  or other licences permitting modification and commercial redistribution. Check
  each game's code, story, graphics, audio, fonts, trademarks and third-party terms;
  retain required notices. A public repo alone is not a licence. Quality, meaningful
  improvements and store rules matter; do not imply blanket rights over assets.
- **Winter arc first step: original SUV prototype.** At the owner's request an
  opt-in fictional compact SUV named Komorebi is under development in
  `games/sakura-rally/suv/`. [Prototype image](https://github.com/Rishidev-20thcenturey/Game-development-3rd-party-/raw/refs/heads/arena/33a238f7-game-development-3rd-party/games/sakura-rally/suv/suv_preview.png)
  is an isolated Godot render, not gameplay. [CI run 48474237702](https://github.com/Rishidev-20thcenturey/Game-development-3rd-party-/actions/runs/48474237702)
  initially passed catalogue, scene-load and wheel-pivot checks. The owner approved
  the concept direction and asked for a finished car exceeding the originals. The
  current model is still visibly low-poly and not yet at that quality. Latest
  [test run 48476365596](https://github.com/Rishidev-20thcenturey/Game-development-3rd-party-/actions/runs/48476365596)
  passed selecting the SUV, loading the model, livery/light binding, and headless
  straight-line acceleration on a flat surface. It has its own experimental hull,
  mass and suspension settings, but uses Sakura's drivetrain and wheel geometry;
  stats and tuning are provisional. Visual refinement, in-game rendering, cornering,
  collision, races, phone gameplay and comparison with the original cars remain.
  The experiment is not in live builds: `suv/install.py` is opt-in on a fresh
  prepared upstream tree. No Mazda names, logos, or copied meshes are used; do not
  claim real-vehicle design rights are cleared.
- **Twelve Fate is an evaluation candidate, not an approved release.** The owner
  asked for a mobile test APK to see what is inside before deciding whether to
  publish. [Source](https://github.com/windy341524-glitch/twelve-fate-cocos),
  inspected at `f97bb71aa326e52d347151bb1c683c623e9b18ad`, declares MIT for the
  project; asset provenance remains unverified. Cocos Creator 3.8.8, TypeScript,
  Chinese text, early-stage WeChat mini-game. No APK has been built or tested;
  no upstream release was found. The sandbox lacks the Cocos editor. A test-only
  Cocos/Android workflow run `48348533460` was cancelled before producing an APK: https://github.com/Rishidev-20thcenturey/Game-development-3rd-party-/actions/runs/48348533460
  Check the run and logs; do not claim success or publish without owner approval
  and rights checks. A successful Actions artifact may require GitHub login.
- The earlier order launch → winter update → next game concerned the **Google Play
  production plan**. It does not block the owner's newly requested evaluation of
  Twelve Fate; winter remains gated on launch and explicit owner GO.

## Where things stand

- **Hanami Drift is already live on itch.io**: https://reyzora.itch.io/hanami-drift,
  paid **$4.99**. Windows, Android, macOS and Linux files were directly uploaded
  behind the paywall. The temporary `hanami-drift-v1.0.0` GitHub release was
  deleted after upload; never restore public paid binaries or use them as itch
  External files. See `games/sakura-rally/store/ITCH_IO_LISTING.md`.
- Storefront uses actual gameplay banner, AI-generated cherry-flower background,
  and the YouTube video https://youtu.be/WTkEPA7gCPo. Images/video centering was
  paused; announcement blog publication is unconfirmed. Reddit promotion was
  posted; whether upstream attribution was added to that post is unconfirmed.
- **Desktop test evidence:** [CI run 48464596027](https://github.com/Rishidev-20thcenturey/Game-development-3rd-party-/actions/runs/48464596027)
  rebuilt using upstream and port inputs from the original desktop release and
  passed headless startup on Windows 2022 x86-64, Ubuntu x86-64, and macOS 15
  Intel. No paid binaries were uploaded. This is not a graphical/gameplay test,
  and the rebuilt files are not the exact itch.io uploads. macOS Apple Silicon,
  Gatekeeper/notarization, graphics, sound, inputs and hardware compatibility
  remain unverified. Obtain the actual ZIPs privately for checksums and test them
  on real devices before claiming full compatibility. macOS export has signing
  disabled, so Gatekeeper may block it.
- **Google Play is not yet launched.** The owner has already researched its account
  and payment requirements; don't suggest repeating that research. Their updated PAN,
  bank account and debit card are pending, and the partner's card was also a blocker.
  Verify current requirements only when relevant, and don't assume a date.

- **Reel FINAL + published** — `hanami-drift-reel` Release, "Hanami Drift — vertical reel (9:16) — FINAL".
  51.60 s, 12 shots, ~131 MB, −14 LUFS, Instagram/YouTube cut. Chase/alongside "cars bumping"
  footage (11–16 s) was deleted at the owner's verdict; race = pack drone (4.60 s) → slow-mo
  gantry charge (8.37 s) → haybale drift (11.07 s). Owner locked it ("That's it complete",
  "Good work"). Do not re-add or re-film that block.
- **Car status (16:9) FINAL + published** — `hanami-drift-car-status` Release (round 6, commits
  `41c28ca` / `1609906`). 27.70 s (48 beats @ 103.999 BPM, 1920×1080), 5 shots: `car_flyover`
  (0.00–8.07 s, village & shrine sweep) → `car_tire` (8.07–10.97 s, slow-mo rear wheel) →
  `car_torii` (10.97–14.43 s, valley curve & sakura grove aerial) → `car_orbit` (14.43–18.47 s,
  360° orbit) → `car_drift` (18.47–27.70 s, slow-mo hay-bale hairpin pass). Both
  `hanami_drift_car_status.mp4` (71.4 MB, drive theme +4.1 dB + SFX −14 LUFS) and
  `hanami_drift_car_status_nomusic.mp4` (71.6 MB, SFX only) are uploaded to the Release; preview
  + contact sheets at `games/sakura-rally/store/deliverables/car_status/`. Locked by owner
  ("The is unexpectedly very amazing i can't want more than this").
- **Game v1.0.0** — paid files on itch.io (temporary GitHub release deleted), package `com.rishidev.hanamidrift`, Godot
  4.7.2-stable, arm64-v8a, Android 7.0+, VIBRATE only (no internet). Installed and working on the
  owner's phone. Build env: `games/sakura-rally/build.env` (upstream `SummerEngine/sakura-rally`
  @ `4c2da60c`, MIT, © 2026 Summer Engine — keep that notice, LICENSE, OFL font licences).
  Music rights remain an unresolved commercial-use check; see `THIRD_PARTY_NOTICES.md`.
- **Not done yet:** Hanami Drift has **not** been published on Google Play. Phase 1 = launch.
  Phase 2 = winter update. Production order: launch → winter → next release;
  Twelve Fate evaluation is allowed now at the owner’s request.

## Key documents

- `docs/STUDIO_PLAYBOOK.md` — studio-wide rules for publishing MIT-licensed games on Play
  (licence check, Play spam policy, pipeline, per-account + per-game checklists).
- `games/sakura-rally/docs/PROJECT_PLAN.md` — owner's brief: Phase 1 (launch) / Phase 2 (winter).
- `games/sakura-rally/store/SHOT_REVIEW.md` — per-scene audit + owner verdicts for the reel.
- `games/sakura-rally/store/deliverables/reel/cut.log` — final reel cut log (shot map, beats).
- `games/sakura-rally/README.md` — build/export/sign details.
- Studio hub for future games: https://github.com/Rishidev-20thcenturey/awesome-opus-5.5-games

## Phase 1 — launch (owner is doing Play Console setup; agent prepares files, owner clicks)

Step 1 is the **AAB + signing plan** (explained to the owner; not implemented yet):

- New `Android AAB (Play)` Godot export preset: same app, `gradle_build/use_gradle_build=true`,
  `export_format=1` (AAB). Install the Android build template in CI. Play requires AAB.
- New **upload key** (RSA-3072) separate from the APK preview key; secrets
  `HANAMI_UPLOAD_KEYSTORE_BASE64` / `HANAMI_UPLOAD_KEYSTORE_PASSWORD` / `HANAMI_UPLOAD_KEYSTORE_ALIAS`
  (+ key password); never committed; owner keeps an offline backup; enroll **Play App Signing**.
- Check Play's current target API level at publish time and bump if needed (as of late 2026
  likely API 36; Godot template values get printed in CI).
- `versionCode` bumps every upload (`build.env`); versionName stays 1.0.0.
- New manual-dispatch workflow uploads the AAB as an Actions artifact only — **never** to a
  GitHub Release. Paid game binaries must not be exposed via public release links.

Owner answers still pending before implementation: (a) generate keystore in sandbox vs owner
generates it; (b) artifact-only confirmed; (c) first upload versionCode 1; (d) Play Console
target-API number; (e) 12 testers for the closed test (14 days, then production review).

Store listing assets already done: name "Hanami Drift", screenshots 01–05 (`store/deliverables/screenshots/`),
20 s preview video (Release `hanami-drift-media`, unlisted YouTube). TODO: short (≤80) + full
(≤4000) descriptions, 512×512 icon, 1024×500 feature graphic (a 512 icon exists at
`games/sakura-rally/android/icons/play_store_512.png` — needs reuse/decision), privacy-policy URL
(GitHub Pages, "no data collected" — verify against the build: VIBRATE only, no internet), Data
safety form, content rating, 13+ audience, Play pricing previously proposed at $2.99 (launch $1.99), still pending owner
confirmation. This is separate from the existing itch.io price of $4.99.

## Phase 2 — winter arc (only after launch; only when owner says GO)

Snow version of a map (spring → autumn → winter), rain + wet roads, props (torii, stone
lanterns, shrine, vending machines, wooden bridge, festival stalls), more rivals with
personalities, new routes. Instagram reel cut for Sia "Snowman" — the song goes in Instagram
only, never in the game or the Play video. After the update, marketing focuses on the winter map.
Later ideas: drift-score mode, ghost racing, daily challenge, photo mode, liveries.
Winter ~ mid-Jan, after a late-Dec launch.

## Hard rules (owner)

- Don't change race tuning or performance; no FPS meter in releases; free tools only.
- Videos/reels go to GitHub Releases, never into git.
- Ask before cancelling CI runs. Evidence/frames over claims; per-scene audits; publish ≠ approval;
  lock only on explicit owner approval.
- Keep replies short and plain.
- Second map is Momiji Valley.
- The bumping chase footage is rejected — never re-add it.

## Gotchas / environment

- **This sandbox's repo checkout can silently revert to the branch base.** Always
  check `git status`, fetch the current branch, compare history and fast-forward only
  when safe. Never discard uncommitted work with `reset --hard`. The workspace path
  is `Game-development-3rd-party-` (trailing dash).
- `gh`/`git` work; GitHub secrets are **not** readable (403) — don't try to enumerate them.
- `prepare.py` is **not re-runnable**; CI fetches upstream fresh and applies it.
- Export presets: `gradle_build/use_gradle_build=false` currently (APK); the AAB preset must be added.
- Current signing: `SAKURA_KEYSTORE_BASE64`/`SAKURA_KEYSTORE_PASSWORD`/`SAKURA_KEY_ALIAS` secrets
  if set, else a preview key in the Actions cache (7-day expiry).
- Workflow `.github/workflows/sakura-rally-android.yml` triggers on `games/sakura-rally/**`
  (docs/** and store/** excluded); `[skip ci]` on docs commits.
- The Android CI historically published APKs to a public GitHub Release. Review and
  change its publishing behavior before running it for a paid build; docs-only pushes
  do not rebuild.
- Play App Signing: Google holds the app-signing key; the upload key only proves identity —
  losing the upload key is recoverable (reset via Play Console), losing the app-signing key is not.
- Identity: model details are not for the repo or chat; keep docs factual only.

## Branch handling

Use the current session's branch and status as given by the environment; older branch
notes may be stale. Do not switch branches or overwrite uncommitted work.

### SUV road comparison (experimental, 2026-12-05)
The opt-in Blender-derived model now exports and passes the Godot prototype probe. CI run 48478279621 drove the actual Hanami route using the same upstream analog autopilot at fixed physics rate: Sakura 112.82 s, Hayate 118.29 s, Komorebi SUV 114.42 s; all finished with 0 resets, impacts, or recorded off-road time. Top speeds respectively 179, 160, 173 km/h. These are automated single-run simulations, not player handling, visual quality, mobile performance, or safety validation. The new model's wheel detail is improved, but the front and silhouette still look blocky compared with the approved concept; don't claim 60% completion or superiority. Studio render is not in-game road footage. Collision and tuning remain provisional; validate animation, braking, livery, human driving and Android on-device before release. No live store update was made. The builder uses the upstream MIT car kit/helpers at pinned commit; standalone bpy needs the guarded post-export exit due to teardown failure. CI stores generated model and preview on this branch only.

User rejected the boxy SUV as not matching the 2026 CX-5 reference. Revision at 309eea6 extends the rear cabin, narrows/rounds the nose, changes the grille to a tapered shield, darkens wheels and adds lower cladding. Run 48479244992 passed the same garage and automated Hanami road checks. The revised studio render remains visibly angular and lacks the reference's sculpted fenders, sloping side glass, detailed lamps and bumper; it is still not an acceptable likeness. Further modeling is needed; do not present this as the requested finished car or publish it.

SUV revision d743bf5 / multi-view bd56107: raked windscreen/rear cabin and projected wheel-arch cladding; four actual Godot studio views saved. CI run 48482695280 passed the integration smoke and automated Hanami lap (SUV 114.42 s, no resets or impacts). Inspection of side and rear confirms the mesh is still too slab-sided, rear lights/hatch too simplistic, arch trim looks detached and roof profile isn't close enough to the supplied CX-5 photo. Studio view is frozen, not evidence of wheel grounding. Keep opt-in; no visual acceptance, mobile playtest or publication.

SUV b37c737: replaced old sports-car-derived body cross sections with independently defined, denser rounded sections; rebuilt cabin loft with shell-conforming base, tapered roof and additional side-window divisions. CI 48483590450 passed garage probe, automated Hanami lap and four studio renders. Visual inspection: still recognizably a simple low-poly wagon rather than an accurate CX-5; roof bars float above roof, rear is rudimentary, side panels are flat and wheel arch trim is incomplete. Do not claim a likeness, a production-ready model, a phone playtest or permission to publish. Simulation lap alone does not assess visual quality or player handling.

### Winter road experiment (2026-12-05)
User requested Winter Arc. Built opt-in visual winter pass for existing Hanami world at `games/sakura-rally/winter/`, not a new route or live build. Separate CI run 48486183133 imported and rendered actual road and ran upstream analog Sakura lap: 112.82 s, 0 impacts/resets/off-road. Car physics and road geometry unchanged; no ice physics. Image `winter_road.png` shows snowy terrain, white foliage and cool lighting; visual pass is incomplete (overexposed white canopies, spring signage/green foliage, some particle artifacts at start). No human or phone playtest, mobile FPS, ice handling, new layout, build distribution or publishing. Preview script captures staged stills, not video or proof of graphical playability. Preserve existing release isolation.

### Private winter Android test
Run 48487798843 produced and cryptographically verified a separately signed ARM64 Android winter test APK with unique package ID `com.rishidev.hanamidriftwintertest`. It uses the opt-in visual winter pass; no ice physics, no human/device test yet, and it is not the live store build. The plain APK was not published. An AES-encrypted 7z archive only was uploaded to GitHub Actions with one-day retention (artifact 16373841242); its password was supplied privately in the conversation, not committed. One-off public certificate and session-specific workflow were removed after successful build. The test signing key was temporary; future builds need a stable key to update this test app. It may install alongside the paid app, but compatibility is not proven on the user's phone.

### Ghost car private winter test
User uploaded `bmw_m4_ghost_repaired.glb` to the public repository's **main** branch (commit a30e73b167aa535aef4a75fde1d4c77af16dda1a); do not assume it is private. The 17.7 MB GLB contains 164,267 triangles and metadata attributing its source as “BMW M4 Competition M Package” by SRT Performance, CC BY 4.0; further rights verification and attribution are needed and BMW branding remains. User authorized private testing only. `games/sakura-rally/ghost/install.py` makes an opt-in GLB adaptation, names four original wheel pivots, rotates/scales to chassis, and adds a garage entry to a separately prepared winter project. Run 48940292025 passed headless imported-model, wheel-pivot spin and analog winter Hanami lap (112.82s, no resets/impacts). This is the original chassis/drivetrain, not tuned Ghost physics; no livery, headlight, collision accuracy, visual rendering or phone performance claims. Run 48940393040 built a distinct `com.rishidev.hanamidriftghosttest` ARM64 test APK and uploaded only an AES-encrypted archive, artifact 16602456385, retention one day; password supplied privately in conversation. APK is signed with a temporary test key; future updates may require reinstall. No store upload or public plaintext APK. One-time certificate and private build workflow removed after use; integration test workflow remains.
