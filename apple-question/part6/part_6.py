"""Part 6 (0:48-end) of «التفاحة التي صارت سؤالًا»: today Einstein's answer is a question again; the quote; the logo.
Run from apple-question/:  python3 part6/part6_prep.py   (once: cut-outs AW, AX, AY)
                           python3 part6/part_6.py 0 114    (render frames to proj/frames_p6/)
                           python3 part6/part_6.py encode out.mp4
Times below are local (0 = 0:48 in the Short); they get re-timed to the narration later.
The previews of parts 1-5 run 50.4 s together, so this part is kept to 9.5 s to keep the Short under 60 s."""
import sys, os, math, functools
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import basira_engine as E
from p23 import *

OUT = os.path.join("proj", "frames_p6"); os.makedirs(OUT, exist_ok=True)
DUR = 9.5
T = dict(flip=0.0, tunnel=0.9, land=2.1, think=2.9, back=3.75, card=4.5, quote=5.4, logo=7.9, mark=8.4)
TUN = T["land"] - T["tunnel"]           # tunnel shot length
CREAM = (241, 235, 223)

def bg_pt(n, fx, fy, cx=0.5, cy=0.5, zoom=1.0):
    """Canvas position of the point (fx, fy) (fractions of the source image) in bgv(n, cx, cy, zoom)."""
    sw, sh = src_bg(n).size
    ww = sw / zoom; wh = ww * 16 / 9
    if wh > sh: wh = sh; ww = wh * 9 / 16
    x = np.clip(cx * sw - ww / 2, 0, sw - ww); y = np.clip(cy * sh - wh / 2, 0, sh - wh)
    return (fx * sw - x) * W / ww, (fy * sh - y) * H / wh

