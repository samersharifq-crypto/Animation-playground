"""Part 5 (0:40-0:48) of «التفاحة التي صارت سؤالًا»: gravity is not a force but a curve in space and time.
Run from apple-question/:  python3 part5/part5_prep.py   (once: cut-outs AP, AQ, AR, AS)
                           python3 part5/part_5.py 0 101    (render frames to proj/frames_p5/)
                           python3 part5/part_5.py encode out.mp4
Times below are local (0 = 0:40 in the Short); they get re-timed to the narration later."""
import sys, os, math, functools
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import basira_engine as E
from p23 import *

OUT = os.path.join("proj", "frames_p5"); os.makedirs(OUT, exist_ok=True)
DUR = 8.4                               # the red card holds a little longer, like the earlier parts
T = dict(rise=0.0, present=1.0, cut=2.0, curve=3.5, orbit=5.0, watch=6.2, card=7.2)

def office_bg(f, blur=0, z=1.35):
    return bgv("AI", f, cx=0.5, cy=0.6, zoom=z, blur=blur)

def space_bg(f, z=1.0, cy=0.5):
    return bgv("AO", f, cx=0.5, cy=cy, zoom=z)

# ------------------------------------------------------------------ 0:40 the graph sheet lifts off the desk and becomes a surface
def rise(t, f):
    lt = tq(t - T["rise"])
    c = office_bg(f)
    k = E.step(lt, 0.15, 0.85)
    w = lerp(260, 1150, k)
    h = w * 1235 / 2144
    x, y = lerp(330, 540, k), lerp(700, 980, k) - 160 * math.sin(k * math.pi)
    rot = lerp(-8, 4, k) + (0 if k >= 1 else 6 * math.sin(lt * 9))
    if k > 0: c = darken(c, 1 - 0.25 * k)
    E.paste(c, cut("grid_flat", h), x, y, rot=rot, seed=21, f=f)
    return c

# ------------------------------------------------------------------ 0:41 AR presents the new answer: the sheet floats over his palm
AR_H, AR_C = 1500, (470, 1230)
PALM = (790, 1060)                   # his open palm on the canvas

def present(t, f):
    lt = tq(t - T["present"])
    c = office_bg(f, blur=4, z=1.25)
    E.paste(c, cut("einstein_present", AR_H), AR_C[0], AR_C[1], seed=31, f=f)
    px, py = PALM
    bob = 14 * math.sin(lt * 5)
    glow(c, px + 40, py - 170, 220, alpha=70)
    E.paste(c, cut("grid_flat", 230), px + 40, py - 120 + bob, rot=3 * math.sin(lt * 4), seed=32, f=f)
    return c

# ------------------------------------------------------------------ 0:42 the string is cut, the apple does not fall; red strips strike «قوة»
APPLE_X, APPLE_Y = 540, 1080
CUT_Y = 640
SNIP = 0.5                            # local time of the snip

def string_and_apple(c, t, f, lt):
    sway = 4 * math.sin(lt * 3)
    if lt < SNIP:
        rope(c, (APPLE_X, -40), (APPLE_X + sway, APPLE_Y - 130), f, sag=0, width=12)
        E.paste(c, cut("apple1", 300), APPLE_X + sway, APPLE_Y, rot=sway, seed=41, f=f)
        return
    u = lt - SNIP
    up = min(1.0, u * 3) * 260                                       # the upper end springs up
    rope(c, (APPLE_X, -40), (APPLE_X, CUT_Y - 100 - up), f, sag=0, width=12)
    E.paste(c, E.scaled("snap_top", 70).rotate(-90, expand=True), APPLE_X - 6, CUT_Y - 20 - up, seed=42, f=f)
    drift = -18 * u                                                   # the apple floats instead of falling
    ay = APPLE_Y + drift; ax = APPLE_X + 10 * math.sin(u * 2)
    rope(c, (ax, CUT_Y + 120 + drift), (ax, ay - 130), f, sag=0, width=12)
    E.paste(c, E.scaled("snap_bottom", 74).rotate(-90, expand=True), ax + 6, CUT_Y + 80 + drift, seed=43, f=f)
    E.paste(c, cut("apple1", 300), ax, ay, rot=4 * math.sin(u * 2.5), seed=41, f=f)

STRIPS = [("strip1", 0.85, 540, 400, -14), ("strip2", 1.0, 540, 480, 10), ("strip3", 1.15, 540, 330, 4)]

