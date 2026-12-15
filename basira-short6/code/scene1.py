# Short 6 v4, scene 1 (poster style), revision 2:
# wide injection -> push-in to the mouse in her hands (needle in shot) -> eyes widen -> leap -> chase down one continuous street
import sys, math, json, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage
sys.path.insert(0, "/mnt/project-files/basira/short6/code")
import cine as C

W, H, FPS = 1080, 1920, 24
CUT = "/home/user/v4/cut/"
FD = "/mnt/project-files/basira/short6/font/"
BROWN = (60, 40, 28)
S_LAB, ST_Y0 = 0.62, 571                         # street strip scale and top (source row 848)
FEET = 1700
LAYOUT = json.load(open(CUT + "street.json"))
LAB_O = LAYOUT["origin_x"][-1]                   # street px where the lab's original x=0 sits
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

# ------------------------------------------------------------------ shot 1: medium shot, both scientists whole
# shot 2: insert, the needle goes into the mouse's back   shot 3: the mouse's face, eyes go wide   shot 4: the leap
from syringe import syringe
INJ_H = 470
def inj_layout():
    src = L("inj_0"); s0 = INJ_H / src.height
    return s0, 560 - src.width * s0 / 2, FEET - src.height * s0
def wp(s0, x0, y0, sx, sy): return (x0 + sx * s0, y0 + sy * s0)    # source px -> world px

@functools.lru_cache(None)
def world0(): return world(0.0)
@functools.lru_cache(None)
def INJ(): return L("inj_0")
@functools.lru_cache(None)
def INJE(): return L("inj_empty")
@functools.lru_cache(None)
def MOUSE(): return L("mcalm_r")

def bulge(im, cx, cy, R, amt):
    a = np.asarray(im).astype(np.float32)
    x0, y0 = int(cx - R), int(cy - R); sub = a[y0:y0 + 2 * R, x0:x0 + 2 * R]
    yy, xx = np.mgrid[0:2 * R, 0:2 * R].astype(np.float32)
    dx, dy = xx - R, yy - R; r = np.hypot(dx, dy) / R
    f = np.where(r < 1, 1 - amt * (1 - r ** 2) ** 2, 1.0)
    out = np.stack([ndimage.map_coordinates(sub[..., ch], [R + dy * f, R + dx * f], order=1, mode="nearest") for ch in range(4)], -1)
    b = a.copy(); b[y0:y0 + 2 * R, x0:x0 + 2 * R] = out
    return Image.fromarray(np.clip(b, 0, 255).astype(np.uint8))

def draw_src(c, im, S, ox, oy, sharpen=True):
    """draw a source image scaled by S with its (0,0) at screen (ox, oy)"""
    lay = im.transform((W, H), Image.AFFINE, (1 / S, 0, -ox / S, 0, 1 / S, -oy / S), Image.BICUBIC)
    if sharpen and S > 1.2: lay = lay.filter(ImageFilter.UnsharpMask(1.4, 45, 3))
    c.alpha_composite(lay)

def bg_at(S, fx, fy, tx, ty, blur):
    """the lab street behind the scientists, framed like a source-space camera (scale S, source point f at screen t)"""
    s0, x0, y0 = inj_layout(); k = S / s0
    F = wp(s0, x0, y0, fx, fy)
    c = zoomc(world0(), k, F, (tx, ty))
    return c.filter(ImageFilter.GaussianBlur(blur)) if blur else c

T_A, T_B, T_C, T_LEAP, T_CHASE = 0.0, 1.3, 2.6, 3.5, 3.85

@functools.lru_cache(None)
def wash():
    p = paper().copy(); a = np.zeros((H, W), np.float32)
    y = np.arange(H)[:, None]; a[:] = np.clip((470 - y) / 170, 0, 1) * 0.93
    p.putalpha(Image.fromarray((a * 255).astype(np.uint8))); return p

