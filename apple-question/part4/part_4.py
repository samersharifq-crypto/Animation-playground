"""Part 4 (0:24-0:40) of «التفاحة التي صارت سؤالًا»: 1907, Einstein turns the answer into a question.
Run from apple-question/:  python3 part4/part4_prep.py   (once: cut-outs AD-AL)
                           python3 part4/part_4.py 0 197   (render frames to proj/frames_p4/)
                           python3 part4/part_4.py encode out.mp4
Times below are local (0 = 0:24 in the Short); they get re-timed to the narration later."""
import sys, os, math, functools
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import basira_engine as E
from p23 import *

OUT = os.path.join("proj", "frames_p4"); os.makedirs(OUT, exist_ok=True)
DUR = 16.4                              # the floating painter holds a little longer
T = dict(bridge=0.0, street=1.0, office=2.5, desk=4.0, fly=5.5, shock=6.0, card=7.0, turn=8.5,
         chair=10.5, happy=11.5, roof=13.0, sky=14.5)

# ------------------------------------------------------------------ a 9:16 window into any 2160-wide image (same maths as bgv)
def view(im, f, cx=0.5, cy=0.5, zoom=1.0, mode=Image.BILINEAR):
    sw, sh = im.size
    ww = sw / zoom; wh = ww * 16 / 9
    if wh > sh: wh = sh; ww = wh * 9 / 16
    dx, dy, _ = E.jit(f // 2, 31, 1.4, 0)
    x = np.clip(cx * sw - ww / 2 + dx * ww / W, 0, sw - ww)
    y = np.clip(cy * sh - wh / 2 + dy * wh / H, 0, sh - wh)
    return im.resize((W, H), mode, box=(x, y, x + ww, y + wh))

SRC_S = 2160 / 1449                     # src_bg scale for the 1449-wide images

# ------------------------------------------------------------------ 0:24 the apple falls through the torn parchment AJ
HOLE = [(390, 705), (720, 666), (990, 705), (1110, 795), (1185, 990), (1200, 1290), (1170, 1560), (1110, 1710),
        (1020, 1830), (870, 1890), (660, 1905), (480, 1845), (360, 1710), (300, 1440), (285, 1200), (300, 930), (345, 795)]

@functools.lru_cache(None)
def hole_mask():
    m = Image.new("L", src_bg("AJ").size, 0)
    ImageDraw.Draw(m).polygon([(x * SRC_S, y * SRC_S) for x, y in HOLE], fill=255)
    return m.filter(ImageFilter.GaussianBlur(6))

def bridge(t, f):
    lt = t - T["bridge"]
    z = 1.0 if lt < 0.55 else lerp(1.0, 2.6, E.step(t, T["bridge"] + 0.55, T["bridge"] + 1.0))
    c = bgv("AJ", f, cx=0.497, cy=0.5, zoom=z)
    ts = tq(lt, 1)
    if ts < 0.34:                                          # in front of the parchment, falling faster each frame
        u = ts / 0.34
        E.paste(c, cut("apple1", 300), 560, lerp(-200, 900, u * u), rot=-20 + 40 * u, seed=12, f=f)
    elif ts < 0.75:                                        # through the hole, away into the graph-paper world
        u = (ts - 0.34) / 0.41
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        hz = lerp(300, 50, u) * z
        E.paste(lay, cut("apple1", hz), 540 + (560 - 540) * (1 - u), lerp(900, 1180, u) * 1 + (z - 1) * 0, rot=20 + 60 * u,
                seed=12, f=f, shadow=False)
        m = view(hole_mask(), f, 0.497, 0.5, z)
        a = np.asarray(lay).copy(); a[..., 3] = (a[..., 3].astype(int) * np.asarray(m) // 255).astype(np.uint8)
        c.alpha_composite(Image.fromarray(a, "RGBA"))
    return c

# ------------------------------------------------------------------ 0:25 Bern 1907
def street(t, f):
    lt = t - T["street"]
    c = bgv("AH", f, cx=0.5, cy=0.55, zoom=lerp(1.0, 1.1, tq(lt) / 1.5))
    show_title(c, ttl(("١٩٠٧",), gold=("١٩٠٧",), size=300, seed=31), t, T["street"] + 0.3, W / 2, 330, f, seed=91)
    return c

def office(t, f):                     # 0:26.5 the camera walks in between the desks
    lt = t - T["office"]
    return bgv("AI", f, cx=0.5, cy=lerp(0.55, 0.6, tq(lt) / 1.5), zoom=lerp(1.0, 1.35, E.step(tq(lt), 0, 1.5)))

# ------------------------------------------------------------------ 0:28 Einstein at his desk, the papers pile up
DESK_H, DESK_C = 1250, (560, 1200)
APPLE_DESK = (770, 1300)
PILE = [("paper_stack", 330, 930, 1230, -6), ("sheet1", 230, 820, 1330, 12), ("patent1", 290, 190, 1480, -14),
        ("sheet2", 220, 910, 1690, 20), ("patent2", 270, 960, 1500, 9), ("sheet3", 230, 150, 1760, -25),
        ("sheet4", 220, 640, 1820, 8), ("patent3", 260, 290, 1170, 16), ("sheet1", 210, 990, 1020, -18),
        ("sheet3", 240, 380, 1880, 30)]

def office_bg(f, blur=0, z=1.35):
    return bgv("AI", f, cx=0.5, cy=0.6, zoom=z, blur=blur)

def pile(c, t, f, fly_t=None):
    for i, (n, h, x, y, r) in enumerate(PILE):
        t0 = T["desk"] + 0.25 + 0.11 * i
        if t < t0: continue
        k = min(1.0, (tq(t, 1) - t0) * FPS / 2)          # two frames from the top of the frame to its place
        yy = lerp(-300, y, k); rr = r + (1 - k) * 40
        if fly_t is not None and fly_t > 0:                # blown away from the apple
            dx, dy = x - APPLE_DESK[0], y - APPLE_DESK[1]; d = math.hypot(dx, dy) + 1
            sp = 2600 * fly_t
            x2, yy = x + dx / d * sp, y + dy / d * sp - 900 * fly_t
            rr = r + (1 if i % 2 else -1) * 500 * fly_t
            E.paste(c, cut(n, h), x2, yy, rot=rr, seed=300 + i, f=f)
        else:
            E.paste(c, cut(n, h), x, yy, rot=rr, seed=300 + i, f=f)

def desk(t, f):
    c = office_bg(f)
    E.paste(c, cut("einstein_desk", DESK_H), DESK_C[0], DESK_C[1], seed=41, f=f)
    pile(c, t, f)
    show_title(c, ttl(("أينشتاين",), gold=("أينشتاين",), size=240, seed=32), t, T["desk"] + 0.15, W / 2, 300, f, seed=92)
    return c

def fly(t, f):                        # 0:29.5 the apple lands on the desk and the papers fly
    lt = tq(t - T["fly"], 1)
    c = office_bg(f)
    E.paste(c, cut("einstein_desk", DESK_H), DESK_C[0], DESK_C[1], seed=41, f=f)
    k = min(1.0, lt * FPS / 2)
    E.paste(c, cut("apple1", 170), APPLE_DESK[0], lerp(-200, APPLE_DESK[1], k), rot=15, seed=12, f=f)
    pile(c, t, f, fly_t=max(0.0, lt - 0.17))
    return c

def shock(t, f):                      # AF close: «حوّل الجوابَ»
    lt = t - T["shock"]
    c = office_bg(f, blur=6, z=1.7)
    s = lerp(1.0, 1.05, tq(lt))
    E.paste(c, cut("einstein_shock", 1700 * s), 540, H - 1700 * s / 2 + 60, seed=51, f=f)
    for i, (n, h, x0, y0, sp) in enumerate([("sheet2", 380, 1250, 300, -900), ("sheet4", 330, -180, 1500, 800)]):
        E.paste(c, cut(n, h), x0 + sp * tq(lt), y0 + 250 * tq(lt), rot=30 * i - 15 + 200 * tq(lt), seed=310 + i, f=f)
    return c

# ------------------------------------------------------------------ 0:31 red card AN: the tag turns from «الجاذبية» to «؟»
TAG = (815, 1760)                     # centre of the blank tag in AN (source px)
TAG_ROT = 27

@functools.lru_cache(None)
def tag_word(text, size):
    fnt = ImageFont.truetype(KUFI, size); fnt.set_variation_by_name("Bold")
    lay = Image.new("RGBA", (720, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    bb = d.textbbox((0, 0), text, font=fnt, direction="rtl", language="ar")
    d.text(((720 - (bb[2] - bb[0])) / 2 - bb[0], (300 - (bb[3] - bb[1])) / 2 - bb[1]), text, font=fnt,
           fill=(70, 38, 22, 240), direction="rtl", language="ar")
    return lay

def card(t, f):
    lt = tq(t - T["card"], 1)
    flip0 = 0.6
    if lt < flip0: word, sq = tag_word("الجاذبية", 58), 1.0
    elif lt < flip0 + 0.25:
        u = (lt - flip0) / 0.25
        word = tag_word("الجاذبية", 58) if u < 0.5 else tag_word("؟", 170); sq = abs(math.cos(u * math.pi))
    else: word, sq = tag_word("؟", 170), 1.0
    im = src_bg("AN").convert("RGBA")
    if sq > 0.05:
        w2 = word.resize((max(1, int(word.width * sq)), word.height), Image.LANCZOS)
        s = SRC_S
        w2 = w2.resize((int(w2.width * s), int(w2.height * s)), Image.LANCZOS).rotate(TAG_ROT, resample=Image.BICUBIC, expand=True)
        im.alpha_composite(w2, (int(TAG[0] * s - w2.width / 2), int(TAG[1] * s - w2.height / 2)))
    c = view(im, f, 0.5, 0.5, lerp(1.0, 1.06, lt / 1.5)).convert("RGBA")
    show_title(c, ttl(("سؤال",), gold=("سؤال",), size=280, seed=33), t, T["card"] + flip0 + 0.3, W / 2, 300, f, seed=93)
    return c

# ------------------------------------------------------------------ 0:32.5 AD turns the apple and its «؟» tag over
AD_H, AD_C = 1500, (500, 1200)
AD_APPLE = (1009, 769)                # apple centre in the cut-out (px of einstein_apple.png)

@functools.lru_cache(None)
def q_tag(h, back=False):
    im = E.load("tag2").copy()                           # blank tag from sheet M, «؟» written on it
    if back:                                             # its blank back, seen when he turns it over
        im = im.transpose(Image.FLIP_LEFT_RIGHT); k = h / im.height
        return im.resize((int(im.width * k), int(h)), Image.LANCZOS)
    lay = tag_word("؟", 170); lay = lay.crop(lay.getbbox())
    s = im.height * 0.42 / lay.height
    lay = lay.resize((int(lay.width * s), int(lay.height * s)), Image.LANCZOS)
    im.alpha_composite(lay, (int(im.width * 0.47 - lay.width / 2), int(im.height * 0.6 - lay.height / 2)))
    k = h / im.height
    return im.resize((int(im.width * k), int(h)), Image.LANCZOS)

TAG2_KNOT = (210 / 481, 25 / 574)       # where the string ties on, as a fraction of tag2

def turn(t, f):
    lt = t - T["turn"]
    c = office_bg(f, blur=3, z=1.2)
    k = int(tq(lt) * FPS) // 3
    rock = (-3, 0, 3, 0)[k % 4]
    E.paste(c, cut("einstein_apple", AD_H), AD_C[0], AD_C[1], rot=rock, seed=61, f=f)
    s = AD_H / 2139
    ax = AD_C[0] + (AD_APPLE[0] - 583) * s; ay = AD_C[1] + (AD_APPLE[1] - 1069.5) * s
    back = k % 4 == 2                                    # the tag turned round
    tg = q_tag(330, back)
    ang = (25, 8, -20, 8)[k % 4]
    kx = 1 - TAG2_KNOT[0] if back else TAG2_KNOT[0]
    rope(c, (ax + 10, ay + 40), (ax + 30, ay + 130), f, sag=6, width=6)
    E.pivot_paste(c, tg, (tg.width * kx, tg.height * TAG2_KNOT[1]), (ax + 30, ay + 125), ang, f, seed=62)
    return c

# ------------------------------------------------------------------ 0:34.5 AG in his chair, the pocket watch swings
def watch(c, t, f, px, py, h=420):
    s = h / 457
    ang = 22 * math.sin(tq(t, 1) * 4.2)
    rope(c, (px, -40), (px, py + 6), f, sag=0, width=7)
    E.pivot_paste(c, cut("watch", h), (287.5 * s, 4), (px, py), ang, f, seed=71)

def chair(t, f):
    lt = t - T["chair"]
    c = office_bg(f, blur=3, z=1.25)
    E.paste(c, cut("einstein_chair", 1500), 500, 1220, seed=72, f=f)
    watch(c, t, f, 880, 560)
    return c

def happy(t, f):                      # closer: «أسعد فكرة»
    lt = t - T["happy"]
    c = office_bg(f, blur=6, z=1.7)
    s = lerp(1.0, 1.04, tq(lt) / 1.5)
    E.paste(c, cut("einstein_chair", 2700 * s), 620, 1560, seed=72, f=f)
    watch(c, t, f, 930, 760, h=360)
    show_title(c, ttl(("أسعد فكرة",), gold=("أسعد", "فكرة"), size=170, seed=34), t, T["happy"] + 0.2, W / 2, 260, f, seed=94)
    return c

# ------------------------------------------------------------------ 0:37 the painter falls from the roof edge (AM)
def roof(t, f):
    lt = tq(t - T["roof"], 1)
    c = bgv("AM", f, cx=0.5, cy=0.5, zoom=1.0)
    if lt < 0.3:
        y, r = 470 + (6 if f % 2 else 0), (-4 if f % 2 else 4)       # wobbling on the edge
    else:
        u = (lt - 0.3) / 1.2; y = lerp(470, 1350, min(1, u) ** 1.6); r = 35 * u
    E.paste(c, cut("painter", 520), 640, y, rot=r, seed=81, f=f)
    return c

FLOAT = [("bucket", 280, 170, 520, 1.0), ("brush", 260, 920, 470, -1.3), ("hammer", 300, 930, 1560, 0.8), ("cap", 250, 160, 1560, -0.9)]

def sky(t, f):                        # 0:38.5 in the sky nothing has weight: painter, bucket, brush, hammer, cap float
    lt = tq(t - T["sky"], 1)
    c = bgv("AM", f, cx=0.5, cy=0.47, zoom=lerp(1.6, 1.7, lt / 2))
    E.paste(c, cut("painter", 950), 540 + 10 * math.sin(lt * 1.5), 1000 - 30 * lt, rot=6 * math.sin(lt * 1.2), seed=82, f=f)
    for i, (n, h, x, y, sp) in enumerate(FLOAT):
        E.paste(c, cut(n, h), x + 30 * math.sin(lt * 1.3 + i), y - 40 * lt + 20 * math.cos(lt + i), rot=lt * 25 * sp + 15 * i,
                seed=400 + i, f=f)
    return c

SHOTS = [(T["bridge"], bridge, False), (T["street"], street, True), (T["office"], office, True), (T["desk"], desk, False),
         (T["fly"], fly, False), (T["shock"], shock, False), (T["card"], card, True), (T["turn"], turn, True),
         (T["chair"], chair, False), (T["happy"], happy, False), (T["roof"], roof, True), (T["sky"], sky, False)]

if __name__ == "__main__":
    if sys.argv[1] == "encode":
        encode(OUT, sys.argv[2], DUR); sys.exit()
    if sys.argv[1] == "sheet":
        sheet(OUT, [float(x) for x in sys.argv[3:]], sys.argv[2]); sys.exit()
    a, b = int(sys.argv[1]), int(sys.argv[2])
    for f in range(a, min(b, int(round(DUR * FPS)))): frame(f, SHOTS, OUT, flash=(4, 5))
