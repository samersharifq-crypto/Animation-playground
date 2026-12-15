# Short 6 «الثمن… والخبر الجيّد» — 40 shots, «reference 2» look + the user's 12-15 references:
# kinetic type (dim -> bright, two sizes), an accent disc behind the hero, drop-ins that overshoot and settle,
# whip-pan motion-blur cuts, a tracking camera with parallax, a blue strip torn away to reveal gold.
# Estimated timing (no voice yet): SHOTS durations; re-timed on the voice later.
# python3 s6.py <first frame> <last frame> <outdir>
import sys, os, math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont
import cine as C
from cine import W, H, FPS, cl, eo, eio, ein, lerp, put, _safe

HERE = os.path.dirname(os.path.abspath(__file__))
BLUE = (78, 156, 255); ICE = (170, 205, 255); GOLD = (246, 188, 70); AMBER = (255, 214, 140)
WHITE = (250, 248, 242); CREAM = (250, 246, 236)
BW = "bw"; COLD = (0.80, 0.88, 1.02); NIGHT = (0.62, 0.72, 0.92); WARM = (1.06, 0.97, 0.84); NEUT = (1, 1, 1)

# ------------------------------------------------------------------ pictures
@functools.lru_cache(None)
def plate_img(name, grade=None, sat=1.0, bright=1.0, blur=0):
    im = Image.open(os.path.join(HERE, "bg", name + ".jpg")).convert("RGB")
    if sat != 1.0: im = ImageEnhance.Color(im).enhance(sat)
    if bright != 1.0: im = ImageEnhance.Brightness(im).enhance(bright)
    if grade == BW: im = ImageEnhance.Contrast(im.convert("L")).enhance(1.1).convert("RGB")
    elif grade:
        a = np.asarray(im).astype(np.float32) * np.array(grade, np.float32)[None, None]; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    return im.convert("RGBA")

def plate(c, name, s=1.05, fx=0.5, fy=0.5, **kw):
    """background at zoom s framed on (fx,fy) in 0..1 of the free travel; no edges ever show"""
    im = plate_img(name, **kw); s = max(1.0, s)
    cx = W / (2 * s) + (W - W / s) * fx; cy = H / (2 * s) + (H - H / s) * fy
    c.alpha_composite(C.view(im, s, cx, cy))

def blend_plates(c, a, b, k, s=1.05, fx=0.5, fy=0.5, ka={}, kb={}):
    if k <= 0: return plate(c, a, s, fx, fy, **ka)
    if k >= 1: return plate(c, b, s, fx, fy, **kb)
    l1 = Image.new("RGBA", (W, H)); plate(l1, a, s, fx, fy, **ka)
    l2 = Image.new("RGBA", (W, H)); plate(l2, b, s, fx, fy, **kb)
    c.alpha_composite(Image.blend(l1, l2, k))

@functools.lru_cache(None)
def _loadcut(n):
    im = C.load(n)
    return im

@functools.lru_cache(None)
def cut(n, h, tint=None, rot=0, flip=False):
    im = _loadcut(n)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    s = h / im.height; im = im.resize((max(1, int(im.width * s)), int(h)), Image.LANCZOS)
    if tint == BW: im = C.bw(im)
    elif tint:
        a = np.asarray(im).astype(np.float32); a[..., :3] *= np.array(tint, np.float32)[None, None]
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    return im

def spring(t, k=7.0, w=13.0):
    """0 -> 1 with one overshoot and a settle (the painting that drops in and wobbles into place)"""
    if t <= 0: return 0.0
    return 1 - math.exp(-k * t) * math.cos(w * t)

def hero(c, n, h, x, y, u, t0=0.0, tint=None, enter="up", shadow=14, flip=False, rot=0, scale=1.0, alpha=1.0, blur=0):
    if u < t0: return
    b = u - t0; im = cut(n, int(h), tint, 0, flip)
    if enter == "up":   v = eo(b / 0.35); y += (1 - v) * 70; a = cl(b / 0.12)
    elif enter == "drop": v = spring(b); y -= (1 - v) * (H * 0.7); a = 1; rot += (1 - v) * 9
    elif enter == "pop":  scale *= 0.55 + 0.45 * spring(b, 8, 16); a = cl(b / 0.08)
    elif enter == "right": x += (1 - spring(b, 8, 12)) * 900; a = 1
    elif enter == "left":  x -= (1 - spring(b, 8, 12)) * 900; a = 1
    else: a = 1
    put(c, im, x, y, rot=rot, scale=scale, alpha=a * alpha, shadow=shadow, blur=blur)

def fg(c, n, h, x, y, blur=26, tint=(0.55, 0.52, 0.5), alpha=1.0, rot=0, flip=False):
    """the near layer: big, out of focus, passing in front of the lens"""
    put(c, cut(n, int(h), tint, 0, flip), x, y, blur=blur, alpha=alpha, rot=rot)


YOUNG_GAIT = ["M6_mouse_0", "M6_mouse_1", "M6_mouse_3", "M6_mouse_1"]     # stretched -> gathered -> stretched -> gathered
@functools.lru_cache(None)
def gait_pose(n, length, tint, flip=False):
    im = cut(n, 400, tint, 0, flip); a = np.asarray(im)[..., 3]; ys, xs = np.where(a > 40)
    im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)); s = length / im.width
    return im.resize((int(length), max(1, int(im.height * s))), Image.LANCZOS)

def run_mouse(c, u, x, feet_y, length, tint=BW, rate=11, old=False, shadow=10):
    """x = centre of the body, feet_y = ground line. Young mouse: 4-pose gallop at `rate` poses/s.
    Old mouse: its one running pose with a tired two-beat stride (a stretch and a lift)."""
    k = int(u * rate)
    if old:
        im = gait_pose("M6_oldmouse_fix_1", length, tint); ph = k % 2
        if ph: im = im.resize((int(im.width * 0.94), int(im.height * 1.06)), Image.LANCZOS)
        lift = 8 if ph else 0
    else:
        n = YOUNG_GAIT[k % 4]; im = gait_pose(n, length * (0.92 if n == "M6_mouse_1" else 1.0), tint)
        lift = 14 if n == "M6_mouse_1" else 0
    put(c, im, x, feet_y - im.height / 2 - lift, shadow=0)
    gs = Image.new("RGBA", (int(length * 0.8), 40), (0, 0, 0, 0))              # contact shadow on the ground
    ImageDraw.Draw(gs).ellipse((0, 8, gs.width, 32), fill=(0, 0, 0, 110 - lift * 3))
    put(c, gs.filter(ImageFilter.GaussianBlur(9)), x, feet_y + 2)

def run_bob(u, rate=26, amp=14): return -abs(math.sin(u * rate)) * amp

# ------------------------------------------------------------------ light
@functools.lru_cache(None)
def disc(r, col, soft=0):
    S = int(r * 2 + 4 + soft * 4); im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse((S / 2 - r, S / 2 - r, S / 2 + r, S / 2 + r), fill=col + (255,))
    return im.filter(ImageFilter.GaussianBlur(soft)) if soft else im

@functools.lru_cache(None)
def star(r, col=CREAM):
    S = int(r * 2.4); im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); m = S / 2
    d.polygon([(m, m - r), (m + r * 0.11, m), (m, m + r), (m - r * 0.11, m)], fill=col + (255,))
    d.polygon([(m - r, m), (m, m - r * 0.11), (m + r, m), (m, m + r * 0.11)], fill=col + (255,))
    g = im.filter(ImageFilter.GaussianBlur(r * 0.18)); g.alpha_composite(im)
    halo = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(halo).ellipse((m - r * 0.35, m - r * 0.35, m + r * 0.35, m + r * 0.35), fill=col + (140,))
    halo = halo.filter(ImageFilter.GaussianBlur(r * 0.2)); halo.alpha_composite(g); return halo

