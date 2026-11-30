#!/usr/bin/env python3
"""Butterfly on the Nose — Cutest Cat Picture Showdown, v2.

A tiny WHITE kitten, big face close-up filling most of the frame, huge
glossy eyes looking up at the viewer, a small orange butterfly landing on
its pink nose. Soft pastel garden background, muted bokeh, warm morning
light. One clear small story (butterfly + nose). No text in the image.

Drawn procedurally with Pillow only. Deterministic: fixed seed, no network,
no fetched images. Rendered at 2x (2048) and downscaled to 1024x1024.
"""
import math
import random

from PIL import Image, ImageDraw, ImageFilter

SEED = 20261130
random.seed(SEED)

S = 2            # supersampling factor
W = H = 1024 * S

WHITE = (255, 255, 255)
CREAM = (253, 246, 227)
FUR = (252, 251, 247)
FUR_SHADE = (226, 232, 235)
FUR_WARM = (250, 238, 220)
PINK = (244, 178, 186)
PINK_DARK = (232, 140, 152)
NOSE = (240, 150, 162)
ORANGE = (245, 166, 38)
ORANGE_DARK = (224, 122, 20)
INK = (52, 44, 44)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def new_layer():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def paste(base, layer):
    base.alpha_composite(layer)


def ellipse(draw, box, fill=None, outline=None, width=1):
    draw.ellipse(box, fill=fill, outline=outline, width=width)


def rounded_triangle(draw, p1, p2, p3, fill):
    """Triangle with soft corners: draw thick lines + circles at vertices."""
    draw.line([p1, p2, p3, p1], fill=fill, width=90, joint="curve")
    for p in (p1, p2, p3):
        draw.ellipse([p[0] - 45, p[1] - 45, p[0] + 45, p[1] + 45], fill=fill)


# ---------------------------------------------------------------- background
img = Image.new("RGB", (W, H), CREAM)
# Vertical pastel gradient: pale sky lavender -> soft mint -> warm cream.
top = (234, 240, 248)
mid = (233, 245, 234)
bot = (253, 243, 219)
for y in range(H):
    t = y / (H - 1)
    if t < 0.55:
        c = lerp(top, mid, t / 0.55)
    else:
        c = lerp(mid, bot, (t - 0.55) / 0.45)
    ImageDraw.Draw(img).line([(0, y), (W, y)], fill=c)

# Warm morning sun glow, top right.
glow = new_layer()
gd = ImageDraw.Draw(glow)
gd.ellipse([W * 0.55, -W * 0.35, W * 1.35, W * 0.45],
           fill=(255, 236, 180, 110))
glow = glow.filter(ImageFilter.GaussianBlur(220))
img = Image.alpha_composite(img.convert("RGBA"), glow)

# Soft blurred foliage at the very bottom corners (muted, out of focus).
fol = new_layer()
fd = ImageDraw.Draw(fol)
for cx, cy, r, col in [
    (-60, H + 40, 520, (150, 190, 140, 90)),
    (W + 60, H + 20, 560, (140, 185, 150, 90)),
    (W * 0.08, H + 120, 420, (170, 200, 150, 70)),
    (W * 0.94, H + 140, 400, (165, 195, 145, 70)),
]:
    fd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
fol = fol.filter(ImageFilter.GaussianBlur(90))
img = Image.alpha_composite(img, fol)

# Muted pastel bokeh dots.
bok = new_layer()
bd = ImageDraw.Draw(bok)
bokeh_cols = [(255, 200, 210), (210, 220, 250), (255, 235, 190),
              (200, 235, 210), (245, 205, 225)]
for _ in range(16):
    x = random.uniform(0, W)
    y = random.uniform(0, H * 0.62)
    r = random.uniform(28, 95)
    col = random.choice(bokeh_cols)
    a = random.randint(24, 52)
    bd.ellipse([x - r, y - r, x + r, y + r], fill=col + (a,))
bok = bok.filter(ImageFilter.GaussianBlur(40))
img = Image.alpha_composite(img, bok)

# A few soft blurred blossom dots low in the frame (garden hint, no clutter).
bl = new_layer()
bld = ImageDraw.Draw(bl)
for x, y, r in [(W * 0.07, H * 0.86, 26), (W * 0.93, H * 0.84, 30),
                (W * 0.16, H * 0.93, 20), (W * 0.86, H * 0.94, 22)]:
    bld.ellipse([x - r, y - r, x + r, y + r], fill=(250, 205, 215, 120))
    bld.ellipse([x - r * 0.45, y - r * 0.45, x + r * 0.45, y + r * 0.45],
                fill=(255, 240, 190, 140))
