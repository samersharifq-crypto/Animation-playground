"""Part 1 (0:00-0:08) of «التفاحة التي صارت سؤالًا»: 1080x1920, 12 fps stop-motion.
Run from apple-question/:  python3 part1/part_1.py prep   (once: split the items sheet)
                           python3 part1/part_1.py 0 104  (render frames)"""
import sys, os, math, functools
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import basira_engine as E
from title3d import title

W, H, FPS = 1080, 1920, 12
E.W, E.H = W, H                     # tear() uses the engine's frame size
E.setup("proj", None)
OUT = os.path.join("proj", "frames_p1")
os.makedirs(OUT, exist_ok=True)
DUR = 8.6

# ------------------------------------------------------------------ backgrounds (crop the cream margins off B and H)
CROP = {"B": (0.09, 0.05, 0.91, 0.945), "H": (0.08, 0.05, 0.92, 0.96), "F": (0, 0, 1, 1), "J": (0, 0, 1, 1)}

@functools.lru_cache(None)
def src_bg(n, blur=0.0, bright=1.0, sat=1.0):
    im = Image.open(f"src/{n}.jpg").convert("RGB"); w, h = im.size
    l, t, r, b = CROP[n]
    im = im.crop((int(l * w), int(t * h), int(r * w), int(b * h)))
    s = 2160 / im.width
    im = im.resize((2160, int(im.height * s)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60, 2))
    if sat != 1.0: im = ImageEnhance.Color(im).enhance(sat)
    if bright != 1.0: im = ImageEnhance.Brightness(im).enhance(bright)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    return im

def bgv(n, f, cx=0.5, cy=0.5, zoom=1.0, **kw):
    """9:16 window into a background. cx, cy: window centre as fractions; zoom 1 = full width."""
    im = src_bg(n, **kw); sw, sh = im.size
    ww = sw / zoom; wh = ww * 16 / 9
    if wh > sh: wh = sh; ww = wh * 9 / 16
    dx, dy, _ = E.jit(f // 2, 31, 1.4, 0)              # the camera boils too
    x = np.clip(cx * sw - ww / 2 + dx * ww / W, 0, sw - ww)
    y = np.clip(cy * sh - wh / 2 + dy * wh / H, 0, sh - wh)
    return im.resize((W, H), Image.BILINEAR, box=(x, y, x + ww, y + wh)).convert("RGBA")

def tq(t, every=2):
    """time stepped on every 2nd frame: camera moves read as stop-motion."""
    return (int(t * FPS) // every) * every / FPS

def lerp(a, b, k): return a + (b - a) * k

# ------------------------------------------------------------------ items sheet (I): apples, branch apple, leaves, moon
def prep():
    E.cutout("items", "src/I.jpg", border=8, min_hole=10 ** 9)
    ps = E.pieces("items", min_px=3000)
    info = []
    for p in ps:
        a = np.asarray(p).astype(float); m = a[..., 3] > 200
        rgb = a[m, :3]
        red = ((rgb[:, 0] > 150) & (rgb[:, 1] < 90)).mean()
        green = ((rgb[:, 1] > rgb[:, 0] + 10) & (rgb[:, 1] > rgb[:, 2] + 10)).mean()
        yellow = ((rgb[:, 0] > 180) & (rgb[:, 1] > 160) & (rgb[:, 2] < 170)).mean()
        info.append((p, m.sum(), red, green, yellow))
    moon = max(info, key=lambda i: i[4] * i[1])[0]
    apples = [i for i in info if i[2] > 0.3 and i[3] < 0.25]
    branch = max([i for i in info if i[2] > 0.15 and i[3] > 0.15], key=lambda i: i[1])[0]
    leaves = [i for i in info if i[3] > 0.45 and i[2] < 0.05]
    moon.save("proj/cut/moon.png"); branch.save("proj/cut/branch_apple.png")
    for k, i in enumerate(apples): i[0].save(f"proj/cut/apple{k + 1}.png")
    for k, i in enumerate(leaves): i[0].save(f"proj/cut/leaf{k + 1}.png")
    # the branch apple is torn off its branch: split red apple (with its own paper rim) from the branch
    a = np.asarray(branch).copy()
    rgb = a[..., :3].astype(int)
    from scipy import ndimage
    red = (rgb[..., 0] > 120) & (rgb[..., 0] > rgb[..., 1] + 50) & (a[..., 3] > 0)
    lab, n = ndimage.label(red)
    big = np.argmax(ndimage.sum(red, lab, range(1, n + 1))) + 1
    ap = ndimage.binary_fill_holes(ndimage.binary_closing(lab == big, iterations=4))
    rim = ndimage.binary_dilation(ap, iterations=7) & (a[..., 3] > 0)
    loose = a.copy(); loose[~rim, 3] = 0
    loose[rim & ~ap, :3] = E.CREAM
    ys, xs = np.where(rim)
    Image.fromarray(loose, "RGBA").crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)).save("proj/cut/torn_apple.png")
    bare = a.copy(); bare[ap, 3] = 0
    cream = (np.abs(rgb - np.array(E.CREAM)).max(-1) < 40) | (rgb.min(-1) > 200)
    near = ndimage.binary_dilation(ap, iterations=22)
    greenish = (rgb[..., 1] > rgb[..., 0] + 5)
    bare[near & cream, 3] = 0                                            # no empty paper outline left behind
    bare[near & (rgb[..., 0] > rgb[..., 1] + 60), 3] = 0                 # red scraps
    bare[ndimage.binary_dilation(ap, iterations=5) & ~greenish, 3] = 0   # dark rim line
    Image.fromarray(bare, "RGBA").save("proj/cut/branch_bare.png")
    with open("proj/cut/torn_apple_pos.txt", "w") as fh:
        fh.write(f"{(xs.min() + xs.max()) / 2} {(ys.min() + ys.max()) / 2} {a.shape[1]} {a.shape[0]}")
    print(len(ps), "pieces:", len(apples), "apples,", len(leaves), "leaves")