def sparkles(c, u, pts, col=CREAM, amp=1.0):
    for i, (x, y, r, ph) in enumerate(pts):
        v = (0.5 + 0.5 * math.sin(u * 2.8 + ph)) ** 2 * amp
        if v > 0.05: put(c, star(int(r), col), x, y, scale=0.55 + 0.45 * v, alpha=cl(v))

def dust(c, u, n=40, col=(255, 236, 200), seed=5, box=(0, 0, W, H), fall=60):
    r = np.random.default_rng(seed); L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    x0, y0, x1, y1 = box
    for i in range(n):
        x = r.uniform(x0, x1) + 20 * math.sin(u * 0.9 + i); y = y0 + (r.uniform(0, y1 - y0) + u * fall * r.uniform(0.5, 1.5)) % (y1 - y0)
        s = r.uniform(1.5, 4.5); a = int(120 + 120 * math.sin(u * 2 + i) ** 2)
        d.ellipse((x - s, y - s, x + s, y + s), fill=col + (a,))
    c.alpha_composite(L.filter(ImageFilter.GaussianBlur(0.8)))

def light_cone(c, x, y, w, h, col=(255, 230, 180), a=0.35):
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(L).polygon([(x - 30, y), (x + 30, y), (x + w / 2, y + h), (x - w / 2, y + h)], fill=col + (int(255 * a),))
    c.alpha_composite(L.filter(ImageFilter.GaussianBlur(60)))

def vignette_col(c, col, a):
    if a <= 0: return
    c.alpha_composite(Image.new("RGBA", (W, H), col + (int(255 * cl(a)),)))

# ------------------------------------------------------------------ type
def wimg(text, size, col, bold):
    im, bo, p = C.word_img(text, "reem", size, 800 if bold else 400, col, shadow=10)
    return im, bo, p

def cap(c, u, t0, t1, parts, y, size=96, stagger=0.12):
    """kinetic line: parts [(text, colour, bold)] in reading order (right->left); each word arrives dim, then brightens,
    rising a little (the reference's 'it's about how you absorb' reveal). Leaves with a soft blur."""
    if u < t0 - 0.01 or u > t1: return
    out = cl((t1 - u) / 0.18)
    ims = [wimg(t, size if not b else int(size * 1.12), col, b) for t, col, b in parts]
    gap = int(size * 0.26); tot = sum(im.width - 2 * p for im, bo, p in ims) + gap * (len(ims) - 1)
    x = W / 2 + tot / 2
    for k, ((im, bo, p), (t, col, b)) in enumerate(zip(ims, parts)):
        ww = im.width - 2 * p; tk = t0 + k * stagger; a = C.reveal_alpha(u, tk) * out
        if a > 0:
            dy = 26 * (1 - eo((u - tk) / 0.35)); bl = max(0, (1 - eo((u - tk) / 0.2)) * 6) + (1 - out) * 8
            put(c, im, x - ww / 2, y + dy, alpha=a, blur=bl)
        x -= ww + gap

def cap2(c, u, t0, t1, small, big, y, col=WHITE, size=78, bsize=150):
    """two-size reveal: a thin small line, then the key word big and bold under it (reference 1)"""
    cap(c, u, t0, t1, [(w, WHITE, False) for w in small.split()], y, size)
    cap(c, u, t0 + 0.12 * len(small.split()) + 0.05, t1, [(w, col, True) for w in big.split()], y + size * 0.6 + bsize * 0.7, int(bsize / 1.12))

@functools.lru_cache(None)
def title_img(text, size, col):
    f = ImageFont.truetype(C.FD + "/ReemKufi-Bold.ttf", size); x0, y0, x1, y1 = f.getbbox(text, direction="rtl", language="ar"); p = 40
    im = Image.new("RGBA", (x1 - x0 + 2 * p, y1 - y0 + 2 * p), (0, 0, 0, 0)); sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((p - x0, p - y0), text, font=f, fill=(0, 0, 0, 170), direction="rtl", language="ar")
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)), (0, 6))
    ImageDraw.Draw(im).text((p - x0, p - y0), text, font=f, fill=col + (255,), direction="rtl", language="ar"); return im

def typed(c, u, t0, t1, text, y, size=170, col=WHITE, cps=11):
    """big bold title typed letter by letter (the reference's «THE SCREAM»), anchored on its right edge"""
    if u < t0 or u > t1: return
    full = title_img(text, size, col); n = min(len(text), int((u - t0) * cps) + 1)
    s = text[:n]
    while s and s[-1] == " ": s = s[:-1]
    im = title_img(s, size, col); out = cl((t1 - u) / 0.18)
    xr = W / 2 + full.width / 2
    put(c, im, xr - im.width / 2, y, alpha=out, blur=(1 - out) * 8)

@functools.lru_cache(None)
def small_note(text, size=40, col=(235, 232, 226)):
    im, bo, p = C.word_img(text, "reem", size, 400, col, shadow=6); return im

def poster_marks(c, a=1.0, col=(235, 232, 226), tag="أمّة الدوبامين / الفصل ٣"):
    """thin frame lines + micro type (the design-poster furniture of the references)"""
    if a <= 0: return
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.line([(60, 260), (60, 1760)], fill=col + (200,), width=2); d.line([(600, 210), (1020, 210)], fill=col + (200,), width=2)
    d.line([(1020, 210), (1020, 520)], fill=col + (200,), width=2); d.line([(60, 1760), (220, 1760)], fill=col + (200,), width=2)
    d.rounded_rectangle((86, 1782, 166, 1800), radius=9, fill=col + (220,))
    f = C.font("sans", 24, 600)
    d.text((1000, 1560), tag, font=f, fill=col + (220,), anchor="ra", direction="rtl", language="ar")
    d.text((1000, 1594), "بصيرة", font=C.font("sans", 24, 800), fill=col + (220,), anchor="ra", direction="rtl", language="ar")
    c.alpha_composite(C.fade(L, a))

