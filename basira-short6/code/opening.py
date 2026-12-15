# Short 6 v3 opening: injection -> eyes pop -> leap -> chase (white 2D side view)
import sys, math, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import chase as K
C = K.C; W, H, FPS = K.W, K.H, K.FPS; INK = K.INK; FLOOR = K.FLOOR
BG = (251, 250, 247, 255); GOLD = (240, 186, 58)
T_ZOOM, T_CLOSE, T_POP, T_CROUCH, T_LEAP, T_CHASE = 0.15, 1.15, 1.45, 2.15, 2.35, 2.62
DUR = 8.0

def ease_back(u, s=1.9):
    u = K.C.cl(u); return 1 + (s + 1) * (u - 1) ** 3 + s * (u - 1) ** 2

def zoom(c, k, fx, fy, tx, ty):
    """scale canvas by k around focal (fx,fy) and place the focal at (tx,ty)"""
    if k == 1 and fx == tx and fy == ty: return c
    cw, ch = W / k, H / k
    x0 = fx - tx / k; y0 = fy - ty / k
    return c.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BICUBIC, fillcolor=BG)

def star(c, cx, cy, r, rot=0):
    d = ImageDraw.Draw(c); pts = []
    for i in range(16):
        rr = r if i % 2 == 0 else r * 0.42; a = rot + i * math.pi / 8
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=GOLD + (255,), outline=INK + (255,), width=max(2, int(r / 14)))

# ---------------- beat 1: injection, slow push-in to the mouse
INJ_H = 1260
@functools.lru_cache(None)
def INJ():
    return Image.open(K.CUT + "inj_0.png").convert("RGBA")
def injection(t, f):
    src = INJ(); s0 = INJ_H / src.height
    u = K.C.eio((t - T_ZOOM) / (T_CLOSE - T_ZOOM))
    k = 1 + 1.7 * u ** 1.5
    mxs, mys = 120, 530                               # mouse in her hands (source px)
    x0 = W / 2 - src.width * s0 / 2 + 10; y0 = FLOOR + 50 - src.height * s0
    mx, my = x0 + mxs * s0, y0 + mys * s0             # mouse at k=1 (screen)
    tx = mx + (W / 2 - mx) * u; ty = my + (H * 0.5 - my) * u
    if 0.84 <= t < 0.96: tx += 9 * (-1) ** f; ty += 6 * (-1) ** (f // 2)
    S = s0 * k                                        # screen px per source px
    ox, oy = tx - mxs * S, ty - mys * S               # screen pos of source (0,0)
    c = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(c)
    fy = ty + (FLOOR + 50 - my) * k
    if fy < H: d.rectangle((0, fy, W, H), fill=(241, 240, 236, 255))
    sh = K.shadow(int(src.width * S * 0.8))
    if sh.width < 4000: C._safe(c, sh, int(ox + src.width * S / 2 - sh.width / 2), int(fy - 28))
    lay = src.transform((W, H), Image.AFFINE, (1 / S, 0, -ox / S, 0, 1 / S, -oy / S), Image.BICUBIC)
    c.alpha_composite(lay)
    nx, ny = ox + 232 * S, oy + 522 * S               # needle tip
    if 0.82 <= t < 1.12:
        v = (t - 0.82) / 0.3
        star(c, nx, ny, 45 * k * ease_back(min(1, v * 2.2)) * (1 - 0.5 * max(0, v - 0.5) * 2), rot=t * 3)
    return c

# ---------------- beat 2: close-up, eyes pop
EYES = {"mex_1": ((166, 128, 23, 27, 1.0), (97, 123, 12, 25, 0.75)),
        "mex_2": ((147, 122, 20, 25, 1.0), (85, 112, 8, 18, 0.6)),
        "mex_3": ((137, 97, 20, 22, 1.0),)}
def big_eyes(name, k):
    im = Image.open(K.CUT + name + ".png").convert("RGBA")
    d = ImageDraw.Draw(im)
    for cx, cy, rx, ry, ps in EYES[name][::-1]:
        RX, RY = rx * k, ry * k
        d.ellipse((cx - RX, cy - RY, cx + RX, cy + RY), fill=(255, 255, 255, 255), outline=(20, 20, 24, 255), width=5)
        pr = 7.5 * ps * (0.8 + 0.2 * k); px = cx - RX * 0.18
        d.ellipse((px - pr, cy - pr, px + pr, cy + pr), fill=(14, 14, 16, 255))
        d.ellipse((px - pr * 0.35 - 2, cy - pr * 0.6, px - pr * 0.35 + 2, cy - pr * 0.6 + 4), fill=(255, 255, 255, 255))
    return im

@functools.lru_cache(None)
def eyes_img(name, k100, w):
    im = big_eyes(name, k100 / 100); s = w / im.width
    return im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)

