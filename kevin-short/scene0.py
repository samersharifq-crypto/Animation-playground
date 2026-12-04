"""Scene 0 (hook) of the Kevin Short — clay stop-motion, 1080x1920, 12 fps.
Usage: python3 scene0.py [first_frame last_frame]   -> frames/s0_XXXX.png
Timings are estimates until the k0 voice recording arrives."""
import os, sys, math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from scipy import ndimage

W, H, FPS = 1080, 1920, 12
IMG, CUT, OUT = "images", "cut", "frames"
FONT = "font/ReemKufi.ttf"
CREAM, INK, RED = (244, 236, 220), (30, 26, 24), (200, 40, 36)
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------- timeline (seconds)
T_GULP = 0.95
A0, B0, C0, D0, E0, END = 0.0, 1.1, 2.75, 3.75, 5.5, 7.5
T_LA = 1.9          # «لا»
T_ABADAN = 2.9      # «أبدًا»
T_CLICK = 6.2       # drawer shuts
DUR = END

# ---------------------------------------------------------------- helpers
def jit(f, seed, px=2.5, deg=0.5):
    r = np.random.default_rng(seed * 7919 + f)
    return r.normal(0, px), r.normal(0, px), r.normal(0, deg)

def step(t, t0, t1):
    if t <= t0: return 0.0
    if t >= t1: return 1.0
    u = (t - t0) / (t1 - t0); return 1 - (1 - u) ** 3

@functools.lru_cache(None)
def src(name):
    return Image.open(os.path.join(IMG, name + ".jpg")).convert("RGB")

@functools.lru_cache(None)
def cut(name, h):
    im = Image.open(os.path.join(CUT, name + ".png")).convert("RGBA")
    s = h / im.height
    return im.resize((max(1, int(im.width * s)), int(h)), Image.LANCZOS)

def view(im, cx, cy, zoom, f=0, seed=1, shake=1.5):
    """Vertical window of an image: cx,cy = centre in source px, zoom = how many source px per output px (inverse)."""
    dx, dy, _ = jit(f, seed, shake, 0)
    cw, ch = W / zoom, H / zoom
    x0 = np.clip(cx + dx / zoom - cw / 2, 0, im.width - cw)
    y0 = np.clip(cy + dy / zoom - ch / 2, 0, im.height - ch)
    return im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch)).convert("RGBA")

def safe(canvas, im, x, y):
    sx, sy, dx, dy = max(0, -x), max(0, -y), max(0, x), max(0, y)
    w = min(im.width - sx, canvas.width - dx); h = min(im.height - sy, canvas.height - dy)
    if w > 0 and h > 0:
        canvas.alpha_composite(im.crop((sx, sy, sx + w, sy + h)), (dx, dy))

def paste(canvas, im, cx, by, f=0, seed=3, rot=0.0, shadow=0.45, boil=True):
    """Paste a cut-out by its bottom-centre (feet) with soft contact shadow and boil."""
    if boil:
        dx, dy, dr = jit(f, seed, 2.0, 0.35); cx += dx; by += dy; rot += dr
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    x, y = int(cx - im.width / 2), int(by - im.height)
    if shadow:
        sh = Image.new("RGBA", im.size, (10, 8, 6, 0))
        sh.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * shadow)))
        safe(canvas, sh, x + 14, y + 10)
    safe(canvas, im, x, y)

def tint(im, mul, add=(0, 0, 0)):
    a = np.asarray(im).astype(float)
    a[..., :3] = np.clip(a[..., :3] * np.array(mul) + np.array(add), 0, 255)
    return Image.fromarray(a.astype(np.uint8), im.mode)

def glow(canvas, cx, cy, rx, ry, color, strength):
    g = Image.new("L", (W, H), 0)
    ImageDraw.Draw(g).ellipse((cx - rx, cy - ry, cx + rx, cy + ry), fill=int(255 * min(1, strength)))
    g = g.filter(ImageFilter.GaussianBlur(max(rx, ry) * 0.45))
    layer = Image.new("RGBA", (W, H), color + (0,)); layer.putalpha(g)
    canvas.alpha_composite(layer)

