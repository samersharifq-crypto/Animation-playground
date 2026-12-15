# Short 6 v4, scene 1 (poster style), revision 2:
# wide -> push-in to her hands -> close on the mouse: a syringe comes in, its tip touches the back, the gold dose goes in
# and glows through the mouse -> syringe out -> eyes widen -> leap -> chase down one continuous street
import sys, os, math, json, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cine as C

W, H, FPS = 1080, 1920, 24
CUT = HERE + "/cut4/"
FD = HERE + "/../font/"
BROWN = (60, 40, 28)
S_LAB, ST_Y0 = 0.62, 700                         # street strip scale and top (source row 848)
FEET = 1700
LAYOUT = json.load(open(CUT + "street.json"))
LAB_O = LAYOUT["origin_x"][-1]                   # street px where the lab's original x=0 sits
T_PUSH, T_HOLD = 1.2, 1.9
T_IN, T_TOUCH, T_PRESS, T_OUT = 2.05, 2.55, 2.7, 3.35            # syringe enters, touches, plunger down, pulls away
T_START = 3.65
T_CROUCH, T_LEAP, T_CHASE = T_START + 0.85, T_START + 1.0, T_START + 1.5
V, RAMP = 820.0, 0.5

def L(n): return Image.open(CUT + n + ".png").convert("RGBA")

# ------------------------------------------------------------------ paper, ground, street
@functools.lru_cache(None)
def paper():
    y = np.linspace(0, 1, H)[:, None, None]
    top, bot = np.array([234, 215, 176.]), np.array([243, 229, 202.])
    a = top + (bot - top) * np.clip(y * 1.6, 0, 1)
    a = np.broadcast_to(a, (H, W, 3)).copy()
    r = np.random.default_rng(5)
    a += ndimage.gaussian_filter(r.standard_normal((H, W)), 30)[..., None] * 40
    a += ndimage.gaussian_filter(r.standard_normal((H, W)), 1.0)[..., None] * 5
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")

def ground(c, off):
    d = ImageDraw.Draw(c)
    d.rectangle((0, 1512, W, 1540), fill=(229, 211, 177, 255))          # far sidewalk
    d.rectangle((0, 1540, W, 1562), fill=(176, 156, 129, 255))          # far kerb
    d.rectangle((0, 1540, W, 1544), fill=(150, 131, 106, 255))
    d.rectangle((0, 1562, W, 1790), fill=(180, 162, 136, 255))          # road
    d.rectangle((0, 1790, W, 1800), fill=(150, 132, 108, 255))          # near kerb
    d.rectangle((0, 1800, W, H), fill=(226, 208, 174, 255))             # near sidewalk
    for k in range(-1, 8):                                              # paving joints move with the street
        x = (off % 190) + k * 190
        d.line((x, 1800, x - 40, H), fill=(205, 186, 152, 255), width=3)

@functools.lru_cache(None)
def STREET(): return L("street")

def world(off):
    c = paper().copy(); ground(c, off)
    C._safe(c, STREET(), int(round(off - LAB_O)), ST_Y0)
    return c

def view(k, F, T):
    x0 = min(max(F[0] - T[0] / k, 0), W - W / k); y0 = min(max(F[1] - T[1] / k, 0), H - H / k)
    return x0, y0
def zoomc(c, k, F, T):
    x0, y0 = view(k, F, T)
    if abs(k - 1) < 1e-4 and x0 == 0 and y0 == 0: return c
    return c.transform((W, H), Image.EXTENT, (x0, y0, x0 + W / k, y0 + H / k), Image.BICUBIC)

def shadow(c, x, y, w, a=60):
    lay = Image.new("RGBA", (int(w * 1.6), 80), (0, 0, 0, 0))
    ImageDraw.Draw(lay).ellipse((w * 0.3, 30, w * 1.3, 50), fill=(70, 50, 30, a))
    lay = lay.filter(ImageFilter.GaussianBlur(8))
    C._safe(c, lay, int(x - lay.width / 2), int(y - 40))

