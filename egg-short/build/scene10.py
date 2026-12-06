"""Scene 10, the logo (0:54-0:57, 3 s = 36 frames): «بصيرة..» and «نرى ما وراء الحكاية».

The last view of scene 9 (the sea of shells) goes out of focus and dark, then the name lands
as orange clay letters (the bird's colour), squashes and settles; the line under it is pressed
in after. The letters are modelled, not drawn flat: a height map from the blurred text, small
bumps and finger marks, lit from the top left, with a soft shadow on the background. Each
drawing gets new fine marks and a hair of shift (the "boil" of hand-moved clay).

  python3 build/scene10.py      # frames/scene10/00.png ...

Fonts (assets/fonts, SIL Open Font License): Aref Ruqaa Bold (the name), Amiri Bold (the line).
"""
import os, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import crops

F = crops.fdir('scene10'); FONTS = os.path.join(ROOT, 'assets', 'fonts')
NAME, LINE = 'بصيرة..', 'نرى ما وراء الحكاية'
ORANGE = (60, 150, 235)   # BGR, the bird
CREAM = (185, 218, 240)

# drawings: background (blur, dark), name (scale, angle, alpha), line (scale, alpha)
DRAW = [
    dict(bg=(0.0, 1.0)), dict(bg=(0.35, 0.75)), dict(bg=(0.7, 0.5)), dict(bg=(1.0, 0.32)),
    dict(bg=(1.0, 0.28), name=(0.88, -3.0)), dict(bg=(1.0, 0.28), name=(1.05, 1.0)),
    dict(bg=(1.0, 0.28), name=(0.98, -0.4)), dict(bg=(1.0, 0.28), name=(1.0, 0.0)),
    dict(bg=(1.0, 0.28), name=(1.0, 0.0), line=0.94), dict(bg=(1.0, 0.28), name=(1.0, 0.0), line=1.02),
] + [dict(bg=(1.0, 0.28), name=(1.0, 0.0), line=1.0)] * 8


def text_mask(txt, font, size, W, scale=4):
    ft = ImageFont.truetype(os.path.join(FONTS, font), size * scale, layout_engine=ImageFont.Layout.RAQM)
    im = Image.new('L', (W * scale, size * scale * 3), 0)
    ImageDraw.Draw(im).text((W * scale // 2, size * scale * 3 // 2), txt, font=ft, fill=255, anchor='mm', direction='rtl')
    m = np.asarray(im, np.float32) / 255
    ys = np.nonzero(m.max(1) > 0)[0]; m = m[max(0, ys[0] - 40 * scale):ys[-1] + 40 * scale]
    return cv2.resize(m, (m.shape[1] // scale, m.shape[0] // scale), interpolation=cv2.INTER_AREA)


def clay(mask, colour, rng, round_px):
    """shade a flat letter mask as soft clay: rounded edges, bumps, finger marks."""
    h, w = mask.shape
    height = cv2.GaussianBlur(mask, (0, 0), round_px)
    height = np.minimum(height, 0.55) / 0.55   # flat-ish tops, rounded sides
    bumps = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), round_px * 1.2)
    marks = cv2.GaussianBlur(rng.standard_normal((h, w)).astype(np.float32), (0, 0), 1.6)
    height = height * 6 + bumps * 1.6 + marks * 0.25
    gx = cv2.Sobel(height, cv2.CV_32F, 1, 0, ksize=5) / 32; gy = cv2.Sobel(height, cv2.CV_32F, 0, 1, ksize=5) / 32
    n = np.dstack([-gx, -gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    L = np.array([-0.5, -0.6, 0.62]); L /= np.linalg.norm(L)
    diff = np.clip((n * L).sum(2), 0, 1)
    hv = L + np.array([0, 0, 1.0]); hv /= np.linalg.norm(hv)
    spec = np.clip((n * hv).sum(2), 0, 1) ** 24 * 0.18
    col = np.array(colour, np.float32)[None, None] / 255
    out = col * (0.38 + 0.75 * diff[..., None]) + spec[..., None]
    return np.clip(out, 0, 1), mask


def place(bg, layer, m, cx, cy, s, ang, alpha=1.0, shadow=True):
    H, W = bg.shape[:2]; h, w = m.shape
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, s); M[0, 2] += cx - w / 2; M[1, 2] += cy - h / 2
    lw = cv2.warpAffine(layer, M, (W, H)); mw = cv2.warpAffine(m, M, (W, H)) * alpha
    if shadow:
        sh = cv2.GaussianBlur(np.roll(np.roll(mw, 14, 0), 10, 1), (0, 0), 12)
        bg = bg * (1 - 0.6 * sh[..., None])
    return lw * mw[..., None] + bg * (1 - mw[..., None])


def build():
    os.makedirs(F, exist_ok=True)
    last = cv2.imread(os.path.join(crops.fdir('scene9'), '35.png')).astype(np.float32) / 255
    H, W = last.shape[:2]
    name_m = text_mask(NAME, 'ArefRuqaa-Bold.ttf', 380, W)
    line_m = text_mask(LINE, 'Amiri-Bold.ttf', 104, W)
    warm = np.array([0.12, 0.14, 0.18], np.float32)   # BGR, a warm dark brown
    for i, d in enumerate(DRAW):
        rng = np.random.default_rng(100 + i)
        b, k = d['bg']
        fr = cv2.GaussianBlur(last, (0, 0), 0.1 + 28 * b) if b else last.copy()
        fr = fr * k + warm * (1 - k) * b
        jx, jy = rng.normal(0, 1.2, 2)
        if 'name' in d:
            s, ang = d['name']; lay, m = clay(name_m, ORANGE, rng, 9)
            fr = place(fr, lay, m, W / 2 + jx, H * 0.44 + jy, s, ang + rng.normal(0, 0.15))
        if 'line' in d:
            lay, m = clay(line_m, CREAM, rng, 3.5)
            fr = place(fr, lay, m, W / 2 + jx, H * 0.575 + jy, d['line'], rng.normal(0, 0.15))
        cv2.imwrite(os.path.join(F, f'{i:02d}.png'), (np.clip(fr, 0, 1) * 255).astype(np.uint8))
        print(f'move {i:02d}: ' + (', '.join(k for k in ('name', 'line') if k in d) or 'background'))


if __name__ == '__main__':
    build()
