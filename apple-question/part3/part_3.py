"""Part 3 (0:16-0:24) of «التفاحة التي صارت سؤالًا»: Newton admits he does not know the cause.
Run from apple-question/:  python3 part23_prep.py   (once: cut-outs for parts 2-3)
                           python3 part3/part_3.py 0 101   (render frames to proj/frames_p3/)
Times below are local (0 = 0:16 in the Short)."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import basira_engine as E
from p23 import *

OUT = os.path.join("proj", "frames_p3"); os.makedirs(OUT, exist_ok=True)
DUR = 8.4                               # the last card holds a little longer so «ما هي؟» can be read
T = dict(desk=0.0, write=1.2, puzzled=2.2, cause=3.2, does=4.5, out=5.5, what=6.5, card=7.2)

def candle(c, f, x, y, h, lit=True, seed=81):
    """Candle from sheet Y with a flickering glow (lit) or the blown-out one."""
    if lit:
        s = h / 741; fx, fy = x + (258 - 301) * s, y + (110 - 370) * s
        a = 95 + (25 if (f // 1) % 3 == 0 else 0) - (15 if f % 2 else 0)
        glow(c, fx, fy, int(h * 0.75), alpha=a, blur=int(h * 0.22))
        E.paste(c, cut("candle_lit", h * (1.0 + (0.01 if f % 2 else 0))), x, y, seed=seed, f=f)
    else:
        E.paste(c, cut("candle_out", h), x, y, seed=seed, f=f)

def desk(t, f):                       # V at his desk in the study at night, the camera creeps in
    lt = t - T["desk"]
    z = lerp(1.0, 1.12, min(1, tq(lt) / 1.2))
    c = bgv("W", f, cx=0.5, cy=0.6, zoom=z)
    s = lerp(1.0, 1.07, min(1, tq(lt) / 1.2))
    glow(c, 560, 1150, 420, alpha=60, blur=120)
    E.paste(c, cut("newton_desk", 1180 * s), 520, 1170 + 40 * s, seed=11, f=f)
    candle(c, f, 930, 1690, 470)
    return c

QX, QY = 610, 1080                    # where the quill tip touches the manuscript

def hand(c, f, tip, h=1350, seed=21):
    s = h / 1958
    E.paste(c, cut("hand_quill", h), tip[0] - (1409 - 779.5) * s, tip[1] - (1913 - 979) * s, seed=seed, f=f, boil=False)

def write(t, f):                      # X writes on the manuscript Z
    lt = t - T["write"]
    c = bgv("Z", f, cx=0.56, cy=0.5, zoom=lerp(1.25, 1.32, tq(lt)))
    k = int(lt * FPS) // 2                             # a stroke every 2 frames
    tip = (QX - 70 + 24 * (k % 6), QY + (8 if k % 2 else -6) + 30 * (k // 6))
    hand(c, f, tip)
    return c

def puzzled(t, f):                    # AA close, in the dark study
    lt = t - T["puzzled"]
    c = bgv("W", f, cx=0.5, cy=0.55, zoom=1.7, blur=4, bright=0.85)
    glow(c, 540, 900, 520, alpha=50, blur=140)
    s = lerp(1.0, 1.05, tq(lt))
    E.paste(c, cut("newton_puzzled", 1640 * s), 540, H - 1640 * s / 2 + 80, seed=31, f=f)
    return c

def cause(t, f):                      # the quill stops, an ink blot spreads, «سبب»
    lt = t - T["cause"]
    c = bgv("Z", f, cx=0.56, cy=0.5, zoom=1.36)
    tip = (QX - 70 + 24 * 5, QY + 30)
    k = E.step(t, T["cause"] + 0.15, T["cause"] + 0.9); k = round(k * 6) / 6
    if lt >= 0.15:
        sz = lerp(70, 560, k)
        E.paste(c, cut("ink_splat1_bare", sz), tip[0] + 10, tip[1] + sz * 0.12, shadow=False, seed=41, f=f, boil=False)
    hand(c, f, tip)
    show_title(c, ttl(("سبب",), gold=("سبب",), size=320, seed=12), t, T["cause"] + 0.25, W / 2, 330, f, seed=74)
    return c

APPLE_H = 600

def does(t, f):                       # reminder of part 2: the tagged apple pulled down to the grass
    lt = t - T["does"]
    c = bgv("B", f, cx=0.6, cy=0.9, zoom=2.8, blur=2)
    k = 0 if lt < 0.2 else min(3, 1 + int((lt - 0.2) / 0.22))
    y = [620, 820, 980, 1100][k]
    s = APPLE_H / 857
    x = 600 + 10 * k
    E.paste(c, tag_apple_h(APPLE_H), x, y, rot=-4 * k, seed=51, f=f)
    rope(c, (x - 95, y + 280), (470, 1960), f, sag=0)
    leaves_fg(c, lt, f, n=3, seed=7, size=(80, 130))
    return c

def smoke(c, t, t0, x, y, f):
    lt = t - t0
    if lt < 0: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for i in range(6):
        u = tq(lt) * 1.6 - i * 0.12
        if u < 0: continue
        yy = y - u * 520; xx = x + 40 * math.sin(u * 5 + i); r = 26 + u * 60
        d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(215, 215, 210, int(max(0, 120 - u * 70))))
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(14)))

def blowout(t, f):                    # V again, wider; the candle goes out and smoke rises
    lt = t - T["out"]
    off = 0.4
    c = bgv("W", f, cx=0.5, cy=0.58, zoom=1.0)
    if lt < off: glow(c, 560, 1150, 420, alpha=60, blur=120)
    E.paste(c, cut("newton_desk", 1050), 470, 1150, seed=11, f=f)
    h = 600
    candle(c, f, 900, 1640, h, lit=lt < off)
    if lt >= off:
        c = darken(c, lerp(1.0, 0.55, E.step(t, T["out"] + off, T["out"] + off + 0.4)))
        s = h / 741; smoke(c, t, T["out"] + off, 900 + (258 - 301) * s, 1640 + (110 - 370) * s, f)
    return c

@functools.lru_cache(None)
def top_dark():
    yy = np.linspace(0, 1, H)[:, None] * np.ones((1, W))
    a = np.clip(1 - yy / 0.32, 0, 1) ** 1.4 * 255
    lay = np.zeros((H, W, 4), np.uint8); lay[..., 3] = a.astype(np.uint8); lay[..., :3] = (8, 9, 12)
    return Image.fromarray(lay, "RGBA")

def what(t, f):                       # the tagged apple hangs on a twine that vanishes into the dark (AB); the tag shakes
    lt = t - T["what"]
    c = bgv("AB", f, cx=0.5, cy=0.5, zoom=lerp(1.0, 1.06, tq(lt)))
    s = APPLE_H / 857
    px, py = 560, lerp(240, 300, tq(lt) / 0.7)           # pivot = top of the apple's own twine
    rope(c, (px + 4, -30), (px, py + 8), f, sag=0, width=9)
    ang = 0 if lt < 0.25 else (6 if f % 2 else -6)       # the tag trembles on «ما هي»
    im = tag_apple_h(APPLE_H)
    pivot_src = (STRING_TOP[0] * s, 4)
    E.pivot_paste(c, im, pivot_src, (px, py), ang, f, seed=61)
    c.alpha_composite(top_dark())
    return darken(c, 0.88)

def card(t, f):                       # red card AC, «ما هي؟»
    lt = t - T["card"]
    c = bgv("AC", f, cx=0.5, cy=0.5, zoom=lerp(1.0, 1.05, tq(lt)))
    show_title(c, ttl(("ما هي؟",), gold=("ما", "هي؟"), size=230, seed=13), t, T["card"] + 0.1, W / 2, 330, f, seed=75)
    return c

SHOTS = [(T["desk"], desk, False), (T["write"], write, True), (T["puzzled"], puzzled, False), (T["cause"], cause, False),
         (T["does"], does, True), (T["out"], blowout, True), (T["what"], what, False), (T["card"], card, True)]

if __name__ == "__main__":
    if sys.argv[1] == "encode":
        encode(OUT, sys.argv[2], DUR); sys.exit()
    a, b = int(sys.argv[1]), int(sys.argv[2])
    for f in range(a, min(b, int(round(DUR * FPS)))): frame(f, SHOTS, OUT, flash=(3, 7))
