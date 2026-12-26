"""طبقات ورق مقصوص مرسومة بـ skia: كل قطعة لها ظل وحافة فاتحة وقطع خشن."""
import math, functools, os
import numpy as np, skia
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1080, 1920, 12
FONT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../font/ReemKufi-Bold.ttf")
CREAM = (246, 236, 214); GOLD = (255, 201, 74); RED = (214, 48, 40)
F = 0                                    # رقم الإطار الحالي

def col(c, a=255): return skia.Color(int(c[0]), int(c[1]), int(c[2]), int(a))
def mix(a, b, u): return tuple(x + (y - x) * u for x, y in zip(a, b))
def lite(c, k): return tuple(max(0, min(255, x * k + (10 if k > 1 else 0))) for x in c)
def rnd(seed): return np.random.default_rng(seed)
def step(t, a, b):
    if t <= a: return 0.
    if t >= b: return 1.
    return 1 - (1 - (t - a) / (b - a)) ** 3
def lin(t, a, b): return max(0., min(1., (t - a) / (b - a)))

def poly(pts, close=True):
    p = skia.Path(); p.addPoly([skia.Point(float(x), float(y)) for x, y in pts], close); return p
def smooth(pts, close=True):
    """منحنى ناعم يمر بين النقاط."""
    p = skia.Path(); n = len(pts)
    m = [((pts[i][0] + pts[(i + 1) % n][0]) / 2, (pts[i][1] + pts[(i + 1) % n][1]) / 2) for i in range(n)]
    p.moveTo(*m[-1])
    for i in range(n): p.quadTo(*pts[i], *m[i])
    p.close(); return p
def oval(x, y, rx, ry): return skia.Path().addOval(skia.Rect.MakeLTRB(x - rx, y - ry, x + rx, y + ry))
def rrect(x0, y0, x1, y1, r): return skia.Path().addRoundRect(skia.Rect.MakeLTRB(x0, y0, x1, y1), r, r)
def bone(x0, y0, x1, y1, w0, w1):
    a = math.atan2(y1 - y0, x1 - x0); s, k = math.sin(a), math.cos(a)
    return smooth([(x0 + s*w0, y0 - k*w0), ((x0+x1)/2 + s*(w0+w1)*.55, (y0+y1)/2 - k*(w0+w1)*.55), (x1 + s*w1, y1 - k*w1), (x1 + k*w1*.5, y1 + s*w1*.5),
                   (x1 - s*w1, y1 + k*w1), ((x0+x1)/2 - s*(w0+w1)*.55, (y0+y1)/2 + k*(w0+w1)*.55), (x0 - s*w0, y0 + k*w0), (x0 - k*w0*.5, y0 - s*w0*.5)])

