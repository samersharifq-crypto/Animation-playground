"""Surgeons short - opening 0:00-0:16 (vertical 1080x1920). Timing is the script plan until the voice arrives."""
import os, sys, math
os.environ["BASIRA_W"], os.environ["BASIRA_H"] = "1080", "1920"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import basira_engine as E
from assets import PROJ

E.setup(PROJ, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "font", "ReemKufi.ttf"))
E.FADES = False
E.AMBER_WORDS.update({"يبتسم"})
W, H = E.W, E.H
RED = (196, 44, 30)
AMBER = (232, 150, 50)
DARK = (34, 26, 20)       # dark sepia paper ("in the dark")
SEPIA = (92, 70, 50)

def V(t):                  # recording time -> video time (identity until the voice exists)
    return t

# ------------------------------------------------------------------ helpers
def sc(name, h):
    return E.scaled(name, int(h))

def put(c, name, h, x, y, f, seed, rot=0.0, alpha=1.0, boil=True):
    E.paste(c, sc(name, h), x, y, rot=rot, seed=seed, f=f, alpha=alpha, boil=boil)

def sparks(c, t, f, cx, cy, n=22, spread=520, speed=1.0, seed=5, alpha=1.0, inward=False):
    """Red torn-paper embers of pain, swirling around / chasing a point."""
    d = ImageDraw.Draw(c, "RGBA")
    r = np.random.default_rng(seed)
    for i in range(n):
        a0 = r.uniform(0, 2 * math.pi); rad = r.uniform(0.35, 1.0) * spread
        w = r.uniform(0.6, 1.4) * speed * (1 if i % 2 else -1)
        ph = r.uniform(0, 1)
        tt = round(t * 12) / 12
        a = a0 + w * tt
        k = ((tt * 0.6 * speed + ph) % 1.0)
        rr = rad * (1 - 0.6 * k) if inward else rad * (0.6 + 0.4 * math.sin(tt * 2 + ph * 6))
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.8
        s = r.uniform(14, 30) * (1.2 - 0.4 * k)
        ang = (f // 2 + i) % 5 * 0.7
        pts = [(x + s * math.cos(ang + j * 2.1), y + s * math.sin(ang + j * 2.1)) for j in range(3)]
        d.polygon(pts, fill=(255, 120, 70, int(90 * alpha)))
        d.polygon([(px * 0.8 + x * 0.2, py * 0.8 + y * 0.2) for px, py in pts], fill=RED + (int(255 * alpha),))

def glow(c, cx, cy, rx, ry, color=AMBER, a=150, blur=90):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=color + (a,))
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(blur)))

def shake(f, t, t0, dur=0.35, amp=26):
    if t0 <= t < t0 + dur:
        r = np.random.default_rng(f); k = 1 - (t - t0) / dur
        return r.normal(0, amp * k), r.normal(0, amp * k)
    return 0, 0

def slide(t, t0, dist=1300, d=0.25):
    """Fast horizontal whip: element arrives from the right (Arabic reading direction)."""
    return dist * (1 - E.step(t, t0, t0 + d))

def bg(name, f, zoom=1.12, pan=0.5, blur=0.0, sat=0.95, center=None):
    return E.image_bg(name, f, pan=pan, zoom=zoom, blur=blur, sat=sat, center=center)

# ------------------------------------------------------------------ S1 0.0-2.0  runs toward camera
def s1(t, f, c):
    z = 1.10 + 0.10 * E.step(t, 0, 2.0)
    c.alpha_composite(bg("BG1", f, zoom=z, blur=1.2))
    k = E.step(t, 0.0, 2.0)
    h = 880 + 520 * k
    bob = 14 if f % 2 else 0
    sparks(c, t, f, 540, 1150 - 120 * k, n=26, spread=430 + 200 * k, speed=1.6, seed=11)
    put(c, "M2", h, 540, 1180 + 120 * k - bob, f, 21)

# ------------------------------------------------------------------ S2 2.0-5.0  word cuts
CUTS = [(2.00, "P2", 1100, (540, 1080)),   # العمل
        (2.75, "P3", 760, (540, 1060)),    # الديون
        (3.50, "P6", 820, (540, 1100)),    # هموم البيت
        (4.10, "P1", 820, (540, 1080)),
        (4.40, "P4", 620, (540, 1080))]

