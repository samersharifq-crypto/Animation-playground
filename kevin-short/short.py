"""The whole Kevin Short (scenes 0-5), clay stop-motion, 1080x1920, 12 fps.
Scene 0 comes from scene0.py; scenes 1-5 are built here with the same helpers.
Timings are estimates until the narration is recorded: every beat lives in the
timeline table below, so re-syncing to the voice means editing numbers only.

Usage:
  python3 short.py A B            -> frames/k_XXXX.png for frames A..B-1
  python3 short.py sheet t1,t2,.. out.png   -> contact sheet at those seconds
"""
import os, sys, math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps
from scipy import ndimage
import scene0 as S

W, H, FPS = S.W, S.H, S.FPS
CREAM, INK, RED = S.CREAM, S.INK, S.RED
CHAR = (52, 48, 46)          # charcoal for ✗ marks
step, jit, font, glow, safe = S.step, S.jit, S.font, S.glow, S.safe

# ------------------------------------------------------------------ timeline (s)
S1, S2, S3, S4, S5, END = 7.5, 17.5, 29.0, 39.0, 48.0, 61.0

# ------------------------------------------------------------------ assets
@functools.lru_cache(None)
def src(name):
    return Image.open(f"images/{name}.jpg").convert("RGB")

@functools.lru_cache(None)
def cutfull(name):
    return Image.open(f"cut/{name}.png").convert("RGBA")

@functools.lru_cache(4096)
def cutq(name, h, mirror=False):
    """Cut-out scaled to height h (quantised so the cache stays small)."""
    h = max(8, int(round(h / 6.0) * 6))
    im = cutfull(name)
    if mirror: im = ImageOps.mirror(im)
    return im.resize((max(1, int(im.width * h / im.height)), h), Image.LANCZOS)

@functools.lru_cache(None)
def sprites(name, minfrac=0.08):
    """Split a sprite sheet cut-out into its separate pieces, ordered in rows."""
    im = cutfull(name)
    a = np.asarray(im.getchannel("A")) > 40
    a = ndimage.binary_closing(a, iterations=3)
    lab, n = ndimage.label(a)
    objs = ndimage.find_objects(lab)
    sizes = ndimage.sum(a, lab, range(1, n + 1))
    out = []
    for i, sl in enumerate(objs):
        if sizes[i] < minfrac * sizes.max(): continue
        y, x = sl
        piece = im.crop((x.start, y.start, x.stop, y.stop))
        m = (lab[sl] == i + 1)
        al = np.asarray(piece.getchannel("A")).copy(); al[~ndimage.binary_dilation(m, iterations=3)] = 0
        piece.putalpha(Image.fromarray(al))
        out.append(((y.start + y.stop) // 2, (x.start + x.stop) // 2, piece))
    rowh = im.height / 4
    out.sort(key=lambda p: (int(p[0] // rowh), p[1]))
    return [p[2] for p in out]

@functools.lru_cache(512)
def spr(name, i, h):
    ps = sprites(name); im = ps[i % len(ps)]
    h = max(8, int(round(h / 4.0) * 4))
    return im.resize((max(1, int(im.width * h / im.height)), h), Image.LANCZOS)

@functools.lru_cache(None)
def blurred(name, r=14, bright=0.8, sat=1.0):
    im = src(name).filter(ImageFilter.GaussianBlur(r))
    im = ImageEnhance.Brightness(im).enhance(bright)
    return ImageEnhance.Color(im).enhance(sat)

def cam(im, cx, cy, zoom, f=0, seed=1, shake=1.5):
    """Like scene0.view but also returns a mapping from source px to screen px."""
    if isinstance(im, str): im = src(im)
    dx, dy, _ = jit(f, seed, shake, 0)
    cw, ch = W / zoom, H / zoom
    x0 = float(np.clip(cx + dx / zoom - cw / 2, 0, max(0, im.width - cw)))
    y0 = float(np.clip(cy + dy / zoom - ch / 2, 0, max(0, im.height - ch)))
    c = im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch)).convert("RGBA")
    return c, (lambda x, y: (int((x - x0) * zoom), int((y - y0) * zoom)))

def put(c, name, M, x, y, h, zoom, f, seed, rot=0, shadow=0.4, mirror=False, boil=True):
    X, Y = M(x, y)
    S.paste(c, cutq(name, h * zoom, mirror), X, Y, f, seed, rot, shadow, boil)

def place(c, im, cx, cy, f=0, seed=1, rot=0, boil=True, alpha=1.0):
    """Paste an RGBA by its centre."""
    if boil:
        dx, dy, dr = jit(f, seed, 2.0, 0.4); cx += dx; cy += dy; rot += dr
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1:
        im = im.copy(); im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    safe(c, im, int(cx - im.width / 2), int(cy - im.height / 2))

def fade(c, color, a):
    if a <= 0: return c
    return Image.blend(c, Image.new("RGBA", c.size, color + (255,)), min(1, a))

def gray(c, k):
    if k <= 0: return c
    rgb = c.convert("RGB")
    g = ImageEnhance.Color(rgb).enhance(1 - 0.92 * k)
    g = ImageEnhance.Brightness(g).enhance(1 - 0.18 * k)
    return g.convert("RGBA")

def saturate(c, k):
    return ImageEnhance.Color(c.convert("RGB")).enhance(k).convert("RGBA")

def clay_box(size, fill, f, seed, radius=46, edge=None):
    """A wobbly clay slab (RGBA) with a soft inner rim."""
    w, h = size
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    r = np.random.default_rng(seed * 31 + f // 2)
    j = lambda: r.normal(0, 2.2)
    d.rounded_rectangle((20 + j(), 20 + j(), w + 20 + j(), h + 20 + j()), radius, fill=fill + (255,))
    rim = tuple(int(v * 0.86) for v in fill) if edge is None else edge
    d.rounded_rectangle((26, 26, w + 14, h + 14), radius - 6, outline=rim + (255,), width=5)
    sh = Image.new("RGBA", im.size, (20, 14, 10, 0)); sh.putalpha(im.getchannel("A").point(lambda v: int(v * .4)))
    out = Image.new("RGBA", (im.width + 24, im.height + 24), (0, 0, 0, 0))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)), (14, 18)); out.alpha_composite(im, (0, 0))
    return out

def text(c, xy, s, size, color, wght=700, anchor="mm"):
    ImageDraw.Draw(c).text(xy, s, font=font(size, wght), fill=color + (255,), anchor=anchor, direction="rtl")

def puff(c, x, y, age, seed, size=1.0, color=(226, 214, 196)):
    """Little clay dust cloud: a few blobs that grow and fade."""
    if age < 0 or age > 0.6: return
    k = age / 0.6
    r = np.random.default_rng(seed)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(7):
        a = r.uniform(0, 2 * math.pi); dist = (40 + 90 * k) * size * r.uniform(.6, 1.1)
        rr = (22 + 30 * k) * size * r.uniform(.7, 1.2)
        px, py = x + math.cos(a) * dist, y + math.sin(a) * dist * .55
        d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=color + (int(230 * (1 - k)),))
    c.alpha_composite(lay)

