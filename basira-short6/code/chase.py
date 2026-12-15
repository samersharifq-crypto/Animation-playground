# Short 6 v3 motion test: side-scrolling chase on white (reference method: hero fixed, world slides)
import sys, math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, "/mnt/project-files/basira/short6/code")
import cine as C
W, H, FPS = 1080, 1920, 24
INK = (28, 30, 36); RED = (178, 62, 42)
FLOOR = 1390; V = 1050.0          # world speed px/s (world moves right, hero runs left)
CUT = "/home/user/v3/cut/"

@functools.lru_cache(None)
def P(name, h=None, w=None):
    im = Image.open(CUT + name + ".png").convert("RGBA")
    s = (h / im.height) if h else (w / im.width)
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)

@functools.lru_cache(None)
def shadow(w):
    im = Image.new("RGBA", (w + 80, 60), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((40, 18, w + 40, 42), fill=(40, 40, 50, 60))
    return im.filter(ImageFilter.GaussianBlur(7))

def put(c, im, cx, bottom, sh=True):
    x = int(cx - im.width / 2); y = int(bottom - im.height)
    if sh:
        s = shadow(int(im.width * 0.7)); C._safe(c, s, int(cx - s.width / 2), int(FLOOR - 30))
    C._safe(c, im, x, y)

PROPS = [("prop_0", 560, None), ("prop_1", 430, None), ("prop_4", 860, None), ("prop_2", 520, None)]
GAP = 980

def world(c, t, off=None):
    d = ImageDraw.Draw(c)
    off = V * t if off is None else off
    # floor band + tile joints (speed cue)
    d.rectangle((0, FLOOR, W, H), fill=(241, 240, 236, 255))
    d.line((0, FLOOR, W, FLOOR), fill=(205, 203, 198, 255), width=4)
    for k in range(-2, 12):
        x = (k * 170 + off) % (170 * 12) - 170
        d.line((x, FLOOR + 6, x - 90, H), fill=(228, 226, 221, 255), width=3)
    # wall layer (slower): clocks
    for k in range(-1, 3):
        x = (k * 1300 + off * 0.55) % 2600 - 650
        im = P("prop_3", 270); C._safe(c, im, int(x - im.width / 2), 600)
    # floor props
    n = len(PROPS); L = n * GAP
    for k, (nm, h, _) in enumerate(PROPS):
        x = (k * GAP + off) % L - 400
        if -500 < x < W + 500:
            put(c, P(nm, h), x, FLOOR + 8)
            if nm == "prop_0":                     # desk calendar on the table
                cal = P("prop_5", 190); C._safe(c, cal, int(x + 60), int(FLOOR + 8 - h * 0.62 - cal.height))

def dust(c, t, x0, y0):
    d = ImageDraw.Draw(c)
    for i in range(10):
        age = (t * 9 + i / 10) % 1.0
        r = 10 + 28 * age; a = int(110 * (1 - age))
        x = x0 + age * 260 + (i % 3) * 14; y = y0 - age * 50 - (i % 2) * 12
        d.ellipse((x - r, y - r, x + r, y + r), fill=(200, 196, 188, a))
    for i, yy in enumerate((y0 - 120, y0 - 70, y0 - 25)):
        L = 90 + 40 * math.sin(t * 20 + i * 2)
        d.line((x0 + 60, yy, x0 + 60 + L, yy), fill=(170, 168, 162, 255), width=5)

def mouse(c, f, t):
    k = (f // 2) % 4
    im = P(f"mrun_{k}", w=620)
    lift = (36 if k == 3 else 14 if k == 0 else 0)
    cx = 330 + 12 * math.sin(t * 2.1)
    dust(c, t, cx + 200, FLOOR - 6)
    s = shadow(int(im.width * 0.55)); C._safe(c, s, int(cx - s.width / 2), int(FLOOR - 30))
    C._safe(c, im, int(cx - im.width / 2), int(FLOOR + 4 - im.height - lift))

def scientists(c, f, t):
    # woman behind and a little higher in step, man in front
    kw = (f // 3 + 1) % 3; km = (f // 3) % 3
    gap = 80 * math.sin(t * 1.4)
    w = P(f"sci_{3 + kw}", 830); m = P(f"sci_{km}", 900)
    bw = 14 if kw == 1 else 0; bm = 14 if km == 1 else 0
    put(c, w, 1060 + gap, FLOOR + 6 - bw)
    put(c, m, 880 - gap * 0.6, FLOOR + 10 - bm)

def title(c, t):
    lines = [(0.25, 2.8, [("فأرٌ", INK), ("يركضُ", INK), ("بجنون", RED)]),
             (3.08, 9.0, [("بعدَ", INK), ("حقنةٍ", INK), ("واحدة", RED)])]
    for t0, t1, words in lines:
        if not (t0 <= t < t1 + 0.25): continue
        a = C.eo((t - t0) / 0.3) * (1 - C.eo((t - t1) / 0.25))
        dy = 40 * (1 - C.eo((t - t0) / 0.35)) - 60 * C.eo((t - t1) / 0.25)
        ims = [C.word_img(w, "reem", 140, 800, col)[0] for w, col in words]
        tw = sum(i.width for i in ims) + 20 * (len(ims) - 1)
        if tw > 960:
            k = 960 / tw; ims = [i.resize((int(i.width * k), int(i.height * k)), Image.LANCZOS) for i in ims]; tw = 960
        x = W / 2 + tw / 2
        for i, im in enumerate(ims):
            x -= im.width
            C._safe(c, C.fade(im, a), int(x), int(190 + dy))
            x -= 20 * (tw / (sum(i.width for i in ims) + 20 * (len(ims) - 1)))

def frame(f, out):
    t = f / FPS
    c = Image.new("RGBA", (W, H), (251, 250, 247, 255))
    world(c, t)
    scientists(c, f, t)
    mouse(c, f, t)
    title(c, t)
    arr = np.asarray(c.convert("RGB")).astype(np.float32)
    arr += np.random.default_rng(f).normal(0, 3.0, (H, W, 1))
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(f"{out}/{f:05d}.png")

if __name__ == "__main__":
    a, b, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    for f in range(a, b): frame(f, out)
