#!/usr/bin/env python3
"""Re-letters the game's name on the upstream 3D models (Game-development-3rd-party, MIT).

    rename_models.py <upstream-project-dir> <out-dir> [--preview <dir>]

Upstream Sakura Rally models carry "SAKURA RALLY" as real geometry (Blender text curves in
Arial Black, see upstream tools/blender): the pink crowd fences, the start arch, the service
workshop's sign and banner, and the windscreen strip of the Sakura car. This build is published as
HANAMI DRIFT, so this script cuts the old lettering out of those meshes and puts the new name in
the same place: same line centre, cap height, extrusion depth and side, vertex colours taken from
the old letters. The letters are made from Dela Gothic One (OFL, the game's own title font). The
rest of every model (every other vertex, material, node) is left byte-for-byte as it was.

The car decal is not extruded: it is projected onto the windscreen band, so the new letters follow
a quadratic fit of the old letters' surface.

Needs numpy, fonttools and mapbox-earcut (pip). prepare.py does not run this: it copies the
committed results (rename/models/*.glb) over the upstream files after checking their SHA-256.
"""
from __future__ import annotations

import hashlib
import json
import struct
import sys
from pathlib import Path

import mapbox_earcut as earcut
import numpy as np
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont

FONT = "assets/fonts/DelaGothicOne-Regular.ttf"
CURVE_STEPS = 2  # segments per quadratic curve: low-poly like the old resolution-1 text curves

# (model, material, old text, new text, selection box (min, max) in glTF space or None, kind)
JOBS = [
	("assets/models/props/banner_fence.glb", "Banner_Ink", "SAKURA RALLY", "HANAMI DRIFT", None, "solid"),
	("assets/models/props/start_arch.glb", "Banner_Ink", "SAKURA RALLY", "HANAMI DRIFT", None, "solid"),
	("assets/models/props/garage_workshop.glb", "Vermilion", "SAKURA RALLY WORKS", "HANAMI DRIFT WORKS",
	 ((-0.5, 4.45, -3.6), (1.6, 4.7, -3.5)), "solid"),
	("assets/models/props/garage_workshop.glb", "Banner_Ink", "SAKURA RALLY", "HANAMI DRIFT", None, "solid"),
	("assets/models/car/rally_car.glb", "Decal_White", "SAKURA RALLY", "HANAMI DRIFT",
	 ((-0.14, 1.25, -0.29), (0.14, 1.31, -0.23)), "decal"),
]
UP = np.array([0.0, 1.0, 0.0])  # glTF is Y-up
MAX_WIDTH_GROWTH = 1.04  # the new line may be at most this much wider than the old one
MIN_CONDENSE = 0.88  # before shrinking, the letters may be narrowed to this much of their width
TRACKING = 0.035  # extra letter spacing (em): Dela Gothic One sets tighter than Arial Black
SPACE = 0.36  # word space (em); Dela Gothic One's own is very narrow

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


# ------------------------------------------------------------------------------------- glb i/o

