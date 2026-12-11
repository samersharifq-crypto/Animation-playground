"""Big 3D distressed Arabic title, in the style of the reference short."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage
import os
FONT = os.path.join(os.path.dirname(__file__), "..", "font", "ReemKufi.ttf")

def _font(size):
    f = ImageFont.truetype(FONT, size); f.set_variation_by_name("Bold"); return f

SCALE = float(os.environ.get("TITLE_SCALE", "0.72"))   # v2: Samer asked for smaller titles (v1 = 1.0)

def title(words, size=150, gold=(), depth=14, seed=1, max_w=960):
    """words: list of lines (each a string). gold: words drawn in gold. Returns RGBA.
    size and depth are multiplied by SCALE."""
    size = max(20, int(round(size * SCALE))); depth = max(6, int(round(depth * SCALE)))
    f = _font(size)
    tmp = ImageDraw.Draw(Image.new("L", (8, 8)))
    lines = []
    for ln in words:
        ws = ln.split(" ")
        wl = [tmp.textbbox((0, 0), w, font=f, direction="rtl", language="ar") for w in ws]
        lines.append((ws, [b[2] - b[0] for b in wl]))
    sp = size * 0.28; lh = size * 1.35
    W = int(max(sum(w) + sp * (len(w) - 1) for _, w in lines)) + 120
    H = int(lh * len(lines)) + 120
    mask = Image.new("L", (W, H), 0); gm = Image.new("L", (W, H), 0)
    d, dg = ImageDraw.Draw(mask), ImageDraw.Draw(gm)
    for i, (ws, wl) in enumerate(lines):
        tot = sum(wl) + sp * (len(ws) - 1); x = (W + tot) / 2; y = 50 + i * lh
        for w, ww in zip(ws, wl):
            x -= ww
            d.text((x, y), w, font=f, fill=255, direction="rtl", language="ar")
            if w in gold: dg.text((x, y), w, font=f, fill=255, direction="rtl", language="ar")
            x -= sp
    m = np.asarray(mask).astype(float) / 255; g = np.asarray(gm).astype(float) / 255
    r = np.random.default_rng(seed)
    yy = np.linspace(0, 1, H)[:, None]
    # face: silver vertical gradient / gold
    silver = np.stack([235 - 70 * yy, 235 - 68 * yy, 232 - 60 * yy], -1) * np.ones((1, W, 1))
    goldc = np.stack([250 - 40 * yy, 205 - 60 * yy, 90 - 50 * yy], -1) * np.ones((1, W, 1))
    face = silver * (1 - g[..., None]) + goldc * g[..., None]
    # grunge: speckle + scratches knock out bits and darken
    n = ndimage.gaussian_filter(r.standard_normal((H, W)), 1.4); n /= np.abs(n).max()
    big = ndimage.gaussian_filter(r.standard_normal((H, W)), 18); big /= np.abs(big).max()
    face *= (0.86 + 0.14 * big[..., None]) * (1 - 0.35 * (n[..., None] > 0.45))
    holes = (n < -0.62) & (big < 0.1)
    fa = m * (~holes)
    # bevel highlight on top edge
    edge = np.clip(m - ndimage.shift(m, (3, 0), order=0), 0, 1)
    face = face + edge[..., None] * 40
    out = np.zeros((H + depth + 40, W + depth + 40, 4))
    # shadow
    sh = ndimage.gaussian_filter(m, 10)
    out[depth + 22:depth + 22 + H, depth + 14:depth + 14 + W, 3] = sh * 170
    # extrusion
    for k in range(depth, 0, -1):
        c = 60 - 30 * k / depth
        sl = out[k:k + H, k:k + W]
        a = m * 255
        sl[..., :3] = np.where(a[..., None] > 0, c, sl[..., :3]); sl[..., 3] = np.maximum(sl[..., 3], a)
    sl = out[0:H, 0:W]
    a = fa[..., None]
    sl[..., :3] = sl[..., :3] * (1 - a) + face * a
    sl[..., 3] = np.maximum(sl[..., 3], fa * 255)
    im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")
    if im.width > max_w:
        s = max_w / im.width; im = im.resize((max_w, int(im.height * s)), Image.LANCZOS)
    return im

def crimson_bg(w=1080, h=1920, seed=2):
    """Deep red plaster/paper texture used for the reference short's interstitial cards."""
    r = np.random.default_rng(seed)
    a = ndimage.gaussian_filter(r.standard_normal((h, w)), 60); a /= np.abs(a).max()
    b = ndimage.gaussian_filter(r.standard_normal((h, w)), 3); b /= np.abs(b).max()
    c = ndimage.gaussian_filter(r.standard_normal((h, w)), 0.8); c /= np.abs(c).max()
    base = np.array([128, 18, 20], float)
    img = base[None, None] * (1 + 0.22 * a[..., None] + 0.08 * b[..., None] + 0.06 * c[..., None])
    yy, xx = np.mgrid[0:h, 0:w]
    vig = 1 - 0.55 * (((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) ** 1.3
    return Image.fromarray(np.clip(img * vig[..., None], 0, 255).astype(np.uint8)).convert("RGBA")

if __name__ == "__main__":
    import sys
    bg = crimson_bg()
    t = title(["لماذا تسقط", "إلى الأسفل دائمًا؟"], gold=("دائمًا؟",))
    bg.alpha_composite(t, ((1080 - t.width) // 2, 330))
    t2 = title(["١٦٦٦"], size=220, seed=4)
    bg.alpha_composite(t2, ((1080 - t2.width) // 2, 900))
    bg.convert("RGB").save(sys.argv[1])