@functools.lru_cache(None)
def sized(n, s):
    im = L(n); return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)

def put_feet(c, im, cx, by):
    C._safe(c, im, int(cx - im.width / 2), int(by - im.height))

# ------------------------------------------------------------------ titles: Noto Kufi Arabic Black, whole line shaped at once
@functools.lru_cache(None)
def title_img(text, size=150):
    f = ImageFont.truetype(FD + "NotoKufiArabic-VF.ttf", size); f.set_variation_by_axes([900])
    x0, y0, x1, y1 = f.getbbox(text, direction="rtl", language="ar")
    im = Image.new("RGBA", (x1 - x0 + 40, y1 - y0 + 40), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((20 - x0, 20 - y0), text, font=f, fill=BROWN + (255,), direction="rtl", language="ar")
    if im.width > 960:
        s = 960 / im.width; im = im.resize((960, int(im.height * s)), Image.LANCZOS)
    return im

def title(c, text, t, t0, t1, cy=400):
    if t < t0 or t >= t1: return
    a = C.eo((t - t0) / 0.22) * (1 - C.cl((t - (t1 - 0.12)) / 0.12))
    sc = 0.9 + 0.1 * C.eo((t - t0) / 0.28)
    im = title_img(text)
    if sc < 0.999: im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    C._safe(c, C.fade(im, a), int(W / 2 - im.width / 2), int(cy - im.height / 2))

# ------------------------------------------------------------------ shot 1: wide injection, push into her hands, eyes widen
INJ_H = 470
EYE = (131, 419)                                 # mouse eye in the injection painting (source px)
def inj_layout():
    src = L("inj_0"); s0 = INJ_H / src.height
    return s0, 560 - src.width * s0 / 2, FEET - src.height * s0

def bulge(im, cx, cy, R, amt):
    a = np.asarray(im).astype(np.float32)
    x0, y0 = int(cx - R), int(cy - R); sub = a[y0:y0 + 2 * R, x0:x0 + 2 * R]
    yy, xx = np.mgrid[0:2 * R, 0:2 * R].astype(np.float32)
    dx, dy = xx - R, yy - R; r = np.hypot(dx, dy) / R
    f = np.where(r < 1, 1 - amt * (1 - r ** 2) ** 2, 1.0)
    out = np.stack([ndimage.map_coordinates(sub[..., ch], [R + dy * f, R + dx * f], order=1, mode="nearest") for ch in range(4)], -1)
    b = a.copy(); b[y0:y0 + 2 * R, x0:x0 + 2 * R] = out
    return Image.fromarray(np.clip(b, 0, 255).astype(np.uint8))

@functools.lru_cache(None)
def inj_src(q):
    im = L("inj_0")
    return bulge(im, EYE[0], EYE[1], 16, q / 100) if q else im

def wp(s0, x0, y0, sx, sy): return (x0 + sx * s0, y0 + sy * s0)    # source px -> world px

MOUSE_C = (88, 418)                              # mouse body centre (source px)
K2 = 1.45                                        # how much closer than the hands framing for the injection
def cam_inj(t):
    s0, x0, y0 = inj_layout()
    base = (540.0, 1250.0)
    hands = wp(s0, x0, y0, 235, 470); head = wp(s0, x0, y0, 135, 425); body = wp(s0, x0, y0, *MOUSE_C)
    kc = 2.3 / s0                                                   # close framing: 470 source px across the frame
    if t < T_PUSH:
        return 1 + 0.06 * C.eio(t / T_PUSH), base, base
    if t < T_HOLD:
        u = (t - T_PUSH) / (T_HOLD - T_PUSH); e = C.eio(u)
        k = math.exp(math.log(1.06) + (math.log(kc) - math.log(1.06)) * e)
        return k, (C.lerp(base[0], hands[0], e), C.lerp(base[1], hands[1], e)), (540.0, C.lerp(1250, 1000, e))
    TB = (400.0, 1060.0)                                            # mouse left of centre: room for the syringe on the right
    if t < T_START:
        e = C.eio((t - T_HOLD) / 0.55)
        k = math.exp(math.log(kc) + math.log(K2) * e) * (1 + 0.035 * C.eio((t - T_HOLD - 0.55) / (T_START - T_HOLD - 0.55)))
        return k, (C.lerp(hands[0], body[0], e), C.lerp(hands[1], body[1], e)), (C.lerp(540, TB[0], e), C.lerp(1000, TB[1], e))
    v = t - T_START; e = C.eo(v / 0.25)
    k = kc * K2 * 1.035 * (1 + 0.12 * e)
    F = (C.lerp(body[0], head[0], e), C.lerp(body[1], head[1], e)); T = (C.lerp(TB[0], 470, e), C.lerp(TB[1], 980, e))
    if v < 0.5:
        sh = 9 * (1 - v / 0.5); T = (T[0] + sh * (-1) ** int(t * 24), T[1] + sh * (-1) ** (int(t * 24) // 2))
    return k, F, T

# ------------------------------------------------------------------ the syringe (drawn here, same ink and paper look as the paintings)
TIP = (58, 390)                                  # tip rests on the fur line of the back: it touches, nothing goes in
ANG = math.atan2(-0.25, 1.0)                     # from the tip back towards the hand off-frame, up and to the right
INK, GLASS, GOLD = (92, 60, 40, 255), (236, 231, 214, 150), (226, 166, 58, 240)
SS = 4                                           # sprite pixels per source px
NL, HUBL, BL, FL, ROD = 62, 9, 115, 5, 150       # needle, hub, barrel, flange, rod lengths (source px)
def syringe_sprite(p, glow=0.0):
    """p: 0 full, 1 pressed empty. Tip at sprite (0, 22*SS), body along +x."""
    Lx = (NL + HUBL + BL + FL + ROD + 12) * SS; Hy = 44 * SS; cy = 22 * SS
    im = Image.new("RGBA", (Lx, Hy), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    X = lambda v: v * SS
    b0 = NL + HUBL; b1 = b0 + BL
    xs = b0 + 4 + (BL - 8) * 0.85 * (1 - p)                     # stopper front
    # rod and thumb plate
    d.rectangle((X(xs), cy - X(3), X(xs + ROD), cy + X(3)), fill=(178, 172, 158, 255), outline=INK, width=SS)
    d.rounded_rectangle((X(xs + ROD), cy - X(13), X(xs + ROD + 5), cy + X(13)), X(2), fill=(196, 188, 168, 255), outline=INK, width=SS)
    # barrel glass, liquid, stopper
    d.rounded_rectangle((X(b0), cy - X(10), X(b1), cy + X(10)), X(3), fill=GLASS)
    gold = tuple(int(C.lerp(GOLD[i], (250, 206, 110)[i], glow)) for i in range(3)) + (GOLD[3],)
    if xs > b0 + 3: d.rectangle((X(b0 + 2), cy - X(8.5), X(xs), cy + X(8.5)), fill=gold)
    d.rectangle((X(xs), cy - X(9), X(xs + 6), cy + X(9)), fill=(58, 44, 36, 255))
    for i in range(1, 9):                                         # graduations
        gx = X(b0 + 10 + i * 11); d.line((gx, cy - X(10), gx, cy - X(5 if i % 2 else 3)), fill=INK, width=SS)
    d.line((X(b0 + 6), cy - X(6.5), X(b1 - 8), cy - X(6.5)), fill=(255, 252, 240, 170), width=int(SS * 1.6))   # glass highlight
    d.rounded_rectangle((X(b0), cy - X(10), X(b1), cy + X(10)), X(3), outline=INK, width=int(SS * 1.3))
    d.rounded_rectangle((X(b1), cy - X(18), X(b1 + FL), cy + X(18)), X(2), fill=(214, 206, 186, 255), outline=INK, width=SS)
    # hub and needle
    d.polygon([(X(NL), cy - X(2)), (X(b0), cy - X(4.5)), (X(b0), cy + X(4.5)), (X(NL), cy + X(2))], fill=(198, 184, 146, 255), outline=INK)
    d.polygon([(0, cy), (X(NL), cy - X(0.9)), (X(NL), cy + X(0.9))], fill=(150, 150, 146, 255))
    d.line((X(3), cy - X(0.2), X(NL), cy - X(0.6)), fill=(225, 225, 220, 255), width=max(1, SS // 2))
    return im

def put_syringe(c, p, glow, d_off, ox, oy, S):
    """draw the syringe with its tip d_off source px back from TIP along its own axis"""
    spr = syringe_sprite(p, glow)
    ux, uy = math.cos(ANG), math.sin(ANG); vx, vy = -uy, ux
    tx = ox + (TIP[0] + ux * d_off) * S; ty = oy + (TIP[1] + uy * d_off) * S
    sc = S / SS; cy = 22 * SS
    coef = (ux / sc, uy / sc, -(tx * ux + ty * uy) / sc, vx / sc, vy / sc, cy - (tx * vx + ty * vy) / sc)
    lay = spr.transform((W, H), Image.AFFINE, coef, Image.BICUBIC)
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))                  # soft shadow a little below
    sh.putalpha(lay.getchannel("A").point(lambda a: a * 0.22))
    sh = sh.filter(ImageFilter.GaussianBlur(6 * S / 3))
    c.alpha_composite(Image.composite(Image.new("RGBA", (W, H), (60, 40, 25, 255)), Image.new("RGBA", (W, H), (0, 0, 0, 0)), sh.getchannel("A")).transform(
        (W, H), Image.AFFINE, (1, 0, -4 * S, 0, 1, -7 * S), Image.BICUBIC))
    c.alpha_composite(lay)

@functools.lru_cache(None)
def mouse_mask():
    a = np.asarray(L("inj_0")).astype(np.float32); b = np.asarray(L("inj_empty")).astype(np.float32)
    m = (np.abs(a - b).sum(2) > 40) & (a[..., 3] > 100)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    m &= (xx < 175) & (yy > 365) & (yy < 485)
    m = ndimage.binary_opening(m, iterations=1)
    return m

def glow_layer(g):
    """gold warmth spreading from the tip through the mouse, g in 0..1 (spread), returns RGBA in source px"""
    m = mouse_mask(); h, w = m.shape
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.hypot(xx - TIP[0], yy - TIP[1])
    reach = 15 + 150 * C.eo(g)
    inside = m * np.clip((reach - r) / 30, 0, 1)
    halo = np.clip(ndimage.gaussian_filter(inside, 9) * 1.6 - inside, 0, 1)
    al = inside * 0.2 + halo * 0.55
    out = np.zeros((h, w, 4), np.float32); out[..., 0], out[..., 1], out[..., 2] = 255, 212, 110
    out[..., 3] = np.clip(al, 0, 1) * 255
    return Image.fromarray(out.astype(np.uint8), "RGBA")

@functools.lru_cache(None)
def world0(): return world(0.0)

def shot_inj(t, f):
    s0, x0, y0 = inj_layout()
    k, F, T = cam_inj(t)
    c = zoomc(world0(), k, F, T)
    if k > 1.3: c = c.filter(ImageFilter.GaussianBlur(min(9, (k - 1.3) * 1.5)))
    amt = 0
    if t >= T_START:
        v = (t - T_START) / 0.3
        amt = 0.55 * C.cl(1 + 2.2 * (C.cl(v) - 1) ** 3 + 1.2 * (C.cl(v) - 1) ** 2)
    src = inj_src(int(round(amt * 50)) * 2)
    S = s0 * k
    vx, vy = view(k, F, T)
    ox = (x0 - vx) * k; oy = (y0 - vy) * k
    if k < 1.5:
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); shadow(sh, 560, FEET, 230); c.alpha_composite(zoomc(sh, k, F, T))
    lay = src.transform((W, H), Image.AFFINE, (1 / S, 0, -ox / S, 0, 1 / S, -oy / S), Image.BICUBIC)
    if S > 1.2: lay = lay.filter(ImageFilter.UnsharpMask(1.4, 45, 3))
    c.alpha_composite(lay)
    if T_PRESS <= t < T_OUT + 0.6:                                   # the dose glows through the mouse, then settles
        g = (t - T_PRESS) / (T_OUT - T_PRESS + 0.15)
        fade = 1 - C.cl((t - T_OUT - 0.1) / 0.5)
        gl = glow_layer(min(g, 1.0)); gl.putalpha(gl.getchannel("A").point(lambda a: a * fade))
        c.alpha_composite(gl.transform((W, H), Image.AFFINE, (1 / S, 0, -ox / S, 0, 1 / S, -oy / S), Image.BICUBIC))
    if T_IN <= t < T_OUT + 0.35:                                     # the injection
        if t < T_TOUCH: d_off = 330 * (1 - C.eo((t - T_IN) / (T_TOUCH - T_IN)))
        elif t < T_OUT: d_off = 0.0
        else: d_off = 330 * C.ein((t - T_OUT) / 0.35, 2.0)
        p = C.eio((t - T_PRESS) / (T_OUT - T_PRESS - 0.1))
        put_syringe(c, p, 0.5 * C.cl((t - T_PRESS) / 0.3), d_off, ox, oy, S)
        if T_TOUCH <= t < T_TOUCH + 0.4:                             # the touch: a small gold spark at the tip
            v = (t - T_TOUCH) / 0.4
            nx, ny = ox + TIP[0] * S, oy + TIP[1] * S
            gsp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(gsp)
            rr = 9 * S * (0.4 + 0.6 * C.eo(v * 2.5)) * (1 - 0.6 * max(0, v - 0.4))
            dd.ellipse((nx - rr, ny - rr, nx + rr, ny + rr), fill=(240, 186, 74, int(190 * (1 - v * 0.7))))
            c.alpha_composite(gsp.filter(ImageFilter.GaussianBlur(9)))
            dd = ImageDraw.Draw(c)
            for i in range(7):
                a = i * 2 * math.pi / 7 + 0.3; r0 = 7 * S; r1 = r0 + 9 * S * C.eo(v * 3) * (1 - v)
                dd.line((nx + r0 * math.cos(a), ny + r0 * math.sin(a), nx + r1 * math.cos(a), ny + r1 * math.sin(a)),
                        fill=(214, 150, 48, 255), width=max(2, int(1.1 * S)))
    if t >= T_CROUCH:                                               # mouse tenses: tiny vibration before it jumps
        c = c.transform((W, H), Image.AFFINE, (1, 0, 4 * (-1) ** f, 0, 1, 0), Image.BICUBIC)
    title(c, "حقنةٌ واحدة", t, T_TOUCH + 0.05, T_START + 0.05, cy=1640)
    return c

# ------------------------------------------------------------------ shot 2: the leap out of her hands
@functools.lru_cache(None)
def leap_bg():
    s0, x0, y0 = inj_layout()
    k = 2.3 / s0 * 0.9; F = wp(s0, x0, y0, 150, 520); T = (540.0, 1000.0)
    c = zoomc(world0(), k, F, T).filter(ImageFilter.GaussianBlur(9))
    S = s0 * k; vx, vy = view(k, F, T)
    lay = L("inj_empty").transform((W, H), Image.AFFINE, (1 / S, 0, -(x0 - vx) * k / S, 0, 1 / S, -(y0 - vy) * k / S), Image.BICUBIC)
    c.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6)))      # her coat and hands, out of focus behind the jump
    return c