def xmark(c, x, y, age, size=120):
    """Charcoal ✗ stamped on: slams in large, settles."""
    if age < 0: return
    s = size * (1.5 - .5 * step(age, 0, .1))
    lay = Image.new("RGBA", (int(s * 2.4), int(s * 2.4)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    o = s * 1.2
    for a, b in [((o - s, o - s), (o + s, o + s)), ((o + s, o - s), (o - s, o + s))]:
        d.line(a + b, fill=CHAR + (245,), width=int(s * .32))
    lay = lay.rotate(-6, Image.BICUBIC)
    safe(c, lay, int(x - lay.width / 2), int(y - lay.height / 2))

def check(c, x, y, age, size=60, color=(40, 140, 120)):
    if age < 0: return
    s = size * (1.4 - .4 * step(age, 0, .12))
    d = ImageDraw.Draw(c)
    d.line((x - s, y, x - s * .3, y + s * .7, x + s, y - s * .8), fill=color + (255,), width=int(s * .3), joint="curve")

def bounce(t, t0, t1, y0, y1):
    """Drop from y0 to y1 between t0 and t1 with one clay squash-bounce."""
    if t <= t0: return y0, 1.0
    u = min(1, (t - t0) / (t1 - t0))
    if u < .7:
        v = (u / .7) ** 2; return y0 + (y1 - y0) * v, 1.0
    v = (u - .7) / .3
    return y1 - abs(math.sin(v * math.pi)) * (y1 - y0) * .06, 1 - .12 * math.sin(v * math.pi)

# ------------------------------------------------------------------ captions
# (start, end, words, word times, red words, size)
CAPS = [
    (S1 + .15, S1 + 1.55, ["عامَ", "٢٠١٨"], [S1 + .2, S1 + .6], set(), 90),
    (S1 + 1.55, S1 + 3.1, ["أحضرا", "كيفن", "إلى", "العيادة"], [S1 + 1.6, S1 + 1.9, S1 + 2.25, S1 + 2.5], set(), 84),
    (S1 + 3.1, S1 + 4.9, ["كان", "في", "التاسعة", "عشرة"], [S1 + 3.15, S1 + 3.35, S1 + 3.6, S1 + 3.95], {"التاسعة", "عشرة"}, 86),
    (S1 + 4.9, S1 + 6.3, ["لا", "يذهب", "إلى", "الدراسة"], [S1 + 5.0, S1 + 5.25, S1 + 5.5, S1 + 5.7], {"لا"}, 84),
    (S1 + 6.3, S1 + 7.6, ["ولا", "يحتفظ", "بعمل"], [S1 + 6.4, S1 + 6.7, S1 + 7.0], {"ولا"}, 86),
    (S1 + 7.6, S2, ["ولا", "يتّبع", "أيّ", "قاعدة"], [S1 + 7.7, S1 + 8.05, S1 + 8.4, S1 + 8.65], {"ولا"}, 86),

    (S2 + .15, S2 + 1.5, ["لم", "يكونا", "والدين", "سيّئين"], [S2 + .2, S2 + .4, S2 + .7, S2 + 1.0], set(), 84),
    (S2 + 1.5, S2 + 2.7, ["كانا", "يحاولان", "جاهدين"], [S2 + 1.55, S2 + 1.85, S2 + 2.2], set(), 86),
    (S2 + 2.7, S2 + 3.9, ["لكنّهما", "لم", "يستطيعا"], [S2 + 2.75, S2 + 3.2, S2 + 3.4], set(), 86),
    (S2 + 3.9, S2 + 6.6, ["أن", "يضعا", "له", "أيّ", "حدّ"], [S2 + 3.95, S2 + 4.15, S2 + 4.4, S2 + 4.7, S2 + 4.95], {"أيّ", "حدّ"}, 82),
    (S2 + 6.75, S2 + 8.4, ["خافا", "إن", "طالباه", "بشيء"], [S2 + 6.8, S2 + 7.1, S2 + 7.3, S2 + 7.7], set(), 84),
    (S2 + 8.4, S2 + 9.6, ["أن", "يضغطا", "عليه"], [S2 + 8.45, S2 + 8.7, S2 + 9.0], set(), 86),
    (S2 + 9.6, S3, ["أو", "يصيباه", "بصدمة"], [S2 + 9.65, S2 + 9.85, S2 + 10.1], {"بصدمة"}, 88),

    (S3 + .1, S3 + 1.1, ["فشرح", "كيفن", "فلسفته"], [S3 + .15, S3 + .45, S3 + .7], set(), 86),
    (S3 + 1.1, S3 + 2.3, ["أفعل", "ما", "أريد"], [S3 + 1.15, S3 + 1.45, S3 + 1.65], {"أفعل", "ما", "أريد"}, 92),
    (S3 + 2.3, S3 + 3.4, ["وقتما", "أريد"], [S3 + 2.35, S3 + 2.75], {"وقتما", "أريد"}, 92),
    (S3 + 3.4, S3 + 5.2, ["أبقى", "في", "سريري...", "بقيت"], [S3 + 3.45, S3 + 3.7, S3 + 3.85, S3 + 4.4], set(), 84),
    (S3 + 5.2, S3 + 6.8, ["ألعب...", "لعبت"], [S3 + 5.25, S3 + 5.9], set(), 90),
    (S3 + 6.8, S3 + 8.0, ["وأيّ", "رغبة", "أخرى..."], [S3 + 6.85, S3 + 7.1, S3 + 7.35], set(), 86),
    (S3 + 8.0, S4, ["رسالة", "من", "هاتفي،", "وتصل"], [S3 + 8.05, S3 + 8.3, S3 + 8.45, S3 + 9.0], set(), 84),

    (S4 + .1, S4 + 1.6, ["سألته:", "وما", "أثر", "ذلك", "عليك؟"], [S4 + .15, S4 + .5, S4 + .7, S4 + .9, S4 + 1.1], set(), 78),
    (S4 + 1.8, S4 + 3.4, ["فقال:"], [S4 + 2.4], set(), 88),
    (S4 + 3.4, S4 + 5.6, ["ليس", "جيّدًا"], [S4 + 3.5, S4 + 3.9], {"ليس", "جيّدًا"}, 96),
    (S4 + 5.6, S4 + 7.6, ["وبدا", "عليه", "الخجل..."], [S4 + 5.7, S4 + 6.0, S4 + 6.3], {"الخجل..."}, 88),
    (S4 + 7.6, S5, ["للحظة"], [S4 + 7.9], set(), 96),

    (S5 + .15, S5 + 1.4, ["حياةٌ", "بلا", "«لا»..."], [S5 + .2, S5 + .5, S5 + .75], {"«لا»..."}, 88),
    (S5 + 1.4, S5 + 2.6, ["لم", "تجعله", "حرًّا"], [S5 + 1.45, S5 + 1.7, S5 + 2.0], {"حرًّا"}, 90),
    (S5 + 2.6, S5 + 4.6, ["جعلته", "بالكاد", "ينهض", "من", "فراشه"], [S5 + 2.65, S5 + 3.0, S5 + 3.3, S5 + 3.55, S5 + 3.7], set(), 78),
    (S5 + 6.2, S5 + 8.4, ["فمتى", "كانت", "آخر", "«لا»..."], [S5 + 6.3, S5 + 6.6, S5 + 6.9, S5 + 7.3], {"آخر", "«لا»..."}, 84),
    (S5 + 8.6, S5 + 10.6, ["قلتَها", "لنفسك؟"], [S5 + 8.7, S5 + 9.1], {"لنفسك؟"}, 94),
]

# ================================================================== SCENE 1 · clinic
def s1_notebook(t, f):
    """FG4 door edge wipes in; close-up of the notebook, «٢٠١٨» written by her pen."""
    c, _ = cam(blurred("B3", 18, .9), 720, 1300, 1080 / 1438 * 1.0, f, 21, 1)
    nb = cutq("D3", 1150)
    k = step(t, S1, S1 + 1.6)
    place(c, nb, 560 + 40 * k, 1150, f, 22)
    # handwriting: reveal «٢٠١٨» left->right (digits run LTR)
    p = step(t, S1 + .35, S1 + 1.3)
    if p > 0:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).text((470 + 40 * k, 1030), "٢٠١٨", font=font(120, 500), fill=(40, 52, 80, 235), anchor="mm")
        m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle((0, 0, 330 + 40 * k + 300 * p, H), fill=255)
        lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay.getchannel("A")), np.asarray(m))))
        c.alpha_composite(lay)
    # door edge wipe at the very start
    if t < S1 + .5:
        door = cutq("FG4", 2100)
        u = step(t, S1, S1 + .5)
        safe(c, door, int(-door.width * .2 + (W + door.width) * u - door.width), -90)
        if u < .5:
            c = fade(c, (120, 80, 50), .6 * (1 - u * 2))
    return c, .05