def cutshot(t, f):
    lt = tq(t - T["cut"], 1)
    c = space_bg(f, z=1.25, cy=0.45)
    string_and_apple(c, t, f, lt)
    # scissors: slide in from the right in two-frame jumps, snip, leave
    sc = cut("scissors", 430)
    if lt < SNIP:
        k = E.step(tq(lt), 0.0, SNIP - 0.1)
        E.paste(c, sc, lerp(1350, 700, k), lerp(500, CUT_Y + 40, k), rot=-25, seed=44, f=f)
    elif lt < SNIP + 0.17:
        E.paste(c, sc, 690, CUT_Y + 40, rot=-38, seed=44, f=f)                    # blades close
        if lt < SNIP + 0.09: glow(c, APPLE_X, CUT_Y, 70, color=(255, 250, 230), alpha=200, blur=20)
    elif lt < SNIP + 0.6:
        k = E.step(tq(lt), SNIP + 0.17, SNIP + 0.6)
        E.paste(c, sc, lerp(690, 1400, k), lerp(CUT_Y + 40, CUT_Y - 200, k), rot=-38 + 30 * k, seed=44, f=f)
    # red strips slapped across the dangling upper string: «قوة تشدّ» struck out
    for n, t0, x, y, r in STRIPS:
        if t < T["cut"] + t0: continue
        k = int((t - T["cut"] - t0) * FPS)
        s = {0: 1.25, 1: 0.96}.get(k, 1.0)
        E.paste(c, cut(n, int(130 * s)), x, y, rot=r, seed=45 + int(t0 * 10), f=f)
    show_title(c, ttl(("ليست قوة",), gold=("ليست", "قوة"), size=210, seed=51), t, T["cut"] + 0.8, W / 2, 1560, f, seed=95)
    return c

# ------------------------------------------------------------------ 0:43.5 the sun drops on the flat sheet, which curves into a funnel
SHEET_W, SHEET_C = 1260, (540, 1120)
FUNNEL = (0.515, 0.571)               # funnel throat as fractions of the sheet cut-outs

def sheet_pos(fx, fy):
    sh = SHEET_W * 1235 / 2144
    return SHEET_C[0] + (fx - 0.5) * SHEET_W, SHEET_C[1] + (fy - 0.5) * sh

@functools.lru_cache(None)
def sheet_mix(k):
    a = cut("grid_flat", int(SHEET_W * 1235 / 2144)); b = cut("grid_curve", int(SHEET_W * 1235 / 2144))
    if k <= 0: return a
    if k >= 1: return b
    b = b.resize(a.size, Image.LANCZOS)
    return Image.blend(a, b, k)

def sheet(c, f, k, seed=61):
    E.paste(c, sheet_mix(k), SHEET_C[0], SHEET_C[1], seed=seed, f=f)

LAND = 0.45                           # sun lands (local)
MORPH = [(LAND + 0.08, 0.3), (LAND + 0.25, 0.6), (LAND + 0.42, 0.85), (LAND + 0.58, 1.0)]

def curve_k(lt):
    k = 0.0
    for t0, v in MORPH:
        if lt >= t0: k = v
    return k

def sun(c, f, x, y, h=190, seed=71):
    glow(c, x, y, h * 0.8, alpha=70, blur=50)
    E.paste(c, cut("sun", h), x, y, seed=seed, f=f)

def curve(t, f):
    lt = tq(t - T["curve"], 1)
    c = space_bg(f, z=1.1)
    k = curve_k(lt)
    sheet(c, f, k)
    fx, fy = sheet_pos(*FUNNEL)
    sink = 40 * k
    if lt < LAND:
        u = E.step(tq(lt), 0.0, LAND)
        sun(c, f, fx, lerp(-250, fy - 60, u))
    else:
        bump = {0: -30, 1: 12}.get(int((lt - LAND) * FPS), 0)
        sun(c, f, fx, fy - 50 + sink + bump)
        if int((lt - LAND) * FPS) == 0:
            glow(c, fx, fy - 40, 260, color=(255, 240, 200), alpha=150, blur=40)
    show_title(c, ttl(("انحناء",), gold=("انحناء",), size=260, seed=52), t, T["curve"] + LAND + 0.15, W / 2, 380, f, seed=96)
    return c

# ------------------------------------------------------------------ 0:45 earth circles in the curve, the apple rolls toward the sun
ORBIT = (330, 120)                    # ellipse radii (canvas px) around the sun, in the sheet's perspective

def on_orbit(ang, s=1.0, tilt=-0.08):
    fx, fy = sheet_pos(*FUNNEL)
    x = ORBIT[0] * s * math.cos(ang); y = ORBIT[1] * s * math.sin(ang)
    return fx + x * math.cos(tilt) - y * math.sin(tilt), fy - 20 + x * math.sin(tilt) + y * math.cos(tilt)