bl = bl.filter(ImageFilter.GaussianBlur(14))
img = Image.alpha_composite(img, bl)

# ------------------------------------------------------------------- kitten
# Head centre / size (face fills most of the frame).
CX, CY = W // 2, int(H * 0.56)
HW, HH = int(W * 0.36), int(H * 0.335)   # half-width / half-height of head

kit = new_layer()
kd = ImageDraw.Draw(kit)

# Ears (behind head): filled triangles on their own layer, lightly blurred
# so the corners round off naturally (vertex circles in the v2 draft made
# ball-tipped "party hat" ears).
ears = new_layer()
ed = ImageDraw.Draw(ears)
ear_l = [(CX - HW + 120, CY - HH + 230), (CX - HW - 60, CY - HH - 270),
         (CX - HW + 400, CY - HH + 20)]
ear_r = [(CX + HW - 120, CY - HH + 230), (CX + HW + 60, CY - HH - 270),
         (CX + HW - 400, CY - HH + 20)]
for ear in (ear_l, ear_r):
    ed.polygon(ear, fill=FUR + (255,))
inner_l = [(CX - HW + 180, CY - HH + 180), (CX - HW - 5, CY - HH - 180),
           (CX - HW + 310, CY - HH + 40)]
inner_r = [(CX + HW - 180, CY - HH + 180), (CX + HW + 5, CY - HH - 180),
           (CX + HW - 310, CY - HH + 40)]
for ear in (inner_l, inner_r):
    ed.polygon(ear, fill=PINK + (255,))
ears = ears.filter(ImageFilter.GaussianBlur(8))
kit.alpha_composite(ears)

# Head: main oval + cheek puffs.
kd.ellipse([CX - HW, CY - HH, CX + HW, CY + HH], fill=FUR + (255,))
kd.ellipse([CX - HW + 40, CY + HH * 0.28, CX - HW * 0.30, CY + HH + 40],
           fill=FUR + (255,))
kd.ellipse([CX + HW * 0.30, CY + HH * 0.28, CX + HW - 40, CY + HH + 40],
           fill=FUR + (255,))

# Fluffy edge tufts around the head outline.
for deg in range(0, 360, 7):
    a = math.radians(deg)
    # skip the very top (ears cover it) and the chin
    if 250 < deg < 290:
        continue
    ex = CX + math.cos(a) * HW * 0.985
    ey = CY + math.sin(a) * HH * 0.985
    r = random.uniform(26, 52)
    kd.ellipse([ex - r, ey - r * 0.8, ex + r, ey + r * 0.8], fill=FUR + (255,))

# Soft shading: cool shadow on the lower-left, warm light upper-right.
sh = new_layer()
sd = ImageDraw.Draw(sh)
sd.ellipse([CX - HW - 60, CY + HH * 0.1, CX - HW * 0.1, CY + HH + 120],
           fill=FUR_SHADE + (70,))
sd.ellipse([CX - HW * 0.55, CY + HH * 0.55, CX + HW * 0.35, CY + HH + 90],
           fill=FUR_SHADE + (45,))
sd.ellipse([CX + HW * 0.35, CY - HH - 40, CX + HW + 80, CY - HH * 0.1],
           fill=FUR_WARM + (90,))
sh = sh.filter(ImageFilter.GaussianBlur(60))
kit.alpha_composite(sh)

# Forehead tuft.
kd.polygon([(CX - 90, CY - HH + 70), (CX - 15, CY - HH - 80),
            (CX + 55, CY - HH + 60), (CX + 135, CY - HH - 45),
            (CX + 160, CY - HH + 90)], fill=FUR + (255,))

# Cheek blush.
blush = new_layer()
bld = ImageDraw.Draw(blush)
bld.ellipse([CX - HW + 60, CY + HH * 0.30, CX - HW * 0.18, CY + HH * 0.62],
            fill=(248, 175, 185, 70))
bld.ellipse([CX + HW * 0.18, CY + HH * 0.30, CX + HW - 60, CY + HH * 0.62],
            fill=(248, 175, 185, 70))
blush = blush.filter(ImageFilter.GaussianBlur(40))
kit.alpha_composite(blush)

# ---------------------------------------------------------------------- eyes
# Huge glossy eyes, looking up at the viewer.
EYE_Y = CY - HH * 0.16
EYE_DX = int(HW * 0.52)
EYE_R = int(W * 0.092)
IRIS = (96, 178, 196)      # soft aqua-blue for a white kitten
IRIS_DARK = (52, 120, 140)