def s1_clinic(t, f):
    """Clinic wide: parents and Kevin on the orange sofa, doctor writing, plant leaves in front."""
    k = step(t, S1 + 1.55, S1 + 3.1)
    z = 1080 / 1438 * (1.05 + .06 * k)
    c, M = cam("B3", 720, 1660, z, f, 23, 1.5)
    put(c, "PC", M, 470, 2240, 720, z, f, 24)
    put(c, "D1", M, 1290, 2250, 640, z, f, 25, mirror=True)
    leaves = cutq("FG2", 520)
    leaves = leaves.filter(ImageFilter.GaussianBlur(5))
    safe(c, leaves, int(-160 - 40 * k + jit(f, 26, 3, 0)[0]), H - leaves.height + 60)
    return c, .05

LEVEL_T0 = S1 + 3.3
SLOTS = [("P7", S1 + 5.0), ("P8", S1 + 6.4), ("P9", S1 + 7.7)]

def s1_card(t, f):
    """Video-game player card: Kevin's bored face, level counts to 19, three slots get ✗."""
    c, _ = cam(blurred("B3", 16, .62, .8), 720, 1700, 1080 / 1438 * 1.1, f, 27, 1)
    # Kevin alone on the small sofa below, not looking
    S.paste(c, cutq("K12", 560), 560, 1940, f, 28, shadow=.3)
    slide = step(t, S1 + 3.1, S1 + 3.45)
    cx = int(W / 2 + (1 - slide) * 900); cy = 960
    card = clay_box((900, 820), (238, 226, 204), f, 29)
    place(c, card, cx, cy, f, 30, boil=False)
    # face medallion (one of the K15 faces)
    face = spr("K15", 0, 250)
    ring = Image.new("RGBA", (300, 300), (0, 0, 0, 0)); ImageDraw.Draw(ring).ellipse((5, 5, 295, 295), fill=(48, 128, 122, 255))
    place(c, ring, cx + 270, cy - 230, f, 31, boil=False)
    place(c, face, cx + 270, cy - 230, f, 32)
    text(c, (cx - 40, cy - 290), "كيفن", 96, INK)
    lv = 1 + int(18 * step(t, LEVEL_T0, LEVEL_T0 + 1.2)) if t >= LEVEL_T0 else 1
    num = "".join("٠١٢٣٤٥٦٧٨٩"[int(d)] for d in str(lv))
    text(c, (cx - 40, cy - 170), "المستوى " + num, 70, (48, 128, 122))
    # three slots
    for i, (name, ts) in enumerate(SLOTS):
        sx = cx + 270 - i * 270; sy = cy + 170
        slot = clay_box((220, 220), (214, 198, 172), f, 40 + i, 36)
        place(c, slot, sx, sy, f, 41 + i, boil=False)
        if t < ts: continue
        y, sq = bounce(t, ts, ts + .3, sy - 700, sy)
        it = cutq(name, 190)
        it = it.resize((it.width, max(8, int(it.height * sq))))
        fly = 0
        if name == "P9" and t > S1 + 8.9:            # rule sheet flies out of frame
            u = step(t, S1 + 8.9, S1 + 9.8)
            place(c, it, sx - 900 * u, y - 1100 * u * u - 200 * u, f, 50, rot=40 * u); fly = 1
        if not fly:
            place(c, it, sx, y + (1 - sq) * 60, f, 51 + i)
        puff(c, sx, sy + 80, t - ts - .28, 60 + i, .9)
        xmark(c, sx, sy, t - ts - .42, 95)
    return c, .05

