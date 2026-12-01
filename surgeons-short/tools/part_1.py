"""Surgeons short - opening 0:00-0:16, vertical 1080x1920, one continuous side-scrolling paper diorama.
He runs to the right; his worries chase him from behind (left) until he reaches the bottle; then 1846.
Timing follows the script plan until the voice arrives."""
import os, sys, math, functools
os.environ["BASIRA_W"], os.environ["BASIRA_H"] = "1080", "1920"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
import basira_engine as E
from assets import PROJ

E.setup(PROJ, os.path.join(HERE, "..", "font", "ReemKufi.ttf"))
E.FADES = False
E.AMBER_WORDS.update({"يبتسم"})
W, H = E.W, E.H
RED = (196, 44, 30)
AMBER = (232, 150, 50)
WALL = (222, 208, 182)
LOWER = (96, 80, 62)

GROUND_Y = 1450            # feet line
BAND_TOP = 880             # top of the buildings strip

# ------------------------------------------------------------------ world strips (built once)
def torn_alpha(im, seed, top=True, bottom=False, amp=7):
    a = Image.new("L", im.size, 0); d = ImageDraw.Draw(a)
    r = np.random.default_rng(seed); w, h = im.size
    tp = [(x, (8 + r.normal(0, amp)) if top else 0) for x in range(0, w + 12, 12)]
    bp = [(x, (h - 8 + r.normal(0, amp)) if bottom else h) for x in range(w + 12, -12, -12)]
    d.polygon(tp + bp, fill=255)
    out = im.convert("RGBA"); out.putalpha(a); return out

@functools.lru_cache(None)
def building_strip():
    """Long horizontal strip of real buildings cut from the vertical street backgrounds, torn top edge."""
    tiles = []
    for name, box in (("BG3", (60, 260, 1378, 1450)), ("BG1", (60, 420, 1378, 1540)),
                      ("BG3", (60, 380, 1378, 1500)), ("BG1", (60, 300, 1378, 1420))):
        im = Image.open(f"{PROJ}/bg/{name}.png").convert("RGB").crop(box)
        im = ImageOps.mirror(im) if len(tiles) % 2 else im
        hh = GROUND_Y - BAND_TOP + 40
        im = im.resize((int(im.width * hh / im.height), hh), Image.LANCZOS)
        tiles.append(im)
    w = sum(t.width for t in tiles)
    strip = Image.new("RGB", (w, tiles[0].height)); x = 0
    for t in tiles: strip.paste(t, (x, 0)); x += t.width
    strip = Image.blend(strip, Image.new("RGB", strip.size, WALL), 0.38)     # paler: background layer
    return torn_alpha(strip, 3, top=True)

@functools.lru_cache(None)
def curb_strip():
    """Light paper pavement strip with slab joints (like the reference's sidewalk)."""
    w, h = 1600, 70
    im = Image.new("RGB", (w, h), (214, 204, 186)); d = ImageDraw.Draw(im)
    for x in range(0, w, 160): d.line((x, 6, x - 10, h), fill=(170, 158, 138), width=3)
    d.line((0, 14, w, 14), fill=(236, 230, 216), width=6)
    return torn_alpha(im, 9, top=True, bottom=True, amp=3)

@functools.lru_cache(None)
def lower_strip():
    """Dark cracked-earth band under the street (cut from BG2's dry ground)."""
    im = Image.open(f"{PROJ}/bg/BG2.png").convert("RGB").crop((170, 1960, 1270, 2380))
    hh = H - GROUND_Y + 20
    im = im.resize((int(im.width * hh / im.height), hh), Image.LANCZOS)
    im = Image.blend(im, Image.new("RGB", im.size, LOWER), 0.45)
    tiles = [im, ImageOps.mirror(im)] * 2
    strip = Image.new("RGB", (sum(t.width for t in tiles), hh)); x = 0
    for t in tiles: strip.paste(t, (x, 0)); x += t.width
    return torn_alpha(strip, 12, top=True, amp=6)