for ex in (CX - EYE_DX, CX + EYE_DX):
    # Eye white / socket shadow.
    kd.ellipse([ex - EYE_R - 14, EYE_Y - EYE_R - 14,
                ex + EYE_R + 14, EYE_Y + EYE_R + 14],
               fill=(255, 255, 255, 255))
    kd.ellipse([ex - EYE_R, EYE_Y - EYE_R, ex + EYE_R, EYE_Y + EYE_R],
               outline=(190, 195, 200, 255), width=6)
    # Iris with radial-ish shading: dark rim, mid tone, lighter top.
    kd.ellipse([ex - EYE_R + 8, EYE_Y - EYE_R + 8,
                ex + EYE_R - 8, EYE_Y + EYE_R - 8], fill=IRIS_DARK + (255,))
    kd.ellipse([ex - EYE_R + 22, EYE_Y - EYE_R + 22,
                ex + EYE_R - 22, EYE_Y + EYE_R - 22], fill=IRIS + (255,))
    kd.ellipse([ex - EYE_R + 46, EYE_Y - EYE_R + 30,
                ex + EYE_R - 60, EYE_Y + EYE_R - 46], fill=(150, 210, 222, 255))
    # Vertical slit pupil (kitten looking up) — widened so it reads feline,
    # not snake-like.
    kd.ellipse([ex - 42, EYE_Y - EYE_R + 26, ex + 42, EYE_Y + EYE_R - 26],
               fill=(24, 22, 26, 255))
    # Big glossy highlights.
    kd.ellipse([ex - EYE_R * 0.62, EYE_Y - EYE_R * 0.72,
                ex - EYE_R * 0.02, EYE_Y - EYE_R * 0.12],
               fill=WHITE + (255,))
    kd.ellipse([ex + EYE_R * 0.30, EYE_Y + EYE_R * 0.42,
                ex + EYE_R * 0.62, EYE_Y + EYE_R * 0.74],
               fill=WHITE + (235,))
    # Upper lid line: soft arc over the top of the eye.
    kd.arc([ex - EYE_R - 6, EYE_Y - EYE_R - 26,
            ex + EYE_R + 6, EYE_Y + EYE_R + 10],
           start=195, end=345, fill=(150, 150, 155, 200), width=10)

# Tiny lashes at the outer corners.
for ex, s in ((CX - EYE_DX, -1), (CX + EYE_DX, 1)):
    for i, (dx, dy, ln) in enumerate([(0, -6, 34), (26, 6, 30), (44, 26, 26)]):
        x0 = ex + s * (EYE_R * 0.86 + dx)
        y0 = EYE_Y - EYE_R * 0.30 + dy
        kd.line([(x0, y0), (x0 + s * ln, y0 - ln * 0.55)],
                fill=(120, 115, 118, 220), width=7)

# ---------------------------------------------------------------- nose + mouth
NOSE_Y = CY + HH * 0.38
# Small pink rounded-triangle nose.
nose = new_layer()
nd = ImageDraw.Draw(nose)
nd.polygon([(CX - 78, NOSE_Y - 42), (CX + 78, NOSE_Y - 42),
            (CX, NOSE_Y + 66)], fill=NOSE + (255,))
nd.ellipse([CX - 78, NOSE_Y - 66, CX + 78, NOSE_Y - 8], fill=NOSE + (255,))
nd.ellipse([CX - 34, NOSE_Y - 52, CX + 10, NOSE_Y - 8],
           fill=(255, 205, 210, 255))
nose = nose.filter(ImageFilter.GaussianBlur(3))
kit.alpha_composite(nose)
# Nostrils.
kd.ellipse([CX - 52, NOSE_Y + 6, CX - 22, NOSE_Y + 30], fill=(190, 90, 105, 255))
kd.ellipse([CX + 22, NOSE_Y + 6, CX + 52, NOSE_Y + 30], fill=(190, 90, 105, 255))
# Little "w" mouth under the nose.
kd.arc([CX - 78, NOSE_Y + 58, CX - 2, NOSE_Y + 138], start=10, end=170,
       fill=(170, 120, 125, 230), width=9)
kd.arc([CX + 2, NOSE_Y + 58, CX + 78, NOSE_Y + 138], start=10, end=170,
       fill=(170, 120, 125, 230), width=9)

# Whiskers: thin, light grey, fanning out.
for side in (-1, 1):
    for i, (dy, droop) in enumerate([(-30, -70), (20, -10), (70, 60)]):
        x0 = CX + side * HW * 0.62
        y0 = NOSE_Y - 10 + dy
        x1 = CX + side * (HW + 130)
        y1 = y0 + droop
        # Slight curve via two segments.
        xm = (x0 + x1) / 2
        ym = (y0 + y1) / 2 - 14
        kd.line([(x0, y0), (xm, ym)], fill=(150, 150, 155, 170), width=6)
        kd.line([(xm, ym), (x1, y1)], fill=(150, 150, 155, 150), width=5)