def shot_leap(t, f):
    c = leap_bg().copy()
    u = (t - T_LEAP) / (T_CHASE - T_LEAP)
    e = C.ein(u, 2.0)
    im = sized("mr_3", 1.6)
    x = 470 - 1500 * e; y = 1020 - 220 * math.sin(math.pi * min(1, u * 1.1))
    for i, al in ((3, 0.10), (2, 0.18), (1, 0.3)):
        C._safe(c, C.fade(im, al), int(x - im.width / 2 + i * 110 * e), int(y - im.height / 2))
    C._safe(c, im, int(x - im.width / 2), int(y - im.height / 2))
    return c

# ------------------------------------------------------------------ shot 3: the chase
OFF_END = 540 + LAB_O - (LAYOUT["starts"][0] + LAYOUT["widths"][0] / 2)   # park centred
DEC = 420.0
def off1(u): return V * (u - RAMP + RAMP * math.exp(-u / RAMP)) if u > 0 else 0.0
def _solve(fn, target, hi=30.0):
    lo = 0.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if fn(mid) < target: lo = mid
        else: hi = mid
    return lo
U1 = _solve(off1, OFF_END - DEC); TD = 2 * DEC / V
def off(u):
    if u <= U1: return off1(u)
    s = min(u - U1, TD); return OFF_END - DEC + V * s - V * s * s / (2 * TD)
