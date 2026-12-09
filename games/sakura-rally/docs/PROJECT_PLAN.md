# Hanami Drift — project plan (saved 2026-12-07 from the owner's brief)
# Current overview: see ../../../docs/HANDOVER.md; this is the Hanami-specific plan.

=== PROJECT ===
- Game: HANAMI DRIFT (花見), package com.rishidev.hanamidrift, version 1.0.0 (code 1).
  "Sakura Rally" is the old demo name; the car is still called "Sakura".
- 3rd-party port workflow: upstream SummerEngine/sakura-rally @4c2da60c (MIT upstream, fonts OFL; keep the © Summer Engine notice; music commercial rights remain to be verified separately).
  - CI fetches upstream fresh, then games/sakura-rally/prepare.py patches in our mobile layer (touch controls, perf, race mode with 6 rivals) + rename/GLBs (HANAMI DRIFT signs).
  - Godot 4.7.2 exports via .github/workflows/sakura-rally-android.yml. Its old public-release behavior must be changed before running paid builds.
  - prepare.py is not re-runnable; it always needs a fresh upstream copy.
- Hanami Drift is live at https://reyzora.itch.io/hanami-drift for $4.99, with four platform builds uploaded directly behind purchase. The temporary GitHub release was deleted; the owner previously tested the Android APK on their phone.
- Rules: don't change race tuning or performance; no FPS meter in releases; free tools only; ask before cancelling runs; videos go to Releases, never into git.

=== PHASE 1: LAUNCH ON GOOGLE PLAY (NEXT) ===
1. AAB build:
   - Add an AAB export to the android workflow: Godot Gradle build + Android build template, export format AAB.
   - Signed with an UPLOAD KEY. Create the upload keystore once and store it as GitHub secrets (base64 + passwords).
     NEVER commit it. Give the owner the keystore and passwords to back up offline; if lost, a key reset is needed.
   - Use Play App Signing.
   - Check Play's current target API level requirement for new apps and make sure the export meets it.
   - Bump versionCode on every upload.
   - Keep test builds separate and do not publish paid APKs on public GitHub releases.
2. Play Console setup (owner does the clicking, agent guides and prepares the files):
   - developer account + identity verification
   - payments profile: PAN, W-8BEN (15% withholding), opt in to the 15% service fee
   - Note: personal accounts made after Nov 2023 need a CLOSED TEST with 12+ testers for 14 days before production access; review takes up to 7 days. Start testing ASAP.
3. Store listing assets:
   - DONE: app name "Hanami Drift"; screenshots 01–05 (store/deliverables/screenshots); 20 s preview video (store video from commit 54e5f04, now in the hanami-drift-media Release; uploaded to YouTube as unlisted, ads off).
   - TODO: short description (<=80 chars) + full description (<=4000)
   - TODO: 512x512 icon PNG + 1024x500 feature graphic
   - TODO: privacy policy URL (simple page, e.g. GitHub Pages, stating no data collected — verify that's true)
   - TODO: Data safety form answers, content rating questionnaire, target audience 13+ (not kids)
4. Previous Play pricing proposal: $2.99, launch sale $1.99; pending owner confirmation. Itch.io price is $4.99.
   - IMPORTANT: a free app can never be changed to paid later. Confirm with the owner before publishing.
   - Check how closed-test testers install a paid app.
5. After launch: post the 50 s reel (locked FINAL) on Instagram/YouTube.

=== PHASE 2: WINTER UPDATE (ONLY AFTER LAUNCH, WHEN THE OWNER SAYS GO) ===
- Timeline is not fixed; wait for launch and the owner’s explicit GO.
- Medium tier:
  - snow version of a map (spring → autumn → winter)
  - rain with wet roads
  - new props: torii gates, stone lanterns, shrine, vending machines, wooden bridge, festival stalls
  - more rivals with personalities
  - new routes
- Marketing:
  - a sad-mood winter reel cut for Sia "Snowman" (owner adds the song inside Instagram; never put it in the game or the Play video because of copyright)
  - after the update, content focuses only on the winter map as a special-occasion map
- Later ideas: drift-score mode, ghost racing, daily challenge, photo mode, liveries.

Phase 1 step 1 (AAB + signing plan) is the entry point. Explain the plan BEFORE pushing.
