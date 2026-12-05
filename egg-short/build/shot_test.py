"""Test shot: sky-blue egg walks to the edge, peeks, heart eyes, jumps. Hero flinches.
Built frame by frame at 12 fps, claymation replacement style."""
import math, random, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
A = os.path.join(HERE, '..', 'assets')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'frames')
os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1080, 1920, 12
S = 2  # puppet supersampling
random.seed(7); np.random.seed(7)

BG = Image.open(os.path.join(A, 'C2_clifftop.jpg')).convert('RGB').resize((W, H), Image.LANCZOS)
bga = np.asarray(BG).astype(float)
lum = bga.mean(2)
yy, xx = np.mgrid[0:H, 0:W]
# foreground lip of the cliff that hides a falling egg
# the void = dark region connected to a point inside it; everything below its lower
# boundary (per column) is the cliff lip in front of the void
dark = ndi.binary_opening(lum < 38, iterations=3)
lab, _ = ndi.label(dark)
void = lab == lab[1150, 960]
occ = np.zeros_like(void)
for x in range(W):
    ys = np.where(void[:, x])[0]
    if len(ys): occ[ys.max() + 1:, x] = True
    elif x > 760: occ[1340:, x] = True
occ = ndi.binary_closing(occ, iterations=4)
OCC = Image.fromarray((ndi.gaussian_filter(occ.astype(float), 2) * 255).astype(np.uint8))

# warm glow from below the edge
gx, gy = 1010, 1180
d = np.sqrt((xx - gx) ** 2 + ((yy - gy) * 1.3) ** 2)
g = np.clip(1 - d / 760, 0, 1) ** 2.2
GLOW = np.dstack([g * 255, g * 120, g * 105]) / 255.0
GLOW2 = np.dstack([g ** 2 * 255, g ** 2 * 190, g ** 2 * 90]) / 255.0  # gold core

def clay(mask, color, s=3.0, noise=0.05):
    """mask: float HxW 0..1 -> RGBA image with clay shading."""
    b = ndi.gaussian_filter(mask, s)
    light = ndi.shift(b, (s, s), order=1) - ndi.shift(b, (-s, -s), order=1)
    n = ndi.gaussian_filter(np.random.rand(*mask.shape), 0.8) - 0.5
    v = 0.86 + 0.9 * light + 0.18 * (b - 0.5) + noise * n * 2
    rgb = np.clip(np.array(color)[None, None, :] / 255.0 * v[..., None], 0, 1)
    return np.dstack([rgb, np.clip(mask, 0, 1)])

def over(dst, src, x, y):
    """alpha-composite float RGBA src onto float RGBA dst at x,y."""
    h, w = src.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return
    s = src[y0 - y:y1 - y, x0 - x:x1 - x]
    dd = dst[y0:y1, x0:x1]
    a = s[..., 3:4]
    dd[..., :3] = s[..., :3] * a + dd[..., :3] * (1 - a)
    dd[..., 3:4] = a + dd[..., 3:4] * (1 - a)

def shape_mask(size, draw_fn, ss=4):
    w, h = size
    im = Image.new('L', (w * ss, h * ss), 0)
    draw_fn(ImageDraw.Draw(im), ss)
    return np.asarray(im.resize((w, h), Image.LANCZOS)).astype(float) / 255

def heart_pts(cx, cy, r, ss):
    pts = []
    for i in range(80):
        t = 2 * math.pi * i / 80
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append(((cx + x * r / 16) * ss, (cy + y * r / 16) * ss))
    return pts

def eye(r, look=(0, 0), mode='open', heart=1.0, wide=1.0):
    """one clay eye as float RGBA, centred in a (4r x 4r) tile."""
    T = int(4 * r); c = T / 2
    tile = np.zeros((T, T, 4))
    if mode == 'closed':
        m = shape_mask((T, T), lambda d, ss: d.line([((c - r) * ss, c * ss), (c * ss, (c + 0.25 * r) * ss), ((c + r) * ss, c * ss)], fill=255, width=int(0.28 * r * ss), joint='curve'))
        over(tile, clay(m, (45, 35, 35), 1.5), 0, 0); return tile
    rr = r * wide
    m = shape_mask((T, T), lambda d, ss: d.ellipse([(c - rr) * ss, (c - rr * 1.08) * ss, (c + rr) * ss, (c + rr * 1.08) * ss], fill=255))
    over(tile, clay(m, (246, 243, 236), r * 0.18, 0.03), 0, 0)
    px, py = c + look[0] * 0.42 * rr, c + look[1] * 0.42 * rr
    if mode == 'heart':
        hr = r * 0.95 * heart
        m = shape_mask((T, T), lambda d, ss: d.polygon(heart_pts(px, py + hr * 0.05, hr, ss), fill=255))
        over(tile, clay(m, (214, 28, 52), r * 0.12, 0.04), 0, 0)
        hl = shape_mask((T, T), lambda d, ss: d.ellipse([(px - hr * 0.55) * ss, (py - hr * 0.55) * ss, (px - hr * 0.3) * ss, (py - hr * 0.3) * ss], fill=255))
    else:
        pr = r * (0.48 if wide <= 1 else 0.34)
        m = shape_mask((T, T), lambda d, ss: d.ellipse([(px - pr) * ss, (py - pr) * ss, (px + pr) * ss, (py + pr) * ss], fill=255))
        over(tile, clay(m, (28, 24, 26), r * 0.1, 0.03), 0, 0)
        hl = shape_mask((T, T), lambda d, ss: d.ellipse([(px - pr * 0.55) * ss, (py - pr * 0.65) * ss, (px - pr * 0.15) * ss, (py - pr * 0.25) * ss], fill=255))
    tile[..., :3] = tile[..., :3] * (1 - hl[..., None] * 0.9) + hl[..., None] * 0.9
    return tile