# ------------------------------------------------------------------ seesaw (Short 2's)
@functools.lru_cache(None)
def plank_level():
    im = C.load("S2plank").rotate(-8.5, resample=Image.BICUBIC, expand=True)
    a = np.asarray(im)[..., 3]; ys, xs = np.where(a > 60); im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    a = np.asarray(im)[..., 3]; w = im.width; mid = np.where(a[:, w // 2] > 128)[0]
    return im, (w / 2, (mid.min() + mid.max()) / 2), w * 0.47, (mid.max() - mid.min()) / 2

def seesaw(c, cx, gy, width, ang, tint=None):
    """ang>0: right end (pleasure) down; ang<0: left end (pain) down. returns the two top end points"""
    pl, (px, py), half, th = plank_level(); s = width / pl.width
    base = C.load("S2base"); bh = int(width * 0.30); b = base.resize((int(base.width * bh / base.height), bh), Image.LANCZOS)
    if tint: b = _tint(b, tint)
    put(c, b, cx, gy - bh / 2, shadow=10)
    pv = (cx, gy - bh * 0.93); p = pl.resize((int(pl.width * s), int(pl.height * s)), Image.LANCZOS)
    if tint: p = _tint(p, tint)
    C.swing_put(c, p, pv[0], pv[1], (px * s, py * s), -ang)
    r = math.radians(ang); L = half * s; t = th * s
    return [(pv[0] + sg * L * math.cos(r) + t * math.sin(r), pv[1] + sg * L * math.sin(r) - t * math.cos(r)) for sg in (-1, 1)]

@functools.lru_cache(None)
def _tint_c(key, t): return None
def _tint(im, t):
    a = np.asarray(im).astype(np.float32); a[..., :3] *= np.array(t, np.float32)[None, None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")

def on_end(c, n, h, end, u, tint=None, dx=0, rot=0, enter=None, t0=0):
    x, y = end; im = cut(n, int(h), tint)
    if enter == "drop" and u >= t0: y -= (1 - spring(u - t0)) * 900
    elif enter == "drop": return
    put(c, im, x + dx, y - im.height / 2 + 6, rot=rot, shadow=10)

# =====================================================================================
# PART 1 — the experiment (black & white, cold blue glints)
# =====================================================================================
def sh_run(c, u, d):                                        # 1 «فأرٌ يركضُ بجنون»
    fx = lerp(0.0, 1.0, u / d)
    plate(c, "s6_labnight", 1.55, fx, 0.62, grade=NIGHT, sat=0.3)
    for k in range(5):                                       # speed streaks behind it
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); yy = 1060 + k * 34 - 60; x = (k * 330 - u * 2400) % 1600 - 300
        ImageDraw.Draw(L).line([(x, yy), (x + 260, yy)], fill=ICE + (90,), width=3); c.alpha_composite(L.filter(ImageFilter.GaussianBlur(2)))
    run_mouse(c, u, 560 + 25 * math.sin(u * 3), 1150, 560, BW, rate=12)
    fg(c, "F4_flasks", 900, 900 - (u / d) * 1900, 1650, blur=24, tint=(0.5, 0.56, 0.68))
    cap(c, u, 0.15, d, [("فأرٌ", WHITE, False), ("يركضُ", WHITE, False), ("بجنون", ICE, True)], 470, 100)

def sh_syringe(c, u, d):                                     # 2 «بعدَ حقنةٍ واحدة»
    plate(c, "s6_labnight", lerp(1.7, 1.8, u / d), 0.25, 0.55, grade=NIGHT, sat=0.3, blur=3)
    put(c, disc(300, BLUE, 120), 540, 1120, alpha=0.45 * eo(u / 0.4))
    hero(c, "L6_lab_objects_2", 330, 540, 1140, u, 0.0, BW, enter="drop")
    sparkles(c, u, [(690, 1060, 46, 0), (410, 1180, 30, 2.0)], col=ICE, amp=eo((u - 0.4) / 0.3))
    cap2(c, u, 0.1, d, "بعدَ حقنةٍ", "واحدة", 420, BLUE)

def sh_strange(c, u, d):                                     # 3 «والغريب؟»
    plate(c, "s6_labnight", 1.3, 0.2, 0.5, grade=NIGHT, sat=0.3, blur=10)
    k = 1 + 0.06 * eo(u / d) + 0.03 * math.exp(-u * 8) * math.sin(u * 40)
    hero(c, "MH6_mouse_heads_0", 980, 540, 1230, u, 0, BW, enter="pop", scale=k)
    typed(c, u, 0.05, d, "والغريب؟", 420, 170, WHITE, 16)

SEAS = ["s6_spring", "s6_summer_a", "s6_autumn", "s6_winter"]
def sh_seasons(c, u, d):                                     # 4 «أنّه لم يأخذ شيئًا منذ سنة»
    k = u / d * 4; i = min(3, int(k)); q = k - i
    s = 1.06 + 0.05 * math.exp(-q * 6)                       # a little punch-in on each season
    plate(c, SEAS[i], s, 0.5, 0.45, sat=0.55)
    if q < 0.12 and i > 0:                                   # quick blend from the previous season
        l2 = Image.new("RGBA", (W, H)); plate(l2, SEAS[i - 1], 1.06, 0.5, 0.45, sat=0.55); c.alpha_composite(C.fade(l2, 1 - q / 0.12))
    fg(c, "F4_blinds", 1300, 540, 140, blur=18, tint=(0.6, 0.62, 0.66))
    names = ["ربيع", "صيف", "خريف", "شتاء"]
    put(c, small_note(names[i], 46), 900, 1700, alpha=0.9)
    cap(c, u, 0.1, d, [("لم", WHITE, False), ("يأخذْ", WHITE, False), ("شيئًا", WHITE, False)], 380, 84)
    cap(c, u, 0.55, d, [("منذُ", WHITE, False), ("سنة", ICE, True)], 520, 120)

def sh_yearago(c, u, d):                                     # 5 «قبلَ سنة»
    plate(c, "s6_labday", lerp(1.12, 1.18, u / d), 0.7, 0.62, grade=BW)
    hero(c, "SC6_scientist_1", 960, 610, 1300, u, 0, BW, enter="up")
    fg(c, "F4_flasks", 820, 980 - u * 120, 1700, blur=22, tint=(0.55, 0.55, 0.58))
    poster_marks(c, eo(u / 0.4))
    typed(c, u, 0.05, d, "قبلَ سنة", 420, 160, WHITE, 12)

def sh_daily(c, u, d):                                       # 6 «أعطَوه الكوكايين كلَّ يوم»
    plate(c, "s6_labday", 1.15, 0.3, 0.6, grade=BW)
    hero(c, "SC6_scientist_0", 1150, 380, 1290, u, 0, BW, enter="up")
    cal = cut("C8_objects_0", 430, BW); x, y = 790, 1000
    put(c, cal, x, y, shadow=14, alpha=cl(u / 0.15))
    n = int(u / d * 7)                                       # pages tear off one by one
    for k in range(2):
        q = (u * 7 / d) - n - 0.0
        if k == 0 and q < 0.5:
            pg = cal.crop((0, int(cal.height * 0.12), cal.width, cal.height)); put(c, pg, x + q * 300, y + 30 + q * 400, rot=-q * 50, alpha=1 - q * 2)
    sparkles(c, u, [(250, 640, 30, 0)], col=ICE)
    cap(c, u, 0.1, d, [("أعطَوه", WHITE, False), ("الكوكايين", WHITE, False)], 380, 84)
    cap(c, u, 0.6, d, [("كلَّ", ICE, True), ("يوم", ICE, True)], 1700, 130)

def sh_week(c, u, d):                                        # 7 «لمدّةِ أسبوع»
    plate(c, "s6_labday", 1.3, 0.4, 0.4, grade=BW, blur=8)
    cal = cut("C8_objects_0", 820, BW); x, y = 540, 1080
    hero(c, "C8_objects_0", 820, x, y, u, 0, BW, enter="drop", shadow=18)
    if u > 0.25:                                             # seven blue marks, one per day of the week
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(L)
        x0, y0 = x - cal.width / 2 + cal.width * 0.12, y - cal.height / 2 + cal.height * 0.37; cw = cal.width * 0.76 / 7
        for k in range(7):
            q = cl((u - 0.25 - k * (d - 0.45) / 7) / 0.12)
            if q <= 0: continue
            cx = x0 + cw * (6 - k) + cw / 2; cy = y0 + cw * 0.45; r = cw * 0.32
            dd.line([(cx - r, cy - r), (cx - r + 2 * r * q, cy - r + 2 * r * q)], fill=BLUE + (255,), width=9)
            if q >= 1: dd.line([(cx + r, cy - r), (cx - r, cy + r)], fill=BLUE + (255,), width=9)
        c.alpha_composite(L)
    cap2(c, u, 0.1, d, "لمدّةِ", "أسبوع", 360, ICE)

def stopwatch(c, x, y, h, ang, tint=BW):
    im = cut("L6_lab_objects_3", int(h), tint); put(c, im, x, y, shadow=10)
    cx, cy = x + im.width * 0.03, y + im.height * 0.08; r = im.height * 0.30
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); a = math.radians(ang)
    ImageDraw.Draw(L).line([(cx, cy), (cx + r * math.sin(a), cy - r * math.cos(a))], fill=(160, 30, 30, 255), width=5); c.alpha_composite(L)

def sh_more(c, u, d):                                        # 8 «فكان يركضُ كلَّ يومٍ أكثر»
    plate(c, "s6_labday", 1.45, 0.75, 0.62, grade=BW)
    k = min(2, int(u / d * 3)); q = (u / d * 3) - k
    run_mouse(c, u, 520 + 40 * q, 1300, 470, BW, rate=[7, 10, 14][k])
    stopwatch(c, 860, 820, 330, u * [40, 200, 700][k] * 3)
    put(c, small_note(["اليوم ١", "اليوم ٤", "اليوم ٧"][k], 48), 220, 820)
    cap(c, u, 0.05, d, [("يركضُ", WHITE, False), ("كلَّ", WHITE, False), ("يومٍ", WHITE, False)], 380, 84)
    cap(c, u, 0.5, d, [("أكثر", ICE, True)], 1640, 150)

def sh_stopped(c, u, d):                                     # 9 «ثمّ توقّفوا»
    k = eio((u - 0.45) / 0.35)                               # the switch: day lab -> night lab
    blend_plates(c, "s6_labday", "s6_labnight", k, 1.1, 0.75, 0.5, ka=dict(grade=BW), kb=dict(grade=NIGHT, sat=0.3, bright=0.75))
    hero(c, "SC6_scientist_3", 1250, 640, 1240, u, 0, BW if k < 0.5 else (0.6, 0.66, 0.85), enter="up")
    typed(c, u, 0.05, d, "توقّفوا", 420, 170, WHITE, 12)

def sh_sleep(c, u, d):                                       # 10 «فتوقّف»
    plate(c, "s6_labnight", lerp(1.55, 1.62, u / d), 0.2, 0.6, grade=NIGHT, sat=0.3, bright=0.7)
    put(c, disc(330, BLUE, 140), 540, 1130, alpha=0.25)
    hero(c, "L6_lab_objects_0", 560, 540, 1150, u, 0, (0.62, 0.7, 0.9), enter="up")
    put(c, cut("S1mouse_5", 120, (0.55, 0.62, 0.82)), 520, 1205, shadow=0)
    for k in range(3):                                       # tiny Z's of sleep
        q = (u * 0.8 + k / 3) % 1
        put(c, small_note("ز", 34 + k * 6, ICE), 620 + q * 60, 1100 - q * 160, alpha=math.sin(q * math.pi) * 0.9)
    typed(c, u, 0.05, d, "فتوقّف", 420, 170, ICE, 12)

def sh_lifetime(c, u, d):                                    # 11 «والسنةُ عمرٌ كامل»
    k = u / d * 3; i = min(3, int(k)); q = k - i
    blend_plates(c, SEAS[i], SEAS[min(3, i + 1)], eio(q), 1.08, 0.5, 0.5, ka=dict(sat=0.45), kb=dict(sat=0.45))
    hero(c, "M6_oldmouse_fix_0", 470, 600, 1600, u, 0, BW, enter="up")
    cap2(c, u, 0.1, d, "والسنةُ", "عمرٌ كامل", 380, ICE)

def sh_oldhead(c, u, d):                                     # 12 «في حياةِ الفأر»
    plate(c, "s6_winter", 1.4, 0.5, 0.6, sat=0.35, blur=14, bright=0.8)
    hero(c, "MH6_mouse_heads_1", 980, 540, 1180, u, 0, BW, enter=None, scale=lerp(1.0, 1.08, eio(u / d)))
    cap(c, u, 0.1, d, [("في", WHITE, False), ("حياةِ", WHITE, False), ("الفأر", WHITE, False)], 1700, 90)

def sh_back(c, u, d):                                        # 13 «ومع ذلك عاد»
    plate(c, "s6_labnight", 1.5, lerp(0.0, 0.9, u / d), 0.62, grade=NIGHT, sat=0.3)
    x = lerp(-500, 700, eo(u / (d * 0.8)))
    run_mouse(c, u, x, 1160, 600, BW, rate=7, old=True)
    if u > 0.3: put(c, disc(260, BLUE, 140), x + 120, 1110, alpha=0.3)
    cap(c, u, 0.05, d, [("ومع", WHITE, False), ("ذلك", WHITE, False)], 400, 84)
    typed(c, u, 0.45, d, "عاد!", 560, 200, ICE, 10)

@functools.lru_cache(None)
def tear_edge(seed=4, y=960, amp=26):
    r = np.random.default_rng(seed); xs = np.arange(-20, W + 40, 18); ys = y + np.cumsum(r.normal(0, 7, len(xs))); ys = y + (ys - ys.mean()) * 0.6 + r.normal(0, amp * 0.3, len(xs))
    return list(zip(xs.tolist(), ys.tolist()))

def sh_split(c, u, d):                                       # 14 «كأنّه في آخرِ يومٍ من التجربة»
    top = Image.new("RGBA", (W, H)); plate(top, "s6_labday", 1.6, 0.3 + 0.4 * u / d, 0.95, grade=BW)
    run_mouse(top, u, 560, 650, 520, BW, rate=12)
    put(top, small_note("قبل سنة", 44), 880, 300)
    bot = Image.new("RGBA", (W, H)); plate(bot, "s6_labnight", 1.3, 0.6 - 0.4 * u / d, 0.7, grade=NIGHT, sat=0.3)
    run_mouse(bot, u, 560, 1560, 560, BW, rate=6, old=True)
    put(bot, small_note("اليوم", 44, ICE), 880, 1220)
    pts = tear_edge(); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(pts + [(W + 40, H + 10), (-20, H + 10)], fill=255)
    off = (1 - eo(u / 0.35)) * 700
    sh = Image.new("RGBA", (W, H)); sh.paste(bot, (0, int(off)))
    out = top.copy(); mm = Image.new("L", (W, H), 0); mm.paste(m, (0, int(off))); out.paste(sh, (0, 0), mm)
    dd = ImageDraw.Draw(out); e = [(x, y + off) for x, y in pts]
    dd.line(e, fill=CREAM + (255,), width=14); dd.line([(x, y + 9) for x, y in e], fill=(20, 22, 30, 255), width=3)
    c.alpha_composite(out)
    cap(c, u, 0.3, d, [("آخرِ", ICE, True), ("يومٍ", ICE, True)], 960 - 140, 120)

def sh_archive(c, u, d):                                     # 15 «لأنّ الدماغَ يحفظُ»
    s = lerp(1.0, 1.45, ein(u / d, 2))                       # dolly down the endless drawers
    plate(c, "s6_archive", s, 0.52, 0.42, sat=0.35)
    vignette_col(c, (10, 16, 30), 0.15)
    cap(c, u, 0.1, d, [("الدماغُ", WHITE, False)], 380, 90)
    typed(c, u, 0.45, d, "يحفظ", 540, 190, ICE, 10)

def sh_memory(c, u, d):                                      # 16 «ذكرى المكافأة»
    plate(c, "s6_archive", 1.5, 0.5, 0.6, sat=0.3, blur=10, bright=0.8)
    light_cone(c, 540, 300, 900, 1300, a=0.25)
    hero(c, "L6_lab_objects_4", 640, 540, 1560, u, 0, (0.9, 0.88, 0.84), enter="up")
    if u > 0.3:
        v = eo((u - 0.3) / 0.5); put(c, disc(330, BLUE, 150), 540, 1000, alpha=0.4 * v)
        hero(c, "C8_objects_2", 520, 540, lerp(1450, 1000, v), u, 0.3, BW, enter=None, rot=lerp(0, -6, v) + 2 * math.sin(u * 3))
        sparkles(c, u, [(320, 820, 40, 0), (780, 900, 30, 1.6), (700, 1180, 26, 3)], col=ICE, amp=v)
    cap2(c, u, 0.1, d, "ذكرى", "المكافأة", 360, ICE)

def sh_forever(c, u, d):                                     # 17 «وقد تبقى معه العمرَ كلَّه»
    plate(c, "s6_archive", 1.25, 0.5, 0.35, sat=0.3, blur=6, bright=0.7)
    light_cone(c, 540, 150, 700, 1100, a=0.3)
    im = cut("C8_objects_2", 680, BW)
    ang = C.pendulum(u, 0.0, amp=16, w=7.5, k=1.4); drop = 1 - eo(u / 0.4)
    C.swing_put(c, im, 540, 640 - drop * 1300, (im.width / 2, 0), ang)       # hangs from a pin and swings to rest
    put(c, disc(10, (40, 40, 44)), 540, 640 - drop * 1300)
    dust(c, u, 50, box=(150, 300, 930, 1700), fall=40)
    cap(c, u, 0.25, d, [("وقد", WHITE, False), ("تبقى", WHITE, False), ("معه", WHITE, False)], 1460, 84)
    cap(c, u, 0.7, d, [("العمرَ", ICE, True), ("كلَّه", ICE, True)], 1620, 140)

def sh_price(c, u, d):                                       # 18 «وهذا هو الثمن»
    c.alpha_composite(C.gradient((232, 230, 226), (200, 198, 196), (540, 900), (246, 245, 242), 900))
    r = 380 * spring(u, 6, 10)
    if r > 2: put(c, disc(int(r), BLUE), 560, 1020)
    poster_marks(c, eo(u / 0.5), col=(40, 40, 44))
    hero(c, "G6_gremlins_3", 760, 520, 1180, u, 0.15, None, enter="drop", shadow=20)
    cap(c, u, 0.05, d, [("وهذا", (40, 40, 44), False), ("هو", (40, 40, 44), False)], 300, 84)
    typed(c, u, 0.55, d, "الثمن", 1680, 220, BLUE, 8)

# =====================================================================================
# PART 2 — Sami, the cold blue days
# =====================================================================================
def sh_stop(c, u, d):                                        # 19 «حين نتوقّف»
    plate(c, "s6_hallway", lerp(1.05, 1.1, u / d), 0.5, 0.7, grade=COLD, sat=0.7)
    hero(c, "P8_hard_days_0", 1050, 540, 1450, u, 0, COLD, enter="up")
    cap(c, u, 0.1, d, [("حين", WHITE, False), ("نتوقّف", ICE, True)], 420, 110)

def sh_tilt(c, u, d, ang_fn=None, words=None):               # 20 «يبقى الميزانُ مائلًا إلى الألم»
    plate(c, "s2_parknight", 1.1, 0.6, 0.85, grade=NIGHT, sat=0.7)
    ang = -14 * spring(u, 4, 7) if ang_fn is None else ang_fn(u)
    ends = seesaw(c, 540, 1560, 980, ang, tint=(0.7, 0.75, 0.9))
    on_end(c, "S2G2_5", 300, ends[0], u, None, dx=60, rot=ang)
    put(c, small_note("الألم", 44, ICE), ends[0][0] + 40, ends[0][1] + 140)
    put(c, small_note("اللذّة", 44), ends[1][0] - 40, ends[1][1] + 140)
    if words: words(c, u, d)
    else:
        cap(c, u, 0.1, d, [("يبقى", WHITE, False), ("الميزانُ", WHITE, False)], 380, 84)
        cap(c, u, 0.6, d, [("مائلًا", WHITE, False), ("إلى", WHITE, False), ("الألم", BLUE, True)], 520, 120)

def word_shot(name, plate_name, pose, h, x, y, word, extra=None, plate_kw=None, enter="pop"):
    def f(c, u, d):
        kw = plate_kw or dict(grade=COLD, sat=0.6)
        plate(c, plate_name, lerp(1.06, 1.12, u / d), 0.5, 0.65, **kw)
        if extra: extra(c, u, d)
        hero(c, pose, h, x, y, u, 0, COLD, enter=enter)
        typed(c, u, 0.02, d, word, 430, 190, ICE, 14)
    f.__name__ = name; return f

def _mug_shake(c, u, d):
    pass
sh_anx = word_shot("anx", "s6_hallway", "P8_hard_days_1", 1250, 540, 1290, "قلقٌ")
def sh_irr(c, u, d):                                         # 22 «وتهيُّج» (the mug bangs: camera jolt + drops)
    plate(c, "s6_hallway", 1.12, 0.45, 0.65, grade=COLD, sat=0.6)
    hit = 0.25; sh = 14 * math.exp(-(u - hit) * 9) * math.sin(u * 80) if u > hit else 0
    hero(c, "P8_hard_days_2", 1250, 540 + sh, 1290, u, 0, COLD, enter="pop")
    if u > hit:
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(L); r = np.random.default_rng(3)
        for k in range(10):
            a = r.uniform(-2.6, -0.5); sp = r.uniform(250, 600); b = u - hit
            x = 300 + math.cos(a) * sp * b; y = 980 + math.sin(a) * sp * b + 900 * b * b
            dd.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(200, 215, 240, int(220 * cl(1 - b / 0.7))))
        c.alpha_composite(L)
    typed(c, u, 0.02, d, "وتهيُّج", 430, 190, ICE, 14)
