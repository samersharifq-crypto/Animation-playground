"""Shared helpers for parts 2 and 3 (same look as part1/part_1.py): 1080x1920, 12 fps stop-motion."""
import os, math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont
import basira_engine as E
from title3d import title, FONT as KUFI

W, H, FPS = 1080, 1920, 12
E.W, E.H = W, H
E.setup("proj", None)

# crop of the cream/torn margins some backgrounds carry
CROP = {"B": (0.09, 0.05, 0.91, 0.945), "H": (0.08, 0.05, 0.92, 0.96),
        "S": (0.05, 0.035, 0.95, 0.965), "O": (0.05, 0.035, 0.95, 0.965), "P": (0.02, 0.01, 0.98, 0.99)}

@functools.lru_cache(None)
def src_bg(n, blur=0.0, bright=1.0, sat=1.0):
    im = Image.open(f"src/{n}.jpg").convert("RGB"); w, h = im.size
    l, t, r, b = CROP.get(n, (0, 0, 1, 1))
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
    dx, dy, _ = E.jit(f // 2, 31, 1.4, 0)
    x = np.clip(cx * sw - ww / 2 + dx * ww / W, 0, sw - ww)
    y = np.clip(cy * sh - wh / 2 + dy * wh / H, 0, sh - wh)
    return im.resize((W, H), Image.BILINEAR, box=(x, y, x + ww, y + wh)).convert("RGBA")

def tq(t, every=2):
    return (int(t * FPS) // every) * every / FPS

def lerp(a, b, k): return a + (b - a) * k

def cut(name, h): return E.scaled(name, int(h))

def darken(c, k):
    """multiply the canvas by k (0..1)."""
    a = np.asarray(c).astype(float); a[..., :3] *= k
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")

# ------------------------------------------------------------------ titles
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

# ------------------------------------------------------------------ twine drawn between two points
def rope(c, p0, p1, f, sag=0.0, width=11, seed=5):
    """Twisted cream twine from p0 to p1, sagging by `sag` px, boiling a little."""
    r = np.random.default_rng(seed * 31 + f // 2)
    n = max(8, int(math.hypot(p1[0] - p0[0], p1[1] - p0[1]) / 22))
    pts = []
    for i in range(n + 1):
        u = i / n
        x = lerp(p0[0], p1[0], u) + r.normal(0, 0.8); y = lerp(p0[1], p1[1], u) + sag * 4 * u * (1 - u) + r.normal(0, 0.8)
        pts.append((x, y))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).line([(x + 8, y + 10) for x, y in pts], fill=(5, 8, 16, 110), width=width)
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)))
    d.line(pts, fill=(92, 70, 44, 255), width=width + 4)
    d.line(pts, fill=(222, 204, 168, 255), width=width)
    for i in range(0, len(pts) - 1):                       # twist marks
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        for u in (0.25, 0.75):
            x, y = lerp(x0, x1, u), lerp(y0, y1, u)
            ang = math.atan2(y1 - y0, x1 - x0) + 0.9
            d.line((x - math.cos(ang) * width * 0.45, y - math.sin(ang) * width * 0.45,
                    x + math.cos(ang) * width * 0.45, y + math.sin(ang) * width * 0.45), fill=(150, 124, 88, 255), width=2)
    c.alpha_composite(lay)

# ------------------------------------------------------------------ the answer tag «الجاذبية» on M's apple
TAG_C, TAG_ROT = (592, 690), 28           # centre and tilt of the blank tag inside proj/cut/tag_apple.png
STRING_TOP = (287, 0)                      # top of its twine (pivot for swinging)
APPLE_C = (235, 600)                       # centre of the apple body