def space_scene(t, f, extra=None):
    c = space_bg(f, z=1.1)
    sheet(c, f, 1.0)
    fx, fy = sheet_pos(*FUNNEL)
    lt = tq(t - T["orbit"])
    items = []                                                         # (depth y, draw)
    ea = 1.2 + lt * 2.6
    ex, ey = on_orbit(ea)
    items.append((ey, lambda: E.paste(c, cut("earth", 110 + 25 * math.sin(ea)), ex, ey, rot=-lt * 40, seed=81, f=f)))
    # apple: a spiral that tightens around the sun
    u = min(1.0, lt / 2.0)
    aa = math.pi * 0.9 + u * 2.4 * math.pi
    ax, ay = on_orbit(aa, s=lerp(1.45, 0.42, u))
    items.append((ay, lambda: E.paste(c, cut("apple1", lerp(120, 70, u)), ax, ay - 20, rot=-u * 720, seed=82, f=f)))
    if extra: items += extra(c, t, f)
    back = [d for y, d in items if y < fy - 40]; front = [d for y, d in items if y >= fy - 40]
    for d in back: d()
    sun(c, f, fx, fy - 12)
    for d in front: d()
    return c

def orbit(t, f):
    return space_scene(t, f)

# ------------------------------------------------------------------ 0:46.2 the pocket watch rolls on the curve; a tag reads «الانحناء»
TAG_X = 380
LOOP_TOP = (90, 8)                    # where the tag hangs from (px of tag_loop.png)
TAG_BODY, TAG_TILT = (640, 300), -27  # centre and tilt of the tag's writing space (px of tag_loop.png)

@functools.lru_cache(None)
def curve_tag():
    im = E.load("tag_loop").copy()
    fnt = ImageFont.truetype(KUFI, 92); fnt.set_variation_by_name("Bold")
    lay = Image.new("RGBA", (560, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    txt = "الانحناء"
    bb = d.textbbox((0, 0), txt, font=fnt, direction="rtl", language="ar")
    d.text(((560 - (bb[2] - bb[0])) / 2 - bb[0], (200 - (bb[3] - bb[1])) / 2 - bb[1]), txt, font=fnt,
           fill=(70, 38, 22, 240), direction="rtl", language="ar")
    lay = lay.rotate(TAG_TILT, resample=Image.BICUBIC, expand=True)
    im.alpha_composite(lay, (int(TAG_BODY[0] - lay.width / 2), int(TAG_BODY[1] - lay.height / 2)))
    return im

def watch_items(c, t, f):
    lt = tq(t - T["watch"])
    wa = -0.4 + lt * 2.2
    wx, wy = on_orbit(wa, s=1.25)
    return [(wy, lambda: E.paste(c, cut("watch", 200), wx, wy - 40, rot=-lt * 260, seed=83, f=f))]

def watch(t, f):
    lt = tq(t - T["watch"])
    c = space_scene(t, f, extra=watch_items)
    # the tag drops in on its twine and swings
    k = E.step(lt, 0.0, 0.35)
    py = lerp(-300, 330, k)
    s = 0.62
    tg = curve_tag(); tg = tg.resize((int(tg.width * s), int(tg.height * s)), Image.LANCZOS)
    rope(c, (TAG_X, -40), (TAG_X, py), f, sag=0, width=8)
    ang = 14 + 6 * math.sin(lt * 4.5)
    E.pivot_paste(c, tg, (LOOP_TOP[0] * s, LOOP_TOP[1] * s), (TAG_X, py), ang, f, seed=84)
    return c

# ------------------------------------------------------------------ 0:47.2 red card AT: hands hold the crumpled graph paper with the apple
def card(t, f):
    lt = tq(t - T["card"])
    return bgv("AT", f, cx=0.5, cy=0.5, zoom=lerp(1.0, 1.08, E.step(lt, 0, 1.2)))

SHOTS = [(T["rise"], rise, False), (T["present"], present, True), (T["cut"], cutshot, True), (T["curve"], curve, False),
         (T["orbit"], orbit, False), (T["watch"], watch, False), (T["card"], card, True)]

if __name__ == "__main__":
    if sys.argv[1] == "encode":
        encode(OUT, sys.argv[2], DUR); sys.exit()
    if sys.argv[1] == "sheet":
        sheet_out = sys.argv[2]
        from p23 import sheet as contact
        contact(OUT, [float(x) for x in sys.argv[3:]], sheet_out); sys.exit()
    a, b = int(sys.argv[1]), int(sys.argv[2])
    for fr in range(a, min(b, int(round(DUR * FPS)))): frame(fr, SHOTS, OUT, flash=(3,))