LEG = (226, 196, 150)

def legs_layer(size, hips, feet, thick):
    w, h = size
    def dr(d, ss):
        for (hx, hy), (fx, fy) in zip(hips, feet):
            d.line([(hx * ss, hy * ss), (fx * ss, fy * ss)], fill=255, width=int(thick * ss))
            d.ellipse([(hx - thick / 2) * ss, (hy - thick / 2) * ss, (hx + thick / 2) * ss, (hy + thick / 2) * ss], fill=255)
            d.ellipse([(fx - thick * 1.05) * ss, (fy - thick * 0.62) * ss, (fx + thick * 1.05) * ss, (fy + thick * 0.38) * ss], fill=255)
    m = shape_mask(size, dr, ss=2)
    return clay(m, LEG, thick * 0.25, 0.05)

EGGS = {
    'blue': Image.open(os.path.join(A, 'X4_skyblue_cut.png')).convert('RGBA'),
    'hero': Image.open(os.path.join(A, 'X1_hero_cut.png')).convert('RGBA'),
}

def puppet(name, eh, eyes='open', look=(0, 0), heart=1.0, wide=1.0, step=0, dirn=1, sweat=None):
    """Build the puppet at S x scale on a square canvas whose centre is the feet anchor."""
    eh2 = int(eh * S)
    src = EGGS[name]
    ew2 = int(src.width * eh2 / src.height)
    body = np.asarray(src.resize((ew2, eh2), Image.LANCZOS)).astype(float) / 255
    L = int(0.2 * eh2)
    R = eh2 + L + int(0.25 * eh2)
    C = np.zeros((2 * R, 2 * R, 4))
    cx, base = R, R  # feet on the anchor
    ebot = base - L
    hipy = ebot - 0.05 * eh2
    thick = 0.075 * ew2 + 0.03 * eh2
    hips = [(cx - 0.17 * ew2, hipy), (cx + 0.17 * ew2, hipy)]
    # step: 0 stand, 1 left leg up, 2 passing, 3 right leg up
    lift, fwd = 0.09 * eh2, 0.07 * ew2 * dirn
    feet = [(cx - 0.2 * ew2, base - thick * 0.4), (cx + 0.2 * ew2, base - thick * 0.4)]
    if step == 1: feet[0] = (feet[0][0] + fwd, feet[0][1] - lift)
    if step == 3: feet[1] = (feet[1][0] + fwd, feet[1][1] - lift)
    if step == 2: feet = [(feet[0][0] + fwd * 0.3, feet[0][1] - lift * 0.3), (feet[1][0] - fwd * 0.2, feet[1][1])]
    over(C, legs_layer((2 * R, 2 * R), hips, feet, thick), 0, 0)
    over(C, body, int(cx - ew2 / 2), int(ebot - eh2))
    r = 0.105 * ew2 + 0.02 * eh2
    ey = ebot - eh2 * 0.6
    shiftx = look[0] * 0.05 * ew2
    for sx in (-1, 1):
        t = eye(r, look, eyes, heart, wide)
        over(C, t, int(cx + sx * 0.19 * ew2 + shiftx - t.shape[1] / 2), int(ey - t.shape[0] / 2))
    if sweat is not None:  # sweat drop slides down the side, 0..1
        sxp, syp = cx + 0.38 * ew2, ebot - eh2 * (0.85 - 0.35 * sweat)
        sr = 0.05 * ew2
        m = shape_mask((2 * R, 2 * R), lambda d, ss: (d.ellipse([(sxp - sr) * ss, (syp - sr) * ss, (sxp + sr) * ss, (syp + sr) * ss], fill=255),
                                                    d.polygon([((sxp - sr * 0.95) * ss, (syp - sr * 0.2) * ss), ((sxp + sr * 0.95) * ss, (syp - sr * 0.2) * ss), (sxp * ss, (syp - sr * 2.4) * ss)], fill=255)), ss=1)
        dr = clay(m, (190, 228, 245), sr * 0.3, 0.02); dr[..., 3] *= 0.9
        over(C, dr, 0, 0)
    return C

