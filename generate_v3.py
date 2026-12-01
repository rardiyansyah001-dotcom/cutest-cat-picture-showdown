#!/usr/bin/env python3
"""v3 — "A Sip of Kitten" — Cutest Cat Picture Showdown.

Clean-room build: written from scratch, Pillow only, deterministic
(fixed seed, no timestamps, no network, nothing photographed).
2x supersampling: drawn at 2048, downscaled to 1024x1024.

Scene: a tiny grey tabby kitten sitting inside a dusty-blue teacup,
front paws draped over the rim, huge glossy amber eyes looking up at
the viewer, steam rising from the tea and curling into a small heart
above its head. Warm cream background, soft light, nothing else in frame.
"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

random.seed(20261201)

S = 2048            # supersampled canvas
OUT = 1024
OUT_PATH = "entry.png"

# ---------------------------------------------------------------- palette
CREAM_TOP = (250, 238, 214)
CREAM_BOT = (238, 214, 180)
GLOW = (255, 244, 224)
FUR = (158, 145, 133)        # warm grey tabby
FUR_DARK = (110, 98, 88)     # tabby stripes
FUR_LIGHT = (196, 184, 170)  # lighter fur / cheeks
CREAM_FUR = (244, 231, 210)  # muzzle / chest
PINK_EAR = (232, 158, 168)
PINK_NOSE = (228, 118, 138)
EYE_AMBER = (198, 132, 43)
EYE_DARK = (60, 42, 28)
CUP_BLUE = (127, 168, 201)
CUP_BLUE_DARK = (96, 134, 168)
CUP_CREAM = (246, 236, 216)
SAUCER = (168, 192, 210)
SHADOW = (120, 96, 72)

# ---------------------------------------------------------------- helpers
def new_layer():
    return Image.new("RGBA", (S, S), (0, 0, 0, 0))


def paste(base, layer, blur=0):
    if blur:
        layer = layer.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(layer)


def ellipse(d, box, fill=None, outline=None, width=1):
    d.ellipse(box, fill=fill, outline=outline, width=width)


def poly(d, pts, fill=None, outline=None):
    d.polygon(pts, fill=fill, outline=outline)


# ---------------------------------------------------------------- background
img = Image.new("RGB", (S, S), CREAM_TOP)
bg = ImageDraw.Draw(img)
for y in range(S):
    t = y / (S - 1)
    r = int(CREAM_TOP[0] + (CREAM_BOT[0] - CREAM_TOP[0]) * t)
    g = int(CREAM_TOP[1] + (CREAM_BOT[1] - CREAM_TOP[1]) * t)
    b = int(CREAM_TOP[2] + (CREAM_BOT[2] - CREAM_TOP[2]) * t)
    bg.line([(0, y), (S, y)], fill=(r, g, b))

img = img.convert("RGBA")

# soft warm radial glow behind the cup
glow = new_layer()
gd = ImageDraw.Draw(glow)
gd.ellipse([512, 500, 1536, 1900], fill=GLOW + (150,))
paste(img, glow, blur=180)

# faint bokeh dots (muted, few, out of focus)
bokeh = new_layer()
bd = ImageDraw.Draw(bokeh)
for (x, y, r, a) in [
    (300, 420, 70, 46), (1760, 360, 90, 40), (1900, 900, 60, 36),
    (180, 1050, 55, 34), (1650, 1650, 80, 30), (380, 1750, 65, 30),
    (1500, 250, 45, 36),
]:
    bd.ellipse([x - r, y - r, x + r, y + r], fill=(255, 250, 235, a))
paste(img, bokeh, blur=26)

# ---------------------------------------------------------------- floor shadow
sh = new_layer()
sd = ImageDraw.Draw(sh)
sd.ellipse([560, 1620, 1488, 1780], fill=SHADOW + (70,))
paste(img, sh, blur=30)

# ---------------------------------------------------------------- saucer
sau = new_layer()
sd = ImageDraw.Draw(sau)
sd.ellipse([520, 1560, 1528, 1740], fill=SAUCER + (255,))
sd.ellipse([600, 1585, 1448, 1700], fill=CUP_CREAM + (255,))
sd.ellipse([700, 1600, 1348, 1680], fill=(210, 224, 232, 255))
paste(img, sau, blur=2)

# ---------------------------------------------------------------- teacup body (behind kitten head bottom)
cup = new_layer()
cd = ImageDraw.Draw(cup)
# cup body: wide rounded trapezoid, rim at y~1180, base at y~1600
cd.polygon([(560, 1180), (1488, 1180), (1380, 1600), (668, 1600)],
           fill=CUP_BLUE + (255,))
# rim band
cd.ellipse([540, 1140, 1508, 1240], fill=CUP_BLUE_DARK + (255,))
cd.ellipse([570, 1152, 1478, 1228], fill=(70, 95, 125, 255))  # tea surface
cd.ellipse([600, 1160, 1448, 1220], fill=(176, 128, 84, 255))  # tea
# cream band + small heart motif on the cup front
cd.polygon([(588, 1330), (1460, 1330), (1428, 1460), (620, 1460)],
           fill=CUP_CREAM + (255,))
# little pink heart on the band
hx, hy, hs = 1024, 1395, 42
cd.ellipse([hx - hs, hy - hs, hx, hy + hs // 2], fill=PINK_NOSE + (255,))
cd.ellipse([hx, hy - hs, hx + hs, hy + hs // 2], fill=PINK_NOSE + (255,))
cd.polygon([(hx - hs, hy), (hx + hs, hy), (hx, hy + hs)], fill=PINK_NOSE + (255,))
# handle (right side)
cd.ellipse([1440, 1240, 1620, 1460], outline=CUP_BLUE + (255,), width=46)
cd.ellipse([1472, 1272, 1588, 1428], outline=CREAM_TOP + (255,), width=0)
paste(img, cup, blur=2)

# ---------------------------------------------------------------- kitten
# Head: big circle centred (1024, 900), r ~ 400 — fills the frame.
# Ears first (behind head), then head, then face features.
cat = new_layer()
d = ImageDraw.Draw(cat)

# --- ears: filled triangles with rounded feel, bases buried in head
# left ear
poly(d, [(700, 700), (820, 420), (960, 660)], fill=FUR + (255,))
poly(d, [(742, 640), (820, 480), (910, 630)], fill=PINK_EAR + (255,))
# right ear
poly(d, [(1348, 700), (1228, 420), (1088, 660)], fill=FUR + (255,))
poly(d, [(1306, 640), (1228, 480), (1138, 630)], fill=PINK_EAR + (255,))
# ear tip tufts (slightly darker)
poly(d, [(800, 470), (820, 420), (845, 465)], fill=FUR_DARK + (255,))
poly(d, [(1203, 470), (1228, 420), (1248, 465)], fill=FUR_DARK + (255,))

# --- head
ellipse(d, [624, 500, 1424, 1300], fill=FUR + (255,))
# cheek fluff: lighter fur patches on lower cheeks
ellipse(d, [660, 1000, 980, 1290], fill=FUR_LIGHT + (255,))
ellipse(d, [1068, 1000, 1388, 1290], fill=FUR_LIGHT + (255,))
# forehead tabby stripes: three short vertical marks
for cx in (920, 1024, 1128):
    d.rounded_rectangle([cx - 16, 560, cx + 16, 690], radius=16,
                        fill=FUR_DARK + (255,))
# small stripe marks on the cheeks
d.arc([700, 1080, 860, 1240], start=300, end=60, fill=FUR_DARK + (255,), width=14)
d.arc([1188, 1080, 1348, 1240], start=120, end=240, fill=FUR_DARK + (255,), width=14)

# --- muzzle: cream patch
ellipse(d, [864, 1020, 1184, 1240], fill=CREAM_FUR + (255,))

# --- eyes: huge round amber eyes, glossy
for cx in (852, 1196):
    cy = 880
    # eye white (barely visible rim)
    ellipse(d, [cx - 118, cy - 118, cx + 118, cy + 118], fill=(255, 252, 246, 255))
    # iris
    ellipse(d, [cx - 104, cy - 104, cx + 104, cy + 104], fill=EYE_AMBER + (255,))
    # iris shading ring
    d.ellipse([cx - 104, cy - 104, cx + 104, cy + 104],
              outline=(150, 96, 30, 255), width=10)
    # pupil (tall oval, not a slit)
    ellipse(d, [cx - 42, cy - 66, cx + 42, cy + 66], fill=(30, 20, 14, 255))
    # gloss highlights
    ellipse(d, [cx - 62, cy - 78, cx - 6, cy - 22], fill=(255, 255, 255, 235))
    ellipse(d, [cx + 34, cy + 40, cx + 66, cy + 72], fill=(255, 255, 255, 160))

# --- nose: small pink triangle, slightly rounded
poly(d, [(986, 1090), (1062, 1090), (1024, 1140)], fill=PINK_NOSE + (255,))
ellipse(d, [1004, 1082, 1044, 1104], fill=PINK_NOSE + (255,))
# mouth: tiny "w" curve under nose
d.arc([968, 1130, 1024, 1180], start=10, end=170, fill=FUR_DARK + (255,), width=10)
d.arc([1024, 1130, 1080, 1180], start=10, end=170, fill=FUR_DARK + (255,), width=10)

# --- whiskers: short, pale, fanning OUTWARD from the muzzle
for (x0, y0, x1, y1) in [
    (900, 1105, 690, 1075), (900, 1140, 685, 1140), (900, 1175, 695, 1200),
    (1148, 1105, 1358, 1075), (1148, 1140, 1363, 1140), (1148, 1175, 1353, 1200),
]:
    d.line([(x0, y0), (x1, y1)], fill=(255, 250, 240, 200), width=7)

paste(img, cat, blur=1)

# soft blur just on the fur edges is already baked in via blur=1 above.

# ---------------------------------------------------------------- paws over the cup rim
paws = new_layer()
pd = ImageDraw.Draw(paws)
for cx in (800, 1248):
    # paw: rounded shape draped over the rim
    ellipse(pd, [cx - 95, 1140, cx + 95, 1330], fill=FUR + (255,))
    ellipse(pd, [cx - 70, 1160, cx + 70, 1300], fill=FUR_LIGHT + (255,))
    # toe lines
    for dx in (-32, 0, 32):
        pd.line([(cx + dx, 1240), (cx + dx, 1300)], fill=FUR_DARK + (255,), width=8)
    # tiny pink toe beans peeking at the bottom edge
    for dx in (-30, 0, 30):
        ellipse(pd, [cx + dx - 14, 1290, cx + dx + 14, 1318],
                fill=PINK_EAR + (255,))
paste(img, paws, blur=1)

# ---------------------------------------------------------------- steam curling into a heart
steam = new_layer()
sd = ImageDraw.Draw(steam)
# two wavy steam ribbons rising from the tea, left and right of the head
def wavy(x0, y0, x1, y1, amp, steps=60):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        x = x0 + (x1 - x0) * t + amp * math.sin(t * math.pi * 2.2)
        y = y0 + (y1 - y0) * t
        pts.append((x, y))
    return pts

sd.line(wavy(880, 1150, 640, 470, 60), fill=(255, 255, 255, 185), width=24)
sd.line(wavy(1170, 1150, 1408, 470, -60), fill=(255, 255, 255, 185), width=24)
# heart made of steam, floating above the head
hx, hy, hs = 1024, 330, 78
sd.ellipse([hx - hs, hy - hs, hx, hy + hs // 2], fill=(255, 255, 255, 190))
sd.ellipse([hx, hy - hs, hx + hs, hy + hs // 2], fill=(255, 255, 255, 190))
sd.polygon([(hx - hs, hy), (hx + hs, hy), (hx, hy + hs)],
           fill=(255, 255, 255, 190))
paste(img, steam, blur=14)

# ---------------------------------------------------------------- vignette (very subtle warm darkening at corners)
vig = new_layer()
vd = ImageDraw.Draw(vig)
vd.ellipse([-260, -260, S + 260, S + 260], outline=(150, 110, 70, 60), width=420)
paste(img, vig, blur=60)

# ---------------------------------------------------------------- finish
img = img.convert("RGB")
img = img.resize((OUT, OUT), Image.LANCZOS)
img.save(OUT_PATH, optimize=True)
print("saved", OUT_PATH, img.size, img.mode)