@functools.lru_cache(None)
def word(text, size, color=(70, 38, 22, 240)):
    fnt = ImageFont.truetype(KUFI, size); fnt.set_variation_by_name("Bold")
    lay = Image.new("RGBA", (int(size * len(text) * 1.2) + 80, int(size * 2)), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    bb = d.textbbox((0, 0), text, font=fnt, direction="rtl", language="ar")
    d.text(((lay.width - (bb[2] - bb[0])) / 2 - bb[0], (lay.height - (bb[3] - bb[1])) / 2 - bb[1]), text, font=fnt,
           fill=color, direction="rtl", language="ar")
    return lay

# ------------------------------------------------------------------ 0:48 the «الانحناء» tag hangs over the curved sheet and flips to «؟»
LOOP_TOP = (90, 8)                     # where the tag hangs from (px of tag_loop.png, from part 5)
TAG_BODY, TAG_TILT = (640, 300), -27   # centre and tilt of its writing space

@functools.lru_cache(None)
def loop_tag(text):
    im = E.load("tag_loop").copy()
    lay = word(text, 92 if len(text) > 1 else 230)
    lay = lay.rotate(TAG_TILT, resample=Image.BICUBIC, expand=True)
    im.alpha_composite(lay, (int(TAG_BODY[0] - lay.width / 2), int(TAG_BODY[1] - lay.height / 2)))
    return im

SHEET_W, SHEET_C = 1260, (540, 1240)
FUNNEL = (0.515, 0.571)
FLIP0 = 0.35

def flip(t, f):
    lt = tq(t - T["flip"], 1)
    c = bgv("AO", f, cx=0.5, cy=0.5, zoom=lerp(1.1, 1.18, lt))
    sh = SHEET_W * 1235 / 2144
    E.paste(c, cut("grid_curve", sh), SHEET_C[0], SHEET_C[1], seed=61, f=f)
    fx = SHEET_C[0] + (FUNNEL[0] - 0.5) * SHEET_W; fy = SHEET_C[1] + (FUNNEL[1] - 0.5) * sh
    glow(c, fx, fy - 12, 150, alpha=70, blur=50)
    E.paste(c, cut("sun", 190), fx, fy - 12, seed=71, f=f)
    # the tag, close to camera, hanging on its twine; it turns over and the back reads «؟»
    if lt < FLIP0: im, sq = loop_tag("الانحناء"), 1.0
    elif lt < FLIP0 + 0.25:
        u = (lt - FLIP0) / 0.25
        im = loop_tag("الانحناء") if u < 0.5 else loop_tag("؟"); sq = max(0.06, abs(math.cos(u * math.pi)))
    else: im, sq = loop_tag("؟"), 1.0
    s = 0.8
    tg = im.resize((max(1, int(im.width * s * sq)), int(im.height * s)), Image.LANCZOS)
    px, py = 210, 430
    rope(c, (px, -40), (px, py), f, sag=0, width=9)
    ang = 16 + 5 * math.sin(lt * 4)
    E.pivot_paste(c, tg, (LOOP_TOP[0] * s * sq, LOOP_TOP[1] * s), (px, py), ang, f, seed=84)
    return c

# ------------------------------------------------------------------ 0:49 «؟» tags without end in the torn-paper tunnel AU; the camera flies in
@functools.lru_cache(None)
def qtag(i):
    im = E.load(f"qtag{i}").copy()
    lay = word("؟", 300); lay = lay.crop(lay.getbbox())
    s = im.height * 0.34 / lay.height
    lay = lay.resize((int(lay.width * s), int(lay.height * s)), Image.LANCZOS)
    im.alpha_composite(lay, (int(im.width * 0.5 - lay.width / 2), int(im.height * 0.66 - lay.height / 2)))
    return im

@functools.lru_cache(None)
def qtag_h(i, h):
    im = qtag(i); k = h / im.height
    return im.resize((max(1, int(im.width * k)), max(1, int(h))), Image.LANCZOS)

R = np.random.default_rng(66)
TAGS = [(1 + k % 8, R.uniform(0, 2 * math.pi), R.uniform(300, 470), 0.9 + k * 0.33, R.uniform(-20, 20)) for k in range(16)]
SPEED = 2.6                            # depth units per second
APPLE_OUT = 0.85                       # local time the apple starts to come out of the tunnel

def tunnel(t, f):
    lt = tq(t - T["tunnel"], 1)
    z = lerp(1.0, 2.1, (lt / TUN) ** 1.3)
    c = bgv("AU", f, cx=0.5, cy=0.5, zoom=z)
    cx, cy = W / 2, H / 2
    items = []
    for i, a, r, z0, rot in TAGS:
        d = z0 - SPEED * lt
        if d < 0.3: continue
        items.append((d, i, a, r, rot))
    for d, i, a, r, rot in sorted(items, reverse=True):          # far first
        x = cx + r * math.cos(a) / d * 1.6; y = cy + r * math.sin(a) / d * 1.4
        h = 360 / d
        if h < 14: continue
        tg = qtag_h(i, int(h))
        top = y - h * 0.48
        if d < 2.0: rope(c, (x + 10 / d, top - 1400 / d), (x, top + h * 0.05), f, sag=0, width=max(2, int(7 / d)), seed=i)
        else:
            ImageDraw.Draw(c).line((x, top - 1400 / d, x, top + h * 0.05), fill=(222, 204, 168, 255), width=2)
        sw_ = 8 * math.sin(lt * 5 + i)
        E.paste(c, tg, x, y, rot=rot + sw_, seed=300 + i, f=f, shadow=d < 2.5)
    if lt >= APPLE_OUT:                                       # the apple comes out of the tunnel at the camera
        u = (lt - APPLE_OUT) / (TUN - APPLE_OUT)
        ah = lerp(40, 1500, u ** 2.2)
        E.paste(c, cut("apple1", ah), cx + 30 * u, cy + 80 * u, rot=-40 * u, seed=12, f=f)
    show_title(c, ttl(("سؤالًا جديدًا",), gold=("سؤالًا", "جديدًا"), size=190, seed=61), t, T["tunnel"] + 0.25, W / 2, 300, f, seed=97)
    return c

# ------------------------------------------------------------------ 0:51.7 the apple lands on the dark modern desk AV, beside the phone
DESK_VIEW = dict(cx=0.6, cy=0.72, zoom=1.5)
APPLE_ON_DESK = (0.6, 0.765)           # where the apple sits (fractions of AV)
APPLE_H = 250

def desk_bg(f, dim=1.0, view=DESK_VIEW):
    c = bgv("AV", f, **view)
    return darken(c, dim) if dim != 1.0 else c

def land(t, f):
    lt = tq(t - T["land"], 1)
    c = desk_bg(f)
    ax, ay = bg_pt("AV", *APPLE_ON_DESK, **DESK_VIEW)
    fall = 0.25
    if lt < fall:
        y = lerp(-300, ay, (lt / fall) ** 2); sq = 1.0
    else:
        k = int((lt - fall) * FPS)
        y = ay - {1: 40, 2: 18}.get(k, 0); sq = {0: 0.82, 1: 1.06}.get(k, 1.0)
        if k == 0: glow(c, ax, ay + 60, 200, color=(255, 230, 190), alpha=90, blur=40)
    a = cut("apple1", APPLE_H)
    if sq != 1.0: a = a.resize((int(a.width / sq ** 0.5), int(a.height * sq)), Image.LANCZOS)
    E.paste(c, a, ax, y + (APPLE_H - a.height) / 2, rot=-6, seed=12, f=f)
    return c

# ------------------------------------------------------------------ 0:52.7 AX at his desk looks at the apple: «هل نكتفي بالإجابة؟»
AX_H, AX_C = 1720, (470, 1100)
AX_DESK = (1290, 1272)                 # a spot on his desk top (px of man_think.png)

def think(t, f):
    lt = t - T["think"]
    c = darken(bgv("AV", f, cx=0.55, cy=0.4, zoom=1.35, blur=5), 0.85)
    s = AX_H / 2096 * lerp(1.0, 1.03, tq(lt) / 0.9)
    E.paste(c, cut("man_think", AX_H * s / (AX_H / 2096)), AX_C[0], AX_C[1], seed=91, f=f)
    ax = AX_C[0] + (AX_DESK[0] - 716.5) * s; ay = AX_C[1] + (AX_DESK[1] - 1048) * s
    E.paste(c, cut("apple1", 190), ax, ay - 88, rot=-6, seed=12, f=f)
    return c

# ------------------------------------------------------------------ 0:53.9 AY over his shoulder, the apple and its «؟» tag in front of him
AY_H, AY_C = 1900, (330, 1030)
AY_DESK = (1410, 1535)                 # a spot on his desk top (px of man_back.png)

def back(t, f):
    lt = t - T["back"]
    c = darken(bgv("AV", f, cx=0.6, cy=0.42, zoom=1.5, blur=6), 0.85)
    s = AY_H / 2157
    E.paste(c, cut("man_back", AY_H), AY_C[0] - 20 * tq(lt), AY_C[1], seed=92, f=f)
    ax = AY_C[0] - 20 * tq(lt) + (AY_DESK[0] - 787) * s; ay = AY_C[1] + (AY_DESK[1] - 1078.5) * s
    E.paste(c, cut("apple1", 230), ax, ay - 105, rot=8, seed=12, f=f)
    tg = qtag_h(3, 300)
    ang = 10 * math.sin(tq(lt, 1) * 5)
    rope(c, (ax - 5, ay - 205), (ax - 60, ay - 120), f, sag=8, width=6)
    E.pivot_paste(c, tg, (tg.width * 0.62, 6), (ax - 60, ay - 120), ang - 8, f, seed=93)
    return c

# ------------------------------------------------------------------ 0:54.9 red card AZ: three hands from three eras reach for the apple, «سؤال»
def card(t, f):
    lt = tq(t - T["card"])
    c = bgv("AZ", f, cx=0.5, cy=0.5, zoom=lerp(1.0, 1.07, E.step(lt, 0, 1.0)))
    show_title(c, ttl(("سؤال",), gold=("سؤال",), size=280, seed=62), t, T["card"] + 0.25, W / 2, 200, f, seed=98)
    return c

# ------------------------------------------------------------------ 0:56 the dark desk again; the quote, then the call to comment
QUOTE = [("«عندما نسأل،",), ("هل نكتفي بالإجابة",), ("أم نحوّلُ الإجابةَ",), ("إلى سؤال؟»",)]
CTA0 = 1.0                              # local time the call to comment comes in

def quote(t, f):
    lt = tq(t - T["quote"], 1)
    c = desk_bg(f, dim=0.42)
    ax, ay = bg_pt("AV", *APPLE_ON_DESK, **DESK_VIEW)
    E.paste(c, cut("apple1", APPLE_H), ax, ay, rot=-6, seed=12, f=f)
    y0, lh = 330, 120
    for i, ln in enumerate(QUOTE):
        im = ttl(ln, gold=("سؤال؟»",), size=128, seed=70 + i)
        show_title(c, im, t, T["quote"] + 0.12 + 0.16 * i, W / 2, y0 + i * lh, f, seed=99 + i)
    if lt >= CTA0:
        cta = ttl(("ما الجواب الذي تريد", "أن تسأله من جديد؟"), size=88, seed=80)
        show_title(c, cta, t, T["quote"] + CTA0, W / 2, 1540, f, seed=110)
        show_title(c, ttl(("اكتبه في التعليقات",), gold=("اكتبه", "في", "التعليقات"), size=100, seed=81), t,
                   T["quote"] + CTA0 + 0.25, W / 2, 1720, f, seed=111)
    return c

# ------------------------------------------------------------------ 0:55.9 the full بصيرة logo, then the mark: the dot under its ب turns into the apple and falls
# (logo files are the channel's own: src/basira_logo_full.png, src/basira_logo_mark.png)
MARK_S = W / 1600                       # the mark file is 1600 px square, shown full width
DOT_C, DOT_R = (799.5, 1157.5), 112     # the red dot (ring + disc) under the ب, px of the mark file
MARK_Y = H / 2 - 40

@functools.lru_cache(None)
def mark_im(dot=True):
    m = Image.open("src/basira_logo_mark.png").convert("RGBA")
    if not dot:                          # the dot gone: paint its place with the card's cream
        d = ImageDraw.Draw(m); x, y = DOT_C; r = DOT_R + 6
        d.ellipse((x - r, y - r, x + r, y + r), fill=CREAM + (255,))
    return m.resize((W, W), Image.LANCZOS)

@functools.lru_cache(None)
def dot_im():
    x, y = DOT_C; r = DOT_R + 4
    im = Image.open("src/basira_logo_mark.png").convert("RGBA").crop((int(x - r), int(y - r), int(x + r), int(y + r)))
    mk = Image.new("L", im.size, 0); ImageDraw.Draw(mk).ellipse((2, 2, im.width - 2, im.height - 2), fill=255)
    im.putalpha(mk)                      # only the round dot, no cream square around it
    return im.resize((int(2 * r * MARK_S), int(2 * r * MARK_S)), Image.LANCZOS)

@functools.lru_cache(None)
def logo_im():
    im = Image.open("src/basira_logo_full.png").convert("RGBA").crop((1693, 0, 3413, 2880))   # the logo's own centre
    return im.resize((W, int(im.height * W / im.width)), Image.LANCZOS)

def logo(t, f):
    lt = t - T["logo"]
    c = Image.new("RGBA", (W, H), CREAM + (255,))
    s = lerp(1.0, 1.03, min(1.0, lt / 0.5))
    m = logo_im(); m = m.resize((int(m.width * s), int(m.height * s)), Image.LANCZOS)
    c.alpha_composite(m, (int(W / 2 - m.width / 2), int(H / 2 - m.height / 2)))
    return c

WOBBLE, MORPH, DROP = 0.3, 0.42, 0.67    # local times in the mark shot
GRAV = 11000                              # px/s^2, so the apple leaves the frame before the end

def mark(t, f):
    lt = tq(t - T["mark"], 1)
    c = Image.new("RGBA", (W, H), CREAM + (255,))
    k = int(lt * FPS); s = {0: 0.8, 1: 1.06, 2: 0.98}.get(k, 1.0)
    m = mark_im(lt < WOBBLE)
    if s != 1.0: m = m.resize((int(m.width * s), int(m.height * s)), Image.LANCZOS)
    ox, oy = W / 2 - m.width / 2, MARK_Y - m.height / 2
    c.alpha_composite(m, (int(ox), int(oy)))
    dx = ox + DOT_C[0] * MARK_S * s; dy = oy + DOT_C[1] * MARK_S * s
    if WOBBLE <= lt < MORPH:              # the dot trembles on its place
        E.paste(c, dot_im(), dx + (-6, 6)[k % 2], dy, rot=(-8, 8)[k % 2], shadow=False, seed=120, f=f, boil=False)
    elif lt >= MORPH:
        a = cut("apple1", 190)
        u = (lt - MORPH) * FPS              # frames since the morph began
        if u < 2:                         # the red dot swells into the apple, in two stop-motion steps
            E.paste(c, dot_im(), dx, dy, shadow=False, seed=120, f=f, boil=False, alpha=1 - 0.5 * (u + 1))
            ah = (150, 175)[int(u)]
            E.paste(c, cut("apple1", ah), dx, dy - 8, rot=-4, seed=12, f=f, alpha=(0.5, 1.0)[int(u)])
        elif lt < DROP:                   # it sits a beat where the dot was, a little squash
            sq = {2: 1.08, 3: 0.95}.get(int(u), 1.0)
            b = a.resize((int(a.width / sq), int(a.height * sq)), Image.LANCZOS)
            E.paste(c, b, dx, dy - 15, rot=-4, seed=12, f=f)
        else:                             # and falls
            v = lt - DROP
            y = dy - 15 + 0.5 * GRAV * v * v
            E.paste(c, a, dx + 30 * v, y, rot=-4 - 60 * v, seed=12, f=f)
    return c

SHOTS = [(T["flip"], flip, False), (T["tunnel"], tunnel, True), (T["land"], land, True), (T["think"], think, False),
         (T["back"], back, False), (T["card"], card, True), (T["quote"], quote, True), (T["logo"], logo, True),
         (T["mark"], mark, True)]

if __name__ == "__main__":
    if sys.argv[1] == "encode":
        encode(OUT, sys.argv[2], DUR); sys.exit()
    if sys.argv[1] == "sheet":
        sheet(OUT, [float(x) for x in sys.argv[3:]], sys.argv[2]); sys.exit()
    a, b = int(sys.argv[1]), int(sys.argv[2])
    for fr in range(a, min(b, int(round(DUR * FPS)))): frame(fr, SHOTS, OUT, flash=(1, 5))