def sh_insom(c, u, d):                                       # 23 «وأرق»
    plate(c, "s4_bedcold", 1.1, 0.4, 0.5, grade=NIGHT, sat=0.7, bright=0.85)
    hero(c, "P8_hard_days_3", 820, 560, 1250, u, 0, NIGHT, enter="up")
    stopwatch_like = cut("C8_objects_1", 300, NIGHT); put(c, stopwatch_like, 860, 1640, shadow=10, rot=3 * math.sin(u * 40) * math.exp(-u * 2))
    put(c, small_note("٣:٠٠", 50, ICE), 860, 1460)
    typed(c, u, 0.02, d, "وأرقٌ", 430, 190, ICE, 14)
def sh_dread(c, u, d):                                       # 24 «وضيقٌ لا يزول»
    plate(c, "s6_hallway", lerp(1.15, 1.25, u / d), 0.2, 0.75, grade=NIGHT, sat=0.5, bright=0.85)
    hero(c, "P8_hard_days_4", 900, 540, 1380, u, 0, NIGHT, enter="up")
    fog = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(fog)
    for k in range(4):
        x = (k * 380 + u * 60) % 1500 - 200; dd.ellipse((x - 380, 1300 + k * 60, x + 380, 1700 + k * 60), fill=(120, 150, 200, 70))
    c.alpha_composite(fog.filter(ImageFilter.GaussianBlur(70)))
    cap(c, u, 0.05, d, [("وضيقٌ", ICE, True)], 400, 150)
    cap(c, u, 0.45, d, [("لا", WHITE, False), ("يزول", WHITE, False)], 590, 96)