# ================================================================== SCENE 2 · house of hiding places
def s2_kitchen(t, f):
    hurry = step(t, S2 + 1.5, S2 + 2.2)
    z = 1080 / 1438 * 1.2
    c, M = cam("B4", 700, 1600, z, f, 61, 1.5 + 3 * hurry)
    ff = f if hurry == 0 else f * 2                  # boil twice as fast when they hurry
    put(c, "M5", M, 430, 2120, 860, z, ff, 62)
    put(c, "F3", M, 1060, 2300, 980, z, ff, 63)
    # sweat drop from mother's brow
    X, Y = M(430, 2120 - 860 + 140)
    ts = S2 + 1.9
    if ts < t < ts + .8:
        u = (t - ts) / .8
        place(c, spr("S9", 0, 70), X + 70, Y + 40 + 500 * u * u, f, 64)
    # FG6 jar + table edge, blurred, in front
    fg = cutq("FG6", 760).filter(ImageFilter.GaussianBlur(7))
    safe(c, fg, int(W - fg.width + 260 + jit(f, 65, 3, 0)[0]), H - fg.height + 170)
    return c, .04

def s2_drawer(t, f):
    """Father puts yet another sign in the drawer; we dive in; signs jump out; he slams it with his body."""
    a, b = S2 + 2.7, S2 + 3.6
    if t < a + .9:
        c, M = cam(blurred("B6", 10, .75), 720, 1400, 1080 / 1439 * 1.05, f, 66, 1)
        S.paste(c, cutq("F2", 1150), 560, 1720, f, 67)
        return c, .06
    if t < b + .9:
        u = step(t, a + .9, b + .9)
        z = 1080 / 1438 * (1.0 + .35 * u)
        c, M = cam("B10", 720, 1300, z, f, 68, 3)
        r = np.random.default_rng(3)
        for i in range(9):
            t0 = a + 1.0 + i * .08
            if t < t0: continue
            v = (t - t0) / .7
            x = 540 + r.uniform(-330, 330); y = 1300 - 900 * v + 900 * v * v * .9
            place(c, cutq("P1", 360), x + r.uniform(-1, 1) * 200 * v, y, f, 70 + i, rot=r.uniform(-60, 60) * v)
        return c, .1
    c, M = cam(blurred("B6", 10, .75), 720, 1400, 1080 / 1439 * 1.05, f, 72, 1)
    age = t - (b + .9)
    S.paste(c, cutq("F4", 1150), 540, 1720 + (14 if age < .1 else 0), f, 73)
    puff(c, 300, 1640, age, 74, 1.1); puff(c, 800, 1640, age, 75, 1.1)
    if age < .08: c = fade(c, (255, 250, 240), .2)
    return c, .06

TOUR = [("P18", S2 + 5.1), ("P19", S2 + 5.6), ("P16", S2 + 6.1)]

def s2_tour(t, f):
    i = max(j for j, (_, ts) in enumerate(TOUR) if t >= ts)
    name, ts = TOUR[i]
    c, _ = cam(blurred("B4", 16, .7), 720, 1500 + 300 * i, 1080 / 1438 * 1.1, f, 80 + i, 1)
    u = step(t, ts, ts + .15)
    place(c, cutq(name, 820), W / 2 + (1 - u) * 700, 1000, f, 83 + i)
    if t - ts < .1: c = fade(c, (255, 248, 235), .25)
    return c, .1