def piece(c, path, color, h=8, rough=2.2, seed=1, rim=True, seg=13):
    """قصاصة واحدة. h = ارتفاعها عن الورقة تحتها."""
    pe = skia.DiscretePathEffect.Make(seg, rough, abs(int(seed)) * 31 + (F // 3) % 3) if rough else None
    def dr(co, dx=0, dy=0, a=255, blur=0):
        p = skia.Paint(AntiAlias=True, Color=col(co, a))
        if pe: p.setPathEffect(pe)
        if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
        c.save(); c.translate(dx, dy); c.drawPath(path, p); c.restore()
    if h: dr((6, 6, 20), h * .5, h * 1.1, 120, h * .8)
    if rim: dr(lite(color, .62), 1.5, 2.5); dr(lite(color, 1.28), -1.5, -2)
    dr(color)

def glow(c, x, y, r, color, a=150):
    sh = skia.GradientShader.MakeRadial(center=(x, y), radius=r, colors=[col(color, a), col(color, 0)])
    c.drawCircle(x, y, r, skia.Paint(Shader=sh, BlendMode=skia.BlendMode.kScreen))

class cam:
    """كاميرا لكل طبقة: depth أكبر = أقرب وأسرع."""
    def __init__(s, c, depth, z=1., x=0., y=0.): s.c, s.d, s.z, s.x, s.y = c, depth, z, x, y
    def __enter__(s):
        s.c.save(); k = 1 + (s.z - 1) * s.d
        s.c.translate(540, 960); s.c.scale(k, k); s.c.translate(-540 - s.x * s.d, -960 - s.y * s.d)
    def __exit__(s, *a): s.c.restore()
class at:
    def __init__(s, c, x, y, rot=0, sx=1., sy=None, boil=0):
        s.c, s.a = c, (x, y, rot, sx, sx if sy is None else sy)
        if boil:
            r = rnd(boil * 7919 + F // 2); s.a = (x + r.normal(0, 1.8), y + r.normal(0, 1.8), rot + r.normal(0, .45)) + s.a[3:]
    def __enter__(s): s.c.save(); s.c.translate(*s.a[:2]); s.c.rotate(s.a[2]); s.c.scale(*s.a[3:])
    def __exit__(s, *a): s.c.restore()

# ---------------------------------------------------------------- كلمات وعدّاد
@functools.lru_cache(None)
def strip(text, gold, n, size=92):
    font = ImageFont.truetype(FONT, size); words = text.split(" ")
    d0 = ImageDraw.Draw(Image.new("RGB", (9, 9))); kw = dict(font=font, direction="rtl", language="ar")
    ws = [d0.textlength(w, **kw) for w in words]; sp = size * .3; w = int(sum(ws) + sp * (len(ws) - 1) + 110); h = int(size * 1.95)
    im = Image.new("RGBA", (w + 24, h + 24)); d = ImageDraw.Draw(im); r = rnd(len(text) + 5)
    def edge(o, fill):
        p = [(x, 12 + o + r.normal(0, 3)) for x in np.linspace(12 + o, w - o, 45)] + [(w - o + r.normal(0, 3), y) for y in np.linspace(12 + o, h - o, 10)]
        p += [(x, h - o + r.normal(0, 3)) for x in np.linspace(w - o, 12 + o, 45)] + [(12 + o + r.normal(0, 3), y) for y in np.linspace(h - o, 12 + o, 10)]
        d.polygon(p, fill=fill)
    edge(0, CREAM + (255,)); edge(9, (30, 27, 62, 255))
    x = w - 49
    for i, (wd, ww) in enumerate(zip(words, ws)):
        if i < n: d.text((x - ww, h / 2 + 6), wd, fill=(GOLD if i in gold else CREAM) + (255,), anchor="lm", **kw)
        x -= ww + sp
    return skia.Image.fromarray(np.ascontiguousarray(np.asarray(im)), colorType=skia.kRGBA_8888_ColorType)
def labels(c, labs, t, big=1.):
    for text, gold, times, hide in labs:
        if not times[0] - .05 <= t < hide: continue
        im = strip(text, tuple(gold), max(1, sum(t >= x - .01 for x in times))); k = int((t - times[0] + .05) * FPS)
        s = {0: .7, 1: 1.08, 2: .97}.get(k, 1.); s *= min(big, 960 / im.width())
        if any(0 <= (t - x) * FPS < 1 for x in times[1:]): s *= 1.035
        with at(c, 540, 400, -1.3, s, boil=52):
            sh = skia.Paint(ImageFilter=skia.ImageFilters.DropShadow(8, 14, 9, 9, col((4, 4, 16), 150)))
            c.drawImage(im, -im.width() / 2, -im.height() / 2, skia.SamplingOptions(skia.FilterMode.kLinear), sh)
TF = None
def badge(c, n, age, x=915, y=215):
    global TF
    TF = TF or skia.Typeface.MakeFromFile(FONT)
    s = {0: .4, 1: 1.35, 2: .92, 3: 1.06}.get(int(age * FPS + .01), 1.)
    with at(c, x, y, 5, s, boil=9):
        piece(c, oval(0, 0, 98, 95), CREAM, 12, 2.5, 3); piece(c, oval(0, 0, 86, 83), RED, 4, 2.5, 4); piece(c, oval(-4, -5, 70, 67), lite(RED, 1.1), 3, 2, 5)
        f = skia.Font(TF, 104 if n else 230); txt = "".join("٠١٢٣٤٥٦٧٨٩"[int(q)] for q in str(n)); b = skia.Rect(); w = f.measureText(txt, bounds=b)
        c.drawString(txt, -b.centerX(), -b.centerY(), f, skia.Paint(AntiAlias=True, Color=col(CREAM)))

# ---------------------------------------------------------------- لمسة الورق على الإطار كاملًا
@functools.lru_cache(None)
def texture():
    from scipy import ndimage
    r = rnd(3); a = ndimage.gaussian_filter(r.standard_normal((H + 40, W + 40)), 1.1); b = ndimage.gaussian_filter(r.standard_normal((H + 40, W + 40)), 5)
    c_ = ndimage.gaussian_filter(r.standard_normal((H + 40, W + 40)), (.6, 7))
    tex = 1 + .035 * a / a.std() * .7 + .022 * b / b.std() + .02 * c_ / c_.std()
    yy, xx = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; v = 1 - .34 * np.clip((xx ** 2 * .7 + yy ** 2 * .8), 0, 2) ** 1.4
    return tex.astype(np.float32), v.astype(np.float32)
def finish(rgb, f):
    tex, v = texture(); r = rnd(f // 2); x, y = r.integers(0, 40, 2)
    return np.clip(rgb.astype(np.float32) * (tex[y:y + H, x:x + W] * v)[..., None], 0, 255).astype(np.uint8)
