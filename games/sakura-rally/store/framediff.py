import subprocess, sys, json
import numpy as np

W, H = 270, 480

def frames_gray(path, t0=None, t1=None):
    cmd = ["ffmpeg", "-v", "error"]
    if t0 is not None:
        cmd += ["-ss", str(t0)]
    if t1 is not None:
        cmd += ["-t", str(t1 - t0)]
    cmd += ["-i", path, "-vf", f"scale={W}:{H},fps=30", "-f", "rawvideo", "-pix_fmt", "gray", "-"]
    raw = subprocess.check_output(cmd)
    n = len(raw) // (W * H)
    return np.frombuffer(raw, dtype=np.uint8).reshape(n, H, W).astype(np.int16)

def analyze(name, path):
    fr = frames_gray(path)
    n = len(fr)
    diff = np.mean(np.abs(fr[1:] - fr[:-1]), axis=(1, 2))
    p99 = np.percentile(np.abs(fr[1:] - fr[:-1]).reshape(n - 1, -1), 99, axis=1)
    out = []
    out.append(f"## {name}")
    out.append(f"frames={n}  duration={n/30:.3f}s  mean_diff={diff.mean():.3f}  min_diff={diff.min():.3f}")
    thr, minlen = 0.5, 9
    i = 0
    runs = []
    while i < len(diff):
        if diff[i] < thr:
            j = i
            while j < len(diff) and diff[j] < thr:
                j += 1
            if j - i >= minlen:
                runs.append((i / 30, (j + 1) / 30, j - i + 1, float(diff[i:j].mean())))
            i = j
        else:
            i += 1
    if runs:
        out.append(f"STUCK RUNS (>0.3s, MAD<0.5): {len(runs)}")
        for (a, b, ln, m) in runs:
            out.append(f"   t {a:7.2f}s -> {b:7.2f}s  len {ln}f  mad {m:.3f}")
    else:
        out.append("STUCK RUNS: none")
    i = 0
    runs0 = []
    while i < len(diff):
        if diff[i] == 0:
            j = i
            while j < len(diff) and diff[j] == 0:
                j += 1
            if j - i >= 6:
                runs0.append((i / 30, (j + 1) / 30, j - i + 1))
            i = j
        else:
            i += 1
    if runs0:
        out.append(f"EXACT DUPLICATE RUNS (>0.2s): {len(runs0)}")
        for (a, b, ln) in runs0:
            out.append(f"   t {a:7.2f}s -> {b:7.2f}s  len {ln}f")
    else:
        out.append("EXACT DUPLICATE RUNS: none")
    cuts = [(i + 1) / 30 for i in range(len(diff)) if diff[i] > 30]
    out.append(f"HARD CUTS ({len(cuts)}): " + ", ".join(f"{c:.2f}" for c in cuts))
    out.append("per-second motion (mean MAD / mean p99):")
    for s in range(int(n // 30) + 1):
        a, b = s * 30, min((s + 1) * 30, len(diff))
        if b <= a:
            break
        out.append(f"   {s:4d}s  {diff[a:b].mean():7.3f}  {p99[a:b].mean():7.2f}")
    return "\n".join(out)

print(analyze("reel out (published hanami_drift_reel.mp4)", "hanami_drift_reel.mp4"))
print()
print(analyze("race_A take (run 47552740870)", "race_A.mkv"))
print()
print(analyze("momiji_p5 take (run 47623795315)", "momiji_p5.mkv"))
print()
print(analyze("demo store 20s", "demo_store.mp4"))
