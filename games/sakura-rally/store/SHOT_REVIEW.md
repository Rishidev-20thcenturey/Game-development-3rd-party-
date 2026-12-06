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