def runaway(u):                                   # how far the runners move left once the street slows down
    if u <= U1: return 0.0
    return V * (u - U1) - (off(u) - (OFF_END - DEC))
def t_off(target): return T_CHASE + _solve(off, target)

TITLES = ["فأرٌ يركضُ بجنون", "لا يتوقّف", "لا يلتفت", "لا يشبع", "يريدُ المزيد", "دائمًا المزيد"]
_starts = LAYOUT["starts"][::-1]                   # lab, pharmacy, library, university, cafe, park
SWITCH = [T_CHASE + 0.35] + [t_off(540 + LAB_O - _starts[j]) for j in range(5)]
END = T_CHASE + U1 + TD + 0.95

def mouse_x(u): return C.lerp(470, 220, C.eo(u / 0.8)) - runaway(u)
def wom_x(u): return C.lerp(484 + off(u), 630, C.eo(u / 1.1)) - runaway(u)
def man_x(u): return C.lerp(598 + off(u), 880, C.eo(u / 1.35)) - runaway(u)

def shot_chase(t, f):
    u = t - T_CHASE; o = off(u)
    c = world(o)
    m = sized(("m_0", "m_1", "m_2")[(f // 3 + 1) % 3], 0.72)
    w = sized(("w_0", "w_1", "w_2")[(f // 3) % 3], 0.68)
    shadow(c, man_x(u), FEET, 200); put_feet(c, m, man_x(u), FEET + 4)
    shadow(c, wom_x(u), FEET, 190); put_feet(c, w, wom_x(u), FEET + 4)
    mr = sized(("mr_0", "mr_1", "mr_2", "mr_3")[(f // 2) % 4], 0.75)
    shadow(c, mouse_x(u), FEET, 260, 70); put_feet(c, mr, mouse_x(u), FEET + 2 - (8 if (f // 2) % 2 else 0))
    for j, tx in enumerate(TITLES):
        title(c, tx, t, SWITCH[j] + (0.06 if j else 0), SWITCH[j + 1] if j + 1 < len(SWITCH) else 99)
    return c

# ------------------------------------------------------------------
def frame(f, out):
    t = f / FPS
    if t < T_LEAP: c = shot_inj(t, f)
    elif t < T_CHASE: c = shot_leap(t, f)
    else: c = shot_chase(t, f)
    C.finish(c, f, grain=3.5, vig=0.16, weave=False).save(f"{out}/{f:05d}.png")

if __name__ == "__main__":
    out = sys.argv[3]
    if len(sys.argv) > 4:
        for tt in sys.argv[4].split(","): frame(int(round(float(tt) * FPS)), out)
    else:
        for f in range(int(sys.argv[1]), int(sys.argv[2])): frame(f, out)