class Glb:
	def __init__(self, path: Path):
		b = path.read_bytes()
		assert b[:4] == b"glTF"
		jl = struct.unpack("<I", b[12:16])[0]
		self.j = json.loads(b[20:20 + jl])
		o = 20 + jl
		bl = struct.unpack("<I", b[o:o + 4])[0]
		self.bin = bytearray(b[o + 8:o + 8 + bl])
		for k in ("skins", "animations", "images"):
			assert k not in self.j, f"{path}: {k} not supported"

	def read(self, i: int) -> np.ndarray:
		a = self.j["accessors"][i]
		bv = self.j["bufferViews"][a["bufferView"]]
		dt = np.dtype(CT[a["componentType"]])
		n = NC[a["type"]]
		off = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
		stride = bv.get("byteStride", 0) or dt.itemsize * n
		rows = [np.frombuffer(self.bin, dt, n, off + r * stride) for r in range(a["count"])] if stride != dt.itemsize * n \
			else [np.frombuffer(self.bin, dt, n * a["count"], off).reshape(-1, n)]
		arr = np.vstack(rows) if stride != dt.itemsize * n else rows[0].copy()
		if a.get("normalized"):
			arr = arr.astype(np.float64) / np.iinfo(dt).max
		return arr if n > 1 else arr[:, 0]

	def add(self, data: np.ndarray, like: int | None, target: int, kind: str, ctype: int, normalized=False) -> int:
		"""Appends an accessor (and its buffer view) for `data`; returns its index."""
		dt = np.dtype(CT[ctype])
		if normalized:
			data = np.round(np.clip(data, 0, 1) * np.iinfo(dt).max)
		raw = np.ascontiguousarray(data.astype(dt)).tobytes()
		while len(self.bin) % 4:
			self.bin.append(0)
		bv = {"buffer": 0, "byteOffset": len(self.bin), "byteLength": len(raw), "target": target}
		self.bin += raw
		self.j["bufferViews"].append(bv)
		a = {"bufferView": len(self.j["bufferViews"]) - 1, "componentType": ctype, "count": int(len(data)), "type": kind}
		if normalized:
			a["normalized"] = True
		if kind == "VEC3" and target == 34962 and like is not None and "min" in self.j["accessors"][like]:
			a["min"] = [float(v) for v in data.min(0)]
			a["max"] = [float(v) for v in data.max(0)]
		self.j["accessors"].append(a)
		return len(self.j["accessors"]) - 1

	def save(self, path: Path) -> None:
		"""Repacks: drops accessors and buffer views nothing refers to any more."""
		j = self.j
		used_acc = sorted({i for m in j["meshes"] for p in m["primitives"]
						   for i in list(p["attributes"].values()) + ([p["indices"]] if "indices" in p else [])})
		acc_map = {old: new for new, old in enumerate(used_acc)}
		accessors = [j["accessors"][i] for i in used_acc]
		used_bv = sorted({a["bufferView"] for a in accessors})
		bv_map = {}
		new_bin = bytearray()
		views = []
		for old in used_bv:
			bv = dict(j["bufferViews"][old])
			while len(new_bin) % 4:
				new_bin.append(0)
			start = bv.get("byteOffset", 0)
			chunk = self.bin[start:start + bv["byteLength"]]
			bv["byteOffset"] = len(new_bin)
			new_bin += chunk
			bv_map[old] = len(views)
			views.append(bv)
		for a in accessors:
			a["bufferView"] = bv_map[a["bufferView"]]
		for m in j["meshes"]:
			for p in m["primitives"]:
				p["attributes"] = {k: acc_map[v] for k, v in p["attributes"].items()}
				if "indices" in p:
					p["indices"] = acc_map[p["indices"]]
		j["accessors"] = accessors
		j["bufferViews"] = views
		while len(new_bin) % 4:
			new_bin.append(0)
		j["buffers"] = [{"byteLength": len(new_bin)}]
		js = json.dumps(j, separators=(",", ":")).encode()
		js += b" " * (-len(js) % 4)
		out = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(new_bin))
		out += struct.pack("<II", len(js), 0x4E4F534A) + js + struct.pack("<II", len(new_bin), 0x004E4942) + bytes(new_bin)
		path.parent.mkdir(parents=True, exist_ok=True)
		path.write_bytes(out)


# ---------------------------------------------------------------------------------- text shapes

class FlatPen(BasePen):
	def __init__(self, glyphset):
		super().__init__(glyphset)
		self.contours: list[list[tuple[float, float]]] = []
		self._cur: list[tuple[float, float]] = []

	def _moveTo(self, p):
		self._cur = [p]

	def _lineTo(self, p):
		self._cur.append(p)

	def _qCurveToOne(self, p1, p2):
		p0 = self._cur[-1]
		for k in range(1, CURVE_STEPS + 1):
			t = k / CURVE_STEPS
			self._cur.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
							  (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))

	def _curveToOne(self, p1, p2, p3):
		p0 = self._cur[-1]
		for k in range(1, CURVE_STEPS * 2 + 1):
			t = k / (CURVE_STEPS * 2)
			self._cur.append(tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d
								   for a, b, c, d in zip(p0, p1, p2, p3)))

	def _closePath(self):
		c = self._cur
		if len(c) > 1 and np.allclose(c[0], c[-1]):
			c = c[:-1]
		if len(c) >= 3:
			self.contours.append(c)
		self._cur = []

	_endPath = _closePath


def area(c: np.ndarray) -> float:
	x, y = c[:, 0], c[:, 1]
	return 0.5 * float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def inside(pt, poly: np.ndarray) -> bool:
	x, y = pt
	j = len(poly) - 1
	hit = False
	for i in range(len(poly)):
		xi, yi = poly[i]
		xj, yj = poly[j]
		if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
			hit = not hit
		j = i
	return hit


