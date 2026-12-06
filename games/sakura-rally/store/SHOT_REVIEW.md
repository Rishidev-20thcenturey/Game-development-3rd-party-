# Hanami Drift — rebuild shot-by-shot review sheet

**Do not upload anything to Release `hanami-drift-reel` without explicit owner approval.**
Branch: `arena/33a238f7-game-development-3rd-party` · Rebuild commit: `d479e99` (pushed 2026-12-06)
CI run filming hanami+momiji: `47599747045` (race NOT re-filmed — kept from run `47552740870` via `[race-keep]`)

## Running order (13 shots, 90.5 beats ≈ 52.2 s @ 104 BPM, 9:16 1080×1920 @30fps) — race drone dropped, front trimmed (owner decision 2026-12-06)

| # | Edit in | Beats | Take · cue (offset) | Overlay | Watch for |
|---|---------|-------|---------------------|---------|-----------|
| 1 | 0.00 s | 7.0 | hanami · flyover (0.0) | logo.png 0–5.6b, tagline 0.7b–5.6b | opening hook; lap readable |
| 2 | ~4.04 | 4.5 | race · racemid_chase (+0.3) | cap_race 0–11.0b (starts here) | wheel-to-wheel from the grid, no flip |
| 3 | ~6.63 | 4.5 | race · racemid_tracking (+0.2) | (cap_race) | alongside bottle rocket energy |
| 4 | ~9.23 | 3.5 | race · racemid_front (+0.3) | (cap_race) | gantry charge in slow-mo; trimmed BEFORE the launch wheelie (src ~9.8) and the off-track excursion (src ~12); keeps the 3-car frame |
| 6 | ~15.58 | 8.0 | hanami · hanami_torii (0.0) | — | Senbon-torii tunnel pass |
| 7 | ~20.19 | 4.5 | hanami · hanami_haybale (0.0) | cap_drift 0–4.5b | bale carve end-to-end slow-mo (newly re-directed); **verify window vs FF gap — stale check flagged it (src 59.67–62.26 s)** |
| 8 | ~22.79 | 10.0 | hanami · mapdrone (+0.5) | — | whole map from air, Ken Burns zoom |
| 9 | ~28.56 | 7.0 | hanami · hanami_bridge (0.0) | — | vermilion bridge from above |
| 10 | ~32.60 | 5.5 | momiji · momiji_intro (+0.3) | cap_seasons 0–5.5b | golden-hour swoop only (no static gantry hold) |
| 11 | ~35.77 | 6.0 | momiji · momiji_village (0.0) | — | village from above |
| 12 | ~39.23 | 9.0 | momiji · momiji_torii (0.0) | — | great torii + stone lanterns, car far off |
| 13 | ~44.42 | 8.0 | momiji · momiji_bridge (0.0) | — | stone bridge from above |
| 13 | ~44.71 | 13.0 | hanami · flyover (0.0) | logo 0–12.5b, tagline 0.5–12.5b | loop point = shot 1, seamless |

Times are approximate until the fresh `cues_*.json` from run 47599747045 lands; hanami cues all shift (hay-bale slow-mo adds footage time).

## How shots are reviewed

Artefacts the CI commits to this branch on a good cut (`deliverables/reel/`):
- `sheet.jpg` — one frame per shot
- `reel_sheet.jpg` / `reel_cut_index/cut_XX.jpg` — 2 fps contact sheets (8×6 tiles)
- `reel_cues.json` — the actual per-shot table (edit0_s, src0_s, length_beats)
- `cues_{hanami,momiji,race}.json`, `cut.log` (incl. any FF-gap warnings)
- `reel_preview.mp4` — full watchable cut (≤5 MB, 480×854)

Review flow: owner approves/swaps **shot by shot**; bad shots are fixed, film re-cut, then the whole film is re-audited (cv2: 0 black/white, 0 frozen >12 f, loop close) before any Release upload (only on explicit approval).

## How to fix a bad shot (cheapest first)

1. **Bad frame window / too long / too short** → edit `EDIT` offset/length in `vertical_cut.py`; re-run via `[recut-only]` (no re-filming, ~4 min).
2. **Wrong take content entirely** → swap the cue window to another usable cue in the same take; `[recut-only]`.
3. **Take itself bad** → re-film just that world (`[reel-hanami <run>]` / `[reel-momiji <run>]` style markers in `sakura-rally-reel.yml`), then re-cut.
4. **Director-level motion wrong** → edit `vertical_reel.gd` and re-film that take (that's why the bale shot needed a re-film).

## Pending

- [ ] Run `47599747045` finishes (hanami + momiji); CI commits fresh artefacts to branch
- [ ] Re-verify ALL source windows vs the NEW FF-gap table (esp. haybale); fix offsets if needed
- [ ] `cut.log` must show no unresolved FF-gap warnings; audit: 0 black/white, 0 frozen, loop seam OK, 50–60 s
- [ ] Present shots one by one to owner; swap as requested
- [ ] Final: only owner-approved upload to Release `hanami-drift-reel`