# ------------------------------------------------------------------ butterfly
# Small orange butterfly landing on the nose: wings spread, body over the
# nose bridge, antennae up. Drawn on its own layer, then pasted.
bf = new_layer()
bd = ImageDraw.Draw(bf)
BX, BY = CX, NOSE_Y - 66          # butterfly centre (on the nose)
WS = 135                          # half wingspan
WH = 96                           # wing height

def wing(cx_sign, upper):
    """One wing as a rotated ellipse pair with dark edge + white dots."""
    lay = new_layer()
    d = ImageDraw.Draw(lay)
    x0, x1 = sorted((BX, BX + cx_sign * WS))
    # Wing body: big ellipse + smaller lobe.
    if upper:
        d.ellipse([x0, BY - WH, x1, BY + 18], fill=ORANGE + (255,))
        lx0, lx1 = sorted((BX + cx_sign * WS * 0.45, BX + cx_sign * WS * 1.02))
        d.ellipse([lx0, BY - WH * 0.45, lx1, BY + 30], fill=ORANGE + (255,))
    else:
        lx0, lx1 = sorted((BX, BX + cx_sign * (WS * 0.72)))
        d.ellipse([lx0, BY - 6, lx1, BY + WH * 0.62],
                  fill=ORANGE_DARK + (255,))
    lay = lay.rotate(18 if upper else -12, center=(BX, BY),
                     resample=Image.BICUBIC)
    return lay

for s in (-1, 1):
    bf.alpha_composite(wing(s, True))
    bf.alpha_composite(wing(s, False))

# Dark wing edges: thin outline hugging the upper wing rim only (v1 draft's
# full arcs read as brown loops). White tip dots stay.
bd = ImageDraw.Draw(bf)
for s in (-1, 1):
    ax0, ax1 = sorted((BX + s * 30, BX + s * (WS + 4)))
    bd.arc([ax0, BY - WH - 2, ax1, BY - 6],
           start=270 if s > 0 else 180, end=90 if s > 0 else 0,
           fill=(150, 90, 40, 255), width=7)
    # White dots near the wing tips.
    for dx, dy, r in [(0.86, -0.72, 15), (0.68, -0.86, 11), (0.97, -0.42, 9)]:
        x = BX + s * WS * dx
        y = BY + WH * dy
        bd.ellipse([x - r, y - r, x + r, y + r], fill=WHITE + (255,))
    # Lower wing dots.
    for dx, dy, r in [(0.55, 0.38, 10), (0.38, 0.52, 8)]:
        x = BX + s * WS * dx
        y = BY + WH * dy
        bd.ellipse([x - r, y - r, x + r, y + r], fill=(255, 240, 200, 255))

# Body: slim dark ellipse over the nose bridge; head + antennae.
bd.ellipse([BX - 13, BY - 46, BX + 13, BY + 52], fill=(70, 45, 35, 255))
bd.ellipse([BX - 16, BY - 62, BX + 16, BY - 30], fill=(70, 45, 35, 255))
for s in (-1, 1):
    bd.line([(BX + s * 8, BY - 56), (BX + s * 44, BY - 118)],
            fill=(70, 45, 35, 255), width=7)
    bd.ellipse([BX + s * 44 - 9, BY - 128, BX + s * 44 + 9, BY - 110],
               fill=(70, 45, 35, 255))

kit.alpha_composite(bf)

# Soft shadow under the butterfly on the nose.
sh2 = new_layer()
sd2 = ImageDraw.Draw(sh2)
sd2.ellipse([BX - 120, BY + 10, BX + 120, BY + 70], fill=(120, 80, 80, 40))
sh2 = sh2.filter(ImageFilter.GaussianBlur(12))
kit.alpha_composite(sh2)

# Gentle fur blur so the head reads soft, not vector-hard.
kit = kit.filter(ImageFilter.GaussianBlur(1.2))
img = Image.alpha_composite(img, kit)

# Warm light wash over the whole scene.
wash = new_layer()
wd = ImageDraw.Draw(wash)
wd.ellipse([W * 0.45, -W * 0.30, W * 1.30, W * 0.40],
           fill=(255, 228, 160, 46))
wash = wash.filter(ImageFilter.GaussianBlur(180))
img = Image.alpha_composite(img, wash)

# Downscale to the gate size and save.
out = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
out.save("entry.png", optimize=True)
print("saved entry.png")
