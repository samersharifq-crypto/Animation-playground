"""Scene 10, the logo (0:54-0:57, 3 s = 36 frames): the channel's own logo, as it is.

The sea of shells (scene 9's last frame) goes soft and fades to the logo's cream. The ب lands
(a small squash), its eye opens, blinks once, the bird flies in from the top right and lands
on top of the ب, then the name with «نرى ما وراء الحكاية» and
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
    (1.0, 1.0, 1.0, 1.0), (1.0, 1.0, 1.0, 1.0), (1.0, 1.0, 1.0, 1.0),
]
HOLDS = [2] * 13 + [4, 4, 4, 10]   # 48 frames (4 s): the bird lands and stays a moment

# the bird flies in from the top right and lands on top of the ب (its flat bar, top at y 825 in the
# 1438 x 2576 frame): per drawing (sprite from crops/scene8, centre x, feet y, height px) or None
BAR_Y = 825
BIRD = [None] * 6 + [
    ('B06', 1390, 330, 150), ('B06', 1180, 500, 185), ('B05', 960, 650, 235), ('B05', 790, 770, 255),
    ('B04', 700, BAR_Y + 4, 250),                                  # touches down, wings still out
    ('B04', 698, BAR_Y + 6, 238),                                  # a little squash on landing
    ('B03', 700, BAR_Y + 4, 262), ('B03', 701, BAR_Y + 4, 262),     # settles, looks up
    ('B03', 699, BAR_Y + 4, 263), ('B01', 690, BAR_Y + 6, 268), ('B01', 690, BAR_Y + 6, 268),   # turns to us
]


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


_birds = {}

def bird_sprite(name):
    """the bird cut out of crops/scene8 (as scene 8 cuts it), green grass bits left out."""
    if name not in _birds:
        import scene8
        pl = crops.plan('scene8')
        sp, m = scene8.cut(os.path.join(crops.cdir('scene8'), name + '.jpg'), pl.get('boxes', {}).get(name + '.jpg'))
        hs = cv2.cvtColor(sp, cv2.COLOR_BGR2HSV).astype(int)
        m = m & ~((hs[..., 0] >= 35) & (hs[..., 0] <= 90) & (hs[..., 1] > 35)).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        ys = np.nonzero(m.any(1))[0]; xs = np.nonzero(m.any(0))[0]
        sp, m = sp[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1], m[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
        _birds[name] = (sp, cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.2))
    return _birds[name]


def put_bird(fr, spec):
    name, cx, fy, h = spec
    sp, m = bird_sprite(name)
    k = h / sp.shape[0]; w = max(1, int(sp.shape[1] * k)); hh = max(1, int(h))
    sp = cv2.resize(sp, (w, hh), interpolation=cv2.INTER_AREA); m = cv2.resize(m, (w, hh), interpolation=cv2.INTER_AREA)
    x0, y0 = int(cx - w / 2), int(fy - hh)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(fr.shape[1], x0 + w), min(fr.shape[0], y0 + hh)
    if X1 <= X0 or Y1 <= Y0: return fr
    a = m[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0, None]
    roi = fr[Y0:Y1, X0:X1].astype(np.float32)
    fr[Y0:Y1, X0:X1] = (roi * (1 - a) + sp[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] * a).astype(np.uint8)
    return fr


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
        if BIRD[i] is not None:
            fr = put_bird(fr, BIRD[i])
        cv2.imwrite(os.path.join(F, f'{i:02d}.png'), fr)
    print(f'{len(DRAW)} drawings in frames/scene10; holds {HOLDS} = {sum(HOLDS)} frames')


if __name__ == '__main__':
    build()
