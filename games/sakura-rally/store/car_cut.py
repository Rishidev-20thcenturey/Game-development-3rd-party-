#!/usr/bin/env python3
"""Cuts the HANAMI DRIFT "car status" — a 16:9 (1920x1080, 30 fps), ~20 s, car-only edit for a
social status post. MIT.

    car_cut.py <footage_dir> <out_dir> [<proj_dir>]

<footage_dir> holds the one take the status was filmed in (games/sakura-rally/store/car_status.gd,
run by .github/workflows/sakura-rally-car-status.yml), with its Movie Maker file and cues.json:

    <footage_dir>/car/{car.mkv,cues.json}

The edit (EDIT below, beats on the drive theme's 104 BPM grid, beat 0.577 s) — the car and
nothing else, for a feed cut: the menu flyover (the valley's money shot) -> the tire close-up in slow motion
-> the Senbon-torii gates rush-by -> the full 360° orbit -> the hay-bale hairpin, sideways,
in slow motion. No text, no overlays.

Writes two deliverables to <out_dir>:
  hanami_drift_car_status.mp4          the status with the game's drive theme (music + game SFX)
  hanami_drift_car_status_nomusic.mp4  the same cut with game SFX only (lay a song on top)
and sheet.jpg (a frame of each shot) and car_cues.json.
"""
import json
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
MUSIC_START_BEAT = 56  # the window whose next bar sounds most like its first (as in the store cut)
MUSIC_DB = -4.0
GAME_DB = -3.0
TARGET_LUFS = -14.0

# (source, cue, offset from the cue in beats, length in beats)
EDIT = [
	("car", "car_flyover", 1.0, 14.0),      # the menu swoop: the village, the mountains, the valley
	("car", "car_tire", 2.0, 5.0),          # the tire: low and close, already rolling in slow motion
	("car", "car_torii", 1.0, 6.0),         # through the thousand vermilion gates
	("car", "car_orbit", 1.2, 7.0),         # the whole car, turning around it
	("car", "car_drift", 0.8, 16.0),        # the bales rush-by at slow motion, side -1 roadside
]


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
	cues_file = d / "cues.json"
	if not cues_file.exists():
		cues_file = next((p for p in d.rglob("cues.json")), None) or cues_file
	if not cues_file.exists():
		sys.exit(f"no cues.json in {d}")
	cues: dict[str, float] = {}
	for c in json.loads(cues_file.read_text()):
		cues.setdefault(c["name"], c["t"])
	return mkv, cues


def plan(takes: dict[str, tuple[Path, dict[str, float]]]) -> list[dict]:
	"""Source window (frames) and edit window (frames, beat-aligned) of every shot."""
	shots = []
	beat = 0.0
	for take, cue, offset, length in EDIT:
		_, cues = takes[take]
		if cue not in cues:
			sys.exit(f"cue {cue!r} missing from the {take} take (have: {', '.join(sorted(cues))})")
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


def render(footage: dict[str, Path], shots: list[dict], audio: np.ndarray,
		seconds: float, total_frames: int, out: Path, name: str) -> None:
	"""Concatenates the shots, muxes the audio, writes the mp4."""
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
	# Movie Maker writes full-range BT.601 MJPEG; deliver limited-range BT.709 with the tags set.
	graph.append(f"[base]scale=in_range=full:in_color_matrix=bt601:out_range=limited:out_color_matrix=bt709,"
			"format=yuv420p,setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709[v]")
	cmd += ["-i", str(work)]
	graph.append(f"[{n}:a]alimiter=limit=0.891:attack=4:release=60:level=false,aresample={SR}[a]")
	mp4 = out / name
	cmd += ["-filter_complex", ";".join(graph), "-map", "[v]", "-map", "[a]",
			"-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high",
			"-maxrate", "20M", "-bufsize", "40M", "-r", str(FPS), "-frames:v", str(total_frames),
			"-t", f"{seconds:.6f}",
			"-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(mp4)]
	run(cmd)
	work.unlink()


def main() -> None:
	footage_dir, out = Path(sys.argv[1]), Path(sys.argv[2])
	proj = Path(sys.argv[3]) if len(sys.argv) > 3 else HERE
	music = proj / "assets/audio/music/drive.ogg"
	out.mkdir(parents=True, exist_ok=True)
	taken = {"car": load_take(footage_dir, "car")}
	footage = {t: v[0] for t, v in taken.items()}
	shots = plan(taken)
	total_frames = shots[-1]["edit0"] + shots[-1]["frames"]
	seconds = total_frames / FPS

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

	for name, audio in (("hanami_drift_car_status.mp4", music_mix),
					("hanami_drift_car_status_nomusic.mp4", game_mix)):
		render(footage, shots, audio, seconds, total_frames, out, name)
		p = out / name
		print(f"{p}: {p.stat().st_size / 1e6:.1f} MB")

	for suffix in ("mix_music.wav", "mix_nomusic.wav"):
		(out / suffix).unlink(missing_ok=True)

	# a frame of every shot, tiled (the cut's own contact sheet)
	mids = "+".join(f"eq(n\\,{s['edit0'] + s['frames'] // 2})" for s in shots)
	run(["ffmpeg", "-v", "error", "-y", "-i", str(out / "hanami_drift_car_status.mp4"), "-vf",
		f"select={mids},scale=384:216,tile=5x1", "-frames:v", "1", "-fps_mode", "passthrough",
		str(out / "sheet.jpg")])

	combined = []
	for s in shots:
		combined.append({"edit0_s": round(s["beat0"] * BEAT, 3), "take": s["take"], "cue": s["cue"],
			"length_beats": round(s["frames"] / (BEAT * FPS), 2), "src0_s": round(s["src0"] / FPS, 3)})
	(out / "car_cues.json").write_text(json.dumps(combined, indent=1))

	mv = out / "hanami_drift_car_status.mp4"
	mvn = out / "hanami_drift_car_status_nomusic.mp4"
	print(f"hanami_drift_car_status.mp4: {seconds:.2f} s, {len(shots)} shots, "
		f"music gain {gain_db:+.1f} dB, {mv.stat().st_size / 1e6:.1f} MB / "
		f"no-music {mvn.stat().st_size / 1e6:.1f} MB")
	for s in shots:
		print(f"  {s['edit0'] / FPS:6.2f}s  beat {s['beat0']:5.1f}  {s['take']:<5} {s['cue']:<15} src {s['src0'] / FPS:7.2f}s")


if __name__ == "__main__":
	main()