# --- A: medium shot. Both scientists whole, big in frame; slow push.
def shot_a(t, f):
    k = 1 + 0.05 * C.eio(t / T_B)
    S = 1160 / INJ().height * k                       # figures about 1160 px tall
    fx, fy = INJ().width / 2, INJ().height * 0.62; tx, ty = 540, 1180
    c = bg_at(S, fx, fy, tx, ty, 2.5)
    ox, oy = tx - fx * S, ty - fy * S
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); shadow(sh, ox + INJ().width * S * 0.5, oy + INJ().height * S, int(560 * S), 70)
    c.alpha_composite(sh)
    draw_src(c, INJ(), S, ox, oy)
    c.alpha_composite(wash())
    title(c, "حقنةٌ واحدة", t, 0.2, T_B + 0.05, cy=260)
    return c

# --- mouse placed in her cupped hands (sharp painting, mirrored to face the syringe like the original)
MS = 0.233
M_O = (131 - 566 * MS, 412 - 133 * MS)                 # source position of the mouse image's (0,0)
BACK = (300, 70)                                       # a point inside the fur of its back (mouse px)
EYE_M = (566, 133)
S_B, FOC_B, SCR_B = 5.0, (88, 432), (500, 1120)

@functools.lru_cache(None)
def b_bg(empty=False):
    S = S_B; c = bg_at(S, *FOC_B, *SCR_B, 7)
    ox, oy = SCR_B[0] - FOC_B[0] * S, SCR_B[1] - FOC_B[1] * S
    draw_src(c, INJE(), S, ox, oy)
    return c

def b_mouse_xy(S, ox, oy):
    return ox + M_O[0] * S, oy + M_O[1] * S, MS * S

def rot_place(c, im, anchor, ang, target):
    r = im.rotate(ang, resample=Image.BICUBIC, expand=True)
    cx, cy = im.width / 2, im.height / 2; dx, dy = anchor[0] - cx, anchor[1] - cy
    th = math.radians(ang)
    nx = dx * math.cos(th) + dy * math.sin(th); ny = -dx * math.sin(th) + dy * math.cos(th)
    C._safe(c, r, int(target[0] - (r.width / 2 + nx)), int(target[1] - (r.height / 2 + ny)))

SYR_ANG = 38
@functools.lru_cache(None)
def syr(pq): return syringe(pq / 20, L=1150)

def shot_b(t, f):
    v = t - T_B
    c = b_bg().copy()
    S = S_B; ox, oy = SCR_B[0] - FOC_B[0] * S, SCR_B[1] - FOC_B[1] * S
    mx, my, ms = b_mouse_xy(S, ox, oy)
    flinch = 0.0
    if 0.55 <= v < 0.8: flinch = math.sin((v - 0.55) / 0.25 * math.pi)
    tip = (mx + BACK[0] * ms, my + BACK[1] * ms)
    th = math.radians(SYR_ANG); ax, ay = math.cos(th), -math.sin(th)     # axis pointing from the tip back up-right
    if v < 0.12: d = 9e9
    elif v < 0.55: d = 900 * (1 - C.eo((v - 0.12) / 0.43))
    elif v < 1.1: d = 0
    else: d = 300 * C.ein((v - 1.1) / 0.2, 2)
    p = C.cl((v - 0.65) / 0.4)
    if d < 5000:
        im, tp = syr(int(round(p * 20)))
        rot_place(c, im, tp, SYR_ANG, (tip[0] + ax * d, tip[1] + ay * d))
    m = MOUSE()
    sc = ms * (1 + 0.015 * flinch)
    mi = m.resize((int(m.width * sc), int(m.height * sc)), Image.LANCZOS)
    C._safe(c, mi, int(mx - 3 * flinch), int(my - 6 * flinch))
    if 0.62 <= v < 1.15:                                   # the dose: a warm glow at the entry point
        u = (v - 0.62) / 0.53
        g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(g)
        r = 95 * (0.5 + 0.5 * math.sin(u * math.pi))
        dd.ellipse((tip[0] - r, tip[1] - r, tip[0] + r, tip[1] + r), fill=(240, 178, 64, int(150 * math.sin(u * math.pi))))
        c.alpha_composite(g.filter(ImageFilter.GaussianBlur(22)))
    return c

