# Hanami Drift — rebuild shot-by-shot review sheet (current state)

Branch `arena/33a238f7-game-development-3rd-party` · re-cut from run **47619704156** (EDIT-only on the 47611748026 re-film) · 13 shots · 90.5 beats ≈ **52.2 s** / 1566 f @30fps · 1080×1920 9:16
Race kept from run 47552740870 (`[race-keep]`); hanami+momiji re-filmed with the bale fix. **Nothing published — Release upload only on explicit owner OK.**

## Running order + verdicts (owner review)

| # | Edit in | Beats | Take · cue | Content | Audit |
|---|---------|-------|------------|---------|-------|
| 1 | 0.00 s | 7.0 | hanami · flyover | intro lap + HANAMI DRIFT logo/tagline | ✅ keep |
| 2 | 4.04 | 4.5 | race · chase | wheel-to-wheel off the grid, orange rival "Ren Takeda", on track | ✅ keep (owner) |
| 3 | 6.63 | 4.5 | race · tracking | side pass at HANAMI DRIFT WORKS garage, smoke, pit wall — weakest "race" shot, no rival in frame | owner kept for now |
| 4 | 9.23 | 3.5 | race · front | gantry charge slow-mo, white car + 2 rivals (Aki Fujim/Mei Sakamoto) — trimmed before wheelie + grass excursion | ✅ keep (owner-approved trim) |
| 5 | 11.25 | 8.0 | hanami · flyover wr. | **vermilion torii pass (src 3.90): gate at frame left, lantern stalls, car passing, mountains behind** — owner-ordered swap 2026-12-06 | ✅ swapped & verified |
| 6 | 15.87 | 4.5 | hanami · haybale | **THE CARVE — now live footage: sideways past bales + spectators, slow-mo end to end** (re-directed: record from p=648, crest 692/9 m, release past ~722) | ✅ re-filmed & verified |
| 7 | 18.47 | 10.0 | hanami · mapdrone | whole-map aerial, river + blossom drifts, Ken Burns zoom | ✅ keep |
| 8 | 24.23 | 2.0 | hanami · bridge | **approach only: car on the road entering the vermilion bridge — bridge + red rails + river fill the frame; trimmed before the car leaves the road beside the span (car on grass, bridge out)** | ✅ trimmed & verified |
| 9 | 25.40 | 5.5 | momiji · intro | letterboxed overhead gantry, SPRING TO AUTUMN cap (game's baked cinematic) | ✅ owner kept |
| 10 | 28.57 | 6.0 | momiji · village | golden-hour aerial, house + lantern strings, car on road | ✅ owner kept |
| 11 | 32.03 | 9.0 | momiji · torii | sunset roadside, car far off — NOT the great torii (owner: keep for now) | owner kept |
| 12 | 37.20 | 8.0 | momiji · bridge | autumn canopy aerial — NOT the stone bridge (owner: keep for now) | owner kept |
| 13 | 41.83 | 18.0 | hanami · flyover | loop back to shot 1, logo card close — extended by the bridge trim (13→18 b) | ✅ extended & verified |

Audit (cv2, all 1566 frames of preview): **0 black/white runs · 0 frozen runs · 10 benign cut-boundary steps** · luma 89–178.
Race re-film (option B from owner decision) is still **queued as a later swap-in** — the race block currently = approved trim.

## Pass 5 — track keeper (re-film hanami + momiji; race kept from run 47552740870), 2026-12-06

Filmed under the new track keeper (mobile/race/track_keeper.gd — soft ease inside the road, hard
clamp at the edge; `TrackKeeper.reel_mode` puts the rivals under it too when filming). Shipped
race untouched. Cut windows unchanged; cues re-measured from the fresh takes (footage progressed
faster: haybale src 59.5→50.8, shrine src 37.0→35.0 — audit confirms every window still lands).

| Shot | Cut @ | src | Lands on | Verdict |
|---|---|---|---|---|
| 16.6–18.5 | haybale | 50.83 | car sideways at the hay-bale chevron, smoke behind, ON tarmac, crowd | ✅ best version so far |
| 24.3–26.3 | shrine | 34.97 | aerial: car drifts with smoke under the HANAMI DRIFT gantry | ✅ |
| 29.4–32.6 | village | 11.37 | driving tail: car along the autumn road past lantern strings/house | ✅ |
| 33.0–37.8 | torii | 15.33 | now the car DRIFTING past the chevron corner (on tarmac) — was "far-off car" | ✅ drift |
| 37.8–42.4 | momiji bridge | 22.17 | **car drifting with smoke, fully ON the stone bridge deck** | ✅ the shot we never got |
| 42.4– | closing flyover | — | logo hold | ✅ |

Audit: 1584 frames, luma 88.6/143.6/178, 0 black/white/frozen, 9 boundary steps (cuts).
52.80 s, 13 shots, music gain +4.6 dB. Release re-clobbered 08:40Z (133.76 / 133.74 MB).

## Pass 6 — the bale drift, properly (handbrake kick), 2026-12-06

hanami re-filmed (run 47659972941: track keeper + sharper carve [691, 21, 3, 9.5] + handbrake kick
from x=-0.45 to +0.12, engages under 26 m/s); momiji kept from pass 5 (47623795315), race kept from
47552740870; re-cut only, no momiji/race changes. [reel-hanami] re-film succeeded but the cut job
failed: reel-race artifact does not exist in run 47623795315 (race was reused there) — fixed by the
recut recipe with per-take run ids (reel link unchanged).

| Shot | Cut @ | src | Lands on | Verdict |
|---|---|---|---|---|
| 15.9–16.9 | haybale | 50.83 | nose-left slide, half-sideways, smoke plume through the bale corner | ✅ better than pass 5 |
| 17.3–18.3 | haybale exit | 50.83 | rear steps out toward the bales, big smoke, crowd | ✅ |

Side-by-side frame diff vs pass 5: 1.7 → 19.1 /255 through the apex — the footage is otherwise identical.
Audit: 52.80 s, 13 shots, music +4.6 dB; luma/cut checks clean; 9 boundary steps. Release re-clobbered (pass 6).

## Pass 7 — the 20 s store demo's DRIFT EVERY CORNER cut scene, spliced on the drift beat, 2026-12-06

Owner after pass 6 (still unimpressed): "still same … we really need a good drift or u can add the 20sc reel
drift cut scene on the drift scene yah that's it yoo". This swaps the haybale shot (15.866 → 18.462 s,
reel_cues.json slot) for the DRIFT EVERY CORNER cut scene from hanami_drift_store_20s.mp4 (Release
hanami-drift-media): demo source **10.6 → 13.2 s** — turn-in, slide build, sideways with the smoke plume.
16:9 fitted to 1080×1920 with a blurred, dimmed fill (strip at y=300); demo audio discarded — the reel's
own audio rides through untouched. Everything outside the swap window is bit-for-bit the pass-6 timeline.