def sh_return(c, u, d):                                      # 25 «فنعودُ إلى ما أدمنّاه»
    plate(c, "s6_hallway", 1.08, 0.5, 0.7, grade=COLD, sat=0.6)
    hero(c, "P8_hard_days_5", 1050, 540, 1450, u, 0, COLD, enter="up")
    cap(c, u, 0.1, d, [("فنعودُ", WHITE, False), ("إلى", WHITE, False), ("ما", WHITE, False), ("أدمنّاه", ICE, True)], 420, 96)

def sh_notfun(c, u, d):                                      # 26 «لا لنستمتع» (close on his pained face)
    L = Image.new("RGBA", (W, H)); plate(L, "s6_hallway", 1.08, 0.5, 0.7, grade=COLD, sat=0.6)
    hero(L, "P8_hard_days_5", 1050, 540, 1450, 9, 0, COLD, enter=None)
    im = cut("P8_hard_days_5", 1050, COLD); fx = 540 + im.width * 0.24; fy = 1450 - im.height * 0.38
    s = lerp(2.3, 2.6, eio(u / d)); c.alpha_composite(C.view(L, s, fx, fy, 540, 1050))
    cap(c, u, 0.05, d, [("لا", WHITE, False), ("لنستمتع", ICE, True)], 1640, 120)