# --- C: the mouse's face fills the frame; its eyes go wide
T_POP = T_C + 0.22
@functools.lru_cache(None)
def c_bg():
    b = b_bg(); k = 1.8; F = (520, 1150)
    return zoomc(b, k, F, (540, 960)).filter(ImageFilter.GaussianBlur(10))

@functools.lru_cache(None)
def mouse_pop(q):
    return bulge(MOUSE(), EYE_M[0], EYE_M[1], 46, q / 100) if q else MOUSE()

def shot_c(t, f):
    v = t - T_C
    c = c_bg().copy()
    amt = 0.0
    if t >= T_POP:
        u = C.cl((t - T_POP) / 0.22)
        amt = 0.7 * C.cl(1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2)
    k = 2.6 * (1 + 0.04 * C.eio(v / 0.9)) * (1 + (0.12 * C.eo(C.cl((t - T_POP) / 0.2)) if t >= T_POP else 0))
    m = mouse_pop(int(round(amt * 50)) * 2)
    mi = m.resize((int(m.width * k), int(m.height * k)), Image.LANCZOS)
    ex, ey = 520, 960
    sx = sy = 0
    if T_POP <= t < T_POP + 0.3:
        a = 12 * (1 - (t - T_POP) / 0.3); sx = a * (-1) ** f; sy = a * (-1) ** (f // 2)
    if t >= T_LEAP - 0.22: sx += 5 * (-1) ** f
    C._safe(c, mi, int(ex - EYE_M[0] * k + sx), int(ey - EYE_M[1] * k + sy))
    if t >= T_POP:                                          # surprise ticks round the head, poster style
        u = C.cl((t - T_POP) / 0.18); d = ImageDraw.Draw(c)
        hx = ex + (590 - EYE_M[0]) * k + sx; hy = ey + (120 - EYE_M[1]) * k + sy
        for a in (-118, -84, -50, -16):
            ar = math.radians(a); r0 = 150 * k; r1 = r0 + 60 * k * u
            d.line((hx + r0 * math.cos(ar), hy + r0 * math.sin(ar), hx + r1 * math.cos(ar), hy + r1 * math.sin(ar)),
                   fill=BROWN + (255,), width=14)
    return c

@functools.lru_cache(None)
def d_bg():                                             # a fast whip: the background smears, the mouse stays sharp
    b = b_bg(True).filter(ImageFilter.GaussianBlur(5))
    a = np.asarray(b).astype(np.float32)
    a = ndimage.uniform_filter1d(a, 61, axis=1)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

# --- D: the leap out of her hands, readable: crouch, spring, arc out to the left
def shot_d(t, f):
    c = d_bg().copy()
    u = (t - T_LEAP) / (T_CHASE - T_LEAP)
    S = S_B; ox, oy = SCR_B[0] - FOC_B[0] * S, SCR_B[1] - FOC_B[1] * S
    mx, my, ms = b_mouse_xy(S, ox, oy)
    cx0, cy0 = mx + 470 * ms, my + 250 * ms
    im = sized("mr_3", 2.05)
    e = C.ein(C.cl(u / 0.95), 1.6)
    x = cx0 - 1700 * e; y = cy0 - 330 * math.sin(math.pi * min(1, e * 1.2))
    if u < 0.95:
        if e > 0.08:
            for i, al in ((2, 0.14), (1, 0.26)):
                C._safe(c, C.fade(im, al), int(x - im.width / 2 + i * 130 * e), int(y - im.height / 2 + i * 25 * e))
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
    return 1.35 * (V * (u - U1) - (off(u) - (OFF_END - DEC)))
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
    if t < T_B: c = shot_a(t, f)
    elif t < T_C: c = shot_b(t, f)
    elif t < T_LEAP: c = shot_c(t, f)
    elif t < T_CHASE: c = shot_d(t, f)
    else: c = shot_chase(t, f)
    C.finish(c, f, grain=3.5, vig=0.16, weave=False).save(f"{out}/{f:05d}.png")

if __name__ == "__main__":
    out = sys.argv[3]
    if len(sys.argv) > 4:
        for tt in sys.argv[4].split(","): frame(int(round(float(tt) * FPS)), out)
    else:
        for f in range(int(sys.argv[1]), int(sys.argv[2])): frame(f, out)