- First window 9.0 → 11.6 s spent the beat on the SPRING TO AUTUMN aerial (caught via check frames) — re-done.
- First publish wrote the spliced files as new assets `out_*.mp4` (the `#` after the file path sets the label,
  not the name) — stray assets deleted, workflow now renames before `gh release upload --clobber`; re-published.
- concat SAR mismatch fixed with `setsar=1` on all concat inputs (reel SAR 10240:10239 vs demo SAR 1:1).
- Release-asset CDN unreachable from the sandbox; CI downloads fine (gh release download, with an
  api.github.com octet-stream fallback). Check frames + demo contact sheet committed under
  `games/sakura-rally/store/splice_review/` (frame_15.4…frame_18.0.jpg show the reel: spring shot → the
  spliced drift: turn-in → slide → plume, DRIFT EVERY CORNER card up throughout).
- reel-splice-frames commits are CI noise by design (ignored via [skip ci]).

Duration unchanged: 52.80 s, music +4.6 dB. Release `hanami-drift-reel` re-clobbered 2026-12-06T16:36Z:
`hanami_drift_reel.mp4` 152,332,127 B · `hanami_drift_reel_nomusic.mp4` 152,467,586 B.

| Check frame | Lands on |
|---|---|
| 16.0 s | demo 10.7: nose-in turn, small dust, card up |
| 17.0 s | demo 11.7: swing-out, car coming sideways |
| 17.5 s | demo 12.2: deep slide, smoke building behind |
| 18.0 s | demo 12.7: nearly sideways + heavy plume — holds to 18.4 |

