#!/usr/bin/env python3
"""Swaps re-filmed shots into the finished store video (Game-development-3rd-party, MIT).

    store_splice.py <base.mp4> <take.mkv> <take_cues.json> <out_dir> [<proj_dir>]

The first full take (store_reel.gd + store_cut.py) produced a good 20.8 s video except for its
race shots (our AI car reversed at GO, then raced alone) and one gravel shot (the car rolled).
A second, race-only take (store_reel.gd only=race) films a real launch, a chase behind a rival
and a slow-motion overtake. This script keeps every good shot of the base video and replaces the
bad ones with shots from the new take, on the same beat grid:
  * video: base segments are copied frame-exactly; new segments get the same treatment as in
    store_cut.py (30 fps, BT.601 full range -> BT.709 limited) and their captions drawn on;
  * audio: base segments keep the base mix; new segments are mixed exactly as store_cut.py mixes
    (game audio -3 dB + the same drive.ogg bars -4 dB, times the base mix's normalisation gain)
    and joined with 6 ms crossfades, then the whole track goes through the same -1 dBFS limiter.
Writes hanami_drift_store_20s.mp4 and sheet.jpg to <out_dir>.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

import store_cut as sc

W, H, FPS, SR = sc.W, sc.H, sc.FPS, sc.SR
SPF = sc.SAMPLES_PER_FRAME
BEAT = sc.BEAT
BASE_SHA256 = "fccc8288250e64428eeb9f6322be950c841e52334870ec07d2fc832e6bc6a977"
BASE_GAIN_DB = 3.7  # the base mix's loudness gain (its cut.log: "mix gain +3.7 dB")

# (source, offset, beats): "base" keeps the base video from the same beat; any other name is a cue
# of the new take, offset in beats. The beats add up to the base's 36.
SPLICE = [
	("base", 0.0, 7),  # logo over the flyover; the grid swoop with the stage card
	("racing_1", -2.0, 4),  # countdown, GO on the beat, the launch with HUD + touch controls
	("race_chase_clean", 0.0, 3),  # right behind a rival
	("race_00_tracking", 0.5, 2),  # alongside, going for the pass
	("base", 0.0, 5),  # wide through the hay bales; the valley from above
	("race_01_front", 0.3, 4),  # the overtake in slow motion, from the front
	("base", 0.0, 11),  # Momiji, the gravel hairpin, back to the flyover (the loop)
]
# Captions drawn on new segments only (the base already carries its own), beats on the edit grid.
TEXT = [
	("cap_race.png", 11.2, 15.8, True, True),
	("cap_drift.png", 16.3, 24.6, True, True),  # burnt into the base up to beat 21; continues here
]
FADE = sc.FADE


def frame_of(beat: float) -> int:
	return round(beat * BEAT * FPS)


def plan(cues: dict[str, float]) -> list[dict]:
	shots, beat = [], 0.0
	for src, offset, length in SPLICE:
		e0, e1 = frame_of(beat), frame_of(beat + length)
		shot = {"src": src, "edit0": e0, "frames": e1 - e0, "beat0": beat}
		if src == "base":
			shot["src0"] = e0
		else:
			if src not in cues:
				sys.exit(f"cue {src!r} missing from the take's cues (have: {', '.join(sorted(cues))})")
			shot["src0"] = round((cues[src] + offset * BEAT) * FPS)
		shots.append(shot)
		beat += length
	assert beat == 36, beat
	return shots


def decode_audio(path: Path, work: Path, name: str) -> np.ndarray:
	wav = work / f"{name}.wav"
	sc.run(["ffmpeg", "-v", "error", "-y", "-i", str(path), "-vn", "-ac", "2", "-ar", str(SR),
			"-c:a", "pcm_f32le", str(wav)])
	y, _ = sf.read(wav, dtype="float32", always_2d=True)
	wav.unlink()
	return y


def mix(base: Path, take: Path, shots: list[dict], music: Path, work: Path) -> np.ndarray:
	total = (shots[-1]["edit0"] + shots[-1]["frames"]) * SPF
	out = np.zeros((total, 2), np.float32)
	b = decode_audio(base, work, "base")
	out[:min(total, len(b))] = b[:total]
	t = decode_audio(take, work, "take")
	bed = sc.music_bed(total, music)
	gain = np.float32(10 ** (BASE_GAIN_DB / 20.0))
	g_game = np.float32(10 ** (sc.GAME_DB / 20.0))
	xf = int(0.006 * SR)
	ramp = np.linspace(0.0, 1.0, xf, dtype=np.float32)[:, None]
	for s in shots:
		if s["src"] == "base":
			continue
		a0, n = s["edit0"] * SPF, s["frames"] * SPF
		src0 = s["src0"] * SPF
		game = np.zeros((n, 2), np.float32)
		got = t[max(src0, 0):src0 + n]
		game[:len(got)] = got
		new = (game * g_game + bed[a0:a0 + n]) * gain
		# 6 ms equal crossfades into and out of the base mix around the segment
		new[:xf] = new[:xf] * ramp + out[a0:a0 + xf] * (1 - ramp)
		new[-xf:] = new[-xf:] * ramp[::-1] + out[a0 + n - xf:a0 + n] * (1 - ramp[::-1])
		out[a0:a0 + n] = new
	return out


def main() -> None:
	base, take, cues_path, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
	proj = Path(sys.argv[5]) if len(sys.argv) > 5 else sc.HERE
	out.mkdir(parents=True, exist_ok=True)
	got = subprocess.run(["sha256sum", str(base)], capture_output=True, text=True).stdout.split()[0]
	if got != BASE_SHA256:
		print(f"note: {base} is not the video SPLICE was planned on ({got[:12]}); its beats must match")
	cues: dict[str, float] = {}
	for c in json.loads(cues_path.read_text()):
		cues.setdefault(c["name"], c["t"])
	shots = plan(cues)
	total_frames = shots[-1]["edit0"] + shots[-1]["frames"]
	seconds = total_frames / FPS

	wav = out / "splice_mix.wav"
	sf.write(wav, mix(base, take, shots, proj / "assets/audio/music/drive.ogg", out), SR, subtype="FLOAT")

	overlays = out / "overlays"
	cmd = ["ffmpeg", "-v", "error", "-y"]
	graph, idx = [], 0
	for i, s in enumerate(shots):
		start = max(s["src0"] - 0.25, 0) / FPS
		cmd += ["-ss", f"{start:.6f}", "-t", f"{(s['frames'] + 2) / FPS:.6f}",
				"-i", str(base if s["src"] == "base" else take)]
		v = f"[{idx}:v]fps={FPS},trim=end_frame={s['frames']},setpts=PTS-STARTPTS"
		idx += 1
		if s["src"] == "base":
			graph.append(v + f",format=yuv420p[v{i}]")
			continue
		graph.append(v + f",scale={W}:{H}:flags=lanczos,setsar=1[n{i}_0]")
		last = f"n{i}_0"
		seg0, seg1 = s["edit0"] / FPS, (s["edit0"] + s["frames"]) / FPS
		for k, (png, b0, b1, fin, fout) in enumerate(TEXT):
			t0, t1 = b0 * BEAT, b1 * BEAT
			if t1 <= seg0 or t0 >= seg1:
				continue
			dur = s["frames"] / FPS
			cmd += ["-loop", "1", "-framerate", str(FPS), "-t", f"{dur:.6f}", "-i", str(overlays / png)]
			lt0, lt1 = t0 - seg0, t1 - seg0  # segment-local times
			f = f"[{idx}:v]format=rgba"
			idx += 1
			if fin and lt0 >= 0:
				f += f",fade=t=in:st={lt0:.3f}:d={FADE}:alpha=1"
			if fout and lt1 <= dur:
				f += f",fade=t=out:st={lt1 - FADE:.3f}:d={FADE}:alpha=1"
			graph.append(f + f"[o{i}_{k}]")
			graph.append(f"[{last}][o{i}_{k}]overlay=0:0:enable='between(t,{max(lt0, 0):.3f},{min(lt1, dur):.3f})'[n{i}_{k + 1}]")
			last = f"n{i}_{k + 1}"
		# Movie Maker footage is full-range BT.601 MJPEG; the base is already limited BT.709
		graph.append(f"[{last}]scale=in_range=full:in_color_matrix=bt601:out_range=limited:out_color_matrix=bt709,"
				f"format=yuv420p[v{i}]")
	n = len(shots)
	graph.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0,"
			"setparams=range=tv:colorspace=bt709:color_primaries=bt709:color_trc=bt709[v]")
	cmd += ["-i", str(wav)]
	graph.append(f"[{idx}:a]alimiter=limit=0.891:attack=4:release=60:level=false,aresample={SR}[a]")
	mp4 = out / "hanami_drift_store_20s.mp4"
	cmd += ["-filter_complex", ";".join(graph), "-map", "[v]", "-map", "[a]",
			"-c:v", "libx264", "-preset", "slow", "-crf", "19", "-profile:v", "high",
			"-maxrate", "16M", "-bufsize", "32M", "-r", str(FPS), "-frames:v", str(total_frames),
			"-t", f"{seconds:.6f}", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(mp4)]
	sc.run(cmd)
	wav.unlink()

	mids = "+".join(f"eq(n\\,{s['edit0'] + s['frames'] // 2})" for s in shots)
	sc.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-vf",
			f"select={mids},scale=480:-1,tile=4x2", "-frames:v", "1", "-fps_mode", "passthrough",
			str(out / "sheet.jpg")])
	print(f"{mp4}: {seconds:.2f} s, {n} segments, {sc.loudness(mp4):.1f} LUFS, {mp4.stat().st_size / 1e6:.1f} MB")
	for s in shots:
		print(f"  {s['edit0'] / FPS:6.2f}s  beat {s['beat0']:5.1f}  {s['src']:<18} src {s['src0'] / FPS:7.2f}s")


if __name__ == "__main__":
	main()