CRACK_T, HEAL_T = S2 + 10.1, S2 + 10.6

@functools.lru_cache(None)
def k14():
    return src("K14").resize(src("K7").size, Image.LANCZOS)

@functools.lru_cache(None)
def crack_rank():
    a = np.asarray(src("K7")).astype(int); b = np.asarray(k14()).astype(int)
    d = np.abs(a - b).mean(2) > 22
    d = ndimage.binary_opening(d, iterations=1)
    d = ndimage.binary_dilation(d, iterations=3)
    ys, xs = np.where(d)
    rank = np.full(d.shape, 2.0)
    order = (xs - xs.min()) / max(1, xs.max() - xs.min())
    rank[ys, xs] = order
    return rank

def s2_dream(t, f):
    """Glass Kevin under the dome; parents tiptoe in with oven gloves; the sign; crack; heal."""
    t0 = S2 + 6.6
    z = 1080 / 1438 * (1.08 + .06 * step(t, t0, CRACK_T))
    crack = 0.0
    if t >= CRACK_T: crack = step(t, CRACK_T, CRACK_T + .35)
    if t >= HEAL_T + .2: crack = 1 - step(t, HEAL_T + .2, HEAL_T + 1.0)
    base = src("K7")
    if crack > 0:
        rk = crack_rank()
        m = Image.fromarray(((rk <= crack) * 255).astype(np.uint8))
        base = Image.composite(k14(), base, m)
    shake = 9 if CRACK_T <= t < CRACK_T + .3 else 1.2
    c, M = cam(base, 720, 1500, z, f, 90, shake)
    k = step(t, t0, t0 + 1.9)
    tip = abs(math.sin(t * 7)) * 18 * (1 - step(t, CRACK_T, CRACK_T + .1))
    put(c, "M6", M, -100 + 420 * k, 2330 - tip, 720, z, f, 91)
    put(c, "F5", M, 1540 - 420 * k, 2330 - tip, 720, z, f, 92)
    # the sign reaching toward him, then snatched back
    reach = step(t, S2 + 8.5, CRACK_T) * (1 - step(t, CRACK_T + .15, CRACK_T + .4))
    if reach > 0:
        X, Y = M(320 + 230 * reach, 1820 - 80 * reach)
        place(c, cutq("P1", 330 * z / .75), X, Y, f, 93, rot=-25)
    if CRACK_T <= t < CRACK_T + 1.0:                  # glass shards burst
        r = np.random.default_rng(9)
        u = t - CRACK_T
        for i in range(10):
            ang = r.uniform(-2.6, -.5); sp = r.uniform(500, 900)
            X, Y = M(720, 1500)
            place(c, spr("S5", i, 60), X + math.cos(ang) * sp * u, Y + math.sin(ang) * sp * u + 900 * u * u, f, 94 + i, rot=300 * u)
    if abs(t - CRACK_T) < .5 / FPS: c = fade(c, (255, 255, 255), .45)
    return c, .04

# ================================================================== SCENE 3 · the «yes» menu
YES = [("السرير", S3 + 3.9), ("اللعب", S3 + 5.5), ("الهاتف", S3 + 7.6)]
MENU_T = S3 + .6

def happiness(t):
    v = .55
    for i, (_, ts) in enumerate(YES):
        if t >= ts:
            age = t - ts
            v = .95 * step(age, 0, .2) + (v - .14) * (1 - step(age, 0, .2))
            v = v - (v - (.45 - .1 * i)) * step(age, .3, 1.3)
    return max(.05, v)

def hud(c, t, f, v=None, gray_=False):
    """Happiness bar + level, top left under the caption."""
    v = happiness(t) if v is None else v
    box = clay_box((330, 120), (238, 226, 204), f, 101, 30)
    place(c, box, 230, 560, f, 102, boil=False)
    ImageDraw.Draw(c).rounded_rectangle((95, 575, 365, 605), 14, fill=(200, 188, 168, 255))
    col = (150, 150, 150) if gray_ else (60, 170, 140) if v > .4 else (220, 150, 60)
    ImageDraw.Draw(c).rounded_rectangle((365 - 270 * v, 575, 365, 605), 14, fill=col + (255,))
    text(c, (230, 530), "المستوى ١٩", 40, INK)

def menu(c, t, f, x, y):
    if t < MENU_T: return
    pop = step(t, MENU_T, MENU_T + .25)
    cols = [(240, 150, 170), (90, 180, 170), (235, 190, 80)]
    for i, (lbl, ts) in enumerate(YES):
        py = y + i * 150
        s = .4 + .6 * step(t, MENU_T + i * .1, MENU_T + i * .1 + .2)
        if t >= ts and t - ts < .12: s *= .9
        btn = clay_box((int(380 * s), int(120 * s)), cols[i], f, 110 + i, int(55 * s))
        place(c, btn, x, py, f, 113 + i, boil=False)
        text(c, (x + 20, py + 4), lbl, int(58 * s), INK)
        if t >= ts:
            check(c, int(x - 130 * s), py + 6, t - ts, 34)
    # cursor taps the current option
    for i, (lbl, ts) in enumerate(YES):
        if ts - .5 < t < ts + .25:
            u = step(t, ts - .5, ts)
            cx, cy = x + 260 - 60 * u, y + i * 150 + 60 + 80 * (1 - u)
            d = ImageDraw.Draw(c)
            d.polygon([(cx, cy), (cx + 26, cy + 70), (cx + 38, cy + 44), (cx + 66, cy + 52)], fill=(250, 248, 240, 255), outline=INK + (255,))

@functools.lru_cache(None)
def b7as1():
    return src("B7").resize(src("B1").size, Image.LANCZOS)