def place(frame, P, x, y, sx=1, sy=1, ang=0, dark=0.0):
    """scale (from S), rotate about anchor (clockwise deg), paste so anchor lands on x,y."""
    im = Image.fromarray((np.clip(P, 0, 1) * 255).astype(np.uint8), 'RGBA')
    n = P.shape[0]
    w, h = max(2, int(n * sx / S)), max(2, int(n * sy / S))
    im = im.resize((w, h), Image.LANCZOS)
    # anchor: centre x, centre y (scaled) -> pad to keep centre
    side = int(max(w, h) * 1.5)
    can = Image.new('RGBA', (side, side), (0, 0, 0, 0))
    can.paste(im, (side // 2 - w // 2, side // 2 - h // 2))
    can = can.rotate(-ang, resample=Image.BICUBIC, center=(side / 2, side / 2)).filter(ImageFilter.GaussianBlur(0.7))
    p = np.asarray(can).astype(float) / 255
    # match the set lighting: slightly warmer/dimmer, darker toward the ground
    gy_ = np.linspace(0, 1, side)[:, None, None]
    p[..., :3] *= np.array([0.93, 0.92, 0.88]) * (1.02 - 0.16 * np.clip((gy_ - 0.25) / 0.3, 0, 1))
    if dark: p[..., :3] *= (1 - dark)
    over(frame, p, int(x - side / 2), int(y - side / 2))

def shadow(frame, x, y, w, strength=0.45):
    if strength <= 0: return
    h = w * 0.16
    m = shape_mask((W, H), lambda d, ss: d.ellipse([(x - w / 2) * ss, (y - h / 2) * ss, (x + w / 2) * ss, (y + h / 2) * ss], fill=255), ss=1)
    m = np.clip(ndi.gaussian_filter(m, 6) * strength * 1.3, 0, 0.7)
    frame[..., :3] *= (1 - m[..., None])

def ease(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t

# ---------------- timeline ----------------
N = 132
BLUE_H, HERO_H = 285, 300
bx0, by0, bx1, by1 = 470, 1342, 790, 1328
hx, hy = 255, 1440

for f in range(N):
    rnd = random.Random(f * 31 + 5)
    j = lambda a: rnd.uniform(-a, a)
    # background with set-jitter and light flicker
    ox, oy = rnd.randint(-1, 1), rnd.randint(-1, 1)
    bgj = np.roll(np.roll(bga, oy, 0), ox, 1) / 255.0
    flick = 1 + j(0.015)
    frame = np.dstack([bgj * flick, np.ones((H, W))])

    # ---- glow level ----
    if f < 42: glow = 0.18 + 0.03 * math.sin(f * 0.7)
    elif f < 54: glow = lerp(0.2, 0.42, ease((f - 42) / 12))
    elif f < 78: glow = 0.45 + 0.12 * (1 if (f // 3) % 2 == 0 else 0)
    elif f < 92: glow = lerp(0.6, 0.85, ease((f - 78) / 8)) if f < 86 else lerp(0.85, 0.3, ease((f - 86) / 6))
    else: glow = 0.26 + 0.04 * math.sin(f * 0.9)
    glow += j(0.02)

    # ---- hero state ----
    h_look = (0.5, 0.15)
    h_eyes, h_wide, h_sx, h_sy, h_x, h_step, h_sweat = 'open', 1.0, 1, 1, hx, 0, None
    if f in (20, 21): h_eyes = 'closed'
    if f >= 12 and f < 42:  # follows the walker
        t = (f - 12) / 30; h_look = (lerp(0.4, 0.85, t), 0.1)
    if f >= 42: h_look = (0.95, 0.25)
    if f >= 60: h_wide = 1.15
    if 78 <= f < 92: h_look = (0.95, lerp(0.0, 0.7, (f - 78) / 13))
    if f >= 92:
        t = f - 92
        h_wide = 1.22; h_look = (0.9, 0.6) if t < 10 else (0.6, 0.2)
        if t < 3: h_sx, h_sy = 1.08, 0.9  # flinch squash
        elif t < 5: h_sx, h_sy = 0.95, 1.06
        # two steps back
        if 12 <= t < 24:
            k = (t - 12) // 3
            h_step = [3, 2, 1, 2][k % 4]
            h_x = hx - 18 * ((t - 12) / 3)
        elif t >= 24: h_x = hx - 72
        if 6 <= t < 9 or 28 <= t < 30: h_eyes = 'closed' if t in (7, 29) else h_eyes
        h_sweat = min(1, max(0, (t - 4) / 30)) if t >= 4 else None
    # heartbeat pulse from f>=60
    hb = 0
    if f >= 60:
        period = 8 if f < 92 else 5
        ph = (f - 60) % period
        hb = 1 if ph == 0 else (0.5 if ph == 2 else 0)
    trem = 2.2 if f >= 92 else (1.0 if f >= 60 else 0)
    shadow(frame, h_x, hy - 4, HERO_H * 0.82)
    HP = puppet('hero', HERO_H, h_eyes, h_look, wide=h_wide, step=h_step, dirn=-1,
                sweat=h_sweat)
    place(frame, HP, h_x + j(1.2) + j(trem), hy + j(0.8),
          h_sx * (1 + 0.035 * hb) + j(0.006), h_sy * (1 + 0.02 * hb) + j(0.006), j(0.6) + j(trem * 0.4))

    # ---- blue egg ----
    b_eyes, b_look, b_heart, b_step = 'open', (0.0, 0.1), 1.0, 0
    bx, by, bsx, bsy, bang, behind, bdark, bshadow = bx0, by0, 1, 1, 0, False, 0, 0.45
    visible = True
    if f < 12:
        b_look = (0.6, 0.2) if f < 6 else (0.9, 0.3)
        if f in (8, 9): b_eyes = 'closed'
    elif f < 42:  # walk, 4 frames per step
        t = (f - 12) / 30
        stepi = (f - 12) // 2
        b_step = [1, 2, 3, 2][stepi % 4]
        bx = lerp(bx0, bx1, (f - 12 + 1) / 30); by = lerp(by0, by1, t)
        if b_step == 2: by -= 7; bsy, bsx = 1.03, 0.98
        else: bsy, bsx = 0.97, 1.02
        bang = 3 if b_step == 1 else (-3 if b_step == 3 else 0)
        b_look = (0.85, 0.1)
    elif f < 54:  # peek over the edge
        bx, by = bx1, by1
        t = ease((f - 42) / 6)
        bang = 10 * t
        b_look = (lerp(0.85, 1.0, t), lerp(0.1, 0.9, t))
        if f >= 50: bang = 12 + j(1)
    elif f < 72:  # heart eyes pulse
        bx, by = bx1, by1
        bang = 11 + j(1)
        b_eyes = 'heart'
        b_look = (0.6, 0.6)
        ph = (f - 54) % 3
        b_heart = [0.6, 1.0, 1.25][ph] if f < 57 else [0.95, 1.3, 1.1][ph]
        if f >= 66: bsy = 1.0 + 0.04 * (f % 2)
    elif f < 78:  # anticipation squash
        bx, by = bx1 - 6, by1
        t = (f - 72) / 5
        b_eyes, b_look, b_heart = 'heart', (0.7, 0.5), 1.2 + 0.1 * (f % 2)
        bsx, bsy = lerp(1, 1.14, t), lerp(1, 0.82, t)
        bang = lerp(11, -6, t)
    elif f < 92:  # jump off: arc and fall
        t = (f - 78)
        b_eyes, b_look, b_heart = 'heart', (0.7, 0.8), 1.25
        bshadow = max(0, 0.45 - 0.15 * t)
        vx, vy0, gr = 9, -28, 10.0
        bx = bx1 + vx * t
        by = by1 + vy0 * t + 0.5 * gr * t * t
        bang = 14 * t
        bsx, bsy = (0.9, 1.15) if t < 3 else (1, 1)
        behind = bx > 850
        bdark = min(0.75, max(0, (by - by1) / 420))
        visible = by < 1640
    else:
        visible = False
    if visible:
        shadow(frame, bx, by - 3, BLUE_H * 0.72, bshadow if not behind else 0)
        BP = puppet('blue', BLUE_H, b_eyes, b_look, heart=b_heart, step=b_step, dirn=1)
        place(frame, BP, bx + j(1.2), by + j(0.8), bsx + j(0.006), bsy + j(0.006), bang + j(0.6), dark=bdark)
        if behind:  # cliff lip in front of the falling egg
            o = np.asarray(OCC).astype(float)[..., None] / 255
            o = np.roll(np.roll(o, oy, 0), ox, 1)
            frame[..., :3] = bgj * flick * o + frame[..., :3] * (1 - o)

    # ---- light: glow from below (screen), vignette, grain ----
    rgb = frame[..., :3]
    gl = GLOW * glow + GLOW2 * glow * 0.6
    rgb = 1 - (1 - rgb) * (1 - np.clip(gl, 0, 1))
    vig = 1 - 0.28 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2)
    rgb = rgb * vig[..., None]
    rgb += (np.random.rand(H, W, 1) - 0.5) * 0.025
    Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).save(os.path.join(OUT, f'f{f:04d}.png'))
    print(f, end=' ', flush=True)
print('done')
