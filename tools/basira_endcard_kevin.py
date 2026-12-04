"""Basira end card for the Kevin short: the dot of the «لا» sign becomes the eye of the logo."""
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

S = os.path.dirname(os.path.abspath(__file__))
U = sys.argv[1]                      # uploads dir
OUT = os.path.join(S, "end")
os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1080, 1920, 24
CREAM = (241, 235, 223); INK = (24, 34, 46); RED = (180, 72, 42)
FB = os.path.join(S, "font/static/ReemKufi-Bold.ttf")
FM = os.path.join(S, "font/static/ReemKufi-Medium.ttf")
FR = os.path.join(S, "font/static/ReemKufi-Regular.ttf")

# ---------------------------------------------------------------- source plates
last = Image.open(os.path.join(S, "orig/01404.png")).convert("RGB")
bgsrc = np.asarray(Image.open(os.path.join(S, "orig/01420.png")).convert("RGB")).copy()
bgsrc[905:950, 605:650] = bgsrc[955:1000, 605:650]          # remove the small dot
BG = Image.fromarray(bgsrc)

diff = np.abs(np.asarray(last).astype(int) - bgsrc.astype(int)).sum(2)
m = Image.fromarray(((diff > 40) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(3))
m = m.filter(ImageFilter.GaussianBlur(1.2))
sign = last.convert("RGBA"); sign.putalpha(m)

RC, RR = (541, 915), 46                                     # the white ring under «لا»
o_np = np.asarray(last).astype(int)
yy0, xx0 = np.mgrid[0:H, 0:W]
dd = np.hypot(xx0 - RC[0], yy0 - RC[1])
ring_white = tuple(int(v) for v in o_np[(dd > 30) & (dd < 38) & (o_np.min(2) > 190)].mean(0))
sign_red = tuple(int(v) for v in o_np[(dd > 52) & (dd < 70) & (o_np[..., 0] > 140) & (o_np[..., 1] < 70)].mean(0))
SS = 4                                                   # supersampled clean ring sprite
ring_sprite = Image.new("RGBA", (2 * RR * SS, 2 * RR * SS), (0, 0, 0, 0))
rd = ImageDraw.Draw(ring_sprite); c0 = RR * SS
rd.ellipse((c0 - 43 * SS, c0 - 43 * SS, c0 + 43 * SS, c0 + 43 * SS), fill=ring_white + (255,))
rd.ellipse((c0 - 17 * SS, c0 - 17 * SS, c0 + 17 * SS, c0 + 17 * SS), fill=sign_red + (255,))
ring_sprite = ring_sprite.resize((2 * RR, 2 * RR), Image.LANCZOS)
hole = Image.new("RGBA", sign.size, (0, 0, 0, 0))
ImageDraw.Draw(hole).ellipse((RC[0] - 50, RC[1] - 40, RC[0] + 50, RC[1] + 51), fill=sign_red + (255,))
hole = hole.filter(ImageFilter.GaussianBlur(3))
sign_nohole = sign.copy(); sign_nohole.alpha_composite(hole)
sign_nohole.putalpha(m)
# split the label strip (top) from the sign (it falls separately)
label = sign_nohole.crop((0, 0, W, 450)); body = sign_nohole.copy()
ImageDraw.Draw(body).rectangle((0, 0, W, 450), fill=(0, 0, 0, 0))

# ---------------------------------------------------------------- logo pieces
src = np.asarray(Image.open(os.path.join(U, "16bcd90f-image.png")).convert("RGB")).astype(float)
lum = src.mean(2); a = np.clip((233 - lum) / (233 - 35), 0, 1)
a[1000:] = 0
mark = np.zeros(src.shape[:2] + (4,), np.uint8); mark[..., :3] = INK; mark[..., 3] = (a * 255).astype(np.uint8)
MARK = Image.fromarray(mark[655:965, 440:1160], "RGBA")       # origin (440,655) in source
SC = 600 / 704
MARK = MARK.resize((int(MARK.width * SC), int(MARK.height * SC)), Image.LANCZOS)
EYE = (540, 900)
MX = EYE[0] - (800 - 440) * SC; MY = EYE[1] - (1158 - 655) * SC    # mark top-left so the eye lines up
R_OUT, R_ST, R_PUP, R_HI = 110 * SC, 12 * SC, 56 * SC, 16 * SC
HI_OFF = (18 * SC, -18 * SC)

def text_img(s, font, size, color):
    f = ImageFont.truetype(font, size)
    d = ImageDraw.Draw(Image.new("RGB", (4, 4)))
    l, t, r, b = d.textbbox((0, 0), s, font=f, direction="rtl", language="ar")
    im = Image.new("RGBA", (r - l + 40, b - t + 40), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((20 - l, 20 - t), s, font=f, fill=color + (255,), direction="rtl", language="ar")
    return im

WORD = text_img("بصيرة", FB, 190, INK)
TAG = text_img("نرى ما وراء الحكاية", FM, 66, INK)
CATS = text_img("تاريخ  ·  علوم  ·  وثائقيات  ·  تأملات", FR, 50, RED)

# paper texture for the cream card
rng = np.random.default_rng(5)
def blurred_noise(sig, amp):
    n = Image.fromarray(((rng.standard_normal((H + 40, W + 40)) * 40) + 128).clip(0, 255).astype(np.uint8))
    n = np.asarray(n.filter(ImageFilter.GaussianBlur(sig))).astype(float) - 128
    return n / (np.abs(n).max() + 1e-6) * amp
TEX = blurred_noise(30, 7) + blurred_noise(1.5, 4)
yy, xx = np.mgrid[0:H, 0:W]
VIG = (1 - 0.22 * (((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2) ** 1.3)[..., None]

def cream(f):
    ox, oy = (f // 2 * 7) % 40, (f // 2 * 13) % 40
    arr = (np.array(CREAM, float)[None, None] + TEX[oy:oy + H, ox:ox + W][..., None]) * VIG
    return Image.fromarray(arr.clip(0, 255).astype(np.uint8)).convert("RGBA")

# ---------------------------------------------------------------- helpers
def ease(u): u = min(max(u, 0), 1); return 1 - (1 - u) ** 3
def seg(t, a, b): return min(max((t - a) / (b - a), 0), 1)
def pop(u):  # 0 -> overshoot -> settle
    if u <= 0: return 0
    if u >= 1: return 1
    return 1 + 0.18 * math.sin(u * math.pi * 1.6) * (1 - u) if u > 0.35 else u / 0.35 * 1.12
def jit(f, seed, px=1.6):
    r = np.random.default_rng(seed * 991 + f // 2); return r.normal(0, px), r.normal(0, px)

def paste_c(c, im, cx, cy, s=1.0, rot=0.0, sx=1.0, sy=1.0, alpha=1.0, shadow=0.0):
    if s <= 0.01 or alpha <= 0: return
    w, h = max(1, int(im.width * s * sx)), max(1, int(im.height * s * sy))
    im = im.resize((w, h), Image.LANCZOS)
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if alpha < 1: im.putalpha(im.getchannel("A").point(lambda v: int(v * alpha)))
    x, y = int(cx - im.width / 2), int(cy - im.height / 2)
    if shadow:
        sh = Image.new("RGBA", im.size, (40, 30, 20, 0))
        sh.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * shadow)))
        c.alpha_composite(sh, (x + 6, y + 9)) if x + 6 >= 0 and y + 9 >= 0 else None
    big = Image.new("RGBA", (W, H), (0, 0, 0, 0)); big.paste(im, (x, y), im); c.alpha_composite(big)

def eye(c, cx, cy, ring_r, stroke, color, pupil=0.0, hi=0.0):
    d = ImageDraw.Draw(c)
    d.ellipse((cx - ring_r, cy - ring_r, cx + ring_r, cy + ring_r), outline=color + (255,), width=max(1, int(round(stroke))))
    if pupil > 0:
        r = R_PUP * pupil; d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=RED + (255,))
    if hi > 0:
        r = R_HI * hi; hx, hy = cx + HI_OFF[0], cy + HI_OFF[1]
        d.ellipse((hx - r, hy - r, hx + r, hy + r), fill=CREAM + (255,))

# ---------------------------------------------------------------- timeline (seconds from the cut)
T_POP, T_FALL, T_BOUNCE, T_IRIS, T_MARK, T_PUP, T_WORD, T_TAG, T_CATS = 0.0, 0.17, 0.45, 0.80, 1.05, 1.42, 1.62, 2.0, 2.3
DUR = 4.2

def frame(f):
    t = (f // 2 * 2) / FPS                     # 12 fps stop-motion steps
    # --- dark world: sign falls, ring bounces
    c = BG.convert("RGBA")
    if t < T_IRIS + 0.45:
        uf = seg(t, T_FALL, T_FALL + 0.55)
        dy = 1400 * uf ** 2; rot = -14 * uf
        paste_c(c, body, W / 2, H / 2 + dy, rot=rot)
        paste_c(c, label, W / 2, 225 - 260 * ease(seg(t, T_FALL, T_FALL + 0.35)), alpha=1 - seg(t, T_POP, T_FALL + 0.1))
    # ring: pops forward, dips with the sign, bounces up and settles at the eye position (grows to logo size)
    up = seg(t, T_POP, T_FALL)
    base_s = 1 + 0.25 * ease(up)
    if t < T_FALL:
        rx, ry = RC
    elif t < T_BOUNCE:
        u = seg(t, T_FALL, T_BOUNCE); rx = RC[0]; ry = RC[1] + 170 * u ** 2
    else:
        u = seg(t, T_BOUNCE, T_IRIS); rx = RC[0] + (EYE[0] - RC[0]) * ease(u)
        ry = (RC[1] + 170) + (EYE[1] - RC[1] - 170) * ease(u) - 120 * math.sin(math.pi * u)
    # squash on bounce
    sq = 1.0
    if 0 <= t - T_BOUNCE < 0.09: sq = 0.75
    grow = seg(t, T_BOUNCE, T_IRIS)
    ring_r = 43 * base_s + (R_OUT - 43 * base_s) * ease(grow)
    # iris: cream opens from the ring
    ui = seg(t, T_IRIS, T_IRIS + 0.42)
    if ui > 0:
        cr = cream(f)
        rad = ease(ui) * 2300
        mm = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mm).ellipse((EYE[0] - rad, EYE[1] - rad, EYE[0] + rad, EYE[1] + rad), fill=255)
        c.paste(cr, (0, 0), mm)
    # ring colour: white sprite while dark, brick ring once on cream
    if ui <= 0:
        s = ring_r / 43
        paste_c(c, ring_sprite, rx, ry, s=s, sx=1 / sq ** 0.5, sy=sq)
    else:
        jx, jy = jit(f, 3, 0.8)
        eye(c, EYE[0] + jx, EYE[1] + jy, R_OUT - R_ST / 2, R_ST, RED,
            pupil=pop(seg(t, T_PUP, T_PUP + 0.3)), hi=pop(seg(t, T_PUP + 0.12, T_PUP + 0.35)))
    # mark drops in with clay squash
    if t >= T_MARK:
        u = seg(t, T_MARK, T_MARK + 0.25)
        my = -400 + (MY + MARK.height / 2 + 400) * (u ** 2)
        sx = sy = 1.0
        k = t - (T_MARK + 0.25)
        if 0 <= k < 0.09: sx, sy = 1.07, 0.86
        elif 0.09 <= k < 0.17: sx, sy = 0.97, 1.05
        jx, jy = jit(f, 7)
        cy = my + (MARK.height * (1 - sy) / 2 if u >= 1 else 0)
        paste_c(c, MARK, MX + MARK.width / 2 + jx, cy + jy, sx=sx, sy=sy, shadow=0.25)
    # wordmark, tagline, categories
    for im, t0, y, seed in ((WORD, T_WORD, 1185, 11), (TAG, T_TAG, 1335, 12), (CATS, T_CATS, 1425, 13)):
        if t >= t0:
            u = seg(t, t0, t0 + 0.25); s = pop(u)
            jx, jy = jit(f, seed, 1.0)
            paste_c(c, im, W / 2 + jx, y + jy + 30 * (1 - ease(u)), s=s, alpha=min(1, u * 3))
    # grain
    arr = np.asarray(c.convert("RGB")).astype(float)
    arr += np.random.default_rng(f).normal(0, 4, (H, W, 1))
    Image.fromarray(arr.clip(0, 255).astype(np.uint8)).save(os.path.join(OUT, f"{f:05d}.png"))

if __name__ == "__main__":
    a, b = int(sys.argv[2]), int(sys.argv[3])
    for f in range(a, min(b, int(DUR * FPS))):
        frame(f)