# ---------------------------------------------------------------- grain + vignette
_yy, _xx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.42 * (((_xx - W / 2) / (W / 2)) ** 2 * 0.8 + ((_yy - H / 2) / (H / 2)) ** 2) ** 1.25)[..., None]
_r = np.random.default_rng(5)
GRAIN = [ndimage.gaussian_filter(_r.standard_normal((H, W)), 0.8)[..., None] * 9 for _ in range(4)]

def finish(canvas, f, dark=0.0):
    a = np.asarray(canvas.convert("RGB")).astype(float)
    a = a * VIG * (1 - dark) + GRAIN[f % 4]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

# ---------------------------------------------------------------- captions
@functools.lru_cache(None)
def font(sz, wght=700):
    f = ImageFont.truetype(FONT, sz)
    try: f.set_variation_by_axes([wght])
    except Exception: pass
    return f

def caption(canvas, words, t, times, red=(), y=330, size=86, f=0):
    """Cream clay strip; words appear one by one at their times, red words in RED."""
    k = sum(1 for tt in times if t >= tt)
    if k == 0: return
    shown = words[:k]
    fn = font(size)
    d0 = ImageDraw.Draw(canvas)
    sp = int(size * 0.3)
    widths = [d0.textlength(w, font=fn, direction="rtl") for w in words]
    full = sum(widths) + sp * (len(words) - 1)
    pad_x, pad_y = 46, 30
    sw, shh = int(full + 2 * pad_x), int(size * 1.25 + 2 * pad_y)
    # pop on appear + jolt on each new word
    age = t - times[0]; s = 0.6 + 0.48 * step(age, 0, 0.12) - 0.11 * step(age, 0.12, 0.25)
    if k > 1 and t - times[k - 1] < 1 / FPS * 1.5: s *= 1.04
    strip = Image.new("RGBA", (sw, shh), (0, 0, 0, 0))
    d = ImageDraw.Draw(strip)
    r = np.random.default_rng(f // 2 + 11)
    pts = [(10 + r.normal(0, 3), 8 + r.normal(0, 3)), (sw - 10 + r.normal(0, 3), 4 + r.normal(0, 3)),
           (sw - 6 + r.normal(0, 3), shh - 8 + r.normal(0, 3)), (6 + r.normal(0, 3), shh - 4 + r.normal(0, 3))]
    d.polygon(pts, fill=CREAM + (250,))
    x = sw - pad_x   # RTL: first word on the right
    for i, w in enumerate(shown):
        x -= widths[i]
        col = RED if w in red else INK
        d.text((x, pad_y - size * 0.12), w, font=fn, fill=col + (255,), direction="rtl")
        x -= sp
    sh = Image.new("RGBA", strip.size, (0, 0, 0, 0)); sh.putalpha(strip.getchannel("A").point(lambda v: int(v * 0.35)))
    sh = sh.filter(ImageFilter.GaussianBlur(8))
    rot = jit(f, 91, 0, 0.6)[2]
    strip = strip.resize((int(sw * s), int(shh * s)), Image.LANCZOS).rotate(rot, Image.BICUBIC, expand=True)
    sh = sh.resize(strip.size)
    cx, cy = W // 2, y
    safe(canvas, sh, cx - strip.width // 2 + 8, cy - strip.height // 2 + 12)
    safe(canvas, strip, cx - strip.width // 2, cy - strip.height // 2)

CAPS = [
    (B0, C0, ["لم", "يقولا", "لابنهما", "«لا»"], [1.45, 1.6, 1.75, T_LA], {"«لا»"}),
    (C0, D0, ["أبدًا"], [T_ABADAN], set()),
    (D0, E0, ["خافا", "أن", "يجرحاه"], [4.05, 4.35, 4.55], set()),
    (E0, END + 1, ["فكيف", "انتهى", "به", "الحال؟"], [5.75, 6.0, 6.25, 6.45], {"فكيف", "انتهى", "به", "الحال؟"}),
]

# ---------------------------------------------------------------- beats
def beat_mouth(t, f):
    """M4 macro: mother's face, lips holding the red «no» disc, trembling; gulp = jolt + flash, then cut."""
    im = src("M4")
    k = step(t, 0, T_GULP)
    zoom = 1920 / 1406 * (1.0 + 0.3 * k)
    cy = 700 + 180 * k
    if t >= T_GULP:
        g = (t - T_GULP) * FPS
        zoom *= 1.1 if g < 1 else 1.04
        cy += 70 if g < 1 else 30
    c = view(im, 1290, cy, zoom, f, seed=2, shake=7 if t < T_GULP else 3)
    if abs(t - T_GULP) < 0.5 / FPS:
        c = Image.blend(c, Image.new("RGBA", c.size, (255, 245, 235, 255)), 0.35)
    return c, 0.0

def beat_hands(t, f):
    """M3: hands behind her back, trembling, hiding the sign; «لا» stamps onto the disc."""
    im = src("M3")
    k = step(t, B0, C0)
    zoom = 1920 / 1405 * (1.35 + 0.2 * k)
    c = view(im, 1640, 960, zoom, f, seed=5, shake=7)
    if t >= T_LA:
        # disc centre in source -> output coordinates
        cw, ch = W / zoom, H / zoom
        dx, dy, _ = jit(f, 5, 7, 0)
        x0 = np.clip(1640 + dx / zoom - cw / 2, 0, im.width - cw); y0 = np.clip(960 + dy / zoom - ch / 2, 0, im.height - ch)
        cx, cy = (1696 - x0) * zoom, (995 - y0) * zoom
        rad = 150 * zoom
        pop = 1.35 - 0.35 * step(t, T_LA, T_LA + 0.15)
        fn = font(int(rad * 1.25 * pop), 400)
        d = ImageDraw.Draw(c)
        d.text((cx, cy), "لا", font=fn, fill=CREAM + (255,), anchor="mm", direction="rtl")
    return c, 0.0

def beat_montage(t, f):
    """B6 hallway, kid in the doorway grows K8→K9→K10→K1 (3 frames each); pencil height ticks; hidden sign in the vase."""
    bg = src("B6")
    c = view(bg, 720, 1290, 1080 / 1439 * 1.02, f, seed=7, shake=2)
    i = min(3, int((t - C0) * FPS) // 3)
    name, h = [("K8", 520), ("K9", 640), ("K10", 760), ("K1", 880)][i]
    d = ImageDraw.Draw(c)
    # pencil ticks on the right door jamb, one more per growth step
    for j in range(i + 1):
        hh = [520, 640, 760, 880][j]
        yy = 1395 - hh + 40
        d.line((760, yy, 800, yy + 2), fill=(40, 36, 34, 255), width=6)
    paste(c, cut("P14", 360), 935, 1300, f, seed=9, shadow=0.3)
    paste(c, cut(name, h), 545, 1420, f, seed=8)
    if (t - C0) * FPS % 3 < 1:             # a little flash on each cut
        c = Image.blend(c, Image.new("RGBA", c.size, (255, 250, 240, 255)), 0.12)
    return c, 0.0

def beat_night(t, f):
    """B2 night room: Kevin lit by the console, parents at the door, curtain in the foreground; camera pulls back."""
    bg = src("B2")
    k = step(t, D0, E0)
    zoom = 1080 / 1438 * (1.3 - 0.3 * k)
    c = view(bg, 700 - 120 * (1 - k), 1450, zoom, f, seed=11, shake=1.5)
    s = zoom / (1080 / 1438)                  # scale relative to the base framing
    ox = W / 2 - (700 - 120 * (1 - k)) * zoom
    oy = H / 2 - 1450 * zoom
    # door light on the right
    glow(c, int(W - 40), int(1250), 260, 520, (255, 190, 110), 0.55)
    # parents in the doorway, warm backlit
    par = tint(cut("PC2", int(560 * s)), (0.45, 0.4, 0.38), (14, 4, 0))
    paste(c, par, int(1230 * zoom + ox), int(1600 * zoom + oy), f, seed=12, shadow=0.25)
    # Kevin in bed, on the empty rug of the new (bed-less) B2
    paste(c, cut("K2", int(430 * s)), int(600 * zoom + ox), int(1990 * zoom + oy), f, seed=13, shadow=0.3)
    glow(c, int(510 * zoom + ox), int(1770 * zoom + oy), int(120 * s), int(90 * s), (90, 200, 255), 0.35)
    # foreground curtain (teal clay) sliding left faster than the room
    cur = curtain()
    cx = int(-cur.width + 300 - 200 * k + jit(f, 14, 3, 0)[0])
    safe(c, cur, cx, -40)
    return c, 0.08

@functools.lru_cache(None)
def curtain():
    im = src("FG1")
    a = np.asarray(im).astype(int)
    m = (a.max(2) - a.min(2) > 45) & (a[..., 1] > a[..., 0])
    m = ndimage.binary_fill_holes(ndimage.binary_closing(m, iterations=5))
    ys, xs = np.where(m)
    rgba = im.convert("RGBA"); rgba.putalpha(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)))
    rgba = rgba.crop((xs.min(), ys.min(), xs.max(), ys.max()))
    rgba = rgba.resize((int(rgba.width * 2000 / rgba.height), 2000), Image.LANCZOS).filter(ImageFilter.GaussianBlur(6))
    return tint(rgba, (0.42, 0.5, 0.62))

def beat_drawer(t, f):
    """Father shoves the sign into the drawer; click; red light leaks from the crack; camera pushes in."""
    bg = src("B6").filter(ImageFilter.GaussianBlur(10))
    bg = ImageEnhance.Brightness(bg).enhance(0.45)
    c = view(bg, 720, 1500, 1080 / 1439 * 1.1, f, seed=15, shake=1)
    push = step(t, E0, T_CLICK)
    fa = cut("F2", 1180)
    sx = int(560 + 40 * push)
    if t < T_CLICK:
        paste(c, fa, sx, 1700, f, seed=16)
    else:
        age = t - T_CLICK
        z = 1080 / 1406 * 2.2 * (1 + 0.25 * step(t, T_CLICK, END))
        c = view(ImageEnhance.Brightness(src("P2")).enhance(0.55), 1440, 640, z, f, seed=17, shake=2)
        pulse = 0.6 + 0.25 * math.sin(age * 9)
        glow(c, 620, 930, 300, 70, (230, 30, 25), pulse)
        glow(c, 620, 930, 160, 30, (255, 90, 70), pulse)
        if age < 1 / FPS:
            c = ImageEnhance.Brightness(c).enhance(0.6)
        return c, 0.1 + 0.4 * step(t, T_CLICK + 0.3, END)
    # camera push-in after the click
    z = 1 + 0.28 * step(t, T_CLICK - 0.1, END)
    if z > 1:
        cw, ch = W / z, H / z
        cx, cy = sx + 150, 1000
        x0 = np.clip(cx - cw / 2, 0, W - cw); y0 = np.clip(cy - ch / 2, 0, H - ch)
        c = c.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
    if abs(t - T_CLICK) < 0.5 / FPS:
        c = ImageEnhance.Brightness(c).enhance(0.6)
    dark = 0.15 + 0.45 * step(t, T_CLICK, END)
    return c, dark

BEATS = [(A0, beat_mouth), (B0, beat_hands), (C0, beat_montage), (D0, beat_night), (E0, beat_drawer)]

def frame(f):
    t = f / FPS
    fn = [b for t0, b in BEATS if t >= t0][-1]
    c, dark = fn(t, f)
    c = c.convert("RGBA")
    for t0, t1, words, times, red in CAPS:
        if t0 <= t < t1:
            caption(c, words, t, times, red, f=f)
    return finish(c, f, dark)

NF = int(round(DUR * FPS))

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "sheet":
        ts = [float(x) for x in sys.argv[2].split(",")]
        ims = [frame(int(round(x * FPS))).resize((270, 480)) for x in ts]
        sheet = Image.new("RGB", (270 * len(ims), 480))
        for i, im in enumerate(ims): sheet.paste(im, (i * 270, 0))
        sheet.save(sys.argv[3]); sys.exit()
    a, b = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (0, NF)
    for f in range(a, min(b, NF)):
        frame(f).save(os.path.join(OUT, "s0_%04d.png" % f))