@functools.lru_cache(None)
def cloud(seed, w):
    r = np.random.default_rng(seed); h = int(w * 0.42)
    im = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i in range(6):
        cx = 20 + w * (0.15 + 0.7 * i / 5) + r.normal(0, 10); rad = w * r.uniform(0.14, 0.24)
        d.ellipse((cx - rad, h + 10 - rad * 1.7, cx + rad, h + 10), fill=(238, 230, 214, 255))
    d.rectangle((20, h - 14, w + 20, h + 14), fill=(238, 230, 214, 255))
    a = im.getchannel("A").filter(ImageFilter.GaussianBlur(1.5)).point(lambda v: 255 if v > 120 else 0)
    im.putalpha(a)
    edge = a.filter(ImageFilter.MaxFilter(9))
    out = Image.new("RGBA", im.size, (250, 246, 236, 0)); out.putalpha(edge)
    out.alpha_composite(im)
    return out

def wrap_paste(c, strip, offset, y):
    x = -(int(offset) % strip.width)
    while x < W:
        E.safe(c, strip, x, y)
        x += strip.width

def world(c, t, f, scroll):
    """Paper diorama: wall + clouds, buildings strip, ground strip, darker lower band."""
    c.alpha_composite(E.paper_bg(f, WALL))
    for i, (seed, w, y, sp) in enumerate(((1, 330, 520, 22), (2, 250, 760, 30), (3, 380, 640, 18))):
        x = (900 - i * 470 - scroll * sp / 100) % (W + 600) - 300
        E.paste(c, cloud(seed, w), x, y, seed=200 + i, f=f, shadow=True)
    wrap_paste(c, building_strip(), scroll * 0.55, BAND_TOP)
    wrap_paste(c, lower_strip(), scroll * 1.15, GROUND_Y + 40)
    wrap_paste(c, curb_strip(), scroll, GROUND_Y - 20)

# ------------------------------------------------------------------ helpers
def sc(name, h, flip=False):
    im = E.scaled(name, int(h))
    return ImageOps.mirror(im) if flip else im

def put(c, name, h, x, y, f, seed, rot=0.0, alpha=1.0, flip=False, shadow=True):
    E.paste(c, sc(name, h, flip), x, y, rot=rot, seed=seed, f=f, alpha=alpha, shadow=shadow)

def feet(name, h, x, gy, f, seed, rot=0.0, alpha=1.0, c=None, flip=False):
    """Place a cut-out with its bottom edge on the ground line."""
    put(c, name, h, x, gy - h / 2, f, seed, rot=rot, alpha=alpha, flip=flip)

def sparks(c, t, f, cx, cy, n=14, spread=260, seed=5, alpha=1.0):
    """Red torn-paper embers of pain trailing the chasers."""
    d = ImageDraw.Draw(c, "RGBA"); r = np.random.default_rng(seed); tt = round(t * 12) / 12
    for i in range(n):
        ph = r.uniform(0, 1); k = (tt * 0.9 + ph) % 1.0
        x = cx - spread * 0.2 + spread * 1.1 * k + r.normal(0, 30)
        y = cy + r.uniform(-1, 1) * spread * 0.5 - 60 * math.sin(k * 3 + i)
        s = r.uniform(10, 22) * (1.1 - 0.6 * k); ang = (f // 2 + i) % 5 * 0.7
        pts = [(x + s * math.cos(ang + j * 2.1), y + s * math.sin(ang + j * 2.1)) for j in range(3)]
        d.polygon(pts, fill=RED + (int(255 * alpha * (1 - 0.5 * k)),))

def glow(c, cx, cy, rx, ry, color=AMBER, a=150, blur=90):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=color + (a,))
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(blur)))

def shake(f, t, t0, dur=0.3, amp=24):
    if t0 <= t < t0 + dur:
        r = np.random.default_rng(f); k = 1 - (t - t0) / dur
        return r.normal(0, amp * k), r.normal(0, amp * k)
    return 0.0, 0.0

# ------------------------------------------------------------------ the chase (0 - 9 s)
T_ARRIVE = 7.4        # world stops: he reaches the bottle

