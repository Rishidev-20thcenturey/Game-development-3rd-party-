#!/usr/bin/env python3
"""Cuts the 20-second store video from store_reel.gd's footage (Game-development-3rd-party, MIT).

    store_cut.py <footage.mkv> <cues.json> <out_dir> [<proj_dir>]

Built on upstream's tools/video/cut_demo.py (MIT, Summer Engine). The edit is 36 beats of the
game's drive theme (104 BPM, 20.8 s) and loops seamlessly:
  * every cut lands on a beat;
  * the first and last shots are one continuous take of the title flyover (the last shot ends on
    the frame the first one starts from), under the same logo, so the loop point is invisible;
  * the music is the 36 beats from beat 56 of drive.ogg, the window whose next bar sounds most
    like its first (chroma similarity 0.998), so the music loops too;
  * each shot keeps its own game audio (engine, gravel, slow motion) under the music, the mix
    is normalised to -14 LUFS through a -1 dBFS limiter.
Text overlays are full-frame PNGs (<out_dir>/overlays, made by make_assets.py with the game's fonts).
Writes hanami_drift_store_20s.mp4 (1920x1080, 30 fps, H.264 + AAC) and sheet.jpg.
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
W, H, FPS, SR = 1920, 1080, 30, 48000
SAMPLES_PER_FRAME = SR // FPS
BPM = 103.999
BEAT = 60.0 / BPM
MUSIC_BEAT0 = 0.054  # first beat of drive.ogg (upstream's librosa beat grid)
MUSIC_START_BEAT = 56  # loop window (see the module doc)
MUSIC_DB = -4.0
GAME_DB = -3.0
TARGET_LUFS = -14.0

# (cue, offset from the cue in beats, length in beats). The loop: the first shot starts LOOP
# beats into the flyover take, the last shot is the TAIL beats just before it.
# LOOP: the flyover's first frame, in beats after its cue: the car's close pass under the logo
# (screenshot 01 is a still of it, 2 s after the cue) falls inside the opening shot.
LOOP, TAIL = 2.0, 3
EDIT = [
	("flyover", LOOP, 4),  # logo over the blossom flyover: the car passes close under it
	("race_intro", 1.0, 3),  # the grid of seven from the intro swoop
	("racing_1", -2.0, 4),  # countdown, GO on the beat, the launch with HUD + touch controls
	("race_chase_clean", 0.0, 4),  # right behind a rival
	("race_00_tracking", 0.5, 3),  # alongside, going for the pass
	("race_01_front", 0.3, 4),  # the overtake in slow motion, from the front
	("hanami_smash|hanami_00_pass", -2.0, 3),  # sideways past the hay bales
	("momiji_intro", 0.5, 3),  # Momiji at golden hour (14.4-19.0 s, as in the first take)
	("momiji_00_drone", 1.0, 2),  # the road through the maples
	("momiji_02_pass", -3.0, 3),  # slow motion through the gravel hairpin
	("flyover", LOOP - TAIL, TAIL),  # back to the flyover: the loop point
]
# (overlay png, first beat, last beat, fade in?, fade out?). Beats on the edit's grid.
TEXT = [
	("logo.png", 0.0, 3.5, False, True),
	("tagline.png", 0.0, 0.6, False, True),
	("cap_race.png", 11.2, 17.8, True, True),
	("cap_drift.png", 18.3, 24.7, True, True),
	("cap_seasons.png", 25.3, 32.6, True, True),
	("logo.png", 33.0, 36.0, True, False),
	("tagline.png", 33.4, 36.0, True, False),
]
FADE = 0.28
# A take that ran out of its time budget before the Hanami time trial has no drift shot: its three
# beats go to the race (the launch, the side shot and the slow-motion overtake one beat longer
# each), so Momiji still starts on beat 25 (14.4 s), and the drift caption gives way to the race one.
DRIFT = "hanami_smash|hanami_00_pass"
EDIT_NO_DRIFT = [
	("flyover", LOOP, 4),
	("race_intro", 1.0, 3),
	("racing_1", -2.0, 5),
	("race_chase_clean", 0.0, 4),
	("race_00_tracking", 0.0, 4),
	("race_01_front", 0.3, 5),
] + [e for e in EDIT if e[0].startswith("momiji") or e[0] == "flyover"][1:]
TEXT_NO_DRIFT = [t for t in TEXT if t[0] not in ("cap_race.png", "cap_drift.png")]
TEXT_NO_DRIFT.insert(2, ("cap_race.png", 11.2, 22.4, True, True))

# Hand-picked from the footage index of run 47473810531 (footage seconds), joined by a race take
# filmed in the middle of the race ([store-race 47473810531]: its cues come after a "base_<run>"
# marker): the race in four shots with no start scrum, then one place and one camera per shot.
EDIT_BY_RUN = {"47473810531": [
	("@2.0", 0.0, 4),  # logo over the side tracking shot through the blossoms
	("@13.4", 0.0, 3),  # drone over the grid of seven, before the start (no scrum yet)
	("@29.6", 0.0, 4),  # alone, past the workshop
	("@38.0", 0.0, 3),  # drone swoop over the Momiji gate
	("@52.6", 0.0, 3),  # the drone rising over the start
	("@96.6", 0.0, 9),  # slow motion: the gravel drift towards the camera
	("@102.6", 0.0, 7),  # the valley in autumn, wide
	("flyover", 0.0, TAIL),  # back into the opening shot: the loop point
]}
# the mid-race shots of a [store-race] take, once one is clean (racemid<k>_chase/_tracking/_front/_drone)
EDIT_RACEMID = [
	("racemid0_chase", 0.3, 4),
	("racemid0_tracking", 0.2, 3),
	("racemid0_front", 0.3, 4),
	("racemid1_drone|racemid0_drone", 0.3, 3),
]
TEXT_BY_RUN = {"47473810531": [
	("logo.png", 0.0, 3.5, False, True),
	("tagline.png", 0.0, 0.6, False, True),
	("cap_race.png", 4.3, 10.6, True, True),
	("cap_seasons.png", 11.3, 16.7, True, True),
	("cap_drift.png", 17.3, 24.7, True, True),
	("logo.png", 33.0, 36.0, True, False),
	("tagline.png", 33.4, 36.0, True, False),
]}


def run(cmd: list[str]) -> subprocess.CompletedProcess:
	p = subprocess.run(cmd, capture_output=True, text=True)
	if p.returncode != 0:
		sys.exit(f"{cmd[0]} failed:\n{p.stderr[-3000:]}")
	return p


def plan(cues: dict[str, float]) -> list[dict]:
	"""Source window (frames) and edit window (frames, beat-aligned) of every shot."""
	shots = []
	beat = 0.0
	for names, offset, length in EDIT:
		# "@52.3" is a moment of the footage itself (seconds), picked from the footage index sheets
		if names.startswith("@"):
			cues = {**cues, names: float(names[1:])}
		cue = next((c for c in names.split("|") if c in cues), None)
		if cue is None:
			sys.exit(f"cue {names!r} missing from cues.json (have: {', '.join(sorted(cues))})")
		edit0 = round(beat * BEAT * FPS)
		edit1 = round((beat + length) * BEAT * FPS)
		src0 = round((cues[cue] + offset * BEAT) * FPS)
		shots.append({"cue": cue, "src0": src0, "frames": edit1 - edit0, "edit0": edit0, "beat0": beat})
		beat += length
	# the loop: the last shot must end on the frame the first one starts from
	last, first = shots[-1], shots[0]
	last["src0"] = first["src0"] - last["frames"]
	return shots


def game_audio(footage: Path, shots: list[dict], work: Path) -> np.ndarray:
	wav = work / "footage.wav"
	run(["ffmpeg", "-v", "error", "-y", "-i", str(footage), "-vn", "-ac", "2", "-ar", str(SR),
			"-c:a", "pcm_f32le", str(wav)])
	src, sr = sf.read(wav, dtype="float32", always_2d=True)
	assert sr == SR
	fade = int(0.006 * SR)
	ramp = np.linspace(0.0, 1.0, fade, dtype=np.float32)[:, None]
	parts = []
	for i, s in enumerate(shots):
		a = s["src0"] * SAMPLES_PER_FRAME
		n = s["frames"] * SAMPLES_PER_FRAME
		clip = np.zeros((n, 2), np.float32)
		got = src[max(a, 0):a + n]
		clip[:len(got)] = got
		# no fade where the two flyover shots meet across the loop point (one continuous take)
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
	return y[a:a + total].copy() * np.float32(10 ** (MUSIC_DB / 20.0))


def loudness(wav: Path) -> float:
	out = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(wav), "-af", "ebur128",
			"-f", "null", "-"], capture_output=True, text=True).stderr
	return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", out)[-1])


def main() -> None:  # noqa: C901
	footage, cues_path, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
	proj = Path(sys.argv[4]) if len(sys.argv) > 4 else HERE
	music = proj / "assets/audio/music/drive.ogg"
	out.mkdir(parents=True, exist_ok=True)
	overlays = out / "overlays"
	cues: dict[str, float] = {}
	for c in json.loads(cues_path.read_text()):
		cues.setdefault(c["name"], c["t"])
	global EDIT, TEXT
	run_id = os.environ.get("FOOTAGE_RUN", "")
	if run_id not in EDIT_BY_RUN:
		run_id = next((k for k in EDIT_BY_RUN if f"base_{k}" in cues), run_id)
	if run_id in EDIT_BY_RUN:
		print(f"hand-picked edit for the footage of run {run_id}")
		EDIT, TEXT = EDIT_BY_RUN[run_id], TEXT_BY_RUN[run_id]
	elif not any(c in cues for c in DRIFT.split("|")):
		print("no drift shot in this take (the Hanami time trial was skipped): the race gets its beats")
		EDIT, TEXT = EDIT_NO_DRIFT, TEXT_NO_DRIFT
	shots = plan(cues)
	total_frames = shots[-1]["edit0"] + shots[-1]["frames"]
	total = total_frames * SAMPLES_PER_FRAME
	seconds = total_frames / FPS

	mix = game_audio(footage, shots, out) + music_bed(total, music)
	wav = out / "mix.wav"
	sf.write(wav, mix, SR, subtype="FLOAT")
	gain_db = TARGET_LUFS - loudness(wav)
	sf.write(wav, mix * np.float32(10 ** (gain_db / 20.0)), SR, subtype="FLOAT")

	cmd = ["ffmpeg", "-v", "error", "-y"]
	graph = []
	for i, s in enumerate(shots):
		cmd += ["-ss", f"{max(s['src0'] - 0.25, 0) / FPS:.6f}", "-t", f"{(s['frames'] + 2) / FPS:.6f}",
				"-i", str(footage)]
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
	cmd += ["-i", str(wav)]
	graph.append(f"[{n + len(TEXT)}:a]alimiter=limit=0.891:attack=4:release=60:level=false,aresample={SR}[a]")
	mp4 = out / "hanami_drift_store_20s.mp4"
	cmd += ["-filter_complex", ";".join(graph), "-map", "[v]", "-map", "[a]",
			"-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high",
			"-maxrate", "20M", "-bufsize", "40M", "-r", str(FPS), "-frames:v", str(total_frames), "-t", f"{seconds:.6f}",
			"-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(mp4)]
	run(cmd)

	mids = "+".join(f"eq(n\\,{s['edit0'] + s['frames'] // 2})" for s in shots)
	rows = (len(shots) + 3) // 4
	run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-vf",
			f"select={mids},scale=480:-1,tile=4x{rows}", "-frames:v", "1", "-fps_mode", "passthrough",
			str(out / "sheet.jpg")])
	wav.unlink()
	(out / "footage.wav").unlink(missing_ok=True)
	print(f"{mp4}: {seconds:.2f} s, {len(shots)} shots, mix gain {gain_db:+.1f} dB, "
			f"{mp4.stat().st_size / 1e6:.1f} MB")
	for s in shots:
		print(f"  {s['edit0'] / FPS:6.2f}s  beat {s['beat0']:5.1f}  {s['cue']:<20} src {s['src0'] / FPS:7.2f}s")


if __name__ == "__main__":
	main()