@functools.lru_cache(None)
def tag_apple(text="الجاذبية"):
    im = E.load("tag_apple").copy()
    if text:
        f = ImageFont.truetype(KUFI, 58); f.set_variation_by_name("Bold")
        lay = Image.new("RGBA", (360, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        bb = d.textbbox((0, 0), text, font=f, direction="rtl", language="ar")
        d.text(((360 - (bb[2] - bb[0])) / 2 - bb[0], (140 - (bb[3] - bb[1])) / 2 - bb[1]), text, font=f,
               fill=(70, 38, 22, 235), direction="rtl", language="ar")
        lay = lay.rotate(TAG_ROT, resample=Image.BICUBIC, expand=True)
        im.alpha_composite(lay, (int(TAG_C[0] - lay.width / 2), int(TAG_C[1] - lay.height / 2 + 30)))
    return im

@functools.lru_cache(None)
def tag_apple_h(h, text="الجاذبية"):
    im = tag_apple(text); s = h / im.height
    return im.resize((int(im.width * s), int(h)), Image.LANCZOS)

# ------------------------------------------------------------------ leaves (from part 1's items sheet)
def leaves_fg(c, t, f, n=5, seed=9, speed=1.0, size=(70, 120), drift=-1):
    r = np.random.default_rng(seed)
    names = [x for x in ("leaf1", "leaf2", "leaf3", "leaf4", "leaf5", "leaf6") if os.path.exists(f"proj/cut/{x}.png")]
    ts = tq(t)
    for i in range(n):
        x0 = r.uniform(-100, W + 100); y0 = r.uniform(-200, H); sp = r.uniform(180, 320) * speed
        hh = r.uniform(*size); rot0 = r.uniform(0, 360)
        y = (y0 + ts * sp) % (H + 300) - 150
        x = x0 + drift * ts * sp * 0.45 + 40 * math.sin(ts * 3 + i)
        E.paste(c, cut(names[i % len(names)], hh), x, y, rot=rot0 + ts * 90 * (1 if i % 2 else -1), seed=200 + i, f=f)

def glow(c, cx, cy, rad, color=(255, 214, 140), alpha=90, blur=80):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse((cx - rad, cy - rad, cx + rad, cy + rad), fill=color + (alpha,))
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(blur)))

# ------------------------------------------------------------------ frame loop
@functools.lru_cache(None)
def vignette():
    yy, xx = np.mgrid[0:H, 0:W]
    return (1 - 0.32 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.2)[..., None]

TEAR = 0.25

def frame(f, shots, out, flash=()):
    """shots: list of (t0, draw(t, f) -> RGBA canvas, rip). flash: shot indices that open on a paper-white hit."""
    t = f / FPS
    i = max(k for k, s in enumerate(shots) if s[0] <= t + 1e-9)
    t0, draw, rip = shots[i]
    c = draw(t, f)
    if rip and i > 0 and t - t0 < TEAR:
        c = E.tear(shots[i - 1][1](t, f), c, (t - t0) / TEAR, f)
    arr = np.asarray(c.convert("RGB")).astype(float) * (0.6 + 0.4 * vignette())
    if f == round(t0 * FPS) and i in flash: arr = arr * 0.6 + 255 * 0.4
    arr += np.random.default_rng(1000 + f).normal(0, 6, (H, W, 1))
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").save(os.path.join(out, f"{f:05d}.png"))

def encode(frames_dir, out, dur):
    import subprocess
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(frames_dir, "%05d.png"),
                    "-r", "24", "-c:v", "libx264", "-profile:v", "main", "-level", "4.0", "-preset", "veryfast",
                    "-crf", "26", "-pix_fmt", "yuv420p", "-t", f"{dur}", "-movflags", "+faststart", out], check=True)

def sheet(frames_dir, times, out, cols=5):
    ims = [Image.open(os.path.join(frames_dir, f"{int(round(t * FPS)):05d}.png")).resize((270, 480)) for t in times]
    rows = (len(ims) + cols - 1) // cols
    s = Image.new("RGB", (270 * cols, 480 * rows))
    for k, im in enumerate(ims): s.paste(im, ((k % cols) * 270, (k // cols) * 480))
    s.save(out, quality=85)