def emanata(c, cx, cy, u):
    d = ImageDraw.Draw(c)
    for a in (-2.4, -2.0, -1.6, -1.2):
        r0 = 300 + 40 * u; r1 = r0 + 70 * K.C.eo(u * 3)
        d.line((cx + r0 * math.cos(a), cy + r0 * math.sin(a), cx + r1 * math.cos(a), cy + r1 * math.sin(a)), fill=INK + (255,), width=9)

CW = 860
def closeup(t, f):
    c = Image.new("RGBA", (W, H), BG)
    cx, base = W / 2 + 30, 1300
    if t < T_POP:
        im = K.P("mex_0", w=CW); lift = 4 * math.sin(t * 9)
        put = (cx, base - lift)
    elif t < T_CROUCH:
        u = (t - T_POP) / 0.28
        k = 1 + 0.95 * ease_back(u, 2.4)
        im = eyes_img("mex_1", int(round(k * 20)) * 5, int(CW * 523 / 518))
        jump = 70 * math.sin(math.pi * K.C.cl((t - T_POP) / 0.22))
        put = (cx, base - jump)
        emanata(c, cx - 170, base - im.height + 120, K.C.cl((t - T_POP) / 0.5))
    elif t < T_LEAP:
        im = eyes_img("mex_2", 190, CW + 40)
        put = (cx + 8 * (-1) ** f, base + 10)
    else:
        u = K.C.ein((t - T_LEAP) / (T_CHASE - T_LEAP), 2)
        im = eyes_img("mex_3", 185, CW + 60)
        put = (cx - 1500 * u, base - 160 * math.sin(math.pi * min(1, u * 1.3)))
        d = ImageDraw.Draw(c)
        for i, yy in enumerate((-60, 0, 60, 120)):
            x1 = put[0] + im.width / 2 + 40; L = 200 + 160 * u
            d.line((x1, put[1] - im.height / 2 + yy, x1 + L, put[1] - im.height / 2 + yy), fill=(160, 158, 152, 255), width=7)
    sh = K.shadow(int(im.width * 0.6)); C._safe(c, sh, int(put[0] - sh.width / 2), int(base - 24))
    C._safe(c, im, int(put[0] - im.width / 2), int(put[1] - im.height))
    return c

# ---------------- beat 3: the chase (from chase.py), world speeds up, scientists run in from the right
def chase(t, f):
    u = t - T_CHASE
    off = K.V * (u - 0.35 + 0.35 * math.exp(-u / 0.35))
    c = Image.new("RGBA", (W, H), BG)
    K.world(c, u, off)
    enter = 900 * (1 - K.C.eo(u / 0.9))
    sub = Image.new("RGBA", (W + 900, H), (0, 0, 0, 0))
    K.scientists(sub, f, u)
    C._safe(c, sub.crop((0, 0, W, H)) if enter < 1 else sub.crop((0, 0, W, H)).transform((W, H), Image.AFFINE, (1, 0, -enter, 0, 1, 0)), 0, 0)
    K.mouse(c, f, u)
    K.title(c, u - 0.05)
    return c

def frame(f, out):
    t = f / FPS
    c = injection(t, f) if t < T_CLOSE else closeup(t, f) if t < T_CHASE else chase(t, f)
    arr = np.asarray(c.convert("RGB")).astype(np.float32)
    arr += np.random.default_rng(f).normal(0, 3.0, (H, W, 1))
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(f"{out}/{f:05d}.png")

if __name__ == "__main__":
    a, b, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    for f in range(a, b): frame(f, out)
