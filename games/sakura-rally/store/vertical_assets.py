#!/usr/bin/env python3
"""Text overlays for the HANAMI DRIFT vertical reel (9:16, 1080x1920). MIT license.

    vertical_assets.py <proj_dir> <out_dir>

<out_dir>/overlays/*.png are full-frame transparent layers vertical_cut.py lays on the video.
Same type and palette as the store assets (Dela Gothic One / Zen Maru Gothic / Yuji Syuku, cream /
ink / sakura pink), laid out for the phone frame: the lock-up centred, captions low and wide.
"""
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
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
	lh = int(size * 1.18)
	w = int(max(text_w(tmp, s, f, size * 0.03) for s in lines)) + 8
	im = Image.new("RGBA", (w, lh * len(lines) + int(size * 0.3)), (0, 0, 0, 0))
	d = ImageDraw.Draw(im)
	for i, s in enumerate(lines):
		draw_spaced(d, (0, size + i * lh), s, f, fill + (255,), spacing=size * 0.03)
	return im


def scrim(size: tuple[int, int], corner: str, strength: float) -> Image.Image:
	"""An ink gradient from one corner so cream type reads on any scene."""
	w, h = size
	g = Image.radial_gradient("L").resize((int(w * 2.1), int(h * 1.6)), Image.BICUBIC)
	g = ImageChops.invert(g)
	cx = 0 if "l" in corner else w
	cy = h if "b" in corner else 0
	big = Image.new("L", size, 0)
	big.paste(g, (int(cx - g.width / 2), int(cy - g.height / 2)))
	big = big.point(lambda v: int(min(255, v * strength)))
	out = Image.new("RGBA", size, INK + (0,))
	out.putalpha(big)
	return out


def overlay_logo(out: Path) -> None:
	im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
	lg = logo(0.52)
	x, y = (W - lg.width) // 2, int(H * 0.40)
	im.alpha_composite(glow((W, H), (max(0, x - 70), y - 40, min(W, x + lg.width + 70), y + lg.height + 160), 0.85, 70))
	im.alpha_composite(lg, (x, y))
	im.save(out / "logo.png")


def overlay_tagline(out: Path) -> None:
	im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
	k = label("旅", "RACE  ·  DRIFT  ·  EXPLORE", 26, ink=INK)
	im.alpha_composite(k, ((W - k.width) // 2, int(H * 0.40) + logo(0.52).height + 60))
	im.save(out / "tagline.png")


def overlay_caption(out: Path, name: str, kanji: str, kicker: str, lines: list[str]) -> None:
	im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
	sc = scrim((W, H), "bl", 0.55)
	im.alpha_composite(sc)
	k = label(kanji, kicker, 26)
	h = headline(lines, 74, CREAM)
	block = Image.new("RGBA", (max(k.width, h.width), k.height + 18 + h.height), (0, 0, 0, 0))
	block.alpha_composite(k, (0, 0))
	block.alpha_composite(h, (0, k.height + 18))
	b = with_shadow(block, 10, 0.55)
	# low and wide, clear of the right edge and of the bottom 15 % (the Reels UI lives there)
	im.alpha_composite(b, (72, H - b.height - 300))
	im.save(out / name)


def overlays(out: Path) -> None:
	out.mkdir(parents=True, exist_ok=True)
	overlay_logo(out)
	overlay_tagline(out)
	overlay_caption(out, "cap_seasons.png", "春秋", "TWO SEASONS", ["SPRING TO", "AUTUMN"])
	overlay_caption(out, "cap_race.png", "勝", "RACE MODE", ["RACE SIX", "RIVALS"])
	overlay_caption(out, "cap_drift.png", "走", "DRIFT", ["DRIFT EVERY", "CORNER"])
	overlay_caption(out, "cap_garage.png", "駐", "PIT STOP", ["MOMIJI VALLEY", "SERVICE PARK"])
	print("overlays:", ", ".join(sorted(p.name for p in out.glob("*.png"))))


def main() -> None:
	out = Path(sys.argv[2])
	overlays(out / "overlays")


if __name__ == "__main__":
	main()
