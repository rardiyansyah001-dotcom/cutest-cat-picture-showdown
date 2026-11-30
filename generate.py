#!/usr/bin/env python3
"""Draw 'The Box Kitten' — Cutest Cat Picture Showdown entry.

A tiny ginger kitten wedged into a small open cardboard box, head and paws
over the rim, huge glossy eyes looking up at the viewer, one ear flopped,
a red yarn ball beside the box with its thread curling to a paw. Warm
golden-cream background, soft glow, a few muted bokeh dots.

All flat illustration drawn with Pillow shapes; nothing photographed,
nothing fetched from the network. Deterministic: fixed seed, no timestamps.
Drawn at 2x and downscaled to 1024x1024 for smooth edges.

Run:  python3 generate.py   (writes entry.png next to this file)
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

random.seed(20261130)

S = 2                      # supersample factor
W, H = 1024 * S, 1024 * S
OUT = Path(__file__).with_name("entry.png")


def sx(v):
    return v * S


# ---------------------------------------------------------------- palette
CREAM_TOP = (255, 233, 201)
CREAM_BOT = (246, 193, 126)
GLOW = (255, 246, 224)
GINGER = (232, 150, 74)
GINGER_DK = (208, 122, 48)
GINGER_LT = (245, 182, 110)
CREAM_FUR = (255, 241, 220)
WHITE = (255, 255, 255)
PINK = (244, 150, 158)
PINK_DK = (228, 110, 122)
NOSE = (232, 120, 130)
EYE_AMBER = (216, 138, 38)
EYE_AMBER_DK = (176, 104, 22)
PUPIL = (38, 26, 18)
INK = (74, 48, 32)
BOX = (198, 143, 86)
BOX_DK = (172, 116, 62)
BOX_IN = (138, 90, 48)
TAPE = (214, 164, 104)
YARN = (214, 74, 82)
YARN_DK = (178, 48, 58)
BLUSH = (244, 150, 140)


def vgrad(size, top, bottom):
    w, h = size
    base = Image.new("RGB", (1, h))
    px = base.load()
    for y in range(h):
        t = y / max(1, h - 1)
        px[0, y] = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
    return base.resize((w, h))


def soft_circle(draw, cx, cy, r, fill):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill)


def rr_paw(draw, box, fill):
    draw.rounded_rectangle(box, radius=(box[2] - box[0]) // 2, fill=fill)


def heart(draw, cx, cy, s, fill):
    # small heart from two circles + triangle
    draw.ellipse([cx - s, cy - s * 0.9, cx, cy + s * 0.2], fill=fill)
    draw.ellipse([cx, cy - s * 0.9, cx + s, cy + s * 0.2], fill=fill)
    draw.polygon([(cx - s, cy), (cx + s, cy), (cx, cy + s * 1.1)], fill=fill)


def arc_pts(cx, cy, rx, ry, a0, a1, n=24):
    return [(cx + rx * math.cos(math.radians(a)),
             cy + ry * math.sin(math.radians(a)))
            for a in [a0 + (a1 - a0) * i / n for i in range(n + 1)]]


# ---------------------------------------------------------------- canvas
img = vgrad((W, H), CREAM_TOP, CREAM_BOT).convert("RGBA")

# soft radial glow behind the kitten
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
soft_circle(gd, sx(512), sx(500), sx(430), GLOW + (255,))
glow = glow.filter(ImageFilter.GaussianBlur(sx(90)))
img = Image.alpha_composite(img, glow)

# muted bokeh dots, kept away from the face
bok = Image.new("RGBA", (W, H), (0, 0, 0, 0))
bd = ImageDraw.Draw(bok)
bokeh = [
    (120, 150, 46, (255, 214, 140, 70)), (905, 130, 58, (255, 200, 170, 60)),
    (80, 520, 34, (255, 220, 160, 55)), (950, 480, 40, (255, 205, 150, 50)),
    (180, 880, 52, (255, 215, 150, 45)), (880, 900, 60, (255, 205, 160, 45)),
    (700, 90, 26, (255, 255, 255, 60)), (320, 120, 22, (255, 255, 255, 55)),
    (60, 300, 24, (255, 225, 180, 50)), (965, 700, 30, (255, 215, 165, 50)),
]
for (x, y, r, c) in bokeh:
    soft_circle(bd, sx(x), sx(y), sx(r), c)
bok = bok.filter(ImageFilter.GaussianBlur(sx(14)))
img = Image.alpha_composite(img, bok)

# tiny pale hearts drifting up, low-key
hrt = Image.new("RGBA", (W, H), (0, 0, 0, 0))
hd = ImageDraw.Draw(hrt)
heart(hd, sx(150), sx(300), sx(16), (244, 150, 158, 90))
heart(hd, sx(880), sx(250), sx(12), (244, 150, 158, 80))
img = Image.alpha_composite(img, hrt)

d = ImageDraw.Draw(img)

# floor shadow under the box
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
sd = ImageDraw.Draw(sh)
sd.ellipse([sx(512 - 330), sx(895), sx(512 + 330), sx(955)],
           fill=(120, 70, 30, 70))
sh = sh.filter(ImageFilter.GaussianBlur(sx(22)))
img = Image.alpha_composite(img, sh)
d = ImageDraw.Draw(img)

# ---------------------------------------------------------------- box
# inner back wall (visible behind the kitten's chin)
d.polygon([(sx(330), sx(640)), (sx(694), sx(640)),
           (sx(694), sx(740)), (sx(330), sx(740))], fill=BOX_IN)
# open flaps
d.polygon([(sx(330), sx(640)), (sx(238), sx(600)),
           (sx(238), sx(760)), (sx(330), sx(740))], fill=BOX_DK)
d.polygon([(sx(694), sx(640)), (sx(786), sx(600)),
           (sx(786), sx(760)), (sx(694), sx(740))], fill=BOX_DK)
# front face
d.rounded_rectangle([sx(300), sx(690), sx(724), sx(930)],
                    radius=sx(14), fill=BOX)
# tape strip down the front
d.rectangle([sx(494), sx(690), sx(530), sx(930)], fill=TAPE)
# top rim highlight
d.rectangle([sx(300), sx(690), sx(724), sx(700)], fill=(222, 168, 108))
# box edge shading
d.line([sx(300), sx(700), sx(300), sx(920)], fill=BOX_DK, width=sx(4))
d.line([sx(724), sx(700), sx(724), sx(920)], fill=BOX_DK, width=sx(4))

# ---------------------------------------------------------------- yarn ball
# thread curling from the ball up to the right paw (quadratic bezier)
def bezier(p0, p1, p2, n=40):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]
        pts.append((sx(x), sx(y)))
    return pts


thread = Image.new("RGBA", (W, H), (0, 0, 0, 0))
td = ImageDraw.Draw(thread)
td.line(bezier((258, 812), (400, 850), (596, 716)),
        fill=YARN_DK + (255,), width=sx(5))
thread = thread.filter(ImageFilter.GaussianBlur(sx(1)))
img = Image.alpha_composite(img, thread)
d = ImageDraw.Draw(img)
soft_circle(d, sx(252), sx(872), sx(64), YARN)
# thread wraps on the ball
for (a0, a1, ry) in [(200, 340, 30), (150, 300, 52), (20, 160, 44)]:
    pts = arc_pts(sx(252), sx(872), sx(62), sx(ry), a0, a1, 30)
    d.line(pts, fill=YARN_DK, width=sx(5))
# highlight
soft_circle(d, sx(232), sx(850), sx(16), (255, 150, 150, 180))

# ---------------------------------------------------------------- kitten head (own layer, tilted)
head = Image.new("RGBA", (W, H), (0, 0, 0, 0))
hd = ImageDraw.Draw(head)
CX, CY, R = sx(512), sx(500), sx(218)

# ears: right upright, left flopped
# right ear (viewer right)
hd.polygon([(sx(636), sx(336)), (sx(720), sx(262)), (sx(704), sx(404))],
           fill=GINGER)
hd.polygon([(sx(654), sx(342)), (sx(696), sx(296)), (sx(690), sx(382))],
           fill=PINK)
# left ear flopped outward
hd.polygon([(sx(388), sx(336)), (sx(288), sx(312)), (sx(356), sx(412))],
           fill=GINGER)
hd.polygon([(sx(370), sx(344)), (sx(314), sx(326)), (sx(354), sx(388))],
           fill=PINK_DK)

# head
soft_circle(hd, CX, CY, R, GINGER)
# lighter muzzle / cheeks
hd.ellipse([CX - sx(150), CY + sx(20), CX + sx(150), CY + sx(185)],
           fill=CREAM_FUR)
# white chest patch peeking above the box rim (ends just below the rim)
hd.ellipse([CX - sx(110), CY + sx(150), CX + sx(110), CY + sx(245)],
           fill=CREAM_FUR)
# forehead stripes: two gentle arcs, one above each eye
for (ex, ey) in [(428, 360), (596, 360)]:
    pts = arc_pts(sx(ex), sx(ey), sx(36), sx(62), 55, 125, 14)
    hd.line(pts, fill=GINGER_DK, width=sx(9))

# blush
bl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
bld = ImageDraw.Draw(bl)
soft_circle(bld, sx(392), sx(600), sx(34), BLUSH + (110,))
soft_circle(bld, sx(632), sx(600), sx(34), BLUSH + (110,))
bl = bl.filter(ImageFilter.GaussianBlur(sx(10)))
head = Image.alpha_composite(head, bl)
hd = ImageDraw.Draw(head)


def eye(cx, cy, r):
    # big round glossy eye
    soft_circle(hd, cx, cy, r + sx(6), INK)
    soft_circle(hd, cx, cy, r, EYE_AMBER)
    # amber shading: darker top crescent
    hd.pieslice([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=EYE_AMBER_DK)
    soft_circle(hd, cx, cy, int(r * 0.72), EYE_AMBER)
    # pupil: tall oval
    hd.ellipse([cx - int(r * 0.30), cy - int(r * 0.52),
                cx + int(r * 0.30), cy + int(r * 0.52)], fill=PUPIL)
    # catchlights: one big, one small
    soft_circle(hd, cx - int(r * 0.34), cy - int(r * 0.38), int(r * 0.26), WHITE)
    soft_circle(hd, cx + int(r * 0.30), cy + int(r * 0.34), int(r * 0.12), WHITE)


eye(sx(428), sx(492), sx(56))
eye(sx(596), sx(492), sx(56))

# nose: small rounded pink triangle
hd.polygon([(sx(492), sx(578)), (sx(532), sx(578)), (sx(512), sx(600))],
           fill=NOSE)
# mouth: tiny omega curve under the nose
for sgn in (-1, 1):
    pts = arc_pts(sx(512 + sgn * 22), sx(606), sx(22), sx(16), 10, 170, 16)
    hd.line(pts, fill=INK, width=sx(5))
# whiskers: three per side, thin and light, kept close to the muzzle
for (x0, y0, x1, y1) in [
        (360, 566, 286, 548), (360, 590, 290, 590), (364, 612, 296, 630),
        (664, 566, 738, 548), (664, 590, 734, 590), (660, 612, 728, 630)]:
    hd.line([(sx(x0), sx(y0)), (sx(x1), sx(y1))],
            fill=(255, 250, 240), width=sx(4))

# tilt the whole head slightly and paste
head = head.rotate(4, center=(CX, CY), resample=Image.BICUBIC)
img = Image.alpha_composite(img, head)
d = ImageDraw.Draw(img)

# ---------------------------------------------------------------- paws over the rim
for (px, py) in [(408, 700), (616, 700)]:
    d.ellipse([sx(px - 54), sx(py - 34), sx(px + 54), sx(py + 40)],
              fill=CREAM_FUR, outline=GINGER_DK, width=sx(3))
    # toe arcs on the paw front
    for dx in (-20, 0, 20):
        pts = arc_pts(sx(px + dx), sx(py + 26), sx(11), sx(14), 200, 340, 10)
        d.line(pts, fill=GINGER_DK, width=sx(4))

# soft shadows just under each paw
sh2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
s2d = ImageDraw.Draw(sh2)
for (px, py) in [(408, 742), (616, 742)]:
    s2d.ellipse([sx(px - 56), sx(py - 8), sx(px + 56), sx(py + 10)],
                fill=(120, 70, 30, 45))
sh2 = sh2.filter(ImageFilter.GaussianBlur(sx(6)))
img = Image.alpha_composite(img, sh2)

# ---------------------------------------------------------------- finish
img = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
img.save(OUT, optimize=True)
print("wrote", OUT, OUT.stat().st_size, "bytes")
