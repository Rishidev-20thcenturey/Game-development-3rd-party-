#!/usr/bin/env python3
"""Cuts the HANAMI DRIFT vertical reel (9:16, 1080x1920, 30 fps) from three filming takes. MIT.

    vertical_cut.py <footage_dir> <out_dir> [<proj_dir>]

<footage_dir> holds the three takes the reel was filmed in (games/sakura-rally/store/vertical_reel.gd,
one CI job each), each with its Movie Maker file and cues.json:

    <footage_dir>/hanami/{hanami.mkv,cues.json}   the title flyover, the whole-map drone, a Hanami TT
    <footage_dir>/momiji/{momiji.mkv,cues.json}   a Momiji TT at golden hour
    <footage_dir>/race/{race.mkv,cues.json}       a Hanami race, mid-race windows

The edit (EDIT below, seconds land on the drive theme's 104 BPM grid, beat 0.577 s): spring at
Hanami Pass (the logo shot, the start village, the Senbon-torii tunnel, the hay bales in slow
motion, the whole-map drone, the vermilion bridge) -> autumn at Momiji Valley (golden-hour swoop,
village, great torii, stone bridge, a slow-motion gravel hairpin) -> the race (chase, alongside,
a slow-motion overtake, a drone) -> back to the flyover with the logo.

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
	("hanami", "flyover", 0.0, 6),          # logo over the blossom flyover
	("hanami", "hanami_shrine", 0.4, 4),    # the start village from above
	("hanami", "hanami_torii", 0.0, 5),     # through the Senbon-torii tunnel
	("hanami", "hanami_haybale", -1.5, 7),  # sideways past the hay bales, slow motion
	("hanami", "mapdrone", 0.5, 8),         # the whole map from the air
	("hanami", "hanami_bridge", 0.0, 5),    # the vermilion bridge from above
	("momiji", "momiji_intro", 0.3, 5),     # Momiji Valley at golden hour
	("momiji", "momiji_village", 0.0, 4),   # the village, from above
	("momiji", "momiji_torii", 0.0, 4),     # the great torii + the stone lanterns
	("momiji", "momiji_bridge", 0.0, 5),    # the stone bridge, from above
	("momiji", "momiji_gravel", -2.2, 9),   # the gravel hairpin, slow motion
	("race", "racemid0_chase", 0.3, 4.5),   # right behind a rival
	("race", "racemid0_tracking", 0.2, 4.5),  # alongside, going for the pass
	("race", "racemid0_front", 0.3, 5.5),   # the overtake in slow motion, from the front
	("race", "racemid0_drone|racemid1_drone", 0.3, 4.5),
	("hanami", "flyover", 6.0, 12),         # back to the flyover: the logo closes the reel
]
# (overlay png, first beat, last beat, fade in?, fade out?)
TEXT = [
	("logo.png", 0.0, 5.6, False, True),
	("tagline.png", 0.7, 5.6, True, True),
	("cap_seasons.png", 35.5, 42.5, True, True),  # the Momiji transition
	("cap_race.png", 62.5, 70.0, True, True),     # the race section
	("logo.png", 81.5, 94.0, True, False),
	("tagline.png", 82.0, 94.0, True, False),
]
FADE = 0.28
TAKES = ("hanami", "momiji", "race")


def run(cmd: list[str]) -> subprocess.CompletedProcess:
	p = subprocess.run(cmd, capture_output=True, text=True)
	if p.returncode != 0:
		sys.exit(f"{cmd[0]} failed:\n{p.stderr[-3000:]}")
	return p


def load_take(footage_dir: Path, take: str) -> tuple[Path, dict[str, float]]:
	d = footage_dir / take
	mkv = next((p for p in d.glob("*.mkv")), None)
	if mkv is None:
		sys.exit(f"no .mkv in {d}")
	cues: dict[str, float] = {}
	cues_file = d / "cues.json"
	if not cues_file.exists():
		sys.exit(f"no cues.json in {d}")
	for c in json.loads(cues_file.read_text()):
		cues.setdefault(c["name"], c["t"])
	return mkv, cues


def plan(takes: dict[str, tuple[Path, dict[str, float]]]) -> list[dict]:
	"""Source window (frames) and edit window (frames, beat-aligned) of every shot."""
	shots = []
	beat = 0.0
	for take, names, offset, length in EDIT:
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
		seconds: float, total_frames: int, out: Path, name: str) -> None:
	"""Concatenates the shots, lays the text overlays, muxes the audio, writes the mp4."""
	work = out / f"mix_{name}.wav"
	sf.write(work, audio, SR, subtype="FLOAT")
	cmd = ["ffmpeg", "-v", "error", "-y"]
	graph = []
	for i, s in enumerate(shots):
		cmd += ["-ss", f"{max(s['src0'] - 0.25, 0) / FPS:.6f}", "-t", f"{(s['frames'] + 2) / FPS:.6f}",
				"-i", str(footage[s["take"]])]
		graph.append(f"[{i}:v]fps={FPS},trim=end_frame={s['frames']},setpts=PTS-STARTPTS,"
				f"scale={W}:{H}:flags=lanczos,setsar=1[v{i}]")
	n = len(shots)
	graph.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[base]")
	last = "base"
	for k, (png, b0, b1, fin, fout) in enumerate(TEXT):
		idx = n + k
		cmd += ["-loop", "1", "-framerate", str(FPS), "-t", f"{seconds:.6f}", "-i", str(overlays / png)]
		t0, t1 = b0 * BEAT, min(b1 * BEAT, seconds)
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
	graph.append(f"[{n + len(TEXT)}:a]alimiter=limit=0.891:attack=4:release=60:level=false,aresample={SR}[a]")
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
	total = total_frames * SAMPLES_PER_FRAME
	seconds = total_frames / FPS

	game = game_audio(taken, shots, out)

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
		render(footage, shots, audio, overlays, seconds, total_frames, out, name)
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
	beat = 0.0
	for (take, names, offset, length), s in zip(EDIT, shots):
		combined.append({"edit0_s": round(beat * BEAT, 3), "take": take, "cue": s["cue"],
			"length_beats": length, "src0_s": round(s["src0"] / FPS, 3)})
		beat += length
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