def cut(name, h): return E.scaled(name, int(h))

def leaves_fg(c, t, f, n=5, seed=9, speed=1.0, size=(70, 120), drift=-1):
    """Loose leaves fluttering across the foreground, faster than the background (parallax)."""
    r = np.random.default_rng(seed)
    names = [x for x in ("leaf1", "leaf2", "leaf3", "leaf4", "leaf5", "leaf6") if os.path.exists(f"proj/cut/{x}.png")]
    if not names: return
    ts = tq(t)
    for i in range(n):
        x0 = r.uniform(-100, W + 100); y0 = r.uniform(-200, H); sp = r.uniform(180, 320) * speed
        hh = r.uniform(*size); rot0 = r.uniform(0, 360)
        y = (y0 + ts * sp) % (H + 300) - 150
        x = x0 + drift * ts * sp * 0.45 + 40 * math.sin(ts * 3 + i)
        E.paste(c, cut(names[i % len(names)], hh), x, y, rot=rot0 + ts * 90 * (1 if i % 2 else -1), seed=200 + i, f=f)

# ------------------------------------------------------------------ fog for the plague street
@functools.lru_cache(None)
def fog_layer(seed):
    from scipy import ndimage
    r = np.random.default_rng(seed)
    n = ndimage.gaussian_filter(r.standard_normal((H // 4, (W + 600) // 4)), 18); n = (n - n.min()) / (n.max() - n.min())
    yy = np.linspace(0, 1, H // 4)[:, None]
    a = np.clip((n - 0.35) * 1.8, 0, 1) * np.exp(-((yy - 0.62) / 0.22) ** 2) * 170
    lay = np.zeros(a.shape + (4,), np.uint8); lay[..., :3] = (205, 205, 200); lay[..., 3] = a.astype(np.uint8)
    return Image.fromarray(lay, "RGBA").resize((W + 600, H), Image.BILINEAR)

def fog(c, t, seed=3, speed=60):
    lay = fog_layer(seed); x = -int((tq(t) * speed) % 600)
    E.safe(c, lay, x, 0)

# ------------------------------------------------------------------ titles (silver 3D Kufi, gold highlight)
@functools.lru_cache(None)
def ttl(lines, gold=(), size=150, seed=1, max_w=960):
    return title(list(lines), size=size, gold=gold, seed=seed, max_w=max_w)

def show_title(c, im, t, t0, cx, cy, f, seed=70):
    if t < t0: return
    k = int((t - t0) * FPS)
    s = {0: 0.55, 1: 1.1, 2: 0.96}.get(k, 1.0)
    if s != 1.0: im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    dx, dy, dr = E.jit(f, seed, 2.0, 0.5)
    E.safe(c, im, int(cx - im.width / 2 + dx), int(cy - im.height / 2 + dy))

# ------------------------------------------------------------------ shots
T = dict(hook=0.0, year=1.0, street=2.0, sit=3.8, fall=4.9, look=5.9, moon=6.8, card=7.5)

def hook(t, f):                       # C on B, an apple drops toward his face
    lt = t - T["hook"]
    c = bgv("B", f, cx=0.62, cy=0.70, zoom=lerp(1.9, 2.05, tq(lt)), blur=5, sat=0.95)
    s = lerp(1.0, 1.07, tq(lt))
    E.paste(c, cut("newton_shock", 1300 * s), 540, H - 1300 * s / 2 + 140, seed=11, f=f)
    k = min(3, int(lt / 0.25))                          # 4 hops: hold, hop, hold ...
    ys = [-60, 170, 360, 520]
    E.paste(c, cut("apple1", 190), 560 + 18 * k, ys[k], rot=-25 + 22 * k, seed=12, f=f)
    leaves_fg(c, lt, f, n=4, seed=5)
    return c

def year(t, f):                       # the orchard, «صيفُ ١٦٦٦»
    lt = t - T["year"]
    c = bgv("B", f, cx=0.5, cy=lerp(0.40, 0.46, tq(lt)), zoom=lerp(1.0, 1.08, tq(lt)), sat=1.0)
    leaves_fg(c, lt + 3, f, n=3, seed=8, size=(60, 95))
    show_title(c, ttl(("صيفُ ١٦٦٦",), gold=("١٦٦٦",), size=210, seed=4), t, T["year"] + 0.1, W / 2, 330, f)
    return c

def street(t, f):                     # D hurries through plague London, the doctor appears in the fog
    lt = t - T["street"]
    c = bgv("F", f, cx=0.5, cy=0.55, zoom=lerp(1.12, 1.24, tq(lt)), sat=0.85)
    if t >= T["street"] + 0.55:
        a = E.step(t, T["street"] + 0.55, T["street"] + 1.3)
        a = round(a * 4) / 4                            # fades in by paper steps
        if a > 0: E.paste(c, cut("plague_doctor", 760), 300, 1000, alpha=a, shadow=a > 0.9, seed=21, f=f)
    fog(c, lt, seed=3, speed=70)
    E.walk_in(c, "newton_run", 1150, t, T["street"], T["street"] + 1.5, -250, 650, 1260, f, seed=22)
    return c

def sit(t, f):                        # A under the apple tree
    lt = t - T["sit"]
    c = bgv("B", f, cx=lerp(0.66, 0.64, tq(lt)), cy=0.80, zoom=1.65)
    E.paste(c, cut("newton_sit", 900), 370, 1400, seed=31, f=f)
    leaves_fg(c, lt, f, n=4, seed=11, speed=1.3, size=(90, 150))
    return c

@functools.lru_cache(None)
def apple_geo():
    x, y, w, h = map(float, open("proj/cut/torn_apple_pos.txt").read().split())
    return x / w, y / h, w, h

def fall(t, f):                       # close-up: the apple tears off the branch and drops in hops
    lt = t - T["fall"]
    c = bgv("B", f, cx=0.62, cy=0.70, zoom=3.0, blur=3)
    bh = 700; fx, fy, w0, h0 = apple_geo(); bw = w0 * bh / h0
    bx, by = 560, 760                                    # centre of the branch piece
    sway = 2.5 * math.sin(tq(lt) * 7)
    E.paste(c, cut("branch_bare", bh), bx, by, rot=sway, seed=41, f=f)
    ax0 = bx - bw / 2 + fx * bw; ay0 = by - bh / 2 + fy * bh
    ah = E.load("torn_apple").height * bh / h0
    k = 0 if lt < 0.35 else min(3, 1 + int((lt - 0.35) / 0.2))
    if k == 0:
        jig = 4 if f % 2 else -4                           # tugging before it tears
        E.paste(c, cut("torn_apple", ah), ax0 + jig, ay0, seed=42, f=f)
    else:
        ys = [ay0, ay0 + 300, ay0 + 640, ay0 + 1020]
        E.paste(c, cut("torn_apple", ah), ax0 + 30 * k, ys[k], rot=18 * k, seed=42, f=f)
    show_title(c, ttl(("تفاحة",), gold=("تفاحة",), size=200, seed=6), t, T["fall"] + 0.35, W / 2, 260, f, seed=71)
    return c

def look(t, f):                       # E kneels and stares at the apple in the grass
    lt = t - T["look"]
    c = bgv("B", f, cx=0.55, cy=0.93, zoom=lerp(2.1, 2.25, tq(lt)), blur=1.5)
    E.paste(c, cut("newton_kneel", 1180), 420, 1170, seed=51, f=f)
    E.paste(c, cut("apple2", 170), 840, 1640, rot=12, seed=52, f=f)
    return c

def moon(t, f):                       # dusk, the moon rises over the tree
    lt = t - T["moon"]
    c = bgv("H", f, cx=0.5, cy=0.42, zoom=1.12)
    k = E.step(t, T["moon"], T["moon"] + 0.6)
    k = round(k * 6) / 6
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    mx, my = 760, lerp(760, 360, k)
    ImageDraw.Draw(glow).ellipse((mx - 260, my - 260, mx + 260, my + 260), fill=(255, 236, 180, 90))
    c.alpha_composite(glow.filter(ImageFilter.GaussianBlur(70)))
    E.paste(c, cut("moon", 330), mx, my, shadow=False, seed=61, f=f)
    return c

def card(t, f):                       # red card J, «لماذا إلى الأسفل… دائمًا؟»
    lt = t - T["card"]
    c = bgv("J", f, cx=0.5, cy=0.5, zoom=lerp(1.0, 1.05, tq(lt)))
    show_title(c, ttl(("لماذا إلى الأسفل…",), size=140, seed=8), t, T["card"] + 0.08, W / 2, 270, f, seed=72)
    show_title(c, ttl(("دائمًا؟",), gold=("دائمًا؟",), size=210, seed=9), t, T["card"] + 0.45, W / 2, 540, f, seed=73)
    return c

SHOTS = [(T["hook"], hook, False), (T["year"], year, False), (T["street"], street, True), (T["sit"], sit, True),
         (T["fall"], fall, False), (T["look"], look, False), (T["moon"], moon, False), (T["card"], card, True)]
TEAR = 0.25

@functools.lru_cache(None)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W]
    return (1 - 0.32 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.2)[..., None]

def frame(f):
    t = f / FPS
    i = max(k for k, s in enumerate(SHOTS) if s[0] <= t + 1e-9)
    t0, draw, rip = SHOTS[i]
    c = draw(t, f)
    if rip and i > 0 and t - t0 < TEAR:
        c = E.tear(SHOTS[i - 1][1](t, f), c, (t - t0) / TEAR, f)
    arr = np.asarray(c.convert("RGB")).astype(float) * (0.6 + 0.4 * vignette())
    if f == round(t0 * FPS) and i in (1, 4): arr = arr * 0.6 + 255 * 0.4        # paper-white hit on two cuts
    arr += np.random.default_rng(1000 + f).normal(0, 6, (H, W, 1))
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").save(os.path.join(OUT, f"{f:05d}.png"))

if __name__ == "__main__":
    if sys.argv[1] == "prep": prep(); sys.exit()
    a, b = int(sys.argv[1]), int(sys.argv[2])
    for f in range(a, min(b, int(round(DUR * FPS)))): frame(f)