def sh_relief(c, u, d):                                      # 27 «بل لنوقفَ الألم» (a small weight only levels it… then it tips back)
    def ang(u):
        lv = eo((u - 0.35) / 0.4); back = eo((u - 1.3) / 0.5)
        return lerp(-14, 0, lv) + lerp(0, -10, back) + 1.5 * math.sin(u * 9) * math.exp(-(u - 0.35) * 3) * (u > 0.35)
    def words(c, u, d):
        cap(c, u, 0.05, d, [("بل", WHITE, False), ("لنوقفَ", WHITE, False), ("الألم", BLUE, True)], 420, 110)
        put(c, small_note("جورج كوب: نعود لنخفّف الضيق", 38), 540, 1800, alpha=eo((u - 0.5) / 0.3))
    sh_tilt(c, u, d, ang, words)
    plate_w = cut("C8_objects_3", 110, COLD)                 # the small weight (a closed book) drops on pleasure
    if u > 0.2:
        a = ang(u); r = math.radians(a); pl, (px, py), half, th = plank_level(); s = 980 / pl.width
        x = 540 + half * s * 0.8 * math.cos(r); y = 1560 - int(980 * 0.30) * 0.93 + half * s * 0.8 * math.sin(r) - th * s
        y -= (1 - spring(u - 0.2, 8, 10)) * 800
        put(c, plate_w, x, y - plate_w.height / 2, rot=-a, shadow=8)

# =====================================================================================
# PART 3 — the good news (warm gold)
# =====================================================================================
@functools.lru_cache(None)
def strip_bg(col, col2):
    return C.gradient(col, col2, (540, 900), tuple(min(255, int(v * 1.2)) for v in col), 1000)

def tear_mask(u, seed=11):
    r = np.random.default_rng(seed); m = Image.new("L", (W, H), 0); xb = W + 260 - u * (W + 700)
    pts = [(xb + 220 * (y / H) + r.normal(0, 16), y) for y in range(-20, H + 40, 26)]
    ImageDraw.Draw(m).polygon([(W + 60, -20)] + pts + [(W + 60, H + 40)], fill=255); return m, pts

def sh_good(c, u, d):                                        # 28 «لكنّ الخبرَ الجيّد» (the blue strip tears away right->left)
    blue = strip_bg((40, 70, 120), (20, 34, 66)).copy()
    put(blue, disc(330, BLUE, 30), 540, 960, alpha=0.9)
    cap(blue, u, 0.05, d, [("لكنّ", WHITE, False)], 600, 110)
    gold = strip_bg((240, 196, 110), (196, 140, 60)).copy()
    put(gold, disc(330, (255, 226, 150), 40), 540, 960, alpha=0.9)
    sparkles(gold, u, [(270, 720, 50, 0), (820, 780, 40, 1.4), (760, 1240, 34, 2.6), (300, 1180, 30, 3.5)], col=(255, 248, 228))
    cap(gold, u, 0.75, d, [("الخبرَ", WHITE, False)], 820, 110)
    typed(gold, u, 0.95, d, "الجيّد", 1060, 230, WHITE, 9)
    k = eio((u - 0.4) / 0.5)
    if k <= 0: c.alpha_composite(blue); return
    if k >= 1: c.alpha_composite(gold); return
    m, pts = tear_mask(k); out = blue.copy(); out.paste(gold, (0, 0), m)
    dd = ImageDraw.Draw(out); dd.line(pts, fill=CREAM + (255,), width=18); dd.line([(x + 12, y) for x, y in pts], fill=(10, 14, 26, 200), width=5)
    c.alpha_composite(out)

def sh_patience(c, u, d):                                    # 29 «إذا صبرْنا وقتًا كافيًا» (the creatures leave one by one; dawn comes)
    k = eio(u / d)
    blend_plates(c, "s2_parknight", "s2_sunrise", k, 1.1, 0.6, 0.85, ka=dict(grade=NIGHT, sat=0.7), kb=dict(grade=WARM))
    ang = lerp(-14, -4, eo(u / d)); ends = seesaw(c, 540, 1560, 980, ang, tint=tuple(lerp(a, b, k) for a, b in zip((0.7, 0.75, 0.9), WARM)))
    lx, ly = ends[0]
    leave = [("G6_gremlins_0", 230, 0.05, -1), ("G6_gremlins_2", 230, 0.35, -1), ("S2G3_4", 200, 0.65, 1), ("S2G3_5", 210, 0.95, 1)]
    for n, h, t0, side in leave:
        q = eio((u - t0) / 0.6)
        x = lx + 70 + side * q * 700; y = ly - h / 2 - 20 + q * 330 * (q < 1) + run_bob(u, 16, 8) * (0 < q < 1)
        put(c, cut(n, h), x, y, shadow=8, alpha=1 - cl((q - 0.85) / 0.15))
    hero(c, "G6_gremlins_1", 300, lx - 60, ly + 140, u, 0, None, enter=None, alpha=1 - eo((u - 1.3) / 0.4))
    cap(c, u, 0.05, d, [("إذا", WHITE, False), ("صبرْنا", GOLD, True)], 380, 110)
    cap(c, u, 0.55, d, [("وقتًا", WHITE, False), ("كافيًا", WHITE, False)], 540, 90)

@functools.lru_cache(None)
def brain_gold(h):
    im = cut("S1brain", h); a = np.asarray(im).astype(np.float32); lum = a[..., :3].mean(2, keepdims=True) / 255
    a[..., :3] = np.clip(np.array(GOLD, np.float32)[None, None] * (0.45 + 0.75 * lum), 0, 255); return Image.fromarray(a.astype(np.uint8), "RGBA")

def sh_adapt(c, u, d):                                       # 30 «يتكيّفُ الدماغ»
    plate(c, "s6_archive", 1.4, 0.5, 0.45, grade=WARM, sat=0.6, blur=10, bright=0.9)
    v = eo(u / d); g = 0.6 + 0.4 * math.sin(u * 5) ** 2
    put(c, disc(420, GOLD, 170), 540, 1050, alpha=0.5 * v * g)
    put(c, cut("S1brain", 560, BW), 540, 1050, alpha=1 - v, shadow=12)
    put(c, brain_gold(560), 540, 1050, alpha=v, scale=1 + 0.03 * g)
    sparkles(c, u, [(300, 820, 44, 0), (820, 900, 36, 1.7), (760, 1300, 30, 3.1), (320, 1260, 26, 4.2)], col=AMBER, amp=v)
    cap(c, u, 0.05, d, [("يتكيّفُ", GOLD, True), ("الدماغ", WHITE, False)], 420, 120)

