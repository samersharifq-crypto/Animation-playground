"""Scene 10, the logo (0:54-0:57, 3 s = 36 frames): the channel's own logo, as it is.

The sea of shells (scene 9's last frame) goes soft and fades to the logo's cream. The ب lands
(a small squash), its eye opens, blinks once, then the name with «نرى ما وراء الحكاية» and
«تاريخ • علوم • وثائقيات • تأملات» lands under it. Drawings on twos like the rest of the film.

  python3 build/scene10.py      # frames/scene10/00.png ...

Logo files (from the channel owner): assets/logo/icon_source.png (the ب with the eye, 1600 px
square) and assets/logo/banner_source.png (5120 x 2880; the name block is cut from it). Both sit
on the same cream, so every piece is laid with "darken" (np.minimum) on a cream frame: no
cutting out needed.
"""
import os, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import crops

F = crops.fdir('scene10'); LOGO = os.path.join(ROOT, 'assets', 'logo')
ICON_BOX = (440, 650, 1160, 1280)        # icon_source.png: the ب and its eye
EYE = (800, 1158, 120)                   # icon_source.png: eye centre and radius (with its ring)
EYE_TOP = 1030                           # icon_source.png: everything below this row is the eye
NAME_BOX = (1815, 1110, 2620, 1790)      # banner_source.png: name, line and the four subjects

# per drawing: fade (0 = scene 9, 1 = cream), icon (scale) or None, eye (open 0..1) or None, name (scale) or None
DRAW = [
    (0.35, None, None, None), (0.7, None, None, None), (1.0, None, None, None),
    (1.0, 0.92, None, None), (1.0, 1.04, None, None), (1.0, 1.0, None, None),
    (1.0, 1.0, 0.15, None), (1.0, 1.0, 1.0, None), (1.0, 1.0, 1.0, None),
    (1.0, 1.0, 0.1, None), (1.0, 1.0, 1.0, None),
    (1.0, 1.0, 1.0, 0.96), (1.0, 1.0, 1.0, 1.0), (1.0, 1.0, 1.0, 1.0),
]
HOLDS = [2] * 13 + [10]   # 36 frames


def pieces():
    ic = cv2.imread(os.path.join(LOGO, 'icon_source.png')); bn = cv2.imread(os.path.join(LOGO, 'banner_source.png'))
    bg = ic[5, 5].astype(np.uint8)
    x0, y0, x1, y1 = ICON_BOX; icon = ic[y0:y1, x0:x1].copy()
    ex, ey, er = EYE[0] - x0, EYE[1] - y0, EYE[2]
    body = icon.copy(); body[EYE_TOP - y0:] = bg
    x0, y0, x1, y1 = NAME_BOX; name = bn[y0:y1, x0:x1].copy()
    return bg, icon, body, (ex, ey, er), name


def eye_state(icon, body, eye, bg, k):
    """the icon with its eye open k (1 = open, small = shut: squashed to a line); None = no eye."""
    if k is None: return body
    if k >= 1: return icon
    ex, ey, er = eye; out = icon.copy()
    p = icon[ey - er:ey + er, ex - er:ex + er]
    h = max(2, int(2 * er * k)); sq = cv2.resize(p, (2 * er, h), interpolation=cv2.INTER_AREA)
    out[ey - er:ey + er, ex - er:ex + er] = bg; out[ey - h // 2:ey - h // 2 + h, ex - er:ex + er] = sq
    return out


def lay(frame, img, cx, cy, width, s, bg):
    """darken-lay img (on cream) centred at (cx, cy), width px wide, scaled by s (the squash)."""
    k = width / img.shape[1] * s; h, w = img.shape[:2]
    M = np.float32([[k, 0, cx - w * k / 2], [0, k * (1 / s if s > 1 else 1), cy - h * k / 2]])   # a landing squash: wider, not taller
    lw = cv2.warpAffine(img, M, (frame.shape[1], frame.shape[0]), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC,
                        borderMode=cv2.BORDER_CONSTANT, borderValue=[int(v) for v in bg])
    return np.minimum(frame, lw)


def build():
    os.makedirs(F, exist_ok=True)
    for f in os.listdir(F):
        if f.endswith('.png'): os.remove(os.path.join(F, f))
    last = cv2.imread(os.path.join(crops.fdir('scene9'), '35.png'))
    H, W = last.shape[:2]
    bg, icon, body, eye, name = pieces()
    cream = np.empty_like(last); cream[:] = bg
    for i, (fade, si, ek, sn) in enumerate(DRAW):
        soft = cv2.GaussianBlur(last, (0, 0), 1 + 30 * fade)
        fr = (soft * (1 - fade) + cream.astype(np.float32) * fade).astype(np.uint8)
        if si is not None:
            fr = lay(fr, eye_state(icon, body, eye, bg, ek), W / 2, H * 0.36, W * 0.40, si, bg)
        if sn is not None:
            fr = lay(fr, name, W / 2, H * 0.62, W * 0.62, sn, bg)
        cv2.imwrite(os.path.join(F, f'{i:02d}.png'), fr)
    print(f'{len(DRAW)} drawings in frames/scene10; holds {HOLDS} = {sum(HOLDS)} frames')


if __name__ == '__main__':
    build()
