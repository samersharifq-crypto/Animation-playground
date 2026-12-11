"""Part 2 (0:08-0:16) of «التفاحة التي صارت سؤالًا»: Newton's answer, gravity, believed for two centuries.
Run from apple-question/:  python3 part23_prep.py   (once: cut-outs for parts 2-3)
                           python3 part2/part_2.py 0 104   (render frames to proj/frames_p2/)
Times below are local (0 = 0:08 in the Short)."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import basira_engine as E
from p23 import *

OUT = os.path.join("proj", "frames_p2"); os.makedirs(OUT, exist_ok=True)
DUR = 8.6                               # the last card holds so the counter can land on ١٩٠٧
T = dict(proud=0.0, eureka=1.2, gravity=2.0, pull=3.2, moon=4.2, planets=5.2, hall=6.2, card=7.0)
FLASH = (2,)

def proud(t, f):                      # K shows off his apple in the orchard, «نيوتن»
    lt = t - T["proud"]
    c = bgv("B", f, cx=0.6, cy=0.86, zoom=lerp(1.6, 1.68, tq(lt)))
    s = 1.0 if int(lt * FPS) > 1 else (0.92 if int(lt * FPS) == 0 else 1.04)   # pops into the pose
    E.paste(c, cut("newton_proud", 1420 * s), 560, 1220, seed=11, f=f)
    leaves_fg(c, lt, f, n=4, seed=3)
    show_title(c, ttl(("نيوتن",), gold=("نيوتن",), size=250, seed=21), t, T["proud"] + 0.15, W / 2, 250, f, seed=81)
    return c

def eureka(t, f):                     # L close: the answer
    lt = t - T["eureka"]
    c = bgv("B", f, cx=0.62, cy=0.66, zoom=2.6, blur=6)
    glow(c, 760, 900, 300, alpha=int(70 + 30 * (f % 2)), blur=90)
    s = lerp(1.0, 1.06, tq(lt) / 0.8)
    E.paste(c, cut("newton_eureka", 1720 * s), 540, H - 1720 * s / 2 + 90, seed=21, f=f)
    return c

def swing(c, f, t, t0, px, py, h, amp=14, rate=6.0, seed=31):
    s = h / 857
    ang = amp * math.sin(tq(t - t0) * rate)
    E.pivot_paste(c, tag_apple_h(h), (STRING_TOP[0] * s, 4), (px, py), ang, f, seed=seed)

def gravity(t, f):                    # the tagged apple swings, «الجاذبية»
    lt = t - T["gravity"]
    c = bgv("B", f, cx=0.62, cy=0.72, zoom=2.5, blur=3)
    rope(c, (560, -40), (560, 120), f, width=12)
    swing(c, f, t, T["gravity"], 560, 115, 880)
    show_title(c, ttl(("الجاذبية",), gold=("الجاذبية",), size=230, seed=22), t, T["gravity"] + 0.15, W / 2, 300, f, seed=82)
    return c

def pull(t, f):                       # an apple from I pulled to the grass by a twine
    lt = t - T["pull"]
    c = bgv("B", f, cx=0.6, cy=0.9, zoom=2.8, blur=2)
    k = 0 if lt < 0.15 else min(3, 1 + int((lt - 0.15) / 0.22))
    x, y = 620 - 25 * k, [520, 820, 1080, 1290][k]
    ah = 300
    E.paste(c, cut("apple1", ah), x, y, rot=-10 + 8 * k, seed=41, f=f)
    rope(c, (x - 10, y + ah * 0.42), (480, 1960), f)
    leaves_fg(c, lt, f, n=3, seed=13, size=(80, 130))
    return c

def moon(t, f):                       # O: the moon rises, tied to the Earth by a twine; the camera pulls back
    lt = t - T["moon"]
    z = lerp(1.25, 1.0, E.step(t, T["moon"], T["moon"] + 1.0))
    z = round(z * 24) / 24
    c = bgv("O", f, cx=0.5, cy=0.5, zoom=z)
    k = E.step(t, T["moon"] + 0.1, T["moon"] + 0.75); k = round(k * 6) / 6
    mx, my = lerp(980, 780, k), lerp(1250, 560, k)
    ex, ey = 560, 960 + (1200 - 960) * z           # a point on the Earth's horizon, following the zoom
    glow(c, mx, my, 230, color=(255, 236, 180), alpha=70, blur=70)
    rope(c, (ex, ey + 30), (mx - 60, my + 90), f, sag=-25, width=10)
    E.paste(c, cut("moon", 300 * z), mx, my, seed=51, f=f)
    return c

PLANETS = [("venus", 210, 90, 0.4), ("earth", 330, 110, 2.2), ("mars", 450, 90, 3.6), ("jupiter", 560, 170, 5.3), ("saturn", 640, 150, 0.9)]

def planets(t, f):                    # P: the sun with the planets on their orbits, every planet tied to it; the camera pulls back
    lt = t - T["planets"]
    z = lerp(1.45, 1.0, E.step(t, T["planets"], T["planets"] + 0.9)); z = round(z * 24) / 24
    c = bgv("P", f, cx=0.5, cy=0.5, zoom=z)
    cx, cy = 540, 960
    ts = tq(lt)
    pos = []
    for i, (n, r, h, a0) in enumerate(PLANETS):
        a = a0 - ts * (0.9 / (1 + i * 0.5))
        rr = r * z * 0.82
        pos.append((n, cx + rr * math.cos(a), cy + rr * math.sin(a) * 1.25, h * z * 0.9))
    for j, (n, x, y, h) in enumerate(pos):
        rope(c, (cx, cy), (x, y), f, width=7, seed=11 + j)
    glow(c, cx, cy, 260, color=(255, 200, 90), alpha=90, blur=80)
    E.paste(c, cut("sun", 300 * z), cx, cy, rot=ts * 20, seed=61, f=f)
    for n, x, y, h in pos:
        E.paste(c, cut(n, h if n != "saturn" else h * 0.55), x, y, seed=62 + len(n), f=f)
    ex, ey = pos[1][1], pos[1][2]                           # the moon still goes round the Earth
    mx, my = ex + 85 * z * math.cos(ts * 3), ey + 85 * z * math.sin(ts * 3)
    rope(c, (ex, ey), (mx, my), f, width=5, seed=9)
    E.paste(c, cut("moon_small", 42 * z), mx, my, seed=69, f=f)
    return c

def hall(t, f):                       # S: the statue lands on the pedestal, the scholars clap
    lt = t - T["hall"]
    c = bgv("S", f, cx=0.5, cy=0.5, zoom=lerp(1.0, 1.04, tq(lt)))
    glow(c, 600, 700, 380, alpha=55, blur=110)
    sh = 880
    k = E.step(t, T["hall"] + 0.05, T["hall"] + 0.35)
    E.paste(c, cut("principia_statue", sh), 600, lerp(-sh, 1215 - sh / 2, k), seed=71, f=f)
    bob = 12 if f % 2 else 0                              # clapping
    E.paste(c, cut("scholars", 820), 540, 1640 - bob, seed=72, f=f)
    return c

DIG = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")
TILES = [(205, 225), (340, 225), (477, 225), (612, 225)]     # centres of the four blank tiles in counter.png

@functools.lru_cache(None)
def counter_img(year):
    im = E.load("counter").copy(); d = ImageDraw.Draw(im)
    fnt = ImageFont.truetype(KUFI, 120); fnt.set_variation_by_name("Bold")
    for (x, y), ch in zip(TILES, str(year).translate(DIG)):
        bb = d.textbbox((0, 0), ch, font=fnt)
        d.text((x - (bb[0] + bb[2]) / 2, y - (bb[1] + bb[3]) / 2), ch, font=fnt, fill=(58, 34, 20, 255))
    return im

def year_at(t):
    t0, t1 = T["card"] + 0.25, T["card"] + 1.25
    if t <= t0: return 1687
    u = min(1.0, (t - t0) / (t1 - t0))
    return int(round(1687 + (1907 - 1687) * (1 - (1 - u) ** 2)))

def flying_pages(c, t, f):
    lt = t - T["card"]
    for i in range(6):
        u = lt - 0.1 - i * 0.09
        if u < 0: continue
        r = np.random.default_rng(40 + i)
        ang = r.uniform(-2.7, -0.4); sp = r.uniform(1500, 2100)
        uq = tq(u)
        x = 600 + math.cos(ang) * sp * uq; y = 860 + math.sin(ang) * sp * uq
        E.paste(c, cut(f"page{i + 1}", r.uniform(200, 260)), x, y, rot=r.uniform(-30, 30) + uq * r.uniform(-260, 260), seed=90 + i, f=f)

def card(t, f):                       # U: the Principia's pages fly out, the counter runs 1687 -> 1907, «مئتي عام»
    lt = t - T["card"]
    c = bgv("U", f, cx=0.5, cy=0.5, zoom=lerp(1.0, 1.05, tq(lt)))
    flying_pages(c, t, f)
    yr = year_at(t)
    jolt = 1.03 if yr != year_at(t - 1 / FPS) else 1.0
    cim = counter_img(yr); w = 560 * jolt
    E.paste(c, cim.resize((int(w), int(w * cim.height / cim.width)), Image.LANCZOS), 380, 1420, rot=-3, seed=95, f=f)
    show_title(c, ttl(("مئتي عام",), gold=("مئتي", "عام"), size=210, seed=23), t, T["card"] + 0.1, W / 2, 280, f, seed=83)
    return c

SHOTS = [(T["proud"], proud, False), (T["eureka"], eureka, False), (T["gravity"], gravity, False), (T["pull"], pull, False),
         (T["moon"], moon, True), (T["planets"], planets, True), (T["hall"], hall, True), (T["card"], card, True)]

if __name__ == "__main__":
    if sys.argv[1] == "encode":
        encode(OUT, sys.argv[2], DUR); sys.exit()
    a, b = int(sys.argv[1]), int(sys.argv[2])
    for f in range(a, min(b, int(round(DUR * FPS)))): frame(f, SHOTS, OUT, flash=FLASH)