def scroll_at(t):
    """Distance travelled (px); the world slows to a stop at T_ARRIVE."""
    v = 560.0
    if t <= 6.4: return v * t
    u = min(t, T_ARRIVE) - 6.4
    return v * 6.4 + v * (u - u * u / (2 * (T_ARRIVE - 6.4)))

# chasers: (name, height, enter time, slot x, slot y, seed); they come in from the left on their word
CHASERS = [("P1", 330, 0.55, 300, 1020, 301),    # time   («كل ألم»)
           ("P2", 470, 2.00, 120, 1180, 302),    # العمل
           ("P3", 330, 2.75, 230, 640, 303),     # الديون
           ("P6", 330, 3.50, -20, 860, 304),     # هموم البيت
           ("P4", 220, 4.10, 380, 780, 305),
           ("P5", 250, 5.20, 260, 1360, 306),
           ("P7", 380, 5.60, 30, 1420, 307)]
RUN_X = 640

def chaser_pos(i, t):
    name, h, t0, sx, sy, seed = CHASERS[i]
    k = E.step(t, t0, t0 + 0.45)
    x = -350 + (sx + 350) * k
    gain = 120 * E.step(t, 5.2, 6.9)            # «اقترب منا أكثر»: they close in
    x += gain + 40 * math.sin(t * 3.1 + i)
    y = sy + 26 * math.sin(t * 5.3 + i * 1.7)
    return x, y, h

def draw_chasers(c, t, f, alpha=1.0, drop=0.0, back=0.0):
    for i, (name, h, t0, sx, sy, seed) in enumerate(CHASERS):
        if t < t0: continue
        x, y, hh = chaser_pos(i, t)
        x -= back * 230
        y += drop * (GROUND_Y + 200 - y) * (0.6 + 0.08 * i)
        rot = 6 * math.sin(t * 4 + i) + drop * (30 + 12 * i)
        sparks(c, t, f, x, y, n=7, spread=200, seed=40 + i, alpha=alpha * (1 - drop))
        put(c, name, hh, x, y, f, seed, rot=rot, alpha=alpha)

MAN_X = 330

def runner(c, t, f):
    if 5.45 <= t < 6.05:                                 # stumbles
        dx, dy = shake(f, t, 5.45, 0.4, 10)
        feet("M3", 580, RUN_X - 30 + dx, GROUND_Y + 25 + dy, f, 401, c=c, flip=True)
    else:
        bob = 16 if f % 2 else 0
        tilt = 3 if f % 2 else -1
        x = RUN_X + (MAN_X - RUN_X) * E.step(t, 6.4, T_ARRIVE)
        feet("M1", 680, x, GROUND_Y - bob, f, 402, rot=tilt, c=c)

BOTTLE_X = 790
def bottle_x(t):
    return BOTTLE_X + (scroll_at(T_ARRIVE) - scroll_at(t))

def chase(t, f, c):
    world(c, t, f, scroll_at(t))
    bx = bottle_x(t)
    if bx < W + 500:                                       # the bottle stands in the world
        if True:
            if t >= 8.1:
                glow(c, bx, 860, 330 + 20 * (f % 2), 240, a=int(190 * E.step(t, 8.1, 8.5)))
            feet("X2" if t >= 8.1 else "X1", 1000, bx, GROUND_Y + 20, f, 501, c=c)
    draw_chasers(c, t, f, back=E.step(t, T_ARRIVE, T_ARRIVE + 0.6))
    if t < T_ARRIVE + 0.1:
        runner(c, t, f)
    else:                                                  # arrived: looks up at the smiling bottle
        feet("M4", 640, MAN_X, GROUND_Y, f, 403, c=c)

