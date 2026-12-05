"""Before/after previews of rename_models.py (orthographic, flat shaded, from the reading side)."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from rename_models import Glb

LIGHT = np.array([0.3, 0.8, 0.5]) / np.linalg.norm([0.3, 0.8, 0.5])


def _tris(path: Path):
	g = Glb(path)
	out = []
	mats = g.j.get("materials", [])
	for m in g.j["meshes"]:
		for p in m["primitives"]:
			pos = g.read(p["attributes"]["POSITION"]).astype(float)
			tri = g.read(p["indices"]).astype(int).reshape(-1, 3)
			base = np.array(mats[p["material"]].get("pbrMetallicRoughness", {}).get("baseColorFactor", [1, 1, 1, 1])[:3]) \
				if "material" in p else np.ones(3)
			col = g.read(p["attributes"]["COLOR_0"])[:, :3].astype(float) if "COLOR_0" in p["attributes"] else None
			out.append((pos, tri, base, col))
	return out


def _draw(tris, view, px=900):
	c, R, U, N, w = view
	h = w * 0.42
	img = Image.new("RGB", (px, int(px * h / w)), (60, 70, 80))
	d = ImageDraw.Draw(img)
	polys = []
	for pos, tri, base, col in tris:
		rel = pos - c
		x, y, z = rel @ R, rel @ U, rel @ N
		for t in tri:
			if np.any(np.abs(x[t]) > w / 2 + 0.05) or np.any(np.abs(y[t]) > h / 2 + 0.05) or np.any(np.abs(z[t]) > w) or z[t].mean() < -0.03:
				continue
			a, b, e = pos[t]
			n = np.cross(b - a, e - a)
			ln = np.linalg.norm(n)
			if ln < 1e-12:
				continue
			n /= ln
			if np.dot(n, N) <= 0:  # back face as seen from the reader
				continue
			k = 0.45 + 0.55 * max(0.0, float(np.dot(n, LIGHT)))
			rgb = base * (col[t].mean(0) if col is not None else 1.0) * k
			rgb = np.clip(rgb ** (1 / 2.2), 0, 1)  # linear -> sRGB, roughly
			sx = (x[t] / w + 0.5) * img.width
			sy = (0.5 - y[t] / h) * img.height
			polys.append((z[t].mean(), list(zip(sx, sy)), tuple(int(v * 255) for v in rgb)))
	for _, pts, rgb in sorted(polys, key=lambda p: p[0]):
		d.polygon(pts, fill=rgb)
	return img


def render(old: Path, new: Path, views, outdir: Path) -> None:
	outdir.mkdir(parents=True, exist_ok=True)
	to, tn = _tris(old), _tris(new)
	for i, v in enumerate(views):
		a, b = _draw(to, v), _draw(tn, v)
		im = Image.new("RGB", (a.width, a.height * 2 + 6), (255, 255, 255))
		im.paste(a, (0, 0))
		im.paste(b, (0, a.height + 6))
		im.save(outdir / f"{old.stem}_{i}.png")