def s2(t, f, c):
    if t < 4.65:
        i = max(j for j, s in enumerate(CUTS) if s[0] <= t)
        t0, name, h, (x, y) = CUTS[i]
        dx = slide(t, t0, 1200, 0.2)
        pull = 1 + 0.08 * (t - t0)        # creeping push-in on each item
        sparks(c, t, f, 540, 1080, n=16, spread=560, speed=2.2, seed=30 + i, alpha=0.8)
        put(c, name, h * pull, x + dx, y, f, 40 + i, rot=-3 + 2 * (i % 3))
        if i > 0 and t - t0 < 0.2:       # previous item leaves to the left
            pt0, pn, ph, (px, py) = CUTS[i - 1]
            put(c, pn, ph * (1 + 0.08 * (t0 - pt0)), px - 1300 * E.step(t, t0, t0 + 0.2), py, f, 40 + i - 1)
    else:                                  # the man runs sideways, the worries chase him
        k = E.step(t, 4.65, 5.0)
        c.alpha_composite(bg("BG1", f, zoom=1.25, blur=3.0, sat=0.8, center=(820, 1700)))
        sparks(c, t, f, 700, 1150, n=22, spread=420, speed=2.4, seed=48)
        put(c, "P7", 520, 1000 - 160 * k, 1420, f, 49)
        put(c, "P3", 380, 980 - 120 * k, 800, f, 50, rot=8)
        put(c, "M1", 900, 470 + slide(t, 4.65, 700, 0.2) - (8 if f % 2 else 0), 1150, f, 51)

# ------------------------------------------------------------------ S3 5.0-7.0  the street rolls up
def street_curl(c, f, u):
    """The street rolls up like a sheet of paper from the runner's feet toward the horizon,
    leaving dark void behind; the roll is a shaded cream cylinder (the back of the paper)."""
    full = bg("BG1", f, zoom=1.12)
    yline = 1330
    roll_y = int(yline - u * (yline - 520))
    rr = int(30 + 90 * u)
    base = full.copy()
    d = ImageDraw.Draw(base)
    d.rectangle((0, roll_y, W, yline), fill=DARK + (255,))
    edge = E.torn_poly([(-20, yline), (W + 20, yline)], f, 6, amp=5)
    d.polygon(edge + [(W + 20, yline - 6), (-20, yline - 6)], fill=DARK + (255,))
    d.line(edge, fill=E.CREAM + (255,), width=10)
    pts = E.torn_poly([(-20, roll_y - rr), (W + 20, roll_y - rr)], f, 5, amp=4)
    for i in range(rr * 2):
        sh = 0.45 + 0.55 * math.sin(math.pi * i / (rr * 2))
        col = tuple(int(v * sh) for v in E.CREAM)
        d.line([(x, y + i) for x, y in pts], fill=col + (255,), width=2)
    for i in range(0, rr * 2, 9):                    # engraving lines on the roll
        d.line([(x, y + i) for x, y in pts[::2]], fill=(120, 96, 70, 120), width=1)
    d.line([(x, y + rr * 2) for x, y in pts], fill=(8, 6, 4, 255), width=7)
    c.alpha_composite(base)

def s3(t, f, c):
    u = E.step(t, 5.0, 6.8)
    street_curl(c, f, u)
    dx, dy = shake(f, t, 5.0, 0.5, 14)
    k = E.step(t, 5.0, 7.0)
    put(c, "P7", 640 + 260 * k, 540, 1980 - 260 * k, f, 61)            # hands rise from below
    put(c, "P5", 330 + 120 * k, 150 + 90 * k, 1640, f, 62, rot=-10)    # chained briefcase closes in
    put(c, "M3", 900, 600 + dx, 1250 + dy - 30 * k, f, 63)              # he stumbles
    sparks(c, t, f, 600, 1250, n=24, spread=520 - 200 * k, speed=2.0, seed=64, inward=True)

# ------------------------------------------------------------------ S4 7.0-9.0  a door that smiles
def s4(t, f, c):
    z = 1.12 + 0.05 * E.step(t, 7.0, 9.0)
    c.alpha_composite(bg("BG2", f, zoom=z, blur=0.6))
    opened = t >= 8.1
    if opened:
        glow(c, 540, 560, 360 + 30 * math.sin(f), 260, a=int(180 * E.step(t, 8.1, 8.5)))
    k = E.step(t, 7.0, 7.6)
    name = "X2" if opened else "X1"
    rise = 300 * (1 - k)
    put(c, name, 1100, 540, 900 + rise, f, 71, rot=0 if opened else -1)
    put(c, "M4", 900, 540, 1560, f, 72)
    sparks(c, t, f, 540, 1550, n=10, spread=360, speed=1.0, seed=73, alpha=0.6 * (1 - E.step(t, 8.1, 8.8)))