# ------------------------------------------------------------------ in through the door (9 - 13 s)
def enter(t, f, c):
    bx = bottle_x(T_ARRIVE)
    world(c, t, f, scroll_at(T_ARRIVE))
    dx, dy = shake(f, t, 9.95, 0.3, 26)
    if t < 9.8:
        draw_chasers(c, t, f, back=1.0)
        glow(c, bx, 900, 340, 250, a=200)
        feet("X2", 1000, bx, GROUND_Y + 20, f, 501, c=c)
        k = E.step(t, 9.0, 9.75)                           # walks into the light, shrinking
        feet("M5", 640 - 360 * k, MAN_X + (bx - 30 - MAN_X) * k, GROUND_Y - 470 * k, f, 404,
             alpha=1 - 0.85 * max(0, k - 0.5) / 0.5, c=c)
    else:
        zk = E.step(t, 10.3, 11.0)                         # camera closes on the bottle
        drop = E.step(t, 11.5, 12.3)                       # «وينطفئ كل شيء»: the worries fall dead
        draw_chasers(c, t, f, alpha=1 - 0.4 * drop, drop=drop, back=1.0 + 1.2 * zk)
        if t >= 11.0:
            glow(c, 540, 1050, 460, 560, a=int(60 + 70 * E.step(t, 11.5, 12.5)))
        name = "X3" if t >= 10.35 else "X1"
        h = 1000 + 300 * zk
        x = bx + (540 - bx) * zk
        gy = GROUND_Y + 20 + 60 * zk
        feet(name, h, x + dx, gy + dy, f, 501, c=c)
        if t < 10.25:                                      # the cap slams down
            k = E.step(t, 9.8, 9.95)
            cap_y = gy - h + 70
            put(c, "X4", 340, x + dx, -300 + (cap_y + 300) * k + dy, f, 502, rot=-14 * (1 - k))

# ------------------------------------------------------------------ 1846 (13 - 16 s)
def past(t, f, c):
    z = 1.08 + 0.10 * E.step(t, 13.0, 16.0)
    c.alpha_composite(E.image_bg("H1", f, zoom=z, pan=0.5, sat=0.6))
    k = E.step(t, 14.6, 15.1)
    if t >= 14.6:
        put(c, "H2", 760, 540 + 900 * (1 - k), 1560, f, 601, rot=-4)

SCENES = [E.Scene(0.0, 9.0, chase, bg=None),
          E.Scene(9.0, 13.0, enter, bg=None, rip=False),
          E.Scene(13.0, 16.0, past, bg=None)]

LY = 300
LABELS = [
    E.Label("نهربُ من كلِّ ألم…", ("ألم…",), [0.25, 0.65, 1.0, 1.35], hide=2.0, y=LY, size=82),
    E.Label("من العمل، من الديون، من هموم البيت", (), [2.0, 2.3, 2.75, 3.05, 3.5, 3.8, 4.1], hide=4.95, y=LY, size=64),
    E.Label("وكلما ركضنا… اقترب منا أكثر", ("اقترب",), [5.15, 5.5, 5.95, 6.3, 6.55], hide=7.0, y=LY, size=72),
    E.Label("ثم نجد بابًا… يبتسم لنا", ("يبتسم",), [7.2, 7.45, 7.85, 8.15, 8.5], hide=9.0, y=LY, size=78),
    E.Label("حبّةٌ واحدة… وينطفئ كلُّ شيء", ("حبّةٌ",), [11.1, 11.5, 12.2, 12.55, 12.8], hide=13.0, y=LY, size=72),
    E.Label("لكن قبل مئةٍ وثمانين عامًا…", (), [13.2, 13.5, 13.8, 14.1, 14.4], hide=14.9, y=LY, size=70),
    E.Label("لم يكن هناك مهرب", ("مهرب",), [15.0, 15.3, 15.55, 15.8], hide=16.5, y=LY, size=82),
]

def post(arr, t, f, idx):
    if idx <= 1:
        arr = arr * np.array([1.04, 0.98, 0.90])[None, None, :]      # present: warm
    else:
        g = arr.mean(axis=2, keepdims=True)
        sep = g * np.array([1.0, 0.86, 0.68])[None, None, :]
        u = E.step(t, 13.0, 13.5)
        arr = arr * (1 - u) + sep * u                                  # 1846: cold sepia
    if 9.8 <= t < 9.95:
        arr = arr * 0.6
    return arr

DUR = 16.0

if __name__ == "__main__":
    a, b = int(sys.argv[1]), int(sys.argv[2])
    E.render(SCENES, LABELS, DUR, frames=range(a, b), post=post)