def sh_level(c, u, d):                                       # 31 «ويعودُ الميزانُ مستويًا»
    plate(c, "s2_sunrise", 1.08, 0.5, 0.5, grade=WARM)
    sy = lerp(1150, 900, eo(u / d)); put(c, disc(240, (255, 220, 140), 90), 540, sy, alpha=0.7); put(c, disc(120, (255, 238, 190), 20), 540, sy, alpha=0.9)
    ang = -4 * (1 - eo(u / 0.6)) + 2.2 * math.sin(u * 8) * math.exp(-u * 2.5)
    seesaw(c, 540, 1560, 980, ang, tint=WARM)
    sparkles(c, u, [(250, 1100, 40, 0), (840, 1180, 34, 2)], col=AMBER)
    cap(c, u, 0.05, d, [("ويعودُ", WHITE, False), ("الميزانُ", WHITE, False)], 380, 88)
    typed(c, u, 0.5, d, "مستويًا", 540, 190, GOLD, 12)

def sh_simple(c, u, d):                                      # 32 «فنفرحُ من جديدٍ بأبسطِ الأشياء»
    plate(c, "s6_parkdawn", lerp(1.05, 1.15, u / d), 0.5, 0.7, grade=WARM)
    k = eo(u / d); hero(c, "P9_good_days_0", lerp(900, 1180, k), 560, lerp(1350, 1480, k), u, 0, WARM, enter="up")
    fg(c, "F4_grass", 900, 300 - u * 120, 1840, blur=16, tint=(0.8, 0.85, 0.7))
    sparkles(c, u, [(240, 760, 36, 0), (860, 700, 30, 2)], col=AMBER)
    cap(c, u, 0.05, d, [("فنفرحُ", WHITE, False), ("من", WHITE, False), ("جديد", WHITE, False)], 380, 88)
    cap(c, u, 0.55, d, [("بأبسطِ", GOLD, True), ("الأشياء", GOLD, True)], 530, 120)

def sh_walk(c, u, d):                                        # 33 «مشيٍ» (tracking: the path slides, he stays)
    plate(c, "s6_parkdawn", 1.25, lerp(0.15, 0.6, u / d), 0.85, grade=WARM)
    hero(c, "P9_good_days_1", 1000, 540, 1420 + run_bob(u, 8, 6), u, 0, WARM, enter=None)
    fg(c, "F4_leaves", 800, lerp(1300, -300, u / d), 380, blur=20, tint=(0.75, 0.82, 0.65))
    typed(c, u, 0.02, d, "مشيٍ", 460, 200, GOLD, 12)

def sh_sun(c, u, d):                                         # 34 «وشروقِ شمس»
    plate(c, "s6_rooftop_a", lerp(1.05, 1.12, u / d), 0.5, 0.6, grade=WARM)
    put(c, disc(300, (255, 214, 140), 120), 330, 690, alpha=0.55 + 0.1 * math.sin(u * 3))
    hero(c, "P9_good_days_2", 1150, 620, 1420, u, 0, WARM, enter="up")
    sparkles(c, u, [(330, 690, 70, 0), (520, 900, 34, 2), (860, 800, 28, 3.3)], col=(255, 240, 200))
    cap(c, u, 0.05, d, [("وشروقِ", WHITE, False), ("شمس", GOLD, True)], 380, 120)

def sh_friends(c, u, d):                                     # 35 «ووجبةٍ مع الأصدقاء»
    plate(c, "s6_dining", lerp(1.08, 1.14, u / d), 0.5, 0.7, grade=WARM)
    hero(c, "P10_dinner_0", 760, 540, 1430, u, 0, WARM, enter="up")
    fg(c, "C8_objects_4", 560, 880, 1750, blur=14, tint=(0.95, 0.88, 0.78))
    put(c, disc(90, (255, 240, 220), 50), 870 + 10 * math.sin(u * 2), 1500 - (u * 120) % 200, alpha=0.25)
    cap(c, u, 0.05, d, [("ووجبةٍ", WHITE, False), ("مع", WHITE, False)], 380, 88)
    cap(c, u, 0.45, d, [("الأصدقاء", GOLD, True)], 530, 140)

def sh_rock(c, u, d):                                        # 36 «وما لا يُمحى» (the camera stops at the boulder)
    s = lerp(1.0, 1.35, eo(u / (d * 0.8)))
    plate(c, "s6_trail", s, 0.25, 0.55, grade=WARM, sat=0.85)
    fg(c, "F4_leaves", 1000, lerp(-100, -300, u / d), 1700, blur=22, tint=(0.6, 0.68, 0.5))
    cap(c, u, 0.05, d, [("وما", WHITE, False)], 380, 96)
    typed(c, u, 0.35, d, "لا يُمحى", 540, 180, GOLD, 12)

def sh_path(c, u, d):                                        # 37 «نبني حولَه طريقًا جديدًا»
    plate(c, "s6_trail", 1.12, lerp(0.4, 0.7, u / d), 0.7, grade=WARM, sat=0.85)
    k = eio(u / d)
    put(c, cut("P9_good_days_1", int(lerp(760, 470, k)), WARM), lerp(620, 760, k), lerp(1640, 1360, k) + run_bob(u, 8, 5), shadow=10)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(L)    # glowing gold steps light up the new path around the rock
    for q in np.linspace(0, cl(u / (d * 0.8)), 14):
        x = lerp(620, 860, q) + 140 * math.sin(q * math.pi); y = lerp(1880, 1230, q); r = lerp(16, 6, q)
        dd.ellipse((x - r * 1.6, y - r * 0.6, x + r * 1.6, y + r * 0.6), fill=AMBER + (230,))
    g = L.filter(ImageFilter.GaussianBlur(10)); c.alpha_composite(g); c.alpha_composite(L)
    cap(c, u, 0.05, d, [("نبني", WHITE, False), ("حولَه", WHITE, False)], 380, 90)
    cap(c, u, 0.5, d, [("طريقًا", GOLD, True), ("جديدًا", GOLD, True)], 540, 130)
    put(c, small_note("إيدي سوليفان", 38), 540, 1800, alpha=eo((u - 0.6) / 0.3))

def sh_book(c, u, d):                                        # 38 «فكيف يُعيدُ الناسُ ميزانَهم؟»
    plate(c, "s6_desk", lerp(1.15, 1.22, u / d), 0.4, 0.6, grade=WARM)
    if u < d * 0.45: hero(c, "C8_objects_3", 520, 520, 1180, u, 0, WARM, enter="drop", shadow=16)
    else:
        q = eo((u - d * 0.45) / 0.3); hero(c, "C8_objects_5", 760, 540, 1180, 9, 0, WARM, enter=None, scale=lerp(0.9, 1, q), alpha=q)
    cap(c, u, 0.05, d, [("فكيف", WHITE, False), ("يُعيدُ", WHITE, False), ("الناسُ", WHITE, False)], 380, 88)
    cap(c, u, 0.6, d, [("ميزانَهم؟", GOLD, True)], 530, 140)