def text_shapes(font: TTFont, text: str) -> tuple[list[tuple[np.ndarray, list[np.ndarray]]], float, float]:
	"""The text as (outer, holes) polygons in font units (outer CCW, holes CW), its width and cap height."""
	gs = font.getGlyphSet()
	cmap = font.getBestCmap()
	em = font["head"].unitsPerEm
	shapes = []
	x = 0.0
	for ch in text:
		if ch == " ":
			x += SPACE * em
			continue
		g = cmap[ord(ch)]
		pen = FlatPen(gs)
		gs[g].draw(pen)
		cs = [np.array(c, float) + (x, 0) for c in pen.contours]
		outers = [c for c in cs if area(c) < 0]  # TrueType: outer contours clockwise
		holes = [c for c in cs if area(c) > 0]
		if not outers and holes:  # a font with the other convention
			outers, holes = holes, []
		for o in outers:
			hs = [h[::-1] for h in holes if inside(h[0], o)]
			shapes.append((o[::-1], hs))  # outer CCW, holes CW
		x += gs[g].width + TRACKING * em
	pts = np.vstack([o for o, _ in shapes])
	return shapes, (pts[:, 0].min(), pts[:, 0].max()), (pts[:, 1].min(), pts[:, 1].max())


def solid(shapes, front: bool = True, back: bool = True, sides: bool = True):
	"""Triangles of the extruded text in a unit slab: (positions (k,3), normals (k,3)), z in [0, 1].

	Flat shaded: every face has its own vertices. Each triangle is wound counter-clockwise seen from
	its normal (glTF front faces)."""
	P, N = [], []

	def tri(a, b, c, n):
		a, b, c, n = (np.asarray(v, float) for v in (a, b, c, n))
		if np.dot(np.cross(b - a, c - a), n) < 0:
			b, c = c, b
		P.extend([a, b, c])
		N.extend([n, n, n])

	for outer, holes in shapes:
		rings = [outer] + holes
		verts = np.vstack(rings)
		ends = np.cumsum([len(r) for r in rings]).astype(np.uint32)
		idx = earcut.triangulate_float64(verts, ends).reshape(-1, 3)
		for t in idx:
			a, b, c = verts[t]
			if front:
				tri((*a, 1), (*b, 1), (*c, 1), (0, 0, 1))
			if back:
				tri((*a, 0), (*b, 0), (*c, 0), (0, 0, -1))
		if sides:
			for r in rings:  # outer CCW, holes CW: the outside of the letter is to the right
				for i in range(len(r)):
					p0, p1 = r[i], r[(i + 1) % len(r)]
					d = p1 - p0
					ln = np.hypot(*d)
					if ln < 1e-9:
						continue
					n = (d[1] / ln, -d[0] / ln, 0)
					tri((*p0, 0), (*p1, 0), (*p1, 1), n)
					tri((*p0, 0), (*p1, 1), (*p0, 1), n)
	return np.array(P), np.array(N)


# ------------------------------------------------------------------------------- old lettering

def components(pos: np.ndarray, tri: np.ndarray) -> np.ndarray:
	"""Connected component id of every triangle (vertices welded by position)."""
	key = np.round(pos / 1e-5).astype(np.int64)
	_, weld = np.unique(key, axis=0, return_inverse=True)
	weld = weld.ravel()
	parent = list(range(int(weld.max()) + 1))

	def find(x):
		while parent[x] != x:
			parent[x] = parent[parent[x]]
			x = parent[x]
		return x

	for t in tri:
		a, b, c = (find(int(weld[k])) for k in t)
		parent[b] = a
		parent[find(c)] = a
	return np.array([find(int(weld[t[0]])) for t in tri])


def word_breaks(text: str) -> list[int]:
	"""Letter counts before each space: "SAKURA RALLY WORKS" -> [6, 11]."""
	out, n = [], 0
	for ch in text:
		if ch == " ":
			out.append(n)
		else:
			n += 1
	return out


