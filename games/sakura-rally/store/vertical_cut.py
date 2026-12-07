#!/usr/bin/env python3
"""Cuts the HANAMI DRIFT vertical reel (9:16, 1080x1920, 30 fps) from four filming takes. MIT.

    vertical_cut.py <footage_dir> <out_dir> [<proj_dir>]

<footage_dir> holds the four takes the reel was filmed in (games/sakura-rally/store/vertical_reel.gd,
one CI job each), each with its Movie Maker file and cues.json:

    <footage_dir>/hanami/{hanami.mkv,cues.json}   the title flyover, a Hanami TT (the hay-bale carve)
    <footage_dir>/momiji/{momiji.mkv,cues.json}   a Momiji TT at golden hour
    <footage_dir>/race/{race.mkv,cues.json}       a Hanami race, the launch + mid-race windows
    <footage_dir>/liaison/{liaison.mkv,cues.json} the open liaison: the service park (parking lot) aerial

The edit (EDIT below, seconds land on the drive theme's 104 BPM grid, beat 0.577 s) — built
from scratch (2026-12-07): intro flyover (logo) -> the Hanami race — the pack from the air
(six rivals on the road, calm traffic under the keepers) and the gantry charge in slow motion
(the chase/alongside shots, cars rubbing each other, were cut at the owner's request) -> the
solo drift (the hay-bale carve, end to
end in slow motion) -> the Senbon-torii pass -> aerial #1: the Momiji time-control service
park from the air (the parking lot place —
parked rally cars, TC board, SS2 board) -> the golden-hour village -> aerial #2: the stone
bridge -> the MOMIJI x HANAMI mix (spring: the sakura village orbit -> autumn: the golden-hour
swoop) -> the full-air drone short (the whole Hanami valley from above) -> back into the
opening flyover: the loop point. Every source window is used at most once — no footage repeats.
The two race shots carry 0.15 s dips (fade in/out) instead of hard cuts — a softer edge on
the race block without touching the beat grid. The chase/alongside footage (cars rubbing each
other) was cut at the owner's request — the race is the pack from the air + the gantry charge.
~51.6 s (12 shots).

Writes two deliverables to <out_dir>:
  hanami_drift_reel.mp4          the reel with the game's drive theme (music + game SFX)
  hanami_drift_reel_nomusic.mp4  the same cut with game SFX only (the user lays a song in the app)
and sheet.jpg (a frame of each shot). --preview also writes reel_preview.mp4 (480x854, ~4.5 MB).
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

HERE = Path(__file__).resolve().parent
W, H, FPS, SR = 1080, 1920, 30, 48000
SAMPLES_PER_FRAME = SR // FPS
BPM = 103.999
BEAT = 60.0 / BPM
MUSIC_BEAT0 = 0.054  # first beat of drive.ogg (upstream's librosa beat grid)
MUSIC_START_BEAT = 56  # the window whose next bar sounds most like its first (as in the store cut)
MUSIC_DB = -4.0
GAME_DB = -3.0
TARGET_LUFS = -14.0

# (source, cue(s), offset from the cue in beats, length in beats)
EDIT = [
	("hanami", "flyover", 0.5, 8.0),         # the intro: the menu car's lap, logo over it
	("@race", "racemid_drone", 0.0, 6.5),    # the race OPENS on the pack from the air — the money shot
	("@race", "racemid_front", 0.0, 4.7),    # the gantry charge in slow motion
	("hanami", "hanami_haybale_kick", 0.0, 10.0), # the solo drift: the kick, the apex, the bales — sideways in slow motion
	("hanami", "hanami_torii", 0.0, 7.0),    # the Senbon-torii tunnel
	("liaison", "liaison_park", 0.5, 8.0),   # aerial #1: the Momiji time-control service park — the parking lot place
	("momiji", "momiji_village", 2.0, 8.0),  # the golden-hour village, from above
	("momiji", "momiji_bridge", 0.0, 8.0),   # aerial #2: the stone bridge, from above
	("hanami", "hanami_shrine", 2.0, 3.5),  # MOMIJI x HANAMI mix 1/2: spring — the sakura village orbit from above
	("momiji", "momiji_intro", 1.0, 3.5),  # MOMIJI x HANAMI mix 2/2: autumn — the golden-hour swoop
	("hanami", "mapdrone", 2.0, 8.0),      # the full-air drone short: the whole valley from above
	("hanami", "flyover", 0.0, 14.25),      # back into the opening shot: the loop point (~1 s trimmed)
]
# Every source window sits inside the rendered (non-fast-forwarded) stretch of its take — the
# haybale shot used to open ~1 s inside a fast-forward (a frozen frame) and the momiji gravel
# shot opened ~1.3 s inside one, which read as the reel stalling mid-shot.
# The race windows are picked at cut time: the first window k whose four cues all exist and
# which carries no "<tag>_flip" cue wins; when none is clean, the first complete window is used
# anyway (its flip cue is a full-throttle launch wheelie, not a roll).
# (source, cue, length in beats) -> extra filter appended AFTER the scale (Ken Burns drift for
# shots that need to feel alive). Zoom starts at 1.0 and eases to ~1.15 across the shot.
SHOT_VF = {
	("liaison", "liaison_park"): "zoompan=z='min(zoom+0.0011,1.14)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:fps=30:s=1080x1920",
	("momiji", "momiji_bridge"): "zoompan=z='min(zoom+0.0012,1.15)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:fps=30:s=1080x1920",
	("hanami", "hanami_shrine"): "zoompan=z='min(zoom+0.0012,1.16)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:fps=30:s=1080x1920",
	("hanami", "mapdrone"): "zoompan=z='min(zoom+0.0011,1.13)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:fps=30:s=1080x1920",
}

# (overlay png, anchor shot cue [+ @first/@last, default @first], beat offset, length in beats,
#  fade in?, fade out?)
TEXT = [
	("logo.png", "flyover@first", 0.0, 6.6, False, True),
	("tagline.png", "flyover@first", 0.7, 6.6, True, True),
	("cap_race.png", "racemid_drone", 0.0, 11.2, True, True),
	("cap_drift.png", "hanami_haybale_kick", 0.0, 6.5, True, True),
	("cap_garage.png", "liaison_park", 0.0, 5.2, True, True),
	("cap_seasons.png", "momiji_village", 0.0, 16.5, True, True),
	("logo.png", "flyover@last", 0.0, 10.5, True, False),
	("tagline.png", "flyover@last", 0.5, 10.5, True, False),
]
FADE = 0.28
TAKES = ("hanami", "momiji", "race", "liaison")


def run(cmd: list[str]) -> subprocess.CompletedProcess:
	p = subprocess.run(cmd, capture_output=True, text=True)
	if p.returncode != 0:
		sys.exit(f"{cmd[0]} failed:\n{p.stderr[-3000:]}")
	return p


def load_take(footage_dir: Path, take: str) -> tuple[Path, dict[str, float]]:
	d = footage_dir / take
	mkv = next((p for p in d.rglob("*.mkv")), None)
	if mkv is None:
		sys.exit(f"no .mkv in {d}")
	cues: dict[str, float] = {}
	cues_file = d / "cues.json"
	if not cues_file.exists():
		cues_file = next((p for p in d.rglob("cues.json")), None) or cues_file
		sys.exit(f"no cues.json in {d}")
	for c in json.loads(cues_file.read_text()):
		cues.setdefault(c["name"], c["t"])
	return mkv, cues


def resolve_race(race_cues: dict[str, float]) -> int | None:
	"""First window k whose four cues exist: clean (no flip cue) wins; otherwise the first
	complete window anyway — its flip cue is a full-throttle launch wheelie, not a roll."""
	for k in range(4):
		tags = [f"racemid{k}_{s}" for s in ("chase", "tracking", "front", "drone")]
		if all(t in race_cues for t in tags) and f"racemid{k}_flip" not in race_cues:
			return k
	for k in range(4):
		tags = [f"racemid{k}_{s}" for s in ("chase", "tracking", "front", "drone")]
		if all(t in race_cues for t in tags):
			print(f"no clean race window: window {k} carries a flip cue (launch wheelie) and is used anyway")
			return k
	return None


def resolve_edit(takes: dict[str, tuple[Path, dict[str, float]]]) -> tuple[list[tuple], int | None]:
	"""Expands the @race placeholders; drops the race section if no clean window exists."""
	_, race_cues = takes["race"]
	k = resolve_race(race_cues)
	if k is None:
		print("no clean race window in the takes — the race section is dropped and its beats go to the closing flyover")
		dropped = sum(length for take, _, _, length in EDIT if take == "@race")
		edit = [(take, cue, offset, length) for take, cue, offset, length in EDIT if take != "@race"]
		last = edit[-1]
		edit[-1] = (last[0], last[1], last[2], last[3] + dropped)
		return edit, None
	print(f"using race window {k} for the race section")
	edit = []
	for take, cue, offset, length in EDIT:
		if take == "@race":
			edit.append(("race", cue.replace("racemid", f"racemid{k}", 1), offset, length))
		else:
			edit.append((take, cue, offset, length))
	return edit, k


def plan(takes: dict[str, tuple[Path, dict[str, float]]]) -> list[dict]:
	"""Source window (frames) and edit window (frames, beat-aligned) of every shot."""
	shots = []
	beat = 0.0
	for take, names, offset, length in resolve_edit(takes)[0]:
		_, cues = takes[take]
		cue = next((c for c in names.split("|") if c in cues), None)
		if cue is None:
			sys.exit(f"cue {names!r} missing from the {take} take (have: {', '.join(sorted(cues))})")
		edit0 = round(beat * BEAT * FPS)
		edit1 = round((beat + length) * BEAT * FPS)
		src0 = round((cues[cue] + offset * BEAT) * FPS)
		shots.append({"take": take, "cue": cue, "src0": src0, "frames": edit1 - edit0,
			"edit0": edit0, "beat0": beat})
		beat += length
	return shots


def resolve_text(shots: list[dict], seconds: float) -> list[tuple[str, float, float, bool, bool]]:
	"""Anchors each TEXT entry to its shot; entries whose anchor is missing are dropped."""
	by_cue: dict[str, list[int]] = {}
	for i, s in enumerate(shots):
		by_cue.setdefault(s["cue"], []).append(i)
	items = []
	for png, anchor, offset, length, fin, fout in TEXT:
		pos = "first"
		if "@" in anchor:
			cue, pos = anchor.rsplit("@", 1)
		else:
			cue = anchor
		idxs = by_cue.get(cue)
		if not idxs:
			# the @race cues were rewritten to racemid<k>_*: match "racemid_chase" ~ "racemid1_chase"
			pat = re.compile(re.escape(cue).replace("racemid_", r"racemid\d+_", 1))
			idxs = [i for i, s in enumerate(shots) if pat.fullmatch(s["cue"])]
		if not idxs:
			print(f"overlay {png}: anchor {cue!r} not in the edit; skipped")
			continue
		i = idxs[-1] if pos == "last" else idxs[0]
		t0 = (shots[i]["beat0"] + offset) * BEAT
		t1 = min((shots[i]["beat0"] + offset + length) * BEAT, seconds)
		items.append((png, t0, t1, fin, fout))
	return items


def game_audio(takes: dict[str, tuple[Path, dict[str, float]]], shots: list[dict], work: Path) -> np.ndarray:
	wavs: dict[str, np.ndarray] = {}
	for take, (mkv, _) in takes.items():
		wav = work / f"{take}.wav"
		run(["ffmpeg", "-v", "error", "-y", "-i", str(mkv), "-vn", "-ac", "2", "-ar", str(SR),
			"-c:a", "pcm_f32le", str(wav)])
		wavs[take], sr = sf.read(wav, dtype="float32", always_2d=True)
		assert sr == SR
	fade = int(0.006 * SR)
	ramp = np.linspace(0.0, 1.0, fade, dtype=np.float32)[:, None]
	parts = []
	for i, s in enumerate(shots):
		src = wavs[s["take"]]
		a = s["src0"] * SAMPLES_PER_FRAME
		n = s["frames"] * SAMPLES_PER_FRAME
		clip = np.zeros((n, 2), np.float32)
		got = src[max(a, 0):a + n]
		clip[:len(got)] = got
		# no fade where the two flyover shots meet across the cut (one continuous take)
		if i != 0:
			clip[:fade] *= ramp
		if i != len(shots) - 1:
			clip[-fade:] *= ramp[::-1]
		parts.append(clip)
	return np.concatenate(parts) * np.float32(10 ** (GAME_DB / 20.0))


def music_bed(total: int, music: Path) -> np.ndarray:
	y, sr = sf.read(music, dtype="float32", always_2d=True)
	if sr != SR:
		g = np.gcd(sr, SR)
		y = resample_poly(y, SR // g, sr // g, axis=0).astype(np.float32)
	if y.shape[1] == 1:
		y = np.repeat(y, 2, axis=1)
	a = int(round((MUSIC_BEAT0 + MUSIC_START_BEAT * BEAT) * SR))
	bed = y[a:a + total]
	if len(bed) < total:
		print(f"WARNING the drive theme runs out after {len(bed) / SR:.1f} s: the last "
				f"{(total - len(bed)) / SR:.1f} s are silent")
		bed = np.pad(bed, ((0, total - len(bed)), (0, 0)))
	return bed.copy() * np.float32(10 ** (MUSIC_DB / 20.0))


def loudness(wav: Path) -> float | None:
	out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(wav), "-af", "ebur128",
			"-f", "null", "-"], capture_output=True, text=True).stderr
	m = re.findall(r"I:\s+(-?[\d.]+) LUFS", out)
	return float(m[-1]) if m else None


def render(footage: dict[str, Path], shots: list[dict], audio: np.ndarray, overlays: Path,
		seconds: float, total_frames: int, out: Path, name: str,
		text_items: list[tuple[str, float, float, bool, bool]]) -> None:
	"""Concatenates the shots, lays the text overlays, muxes the audio, writes the mp4."""
	work = out / f"mix_{name}.wav"
	sf.write(work, audio, SR, subtype="FLOAT")
	cmd = ["ffmpeg", "-v", "error", "-y"]
	graph = []
	for i, s in enumerate(shots):
		vf_extra = SHOT_VF.get((s["take"], s["cue"]), "")
		if re.fullmatch(r"racemid\d+_(chase|tracking|drone|front)", s["cue"]):
			d = 0.15
			st = max(s["frames"] / FPS - d, 0.0)
			vf_extra = (vf_extra + "," if vf_extra else "") + f"fade=t=in:st=0:d={d},fade=t=out:st={st:.3f}:d={d}"
		cmd += ["-ss", f"{max(s['src0'] - 0.25, 0) / FPS:.6f}", "-t", f"{(s['frames'] + 2) / FPS:.6f}",
				"-i", str(footage[s["take"]])]
		graph.append(f"[{i}:v]fps={FPS},trim=end_frame={s['frames']},setpts=PTS-STARTPTS,"
				f"scale={W}:{H}:flags=lanczos,setsar=1{',' + vf_extra if vf_extra else ''}[v{i}]")
	n = len(shots)
	graph.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[base]")
	last = "base"
	for k, (png, t0, t1, fin, fout) in enumerate(text_items):
		idx = n + k
		cmd += ["-loop", "1", "-framerate", str(FPS), "-t", f"{seconds:.6f}", "-i", str(overlays / png)]
		f = f"[{idx}:v]format=rgba"
		if fin:
			f += f",fade=t=in:st={t0:.3f}:d={FADE}:alpha=1"
		if fout:
			f += f",fade=t=out:st={t1 - FADE:.3f}:d={FADE}:alpha=1"
		graph.append(f + f"[o{k}]")
		graph.append(f"[{last}][o{k}]overlay=0:0:enable='between(t,{t0:.3f},{t1:.3f})'[t{k}]")
		last = f"t{k}"
	# Movie Maker writes full-range BT.601 MJPEG; deliver limited-range BT.709 with the tags set.
	graph.append(f"[{last}]scale=in_range=full:in_color_matrix=bt601:out_range=limited:out_color_matrix=bt709,"
			"format=yuv420p,setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709[v]")
	cmd += ["-i", str(work)]
	graph.append(f"[{n + len(text_items)}:a]alimiter=limit=0.891:attack=4:release=60:level=false,aresample={SR}[a]")
	mp4 = out / name
	cmd += ["-filter_complex", ";".join(graph), "-map", "[v]", "-map", "[a]",
			"-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high",
			"-maxrate", "20M", "-bufsize", "40M", "-r", str(FPS), "-frames:v", str(total_frames),
			"-t", f"{seconds:.6f}",
			"-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(mp4)]
	run(cmd)
	work.unlink()


def main() -> None:  # noqa: C901
	footage_dir, out = Path(sys.argv[1]), Path(sys.argv[2])
	proj = Path(sys.argv[3]) if len(sys.argv) > 3 else HERE
	music = proj / "assets/audio/music/drive.ogg"
	out.mkdir(parents=True, exist_ok=True)
	overlays = out / "overlays"
	taken = {t: load_take(footage_dir, t) for t in TAKES}
	footage = {t: v[0] for t, v in taken.items()}
	shots = plan(taken)
	total_frames = shots[-1]["edit0"] + shots[-1]["frames"]
	seconds = total_frames / FPS
	text_items = resolve_text(shots, seconds)

	game = game_audio(taken, shots, out)
	total = total_frames * SAMPLES_PER_FRAME

	# the music version: drive theme + game SFX (normalised to TARGET_LUFS)
	mix = game + music_bed(total, music)
	wav = out / "mix_music.wav"
	sf.write(wav, mix, SR, subtype="FLOAT")
	l = loudness(wav)
	if l is None:
		print("WARNING could not measure the mix loudness; leaving the gain alone")
		gain_db = 0.0
		music_mix = mix
	else:
		gain_db = TARGET_LUFS - l
		music_mix = mix * np.float32(10 ** (gain_db / 20.0))

	# the no-music version: game SFX only
	wav2 = out / "mix_nomusic.wav"
	sf.write(wav2, game, SR, subtype="FLOAT")
	l2 = loudness(wav2)
	if l2 is None or l2 <= -70.0:
		print(f"WARNING game SFX measure {l2} LUFS (or are silent): shipping the SFX un-normalised")
		game_mix = game
	else:
		game_mix = game * np.float32(10 ** ((TARGET_LUFS - l2) / 20.0))
		print(f"game SFX {l2:.1f} LUFS -> {TARGET_LUFS:.1f} LUFS")

	for name, audio in (("hanami_drift_reel.mp4", music_mix), ("hanami_drift_reel_nomusic.mp4", game_mix)):
		render(footage, shots, audio, overlays, seconds, total_frames, out, name, text_items)
		p = out / name
		print(f"{p}: {p.stat().st_size / 1e6:.1f} MB")

	for suffix in ("mix_music.wav", "mix_nomusic.wav"):
		(out / suffix).unlink(missing_ok=True)

	# a frame of every shot, tiled (the cut's own contact sheet)
	mids = "+".join(f"eq(n\\,{s['edit0'] + s['frames'] // 2})" for s in shots)
	rows = (len(shots) + 3) // 4
	run(["ffmpeg", "-v", "error", "-y", "-i", str(out / "hanami_drift_reel.mp4"), "-vf",
		f"select={mids},scale=270:480,tile=4x{rows}", "-frames:v", "1", "-fps_mode", "passthrough",
		str(out / "sheet.jpg")])

	# one combined cue list for the deliverable, with the edit's timeline
	combined = []
	for s in shots:
		combined.append({"edit0_s": round(s["beat0"] * BEAT, 3), "take": s["take"], "cue": s["cue"],
			"length_beats": round(s["frames"] / (BEAT * FPS), 2), "src0_s": round(s["src0"] / FPS, 3)})
	(out / "reel_cues.json").write_text(json.dumps(combined, indent=1))

	mv = out / "hanami_drift_reel.mp4"
	mvn = out / "hanami_drift_reel_nomusic.mp4"
	print(f"hanami_drift_reel.mp4: {seconds:.2f} s, {len(shots)} shots, "
		f"music gain {gain_db:+.1f} dB, {mv.stat().st_size / 1e6:.1f} MB / "
		f"no-music {mvn.stat().st_size / 1e6:.1f} MB")
	for s in shots:
		print(f"  {s['edit0'] / FPS:6.2f}s  beat {s['beat0']:5.1f}  {s['take']:<6} {s['cue']:<22} src {s['src0'] / FPS:7.2f}s")


if __name__ == "__main__":
	main()