def s3_room(t, f):
    # room: B1, saturating; from the phone «yes» it fills up (cross to B7)
    fill = step(t, S3 + 8.0, S3 + 9.4)
    z = 1080 / 1438 * 1.0
    base = src("B1") if fill <= 0 else Image.blend(src("B1"), b7as1(), fill)
    c, M = cam(base, 720, 1460, z, f, 120, 1.5)
    # «وقتما أريد»: day/night flicker and the clock spinning
    if S3 + 2.3 <= t < S3 + 3.4:
        if (f // 2) % 2: c = fade(c, (20, 30, 90), .45)
        X, Y = M(1255, 565); a = (t - S3 - 2.3) * 40
        d = ImageDraw.Draw(c)
        d.line((X, Y, X + 70 * math.cos(a), Y + 70 * math.sin(a)), fill=(240, 150, 170, 255), width=12)
        d.line((X, Y, X + 45 * math.cos(a / 12), Y + 45 * math.sin(a / 12)), fill=(240, 150, 170, 255), width=14)
    # parents peeking at the door, ageing with each «yes»
    if t >= S3 + 3.0:
        name = "M7" if t < YES[1][1] else "M8" if t < YES[2][1] else "PC3"
        hh = {"M7": 400, "M8": 460, "PC3": 540}[name]
        im = cutq(name, hh, name == "M7")
        S.paste(c, im, int(W - im.width / 2 + 40), 1180, f, 121, shadow=.2)
    # Kevin
    y_ = YES
    if t < y_[0][1] + .1:
        put(c, "K13", M, 700, 2150, 900, z, f, 122)
    elif t < y_[1][1] + .1:                           # falls back onto the bed, pillows rain
        put(c, "P21", M, 700, 2120, 560, z, f, 123)
        u = step(t, y_[0][1] + .1, y_[0][1] + .5)
        X, Y = M(700, 1650 + 230 * u)
        place(c, cutq("K11", 520), X, Y - 300 * (1 - u), f, 124, rot=-10 + 10 * u)
        r = np.random.default_rng(4)
        for i in range(7):
            ts = y_[0][1] + .45 + i * .1
            if t < ts: continue
            yy, sq = bounce(t, ts, ts + .45, -200, 1460 + r.uniform(-60, 80))
            place(c, spr("S12", i, 150), 320 + i * 75 + r.uniform(-30, 30), yy, f, 125 + i)
    elif t < y_[2][1] + .1:                           # TV drops, he plays
        yy, sq = bounce(t, y_[1][1] + .1, y_[1][1] + .5, -400, 1380)
        tv = cutq("P10", 420); tv = tv.resize((tv.width, max(8, int(tv.height * sq))))
        place(c, tv, 760, yy, f, 130)
        put(c, "K3", M, 560, 2180, 720, z, f, 131)
        X, Y = M(560, 1600)
        glow(c, X + 40, Y, 170, 150, (80, 170, 255), .45)
    else:                                              # phone: everything rains in
        put(c, "K16", M, 720, 2200, 900, z, f, 132)
        r = np.random.default_rng(8)
        pool = [("S4", 7), ("S3", 8), ("S2", 8), ("S10", 10)]
        n = 0
        for sheet, cnt in pool:
            for i in range(cnt):
                ts = y_[2][1] + .35 + n * .07; n += 1
                if t < ts: continue
                yy, sq = bounce(t, ts, ts + .5, -200, 1500 + r.uniform(-80, 380))
                place(c, spr(sheet, i, 130), r.uniform(80, 1000), yy, f, 140 + n, rot=r.uniform(-30, 30))
        if t > y_[2][1] + .6:
            S.paste(c, cutq("P28", 420), 200, 1900, f, 139, shadow=.3)
    # oversaturation creeping up
    c = saturate(c, 1 + .55 * step(t, S3, S4))
    menu(c, t, f, 620, 640)
    hud(c, t, f)
    return c, .04

# ================================================================== SCENE 4 · «not good»
FREEZE = S4 + 1.8
DRAIN = S4 + 3.4

def s4_doctor(t, f):
    c, _ = cam(blurred("B3", 14, .85), 720, 1200, 1080 / 1438 * 1.15, f, 150, 1)
    k = step(t, S4, FREEZE)
    im = cutq("D2", int(1250 * (1 + .08 * k)))
    S.paste(c, im, W // 2 + 40, H - 120, f, 151, shadow=.25)
    return c, .06

def s4_room(t, f):
    """Everything freezes; Kevin buried; colour drains; the menu collapses to one grey box; balloon sags."""
    fz = FREEZE * FPS
    ff = int(fz)                                       # frozen: same boil every frame
    c, M = cam("B7", 720, 1500, 1080 / 1438 * 1.02, ff, 160, 0)
    put(c, "K6", M, 720, 2250, 980, 1080 / 1438 * 1.02, ff, 161)
    r = np.random.default_rng(11)
    for i in range(6):                                 # objects hanging in the air
        place(c, spr("S2", i, 120), r.uniform(120, 960), r.uniform(700, 1250), ff, 162 + i, rot=r.uniform(-30, 30))
    dr = step(t, DRAIN, DRAIN + 1.1)
    c = gray(c, dr)
    # balloon shrinking in the corner
    bs = 1 - .45 * step(t, DRAIN, S4 + 5.6)
    b = cutq("P15", int(420 * bs))
    if dr > 0: b = ImageEnhance.Color(b).enhance(1 - .7 * dr)
    safe(c, b, W - b.width - 60, 700)
    # menu collapsing to a single grey slot
    if t >= DRAIN:
        u = step(t, DRAIN, DRAIN + .4)
        box = clay_box((int(420 - 40 * u), int(130 + 0 * u)), (150, 148, 144), ff, 170, 50)
        place(c, box, 460, 720, ff, 171, boil=False)
        text(c, (480, 725), "ليس جيّدًا", 58, (60, 58, 56))
    else:
        menu(c, S3 + 9.9, ff, 620, 640)
    hud(c, t, ff, v=.55 * (1 - step(t, DRAIN, DRAIN + .9)), gray_=dr > .5)
    return c, .08

def s4_shame(t, f):
    t0 = S4 + 5.6
    k = step(t, t0, t0 + 2.0)
    c, _ = cam(blurred("B7", 18, .45, .15), 720, 1500, 1080 / 1438 * 1.1, f, 180, .6)
    im = cutq("K4", int(1500 * (1 + .12 * k)))
    S.paste(c, im, W // 2, H + 40, f, 181, shadow=0)
    # blush (pink, never red) creeping into the cheeks
    bl = step(t, t0 + .5, t0 + 1.4)
    if bl > 0:
        sc = im.height / 1406 * 1.0
        x0 = W // 2 - im.width / 2; y0 = H + 40 - im.height
        for cx in (1015, 1230):
            gx = x0 + (cx - 845) * im.width / (2049 - 845); gy = y0 + (690 - 75) * im.height / (1405 - 75)
            glow(c, int(gx), int(gy), int(90 * sc * 1.5), int(55 * sc * 1.5), (235, 120, 140), .55 * bl)
    return c, .1

def s4_moment(t, f):
    t0 = S4 + 7.6
    if t < S4 + 8.6:
        c, _ = cam(blurred("B2", 18, .5), 720, 1400, 1080 / 1438 * 1.1, f, 190, .6)
        S.paste(c, cutq("K18", 1500), W // 2, H + 40, f, 191, shadow=0)
        glow(c, W // 2, H - 100, 420, 260, (80, 160, 255), .35)
        return c, .12
    # «...للحظة»: colours snap back at once
    c, M = cam("B7", 720, 1500, 1080 / 1438 * 1.02, f, 192, 2)
    put(c, "K6", M, 720, 2250, 980, 1080 / 1438 * 1.02, f, 193)
    if t - (S4 + 8.6) < .1: c = fade(c, (255, 255, 255), .3)
    return saturate(c, 1.3), .04

# ================================================================== SCENE 5 · the last «no»
BURST = S5 + 1.5

def s5_room(t, f):
    z = 1080 / 1438 * 1.05
    c, M = cam("B2", 720, 1560, z, f, 200, 1)
    if t < BURST:
        put(c, "P2", M, 230, 1700, 440, z, f, 201, shadow=.3)
    else:
        put(c, "P13", M, 260, 1720, 560, z, f, 202, shadow=.3)
        r = np.random.default_rng(12)
        for i in range(14):                           # red signs drifting through the room like butterflies
            ts = BURST + i * .05
            u = t - ts
            if u < 0: continue
            x = 260 + u * r.uniform(120, 380) + math.sin(u * 2 + i) * 60
            y = 1450 - u * r.uniform(150, 420)
            X, Y = M(x + i * 40, y + r.uniform(-200, 200))
            place(c, spr("S1", i, int(130 * r.uniform(.7, 1.2))), X, Y, f, 203 + i, rot=math.sin(u * 3 + i) * 25)
    put(c, "K5", M, 820, 2080, 680, z, f, 220)
    glow(c, *M(1080, 900), 220, 130, (80, 150, 255), .25)
    return c, .25

def s5_alarm(t, f):
    t0 = S5 + 2.6
    c, _ = cam(blurred("B2", 16, .55), 720, 1700, 1080 / 1438 * 1.1, f, 230, 1)
    if t < t0 + .9:
        sh = 14 * math.sin(t * 70)
        place(c, cutq("P11", 640), W / 2 + sh, 1100, f, 231, rot=sh * .3)
        d = ImageDraw.Draw(c)
        for side in (-1, 1):                         # ring lines
            for j in range(3):
                x = W / 2 + side * (330 + j * 40)
                d.arc((x - 30, 820 + j * 10, x + 30, 900 + j * 30), 200 if side < 0 else -20, 340 if side < 0 else 160, fill=CREAM + (255,), width=8)
        return c, .15
    age = t - t0 - .9
    im = cutq("K17", 720)
    place(c, im, W / 2 - 60, 1150 + (10 if age < .1 else 0), f, 232)
    puff(c, W / 2 + 200, 1030, age, 233, .6)
    return c, .15

def s5_window(t, f):
    t0, t1 = S5 + 4.6, S5 + 6.0
    u = step(t, t0, t1)
    z = 1080 / 1438 * (1.0 + 1.6 * u * u)
    c, M = cam("B11", 900, 1250 - 100 * u, z, f, 240, 1)
    # FG5 frame rushing past the lens
    fr = cutq("FG5", int(1500 * (1 + 2.5 * u)))
    if u < .8:
        safe(c, fr.filter(ImageFilter.GaussianBlur(4 + 10 * u)), int(W / 2 - fr.width / 2), int(H * .48 - fr.height / 2))
    return c, .1

@functools.lru_cache(None)
def b5_windows():
    a = np.asarray(src("B5")).astype(int)
    lit = (a.mean(2) > 150) & (a[..., 0] > 140)
    lit[:500] = False
    lab, n = ndimage.label(ndimage.binary_opening(lit, iterations=2))
    sizes = ndimage.sum(lit, lab, range(1, n + 1))
    keep = [i + 1 for i in range(n) if sizes[i] > 400]
    rng = np.random.default_rng(2); rng.shuffle(keep)
    order = np.zeros(n + 1);
    for j, i in enumerate(keep): order[i] = (j + 1) / len(keep)
    return lab, order

def s5_building(t, f):
    t0 = S5 + 6.0
    u = step(t, t0, t0 + 1.6)
    z = 1080 / 1438 * (2.2 - 1.2 * u)
    off = step(t, S5 + 7.3, S5 + 8.5)
    base = src("B5")
    if off > 0:
        lab, order = b5_windows()
        dark = (order[lab] > 0) & (order[lab] <= off)
        a = np.asarray(base).astype(float)
        a[dark] = a[dark] * .18 + np.array([12, 8, 20])
        a *= 1 - .6 * max(0, off - .8) / .2
        base = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    c, _ = cam(base, 720 - 200 * (1 - u), 1300 + 300 * (1 - u), z, f, 250, 1)
    # one tiny lit room (from S8) at the start of the zoom-out
    if u < .6:
        tile = spr("S8", 5, int(700 * (1 - u)))
        place(c, tile, W / 2, H / 2, f, 251, alpha=1 - u / .6)
    return c, .1 + .5 * off

LA_T = S5 + 8.4
LOGO_T = S5 + 10.6

@functools.lru_cache(None)
def dot_pos(size):
    """Where the dot of «ب» sits: draw «بصيرة» and dotless «ٮصيرة», the difference is the dot."""
    out = []
    for s in ("بصيرة", "ٮصيرة"):
        im = Image.new("L", (W, 600), 0)
        ImageDraw.Draw(im).text((W / 2, 300), s, font=font(size, 700), fill=255, anchor="mm", direction="rtl")
        out.append(np.asarray(im) > 128)
    d = out[0] & ~out[1]
    ys, xs = np.where(d)
    return float(xs.mean()), float(ys.mean()) - 300, float(xs.max() - xs.min())

def s5_last(t, f):
    c = Image.new("RGBA", (W, H), (22, 16, 30, 255))
    glow(c, W // 2, H // 2, 600, 600, (60, 40, 70), .6)
    if t < LOGO_T:
        y, sq = bounce(t, LA_T, LA_T + .35, -500, 1060)
        tr = 4 * math.sin(t * 40) if t > LA_T + .4 else 0
        sign = cutq("P1", 1150)
        sign = sign.resize((sign.width, max(8, int(sign.height * sq))))
        place(c, sign, W / 2 + tr, y, f, 260, rot=tr * .4)
        disc_y = y - sign.height / 2 + sign.height * .27
        if t > LA_T + .3:
            text(c, (W / 2 + tr, disc_y), "لا", 300, CREAM, 400)
        return c, .1
    # logo: the sign shrinks to a red dot, rolls, and becomes the dot of «ب»
    u = step(t, LOGO_T, LOGO_T + .5)
    size = 190
    dx, dy, dw = dot_pos(size)
    ty = 900
    if u < 1:
        s = 1 - .97 * u
        sign = cutq("P1", max(10, int(1150 * s)))
        place(c, sign, W / 2, 1060 - 160 * u, f, 261, boil=False)
    roll = step(t, LOGO_T + .5, LOGO_T + 1.1)
    if t >= LOGO_T + .45:
        r = max(dw * .62, 14)
        x = W / 2 + (dx - W / 2) * roll + 40 * math.sin(roll * math.pi)
        y = 1060 - 160 + (ty + dy - 900) * roll
        ImageDraw.Draw(c).ellipse((x - r, y - r, x + r, y + r), fill=RED + (255,))
    if t >= LOGO_T + .9:
        a = step(t, LOGO_T + .9, LOGO_T + 1.3)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).text((W / 2, ty), "ٮصيرة", font=font(size, 700), fill=CREAM + (int(255 * a),), anchor="mm", direction="rtl")
        c.alpha_composite(lay)
    if t >= LOGO_T + 1.4:
        a = step(t, LOGO_T + 1.4, LOGO_T + 1.8)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(lay).text((W / 2, ty + 200), "بصيرة.. نرى ما وراء الحكاية", font=font(64, 500), fill=CREAM + (int(220 * a),), anchor="mm", direction="rtl")
        c.alpha_composite(lay)
    return c, .1

# ------------------------------------------------------------------ beat table
BEATS = [
    (S1, s1_notebook), (S1 + 1.55, s1_clinic), (S1 + 3.1, s1_card),
    (S2, s2_kitchen), (S2 + 2.7, s2_drawer), (S2 + 5.1, s2_tour), (S2 + 6.6, s2_dream),
    (S3, s3_room),
    (S4, s4_doctor), (S4 + 1.6, s4_room), (S4 + 5.6, s4_shame), (S4 + 7.6, s4_moment),
    (S5, s5_room), (S5 + 2.6, s5_alarm), (S5 + 4.6, s5_window), (S5 + 6.0, s5_building), (S5 + 8.3, s5_last),
]

def frame(f):
    t = f / FPS
    if t < S1:
        return S.frame(f)
    fn = [b for t0, b in BEATS if t >= t0][-1]
    c, dark = fn(t, f)
    c = c.convert("RGBA")
    for t0, t1, words, times, red, size in CAPS:
        if t0 <= t < t1:
            S.caption(c, words, t, times, red, size=size, f=f)
    frozen = FREEZE <= t < DRAIN + 1.0
    return S.finish(c, int(FREEZE * FPS) if frozen else f, dark)

NF = int(round(END * FPS))

if __name__ == "__main__":
    os.makedirs("frames", exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[1] == "sheet":
        ts = [float(x) for x in sys.argv[2].split(",")]
        ims = [frame(int(round(x * FPS))).resize((270, 480)) for x in ts]
        cols = min(8, len(ims)); rows = (len(ims) + cols - 1) // cols
        sheet = Image.new("RGB", (270 * cols, 480 * rows))
        for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * 270, (i // cols) * 480))
        sheet.save(sys.argv[3]); sys.exit()
    a, b = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, NF)
    for f in range(a, min(b, NF)):
        frame(f).save("frames/k_%04d.png" % f)
