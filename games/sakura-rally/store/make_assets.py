#!/usr/bin/env python3
"""Store screenshots and the video's text overlays for Sakura Rally (Game-development-3rd-party, MIT).

    make_assets.py <proj_dir> <stills_dir> <out_dir>

<stills_dir> holds the raw 1920x1080 frames store_reel.gd saved from the real game. Writes:
  <out_dir>/screenshots/0N_*.png   five 1920x1080 Play Store screenshots with captions
  <out_dir>/overlays/*.png         full-frame transparent text layers store_cut.py lays on the video
Type and colours are the game's own: Dela Gothic One for titles, Zen Maru Gothic for body text,
Yuji Syuku for the 桜 brush kanji (all OFL, shipped in the game's assets/fonts), and the UI palette
(cream, ink, sakura pink) of scripts/ui/ui_theme.gd.
"""
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
CREAM = (246, 241, 232)
INK = (42, 36, 51)
PINK = (232, 81, 124)
STAMP = (214, 69, 43)

PROJ = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
FONTS = PROJ / "assets/fonts"


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
	return ImageFont.truetype(str(FONTS / name), size)


def TITLE(s: int) -> ImageFont.FreeTypeFont:
	return font("DelaGothicOne-Regular.ttf", s)


def BODY(s: int) -> ImageFont.FreeTypeFont:
	return font("ZenMaruGothic-Medium.ttf", s)


def BOLD(s: int) -> ImageFont.FreeTypeFont:
	return font("ZenMaruGothic-Black.ttf", s)


def BRUSH(s: int) -> ImageFont.FreeTypeFont:
	return font("YujiSyuku-Regular.ttf", s)


def text_w(d: ImageDraw.ImageDraw, s: str, f: ImageFont.FreeTypeFont, spacing: float = 0.0) -> float:
	if not spacing:
		return d.textlength(s, font=f)
	return sum(d.textlength(c, font=f) for c in s) + spacing * (len(s) - 1)


def draw_spaced(d: ImageDraw.ImageDraw, xy: tuple[float, float], s: str, f: ImageFont.FreeTypeFont,
		fill: tuple, spacing: float = 0.0, anchor: str = "ls") -> None:
	"""Text with letter spacing (Pillow has none), left baseline anchored."""
	x, y = xy
	for c in s:
		d.text((x, y), c, font=f, fill=fill, anchor=anchor)
		x += d.textlength(c, font=f) + spacing


def shadow_layer(layer: Image.Image, radius: float, opacity: float, offset: tuple[int, int] = (0, 6)) -> Image.Image:
	"""A soft ink shadow under the opaque parts of an RGBA layer."""
	a = layer.getchannel("A").filter(ImageFilter.GaussianBlur(radius))
	a = a.point(lambda v: int(v * opacity))
	sh = Image.new("RGBA", layer.size, INK + (0,))
	sh.putalpha(a)
	out = Image.new("RGBA", layer.size, (0, 0, 0, 0))
	out.alpha_composite(sh, offset)
	return out


def with_shadow(layer: Image.Image, radius: float = 14, opacity: float = 0.55) -> Image.Image:
	out = shadow_layer(layer, radius, opacity)
	out.alpha_composite(layer)
	return out