def sh_next(c, u, d):                                        # 39 «هذا ما نراه في الفصلِ القادم»
    plate(c, "s6_desk", 1.35, 0.4, 0.65, grade=WARM, blur=6, bright=0.85)
    v = eo(u / d); put(c, disc(380, GOLD, 160), 540, 1050, alpha=0.6 * v)
    hero(c, "C8_objects_5", 820, 540, 1220, 9, 0, WARM, enter=None)
    light_cone(c, 540, 1150, 900, -900, col=(255, 226, 150), a=0.35 * v)
    dust(c, u, 40, col=(255, 230, 170), box=(150, 300, 930, 1200), fall=-50)
    sparkles(c, u, [(400, 820, 46, 0), (700, 760, 34, 1.5), (560, 600, 28, 3)], col=AMBER, amp=v)
    cap(c, u, 0.05, d, [("هذا", WHITE, False), ("ما", WHITE, False), ("نراه", WHITE, False), ("في", WHITE, False)], 380, 86)
    typed(c, u, 0.6, d, "الفصلِ القادم", 540, 160, GOLD, 12)

# --------------------------------------------------------------- outro: gold band, the mark settles, the eye lights
MK = C.load("logo_mark"); WM = C.load("logo_word")
def sh_outro(c, u, d):                                       # 40 «بصيرة.. نرى ما وراء الحكاية»
    c.alpha_composite(Image.new("RGBA", (W, H), (236, 232, 224, 255)))
    s = eo((u - 0.05) / 0.5)
    if s > 0: ImageDraw.Draw(c).rectangle((540 - 560 * s, 560, 540 + 560 * s, 1290), fill=GOLD + (255,))
    x = lerp(-300, 380, eo((u - 0.2) / 0.8)); run_mouse(c, u if u < 1.0 else 0, x, 1290, 230, None, rate=12)
    head = MK.crop((0, 0, MK.width, 380)); eye = MK.crop((0, 380, MK.width, MK.height))
    ang = C.pendulum(u, 0.9, amp=9, w=8, k=2.2)                         # the ب tips like the seesaw, then levels
    if u > 0.5:
        v = spring(u - 0.5, 7, 12); im = head.rotate(ang, resample=Image.BICUBIC, expand=True)
        put(c, im, 540, 600 + 190 - (1 - v) * 900, shadow=14)
    if u > 1.5:
        v = spring(u - 1.5, 8, 14); put(c, disc(150, (255, 236, 190), 60), 540, 600 + (380 + MK.height) / 2, alpha=0.6 * v)
        put(c, eye, 540, 600 + (380 + MK.height) / 2, scale=lerp(0.5, 1, v))
    sw = eo((u - 1.9) / 0.45)
    if sw > 0: w_ = WM.resize((540, int(WM.height * 540 / WM.width)), Image.LANCZOS); put(c, w_, 540, 1560 + 30 * (1 - sw), alpha=sw)

# =====================================================================================
# timeline (estimated until the voice arrives) — (fn, seconds, cut-in style)
# cut styles: "blur" quick defocus, "whip" motion-blur pan, "zoom" punch-through, "none"
SHOTS = [(sh_run, 1.7, "none"), (sh_syringe, 1.5, "whip"), (sh_strange, 1.1, "zoom"), (sh_seasons, 2.4, "blur"),
         (sh_yearago, 1.1, "whip"), (sh_daily, 1.9, "blur"), (sh_week, 1.3, "zoom"), (sh_more, 2.1, "blur"),
         (sh_stopped, 1.3, "blur"), (sh_sleep, 1.3, "blur"), (sh_lifetime, 1.9, "whip"), (sh_oldhead, 1.3, "blur"),
         (sh_back, 1.4, "zoom"), (sh_split, 2.3, "blur"), (sh_archive, 1.7, "whip"), (sh_memory, 1.6, "blur"),
         (sh_forever, 2.1, "blur"), (sh_price, 2.0, "zoom"),
         (sh_stop, 1.3, "whip"), (sh_tilt, 2.1, "blur"), (sh_anx, 0.95, "zoom"), (sh_irr, 0.95, "zoom"), (sh_insom, 0.95, "zoom"),
         (sh_dread, 1.7, "blur"), (sh_return, 1.7, "blur"), (sh_notfun, 1.3, "zoom"), (sh_relief, 2.2, "blur"),
         (sh_good, 2.2, "none"), (sh_patience, 2.4, "blur"), (sh_adapt, 1.5, "whip"), (sh_level, 1.9, "blur"),
         (sh_simple, 2.3, "whip"), (sh_walk, 1.0, "whip"), (sh_sun, 1.4, "whip"), (sh_friends, 1.9, "whip"),
         (sh_rock, 1.5, "blur"), (sh_path, 2.1, "blur"), (sh_book, 2.1, "whip"), (sh_next, 2.3, "blur"), (sh_outro, 3.6, "blur")]
STARTS = [float(x) for x in np.cumsum([0] + [s[1] for s in SHOTS[:-1]])]
DUR = STARTS[-1] + SHOTS[-1][1]

def render_shot(i, t):
    fn, d, _ = SHOTS[i]; c = Image.new("RGBA", (W, H), C.GREY + (255,)); fn(c, t - STARTS[i], d); return c

def whip(im, k, direction=1):
    """motion-blur pan: smear horizontally (k 0..1) and slide"""
    if k <= 0.01: return im
    n = int(2 + 18 * k); step = int(60 * k)
    acc = np.zeros((H, W, 3), np.float32); a = np.asarray(im.convert("RGB")).astype(np.float32)
    for j in range(n): acc += np.roll(a, direction * (j * step // 2), axis=1)
    out = Image.fromarray((acc / n).astype(np.uint8)).convert("RGBA")
    return C.view(out, 1.18, W / 2 - direction * 75 * k, H / 2)   # zoomed in a little so the slide never shows an edge

def frame(f):
    t = f / FPS; i = max(k for k, s in enumerate(STARTS) if s <= t + 1e-9)
    c = render_shot(i, t)
    for k in (i, i + 1):                                        # transition window around cut k
        if k <= 0 or k >= len(SHOTS): continue
        style = SHOTS[k][2]; dt = t - STARTS[k]
        if style == "blur" and abs(dt) < 3 / FPS: c = c.filter(ImageFilter.GaussianBlur(12 * (1 - abs(dt) * FPS / 3)))
        elif style == "whip" and abs(dt) < 5 / FPS:
            q = 1 - abs(dt) * FPS / 5; c = whip(c, q, -1 if dt < 0 else -1)
        elif style == "zoom" and -4 / FPS < dt < 3 / FPS:
            if dt < 0: q = 1 + dt * FPS / 4; c = C.view(c, 1 + 0.35 * ein(q, 2), W / 2, H / 2).filter(ImageFilter.GaussianBlur(10 * q))
            else: q = 1 - dt * FPS / 3; c = C.view(c, 1 + 0.12 * q, W / 2, H / 2).filter(ImageFilter.GaussianBlur(6 * q))
    return C.finish(c, f, grain=5.0, vig=0.22)

if __name__ == "__main__":
    if sys.argv[1] == "sheet":                                  # contact sheet at given shot indices (mid-shot)
        ids = [int(x) for x in sys.argv[2].split(",")]; ims = []
        for i in ids:
            t = STARTS[i] + SHOTS[i][1] * 0.75; ims.append(frame(int(t * FPS)).resize((270, 480)))
        cols = 8; sheet = Image.new("RGB", (cols * 270, ((len(ims) + cols - 1) // cols) * 480))
        for k, im in enumerate(ims): sheet.paste(im, ((k % cols) * 270, (k // cols) * 480))
        sheet.save(sys.argv[3]); print("dur", DUR)
    else:
        a, b, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; os.makedirs(out, exist_ok=True)
        for f in range(a, min(b, int(DUR * FPS))): frame(f).save(f"{out}/{f:05d}.png")