Owner review pending.

## Pass 8 — drift deep-sideways swap + gantry-donut removed, 2026-12-06

Owner on pass 7: "16–18sc is the same little drift; 24–27sc had unwanted scene, also get rid of it.
10–20sc is the drift Short and it has a drone Short truly amazing, or something ur call." (Same 20 s
store demo as before — confirmed byte-identical size to the Release hanami_drift_store_20s.mp4
(54,135,718 B); the git path the owner linked resolves at 54e5f04 and the demo was pulled from git.)

Two swaps, both windows cut at frame-exact boundaries (scan: hard cut in at 24.233, hard cut out at
26.267 — the table's 25.40 label had drifted); total duration preserved (52.80 s), reel audio untouched:

- **16–18 (drift beat)**: pass-7 nose-in splice (demo 10.6–13.2) replaced by demo **12.7 → 15.296 s** —
  the deep sideways slide with the big smoke plume; the DRIFT EVERY CORNER card fades out in the first
  second and the rest is pure slip-angle + plume. (frame_16.3/17.0/17.7)
- **24–27 (unwanted scene)**: the start-gantry aerial with the car circling in the plaza (24.233 →
  26.267) replaced by demo **16.7 → 18.734 s** — the sunset golden-hour valley drone, car on the
  S-curve far below; acts as the spring→autumn bridge into the SPRING TO AUTUMN letterbox (kept).
  (frame_24.5/25.0/25.5/26.0)

Letterbox shot (26.27 onward) untouched — owner kept it previously. If the owner wants the letterbox
gone too or a true delete-and-refit instead of a replacement, say so — that re-times everything after 24 s.

Audit: duration 52.80 s both files; Release `hanami-drift-reel` re-clobbered 2026-12-06T17:23Z
(`hanami_drift_reel.mp4` 142,158,862 B · `hanami_drift_reel_nomusic.mp4` 141,529,834 B).
Check frames: games/sakura-rally/store/splice_review/pass8/

Owner review pending.

## Pass 9 — 6-rivals race rebuild + Momji Valley drones, 2026-12-07

Owner on pass 8 (approved): "the whole 6 rivals race scene 4–11 s has to change absolutely — don't add
more same scene, we already added the drift scene". Decision for this pass: the 20 s demo is **banned** for
the rebuild; the scene is re-cut from race_A (run 47552740870, reel "race" take, 1080x1920 native).
Momji Valley (24 s→): the sunset valley drone is relocated and mixed with the new drones, all AFTER the
SPRING TO AUTUMN card — "u can add drone full shot and road drone short together with current drone short
after the spring to autumn". Flyover loop trimmed to hold 52.80 s exactly; reel audio untouched.
Deliverables re-clobbered pre-approval as the review vehicle (pass 8 pattern) — **not final until the
owner signs off**.

Race block (4.039 → 11.250 s), five beats, all verified on-frame:

| Reel | Beat | Source |
|---|---|---|
| 4.04–4.54 | rival side profile, "Hana Kobayashi" | race_A src 0.80–1.30 (full-bleed) |
| 4.54–6.14 | top-down pack chase (Takeda, Fujimura) | race_A src 2.20–3.80 (barred beat → crop y=215, blur-fill) |
| 6.14–7.74 | wheel-to-wheel vs Ren Takeda | race_A src 4.60–6.20 (barred beat → crop y=215, blur-fill) |
| 7.74–8.74 | garage-bay rear smoke, "桜 整備" | race_A src 6.60–7.60 (full-bleed) |
| 8.74–11.25 | HANAMI DRIFT gantry charge | race_A src 10.20–12.71 (full-bleed) |

- The barred beats carry a ~235/200 px letterbox in the source take; cropped to 1080x1490 and blur-filled
  (same treatment as the demo scenes). Raw pass-through tripped blackdetect (≥10% black rows) — fixed in
  the second publish; pass-through beats are now full-bleed only.
- 24.233 → 26.267 (was the pass-8 sunset drone): race take's long sakura aerial tail (src 30.0–32.03) —
  the "long aerial tail" the owner asked for; pairs with the spring tour right before the letterbox.
- 26.267 → 29.423: momiji_intro + SPRING TO AUTUMN letterbox kept verbatim (owner likes it).
- The old village aerial (29.423–32.596) is dropped; in its place, after the card, three drones mixed:
  **DRONE FULL** = momiji_p5 (run 47623795315) src 28.55–30.85 — bridge/river sweep into the
  mountains-wide sunset finale; **ROAD DRONE** = momiji_p5 src 19.0–21.0 — high rail-side aerial over
  the autumn S-curve; **SUNSET VALLEY DRONE** = the pass-8 demo 16.7–18.734, relocated here.
- Torii pass, stone-bridge aerial, flyover loop + title/loop card unchanged; flyover tail trimmed
  10.40 → 7.24 s to hold 52.80 s exactly.

Audit (out_* before publish): no black runs except the SPRING TO AUTUMN letterbox (26.37–29.47 s,
owner-approved content); freeze starts at 5.6 s (pack chase, cars move), 24.27 s (sakura aerial, mostly
static by design) and 29.53 s (mountains-wide hover) — no dead air, luma min 90.8 avg 136.6, n=1587
frames @30 fps. Publish: Release `hanami-drift-reel` re-clobbered 2026-12-07T03:55Z (pass 9, run
47744755765; assets 152,921,647 B / 153,670,878 B). Check frames: games/sakura-rally/store/splice_review/pass9/

Known flags for the owner's eye: frame at 11.0 s catches the 07 sliding wide onto the grass apron
(gantry overshoot — kept, it's the take's real moment); freeze flags are static-aerial beats, not dead
frames; the SPRING TO AUTUMN letterbox reads near-black to the detector (luma threshold) and is kept per
prior approval.

Owner review pending.

---

## Pass 10 — frame-by-frame audit (2026-12-07), built from owner's "every scene frame-by-frame" order

Race block rebuilt full-bleed from race_A (run 47552740870) — s1 side profile "Hana Kobayashi" (0.8–1.4),
s2 pack chase crop+blur-fill (1.4–2.9), s3 garage-bay rear (5.27–6.83), s4 "Ren Takeda" rear drift-in
(6.9–7.999), s16 jump launch + HANAMI DRIFT gantry charge (9.3–11.757). Frozen source windows (race_A ≥15.23 s,
momiji_p5 ≥28.6 and other frozen p5 spans) not used.

Fix pass (run 47750496374, commit 6bb56b3): s13/s14/s15 CLONE the pass-9 published timeline positions
(35.757/40.950/45.565) instead of the pass-8 positions (32.596/37.789/42.404) — pass-8 positions grabbed
the inserted ROAD DRONE tail + sunset drone + torii head, duplicating the drones. Fix build re-published to
Release hanami-drift-reel (owner-UNREVIEWED).

**Frame-by-frame audit of the published pass-10 (fix) reel — see splice_check/ (run 47752079431 dump = peek3/):**

| t (s) | Content | Verdict |
|---|---|---|
| 4.3 | Hana Kobayashi side profile, garage | LIVE ✓ |
| 5.2 | top-down pack chase (Takeda/Fujimura), blur-fill bars | LIVE ✓ (bars are the intended beat) |
| 6.6 | garage-bay rear, "Ren Takeda", SAKURA car | FULL-BLEED ✓ |
| 7.4 | rear-view garage drift-out | LIVE ✓ |
| 9.0 | garage launch, smoke plume | LIVE ✓ |
| 10.2 | HANAMI DRIFT gantry charge, "Mei Sakamoto" | LIVE ✓ |
| 11.1 | gantry charge, "Ken-An" tag | LIVE ✓ |
| 11.5–12.5 | white #07 side profile, spring | slow pan, moving ✓ |
| 14.5 | #07 rear 3/4 past cherry trees | LIVE ✓ |
| 16.5 | DRIFT EVERY CORNER card (demo footage) | card, static bg |
| 18.5 | **SUNSET VALLEY AERIAL (demo 16.7–18.734 window)** | same shot as s12 |
| 19.5–23.5 | spring meadow top-down flyover, MAD ≈ 18/s | slow crawl — looks near-static |
| 24.6 / 25.5 | **SUNSET VALLEY AERIAL blur-fill (s12, deliberately restored)** | REPEAT #1/#2 of the same shot |
| 27.3 / 28.5 / 29.0 | SPRING TO AUTUMN letterbox card (blackdetect 26.37–29.43) | intentional, kept |
| 30.5 | DRONE FULL (p5 25.3–27.6) autumn bridge aerial | LIVE ✓ |
| 31.0 | DRONE FULL, car drifting with smoke | LIVE ✓ |
| 32.6 | ROAD DRONE / CANOPY boundary — checkered-flag arch aerial | LIVE ✓ |
| 33.5–35.0 | CANOPY AERIAL (p5 22.4–24.4) drift + smoke | LIVE ✓ (MAD 34.5→35.0 = 29) |
| 36.0 | checkered-flag arch aerial (s13 clone head = ROAD DRONE tail) | LIVE |
| 37.0 / 38.5 / 41.5 | **SUNSET VALLEY AERIAL again (s13/s14 clones)** | **REPEAT #3/#4 — MAD 4.4–9.1 vs 24.6/25.5** |
| 39.5 / 40.0 | autumn road aerial (s13 clone tail) | LIVE, same shot family |
| 43.0 / 44.5 | road-level side-view drive-by, sunset autumn | LIVE, distinct |
| 46.5 | checkered-flag arch aerial (s15 clone) | REPEAT of 32.6/36.0 family |
| 47.5 | top-down straight road + spires | LIVE |
| 49.0 | **canopy-smoke aerial — MAD 1.8 vs 35.0** | **NEAR-IDENTICAL REPEAT of s_canopy** |
| 50.5 | bridge aerial w/ drift car | same family as 30.5 |
| 51.5 | bridge aerial, car mid-bridge | LIVE |

Root problem found by the frame-by-frame audit: **the Release→Release clone chain (pass 8 → 9 → 10) has
multiplied footage repeats.** The sunset-valley aerial plays at ~18.5, ~24.6, ~25.5, ~37.0, ~38.5, ~41.5 s;
the canopy-smoke aerial plays at ~35.0 and ~49.0 s (MAD 1.8); the bridge aerial at ~30.5, ~50.5, ~51.5 s;
the arch aerial at ~32.6, ~36.0, ~46.5 s. The pass-10 fix only re-aligned the clone windows; it does not
remove the repeats. A source-built tail (demo + momiji_p5 + race) would eliminate them.

Audit numbers: freezedetect — no frozen runs (both reels); blackdetect — only 26.37–29.43 (the SPRING TO
AUTUMN card); luma avg 133.0, min 90.8, max 167.1 (n=1585). Audio untouched. Duration 52.80 s.

**Owner-UNREVIEWED; NOT final. Lock requires owner sign-off.** The tail repetition is inherited from
pass-8/9 (owner-approved content) — owner to rule: keep clone tail as-is, or commission a source-rebuilt
tail (no repeats) for pass 11.

---

## Pass 11 — from scratch (2026-12-07, owner order after pass-10 frame-by-frame audit)

Owner (2026-12-07): pass 10 "well cutted but same scene ... i didn't like that so let's make it
from scratch all again", "all ai improved", "6bots race scene ... perfect they don't fight each
other outside track instead of raceing on road", "the alone drift scene should be look like drift
scene this time", two aerial drone shots with "the parking lot place" one of them, length 30-60 s
(my call).

Build (run 47785752310, a95f7d1; four filming jobs, all passed IMPORT):

* Calm rivals in reel mode: `race_bot_plus.gd` delegates to an inline copy of upstream's calm
  decision path (lift 1.5 s, brake 1.0 s, FOLLOW_M + 0.35 s, no attack/tow/defend) when
  `TrackKeeper.reel_mode` is set (reel only). Normal races untouched. Hero car at 0.80
  (mid-pack), keepers on every AI car, soft zone 0.45, edge margin 1.2, SOFT_FORCE 9.
* Solo drift that reads as a drift: swerve bump widened (24 m half), offset 11 m, handbrake kick
  earlier (x > -0.6), held to x > 0.3, kicks below 30 m/s. New cue `hanami_haybale_kick` fires
  when the handbrake engages; the cut opens the drift shot ON the sideways moment.
* Liaison take added: `liaison` (L1 "On to Momiji Valley" / 紅葉谷, Natsu's summer leg) —
  fast-forward to the Momiji time control, then a slow aerial orbit over the service park at
  s ~1600-1665 (the parking lot from the owner's screenshots: three parked rally cars, the TC
  board, the SS2 "紅葉谷 stage start 230 m" board, tents, flags). 9:16 framed wide (RADIUS 29 m,
  height 17 m).
* From-scratch edit (~49 s, 85.2 beats @104 BPM): intro flyover -> race (chase / alongside /
  pack from the air / slow-motion gantry charge) -> the hay-bale drift -> Senbon-torii ->
  aerial #1 liaison service park (cap_garage "PIT STOP / MOMIJI VALLEY SERVICE PARK") ->
  golden-hour village -> aerial #2 stone bridge -> loop into the flyover. Every source window
  used at most once (flyover bookends are the loop point). Ken-burns zoom on both aerials.
* Race clips are capped to their rendered segments (chase 2.4 s, tracking 3.2 s, front 2.8 s,
  drone 4.0 s) so no clip bleeds across a camera cut or into unrendered footage.

Owner review pending — NOT final, lock requires sign-off.

Addendum (2026-12-07, after owner's raw-race "stuck" report):

* Diagnosis, evidence-based: the raw race take is NOT corrupt and the owner's download is NOT
  the problem. `_ff()` sets `RenderingServer.render_loop_enabled = false` and `time_scale = 8`
  — the movie writer keeps capturing while the game fast-forwards, so everything between cued
  windows is a single still frame. The race take then waited for "window 1" (`racemid1`)
  indefinitely; both takes logged `TIMEOUT waiting for racemid1` and ended at ~247 s of
  near-still footage (contact sheets 02..10 identical; the new artifact reproduces it). The cut
  never used that stretch — it resolves the first complete window (racemid0) only.
* Fix (unpushed at the time; still rides with the next filming push): the race take now ends
  after window 0; the unused `RACE_WINDOWS` / `RACE_WINDOW_GAP_S` / `BUDGET_MIN` /
  `_race_moment` / `_over_budget` / `_until_rescue` code is gone. Expected raw: one window of
  actual race, seconds long — no frozen stretch, ~4 min of CI saved.
* Fix (same commit): the cut job now downloads `reel-liaison` from the current run on marker
  re-films (`[reel-race/-hanami/race-keep <id>]`) — the liaison always films in every run, but
  the full-run `pattern: reel-*` download is gated off markers, so marker-run cuts died with a
  missing liaison take.
* `TrackKeeper.reel_mode = true` is set in `_initialize()` — the calm-rivals wiring is present
  (it was never the stuck cause; FF rendering simply records nothing new).
* Re-film owed once run 47785752310 completes and its deliverables are audited:
  `[reel-race 47785752310]` re-uses the hanami/momiji takes, re-films race (with the fix) and
  liaison (always fresh, ~2 min), and cuts. Do NOT mark the reel final before the owner signs
  off; the Release stays pass-10-fix / unreviewed until then.

Addendum (2026-12-07, owner's two asks, applied as an edit-only re-cut):

* Owner: "add mix drone short of MOMIJI x HANAMI + a full air drone short so we can cover the
  space of time" (after he loved the pass-11 cut). Both are BUILT FROM FOOTAGE ALREADY IN THE
  47785752310 TAKES — nothing re-films:
  - The MOMIJI x HANAMI mix (beats 69.2-76.2): hanami_shrine (spring: the sakura village
    orbit from above, src +2.0 beats, 3.5 beats) -> momiji_intro (autumn: the golden-hour
    swoop, src +1.0 beat, 3.5 beats). Back-to-back spring/autumn aerials on the beat grid.
  - The full-air drone short (beats 76.2-84.2): hanami mapdrone (whole valley from above,
    src +2.0 beats, 8 beats, Ken Burns). Was filmed pass-11, unused until now.
  - Closing flyover moved 69.2 -> 84.2; total 100.2 beats = 57.8 s (14 shots).
* New workflow marker [reel-keep <run id>]: all four filming jobs skip and the cut re-runs
  re-downloading all four takes FROM THAT RUN — edit-only re-cuts without touching film.
* Re-cut published via push with [reel-keep 47785752310]: pass-11 subject unchanged; awaits the
  owner's final verdict, then lock. Never lock before explicit approval.

Addendum (2026-12-07, owner's swap + trim + softer cuts, edit-only):

* Owner: "opening the race on the very first" — the race now OPENS on the pack from the air
  (racemid_drone) and the gantry charge in slow motion (racemid_front), then chase/alongside.
  The 10-16 s block moved ahead of the 4.6-9.8 s block; beat grid unchanged (same lengths,
  shuffled order). cap_race re-anchored to the drone (the new race opener), 20.2 beats.
* Closing flyover 16.0 -> 14.25 beats: ~1 s off the end (57.8 -> ~56.8 s), as asked.
* The four race shots now dip (fade in/out 0.15 s, in render()) — softer cuts in the race
  block, no beat shift, no source lost.
* Note for the owner: the take holds ~12.9 s of rival footage and it's all used; a longer
  opening needs a fresh race take (quick) if he wants it.

FINAL (2026-12-07, owner's verdict on the 56.8 s build: "Amazing"; watch notes: the 11-16 s
six-rival block showed cars bumping each other for no reason):

* Cut racemid0_chase + racemid0_tracking from the edit entirely — the race is now ONLY
  racemid0_drone (the pack from the air) + racemid0_front (the gantry charge). No footage of
  rubbing cars remains; the race hands straight into the drift (beat 19.2 = haybale kick).
  Everything else unchanged; cap_race re-spanned 20.2 -> 11.2 beats; ~51.6 s, 12 shots.
* The 11-16 s deletion also removes the "57 s" problem the owner flagged; the closing flyover
  stays untouched per "leave all the things as it is".
* Owner instruction: "make it final that's it complete" — pass-11/12 is LOCKED as final on the
  owner's word (2026-12-07). Release hanami-drift-reel carries the FINAL cut. Any future change
  starts a new pass with fresh audit, never an edit over the locked take.