def stamp(size: int, kanji: str) -> Image.Image:
	"""The red hanko seal of the title screen, two kanji stacked."""
	im = Image.new("RGBA", (size, int(size * 1.55)), (0, 0, 0, 0))
	d = ImageDraw.Draw(im)
	d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=size // 9, fill=STAMP + (255,))
	d.rounded_rectangle((5, 5, im.width - 6, im.height - 6), radius=size // 11, outline=CREAM + (230,), width=2)
	f = BRUSH(int(size * 0.56))
	for i, c in enumerate(kanji):
		d.text((im.width / 2, im.height * (0.3 + 0.4 * i)), c, font=f, fill=CREAM + (255,), anchor="mm")
	return im.rotate(-4, resample=Image.BICUBIC, expand=True)


# ---------------------------------------------------------------- the logo

# The published name (prepare.py renames it in the game the same way); 桜 stays the brush mark.
NAME = "HANAMI DRIFT"
NAME_JP = "花見"

def logo(scale: float = 1.0) -> Image.Image:
	"""桜 + NAME + seal, the title screen's lock-up, on a transparent layer."""
	s = scale
	im = Image.new("RGBA", (int(2300 * s), int(520 * s)), (0, 0, 0, 0))
	d = ImageDraw.Draw(im)
	kanji_f = BRUSH(int(300 * s))
	word_f = TITLE(int(118 * s))
	kx = 20 * s
	d.text((kx, 410 * s), "桜", font=kanji_f, fill=INK + (255,), anchor="ls")
	kw = d.textlength("桜", font=kanji_f)
	wx = kx + kw + 18 * s
	draw_spaced(d, (wx, 305 * s), NAME, word_f, INK + (255,), spacing=10 * s)
	ww = text_w(d, NAME, word_f, 10 * s)
	sub_f = BOLD(int(40 * s))
	d.text((wx + 4 * s, 380 * s), NAME_JP, font=sub_f, fill=PINK + (255,), anchor="ls")
	sw = d.textlength(NAME_JP, font=sub_f)
	d.line((wx + sw + 26 * s, 367 * s, wx + sw + 96 * s, 367 * s), fill=INK + (150,), width=max(2, int(3 * s)))
	d.text((wx + sw + 116 * s, 378 * s), "A rally through Japan's mountain roads", font=BODY(int(34 * s)),
			fill=INK + (255,), anchor="ls")
	seal = stamp(int(70 * s), "山道")
	im.alpha_composite(seal, (int(wx + ww + 26 * s), int(185 * s)))
	return im.crop(im.getbbox())


def glow(size: tuple[int, int], box: tuple[int, int, int, int], opacity: float, blur: float) -> Image.Image:
	"""A soft cream wash behind dark type, the way the title screen fades its left side."""
	g = Image.new("L", size, 0)
	ImageDraw.Draw(g).rounded_rectangle(box, radius=(box[3] - box[1]) // 2, fill=int(255 * opacity))
	g = g.filter(ImageFilter.GaussianBlur(blur))
	out = Image.new("RGBA", size, CREAM + (0,))
	out.putalpha(g)
	return out


# ---------------------------------------------------------------- captions

def label(kanji: str, word: str, size: int = 30, ink: tuple = CREAM) -> Image.Image:
	"""The small kanji + spaced caps kicker above a headline (as on the title's menu items)."""
	f_k = BOLD(int(size * 1.15))
	f_w = BOLD(size)
	tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
	kw = tmp.textlength(kanji, font=f_k)
	ww = text_w(tmp, word, f_w, size * 0.32)
	pad = int(size * 0.45)
	h = int(size * 1.7)
	im = Image.new("RGBA", (int(kw + ww + pad * 4), h), (0, 0, 0, 0))
	d = ImageDraw.Draw(im)
	d.rounded_rectangle((0, 0, int(kw + pad * 2), h - 1), radius=h // 5, fill=PINK + (255,))
	d.text((pad + kw / 2, h / 2), kanji, font=f_k, fill=CREAM + (255,), anchor="mm")
	draw_spaced(d, (kw + pad * 3, h / 2 + size * 0.36), word, f_w, ink + (255,), spacing=size * 0.32)
	return im


def headline(lines: list[str], size: int, fill: tuple) -> Image.Image:
	f = TITLE(size)
	tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
	lh = int(size * 1.12)
	w = int(max(text_w(tmp, s, f, size * 0.03) for s in lines)) + 8
	im = Image.new("RGBA", (w, lh * len(lines) + int(size * 0.3)), (0, 0, 0, 0))
	d = ImageDraw.Draw(im)
	for i, s in enumerate(lines):
		draw_spaced(d, (0, size + i * lh), s, f, fill + (255,), spacing=size * 0.03)
	return im


def caption_block(kanji: str, kicker: str, lines: list[str], sub: str, size: int, dark: bool) -> Image.Image:
	"""Kicker, headline and one line of body text stacked left-aligned."""
	ink = INK if dark else CREAM
	k = label(kanji, kicker, int(size * 0.3))
	h = headline(lines, size, ink)
	f = BODY(int(size * 0.4))
	tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
	sw = int(tmp.textlength(sub, font=f)) + 8
	gap = int(size * 0.18)
	bar_w = int(size * 0.9)
	total_h = k.height + gap + h.height + gap + int(size * 0.12) + gap + int(size * 0.55)
	im = Image.new("RGBA", (max(k.width, h.width, sw, bar_w), total_h), (0, 0, 0, 0))
	im.alpha_composite(k, (0, 0))
	y = k.height + gap
	im.alpha_composite(h, (0, y))
	y += h.height + gap
	d = ImageDraw.Draw(im)
	d.rounded_rectangle((0, y, bar_w, y + int(size * 0.1)), radius=int(size * 0.05), fill=PINK + (255,))
	y += int(size * 0.12) + gap
	d.text((0, y + int(size * 0.42)), sub, font=f, fill=ink + (255,), anchor="ls")
	return im


def scrim(size: tuple[int, int], corner: str, strength: float) -> Image.Image:
	"""An ink gradient from one corner so cream type reads on any scene."""
	w, h = size
	g = Image.radial_gradient("L").resize((int(w * 1.9), int(h * 2.3)), Image.BICUBIC)
	g = ImageChops.invert(g)
	cx = 0 if "l" in corner else w
	cy = h if "b" in corner else 0
	big = Image.new("L", size, 0)
	big.paste(g, (int(cx - g.width / 2), int(cy - g.height / 2)))
	big = big.point(lambda v: int(min(255, v * strength)))
	out = Image.new("RGBA", size, INK + (0,))
	out.putalpha(big)
	return out


# ---------------------------------------------------------------- screenshots

def load_still(stills: Path, names: list[str]) -> tuple[Image.Image, str]:
	for n in names:
		p = stills / f"{n}.jpg"
		if p.exists():
			return Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS), n
	sys.exit(f"none of the stills {names} exist in {stills}")


def full_bleed(still: Image.Image, block: Image.Image, corner: str = "bl") -> Image.Image:
	im = still.convert("RGBA")
	im.alpha_composite(scrim((W, H), corner, 0.62))
	b = with_shadow(block, 10, 0.5)
	x = 104
	y = H - b.height - 86 if "b" in corner else 80
	im.alpha_composite(b, (x, y))
	return im.convert("RGB")


def framed(still: Image.Image, kanji: str, kicker: str, title: str, sub: str) -> Image.Image:
	"""A gameplay frame with its HUD on a cream card, the caption above it."""
	im = Image.new("RGBA", (W, H), CREAM + (255,))
	d = ImageDraw.Draw(im)
	# soft sakura-pink wash and a few petals, the game's paper texture
	im.alpha_composite(glow((W, H), (W - 820, -260, W + 380, 460), 0.0, 1))
	wash = Image.new("L", (W, H), 0)
	ImageDraw.Draw(wash).ellipse((W - 900, -500, W + 500, 520), fill=70)
	wash = wash.filter(ImageFilter.GaussianBlur(120))
	pink = Image.new("RGBA", (W, H), PINK + (0,))
	pink.putalpha(wash)
	im.alpha_composite(pink)
	scale = 0.74
	sw, sh = int(W * scale), int(H * scale)
	shot = still.resize((sw, sh), Image.LANCZOS).convert("RGBA")
	mask = Image.new("L", (sw, sh), 0)
	ImageDraw.Draw(mask).rounded_rectangle((0, 0, sw - 1, sh - 1), radius=30, fill=255)
	shot.putalpha(mask)
	x, y = (W - sw) // 2, H - sh - 30
	card = Image.new("RGBA", (W, H), (0, 0, 0, 0))
	card.alpha_composite(shot, (x, y))
	im.alpha_composite(shadow_layer(card, 22, 0.35, (0, 12)))
	im.alpha_composite(card)
	d.rounded_rectangle((x - 1, y - 1, x + sw, y + sh), radius=31, outline=INK + (40,), width=2)
	# caption stack above the frame: kicker, headline, one line of body text
	k = label(kanji, kicker, 22, ink=INK)
	h = headline([title], 62, INK)
	f = BODY(30)
	stack = k.height + 8 + h.height + 2 + 34
	top = (y - stack) // 2 + 2
	im.alpha_composite(k, (x, top))
	im.alpha_composite(h, (x, top + k.height + 8))
	d.text((x + 2, top + k.height + 8 + h.height + 30), sub, font=f, fill=INK + (225,), anchor="ls")
	seal = stamp(46, "桜道")
	im.alpha_composite(seal, (x + sw - seal.width, top + 6))
	return im.convert("RGB")


def key_art(still: Image.Image) -> Image.Image:
	im = still.convert("RGBA")
	lg = logo(1.0)
	box = (70, 120, 120 + lg.width, 160 + lg.height)
	im.alpha_composite(glow((W, H), box, 0.82, 60))
	im.alpha_composite(lg, (100, 150))
	k = label("旅", "RACE  ·  TIME ATTACK  ·  FREE ROAM", 26)
	im.alpha_composite(with_shadow(k, 8, 0.35), (112, H - k.height - 80))
	return im.convert("RGB")


SCREENS = [
	("01_hanami_drift", None, ["flyover_a", "flyover_b", "flyover_c"]),
	("02_race_six_rivals", "framed", ["race_pack", "race_pack_b", "race_go"]),
	("03_drift_every_corner", "bleed", ["hanami_smash", "hanami_00_pass", "hanami_02_pass", "race_tracking"]),
	("04_spring_to_autumn", "bleed", ["momiji_drone", "momiji_intro", "momiji_02_pass"]),
	("05_beat_the_clock", "framed", ["time_attack"]),
]
CAPTIONS = {
	"02_race_six_rivals": ("勝", "RACE MODE", "RACE SIX RIVALS", "Two laps, a standing start, every place earned"),
	"03_drift_every_corner": ("走", "DRIFT", ["DRIFT EVERY", "CORNER"], "Tarmac hairpins, gravel esses and hay bales"),
	"04_spring_to_autumn": ("春秋", "TWO SEASONS", ["SPRING TO", "AUTUMN"], "Cherry blossom on Hanami Pass, maples in Momiji Valley"),
	"05_beat_the_clock": ("時", "TIME ATTACK", "BEAT THE CLOCK", "Chase gold medals on every stage"),
}


def screenshots(stills: Path, out: Path) -> None:
	out.mkdir(parents=True, exist_ok=True)
	for name, kind, sources in SCREENS:
		still, used = load_still(stills, sources)
		if kind is None:
			im = key_art(still)
		elif kind == "framed":
			k, kick, title, sub = CAPTIONS[name]
			im = framed(still, k, kick, title, sub)
		else:
			k, kick, lines, sub = CAPTIONS[name]
			im = full_bleed(still, caption_block(k, kick, lines, sub, 104, dark=False))
		im.save(out / f"{name}.png", optimize=True)
		print(f"screenshot {name}.png  <- {used}.jpg")


# ---------------------------------------------------------------- video overlays

def overlay_logo(out: Path) -> None:
	im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
	lg = logo(0.95)
	x, y = (W - lg.width) // 2, (H - lg.height) // 2 - 60
	im.alpha_composite(glow((W, H), (x - 60, y - 30, x + lg.width + 60, y + lg.height + 150), 0.8, 70))
	im.alpha_composite(lg, (x, y))
	im.save(out / "logo.png")


def overlay_tagline(out: Path) -> None:
	im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
	k = label("旅", "RACE  ·  DRIFT  ·  EXPLORE", 30, ink=INK)
	im.alpha_composite(k, ((W - k.width) // 2, H // 2 + 110))
	im.save(out / "tagline.png")


def overlay_caption(out: Path, name: str, kanji: str, kicker: str, lines: list[str]) -> None:
	im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
	sc = scrim((W, H), "bl", 0.5)
	im.alpha_composite(sc)
	k = label(kanji, kicker, 28)
	h = headline(lines, 92, CREAM)
	block = Image.new("RGBA", (max(k.width, h.width), k.height + 14 + h.height), (0, 0, 0, 0))
	block.alpha_composite(k, (0, 0))
	block.alpha_composite(h, (0, k.height + 14))
	b = with_shadow(block, 10, 0.55)
	im.alpha_composite(b, (100, H - b.height - 90))
	im.save(out / name)


def overlays(out: Path) -> None:
	out.mkdir(parents=True, exist_ok=True)
	overlay_logo(out)
	overlay_tagline(out)
	overlay_caption(out, "cap_race.png", "勝", "RACE MODE", ["RACE SIX RIVALS"])
	overlay_caption(out, "cap_drift.png", "走", "DRIFT", ["DRIFT EVERY CORNER"])
	overlay_caption(out, "cap_seasons.png", "春秋", "TWO SEASONS", ["SPRING TO AUTUMN"])
	print("overlays:", ", ".join(sorted(p.name for p in out.glob("*.png"))))


def main() -> None:
	stills, out = Path(sys.argv[2]), Path(sys.argv[3])
	overlays(out / "overlays")
	if stills.is_dir() and any(stills.glob("*.jpg")):
		screenshots(stills, out / "screenshots")


if __name__ == "__main__":
	main()