# ------------------------------------------------------------------ S5 9.0-11.0  inside, the cap slams
def s5(t, f, c):
    if t < 9.85:                                     # walks into the open bottle
        c.alpha_composite(bg("BG2", f, zoom=1.17, blur=1.2))
        glow(c, 540, 600, 420, 300, a=200)
        k = E.step(t, 9.0, 9.85)
        put(c, "X2", 1100 + 150 * k, 540, 900 + 40 * k, f, 81)
        put(c, "M5", 900 - 520 * k, 540, 1560 - 600 * k, f, 82, alpha=1 - 0.6 * max(0, k - 0.6) / 0.4)
    elif t < 10.25:                                  # the cap slams down
        c.alpha_composite(bg("BG2", f, zoom=1.17, blur=1.2))
        k = E.step(t, 9.85, 10.0)
        dx, dy = shake(f, t, 10.0, 0.25, 30)
        put(c, "X1", 1250, 540 + dx, 940 + dy, f, 83)
        put(c, "X4", 620, 540 + dx, -400 + 760 * k + dy, f, 84, rot=-14 * (1 - k))
    elif t < 10.6:
        c.alpha_composite(bg("BG3", f, zoom=1.15, blur=1.0))
        put(c, "X3", 1350, 540, 1000, f, 85)
    else:
        z = 1.05 + 0.25 * E.step(t, 10.6, 11.0)
        c.alpha_composite(bg("X6", f, zoom=z, center=None))

# ------------------------------------------------------------------ S6 11.0-13.0  one pill
def s6(t, f, c):
    if t < 11.7:
        name, a = "M6", 1.0
    elif t < 12.35:
        name, a = "M7", 0.8
    else:
        name, a = "M8", max(0.0, 1 - E.step(t, 12.35, 12.9))
    push = 1 + 0.12 * E.step(t, 11.0, 13.0)
    glow(c, 540, 1000, 520, 560, color=(120, 70, 40) if name != "M8" else AMBER, a=110)
    if a > 0:
        sparks(c, t, f, 540, 1000, n=28, spread=560, speed=2.4 if name == "M6" else 1.2, seed=91, alpha=a)
    put(c, name, 1300 * push, 540, 1020, f, 92)

# ------------------------------------------------------------------ S7 13.0-16.0  180 years ago
def s7(t, f, c):
    z = 1.08 + 0.10 * E.step(t, 13.0, 16.0)
    c.alpha_composite(bg("H1", f, zoom=z, pan=0.5, sat=0.6))
    k = E.step(t, 14.6, 15.1)
    if t >= 14.6:
        put(c, "H2", 760, 540 + 900 * (1 - k), 1620, f, 101, rot=-4)

SCENES = [E.Scene(0.0, 2.0, s1, bg=None),
          E.Scene(2.0, 5.0, s2, bg=DARK, rip=False),
          E.Scene(5.0, 7.0, s3, bg=DARK),
          E.Scene(7.0, 9.0, s4, bg=None),
          E.Scene(9.0, 11.0, s5, bg=None, rip=False),
          E.Scene(11.0, 13.0, s6, bg=DARK, rip=False),
          E.Scene(13.0, 16.0, s7, bg=None)]

LY = 360
LABELS = [
    E.Label("نهربُ من كلِّ ألم…", ("ألم…",), [0.25, 0.65, 1.0, 1.35], hide=2.0, y=LY, size=82),
    E.Label("من العمل، من الديون، من هموم البيت", (), [2.0, 2.3, 2.75, 3.05, 3.5, 3.8, 4.1], hide=4.65, y=LY, size=66),
    E.Label("وكلما ركضنا… اقترب منا أكثر", ("اقترب",), [5.15, 5.5, 5.95, 6.3, 6.55], hide=7.0, y=LY, size=72),
    E.Label("ثم نجد بابًا… يبتسم لنا", ("يبتسم",), [7.2, 7.45, 7.85, 8.15, 8.5], hide=9.0, y=LY, size=78),
    E.Label("حبّةٌ واحدة… وينطفئ كلُّ شيء", ("حبّةٌ",), [11.1, 11.5, 12.2, 12.55, 12.8], hide=13.0, y=LY, size=72),
    E.Label("لكن قبل مئةٍ وثمانين عامًا…", (), [13.2, 13.5, 13.8, 14.1, 14.4], hide=14.9, y=LY, size=70),
    E.Label("لم يكن هناك مهرب", ("مهرب",), [15.0, 15.3, 15.55, 15.8], hide=16.5, y=LY, size=82),
]

def post(arr, t, f, idx):
    if idx <= 5:     # present day: warm amber grade
        arr = arr * np.array([1.04, 0.98, 0.90])[None, None, :]
    else:            # 1846: cold sepia; the grade washes in over the first half second
        g = arr.mean(axis=2, keepdims=True)
        sep = g * np.array([1.0, 0.86, 0.68])[None, None, :]
        u = E.step(t, 13.0, 13.5)
        arr = arr * (1 - u) + sep * u
    if 9.85 <= t < 10.0:                    # dark beat as the cap falls
        arr = arr * 0.55
    return arr

DUR = 16.0

if __name__ == "__main__":
    a, b = int(sys.argv[1]), int(sys.argv[2])
    E.render(SCENES, LABELS, DUR, frames=range(a, b), post=post)