def frame_of(verts_by_letter: list[np.ndarray], old_text: str):
	"""Reading frame of one line of old letters: centre, right R, up U, normal N (towards the reader)."""
	allv = np.vstack(verts_by_letter)
	centres = np.array([v.mean(0) for v in verts_by_letter])
	# the line direction: the main axis of the letter centres
	c0 = centres - centres.mean(0)
	axis = np.linalg.svd(c0, full_matrices=False)[2][0]
	order = np.argsort(c0 @ axis)
	pos = (c0 @ axis)[order]
	gaps = np.diff(pos)
	big = sorted(np.argsort(gaps)[-len(word_breaks(old_text)):] + 1) if word_breaks(old_text) else []
	expect = word_breaks(old_text)
	n = len(pos)
	if big == expect:
		R = axis
	elif big == sorted(n - b for b in expect):
		R = -axis
	else:
		raise SystemExit(f"cannot tell the reading direction of {old_text!r}: gaps after {big}, expected {expect}")
	# up: the in-plane direction nearest world up; normal towards the reader (right = up x normal)
	U = UP - np.dot(UP, R) * R
	U /= np.linalg.norm(U)
	N = np.cross(R, U)
	return allv, R, U, N


# ----------------------------------------------------------------------------------- re-letter

def reletter(glb: Glb, material: str, old: str, new: str, box, kind: str, font: TTFont, log: list[str]) -> list:
	names = [m["name"] for m in glb.j["materials"]]
	mi = names.index(material)
	prims = [(m, p) for m in glb.j["meshes"] for p in m["primitives"] if p.get("material") == mi]
	assert len(prims) == 1, f"{material}: {len(prims)} primitives"
	mesh, prim = prims[0]
	attrs = {k: glb.read(v) for k, v in prim["attributes"].items()}
	pos = attrs["POSITION"].astype(np.float64)
	tri = glb.read(prim["indices"]).astype(np.int64).reshape(-1, 3)
	comp = components(pos, tri)
	ids = []
	for c in np.unique(comp):
		v = pos[np.unique(tri[comp == c])]
		if box is None or (np.all(v.min(0) >= box[0]) and np.all(v.max(0) <= box[1])):
			ids.append(c)
	letters = len(old.replace(" ", ""))
	# lines: one per side (front / back) — split the components along the thinnest axis
	cents = np.array([pos[np.unique(tri[comp == c])].mean(0) for c in ids])
	# the letters' thickness axis (their thinnest box side): front and back lines differ along it
	sizes = np.array([np.ptp(pos[np.unique(tri[comp == c])], axis=0) for c in ids])
	ax = int(np.argmin(sizes.mean(0)))
	srt = np.argsort(cents[:, ax])
	if len(ids) == 2 * letters:  # the same line on both faces (the start arch)
		lines = [[ids[k] for k in srt[:letters]], [ids[k] for k in srt[letters:]]]
	else:
		lines = [list(ids)]
	for ln in lines:
		assert len(ln) == letters, f"{material}: a line of {len(ln)} parts, expected {letters} letters of {old!r}"

	shapes, (x0, x1), (y0, y1) = text_shapes(font, new)
	keep = ~np.isin(comp, ids)
	new_pos, new_nrm, new_src, views = [], [], [], []
	for ln in lines:
		vl = [pos[np.unique(tri[comp == c])] for c in ln]
		allv, R, U, N = frame_of(vl, old)
		r = allv @ R
		u = allv @ U
		d = allv @ N
		width, height = r.max() - r.min(), u.max() - u.min()
		centre = R * (r.max() + r.min()) / 2 + U * (u.max() + u.min()) / 2
		s = height / (y1 - y0)  # vertical scale: the old cap height
		sx = s  # horizontal: narrowed (down to MIN_CONDENSE) and only then shrunk to fit the width
		if (x1 - x0) * sx > width * MAX_WIDTH_GROWTH:
			sx = max(width * MAX_WIDTH_GROWTH / (x1 - x0), s * MIN_CONDENSE)
			if (x1 - x0) * sx > width * MAX_WIDTH_GROWTH:
				sx = width * MAX_WIDTH_GROWTH / (x1 - x0)
				s = sx / MIN_CONDENSE
		cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
		if kind == "solid":
			P, Nn = solid(shapes)
			d0, d1 = d.min(), d.max()
			world = (centre + np.outer((P[:, 0] - cx) * sx, R) + np.outer((P[:, 1] - cy) * s, U)
					 + np.outer(d0 + P[:, 2] * (d1 - d0), N))
			# normals of the narrowed letters: the in-plane part scales by the inverse of the stretch
			wn = np.outer(Nn[:, 0] / sx, R) + np.outer(Nn[:, 1] / s, U) + np.outer(Nn[:, 2], N)
			wn /= np.maximum(np.linalg.norm(wn, axis=1, keepdims=True), 1e-12)
		else:  # decal: one face, on a quadratic fit of the old letters' surface
			P, Nn = solid(shapes, back=False, sides=False)
			rr, uu = r - (r.max() + r.min()) / 2, u - (u.max() + u.min()) / 2
			A = np.column_stack([np.ones_like(rr), rr, uu, rr * rr, rr * uu, uu * uu])
			coef = np.linalg.lstsq(A, d, rcond=None)[0]
			pr, pu = (P[:, 0] - cx) * sx, (P[:, 1] - cy) * s
			h = np.column_stack([np.ones_like(pr), pr, pu, pr * pr, pr * pu, pu * pu]) @ coef
			world = centre + np.outer(pr, R) + np.outer(pu, U) + np.outer(h, N)
			# surface normal of the fit: n = N - dh/dr R - dh/du U
			dr = coef[1] + 2 * coef[3] * pr + coef[4] * pu
			du = coef[2] + coef[4] * pr + 2 * coef[5] * pu
			wn = np.outer(np.ones_like(pr), N) - np.outer(dr, R) - np.outer(du, U)
			wn /= np.linalg.norm(wn, axis=1, keepdims=True)
		new_pos.append(world)
		new_nrm.append(wn)
		views.append((centre + N * d.mean(), R, U, N, max(width, (x1 - x0) * sx) * 1.25))
		# every new vertex takes the attributes (colour) of the nearest old letter vertex
		old_idx = np.unique(tri[np.isin(comp, ln)])
		dist = ((world[:, None, :] - pos[old_idx][None, :, :]) ** 2).sum(-1)
		new_src.append(old_idx[dist.argmin(1)])
		log.append(f"  {material}: {old!r} -> {new!r}  centre {np.round(centre + N * d.mean(), 3).tolist()}  "
				   f"reads {np.round(R, 2).tolist()} facing {np.round(N, 2).tolist()}  "
				   f"cap {height:.3f} m (new {(y1 - y0) * s:.3f}, {sx / s:.0%} wide)  width {width:.3f} m -> {(x1 - x0) * sx:.3f}")
	new_pos = np.vstack(new_pos)
	new_nrm = np.vstack(new_nrm)
	new_src = np.concatenate(new_src)

	# rebuild the primitive: the old vertices still used by kept triangles, then the new letters
	kept_tri = tri[keep]
	used = np.unique(kept_tri)
	remap = -np.ones(len(pos), np.int64)
	remap[used] = np.arange(len(used))
	out_tri = np.vstack([remap[kept_tri], len(used) + np.arange(len(new_pos)).reshape(-1, 3)])
	for k, v in prim["attributes"].items():
		a = glb.j["accessors"][v]
		base = attrs[k][used]
		if k == "POSITION":
			add = new_pos
		elif k == "NORMAL":
			add = new_nrm
		else:
			add = attrs[k][new_src]
		data = np.vstack([base.astype(np.float64), np.asarray(add, np.float64)])
		prim["attributes"][k] = glb.add(data, v, 34962, a["type"], a["componentType"], a.get("normalized", False))
	ia = glb.j["accessors"][prim["indices"]]
	ctype = 5125 if out_tri.max() > 65535 else ia["componentType"] if ia["componentType"] != 5121 else 5123
	prim["indices"] = glb.add(out_tri.ravel(), None, 34963, "SCALAR", ctype)
	return views


def sha(p: Path) -> str:
	return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> int:
	args = sys.argv[1:]
	preview = None
	if "--preview" in args:
		i = args.index("--preview")
		preview = Path(args[i + 1])
		del args[i:i + 2]
	proj, out = Path(args[0]), Path(args[1])
	font = TTFont(proj / FONT)
	models = {}
	views = {}
	manifest = {}
	log = []
	for rel, mat, old, new, box, kind in JOBS:
		if rel not in models:
			models[rel] = Glb(proj / rel)
			manifest[rel] = {"upstream_sha256": sha(proj / rel)}
			log.append(rel)
		views.setdefault(rel, []).extend(reletter(models[rel], mat, old, new, box, kind, font, log))
	for rel, glb in models.items():
		dst = out / rel
		glb.save(dst)
		manifest[rel]["sha256"] = sha(dst)
		if preview is not None:
			import preview_models
			preview_models.render(proj / rel, dst, views[rel], preview)
	(out / "manifest.json").write_text(json.dumps(manifest, indent=1) + "\n")
	print("\n".join(log))
	return 0


if __name__ == "__main__":
	sys.exit(main())
