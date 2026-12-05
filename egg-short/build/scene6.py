"""Scene 6, the hero alone: she walks to the rim, puts a leg over the drop, half a heart
flickers in her eyes, she pulls back, sits and closes her eyes.

Gemini redraws the frame whenever an egg moves far, so every move is cut-and-lay
(leave.py): the hero is cut out of Gemini's picture (GrabCut seeded with her colour) and
laid on the plate, which is the master (00) with her taken out. The walk uses only three
pictures (turn, step, step), laid again and again along the path, like a puppet walk cycle.

  python3 build/scene6.py prep     # crops/scene6/E_in.png and R_in.png (her at the rim, from 07)
  python3 build/scene6.py          # frames/scene6/01.png ... 16.png from what has come

Settings: crops/scene6/plan.json, "hero" (her colour, the plate) and "path" (per move: src,
cx, by, h). A move whose picture has not come yet uses the last picture that did, so the
whole scene can be timed and previewed early.
"""
import os, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import crops, leave

SCENE = 'scene6'
C, F = crops.cdir(SCENE), crops.fdir(SCENE)


def plate(pl, base):
    """00 with the hero taken out: Gemini's empty picture when it is there, else the ground
    fill_dx px to the right, blended in (Poisson)."""
    hs = pl['hero']
    hole = hero_hole(hs, base.shape)
    if os.path.exists(os.path.join(C, hs['gone'])):
        return leave.empty_plate(SCENE, 'E', base, hole, hs['gone_in'], hs['gone']), hole
    ys, xs = np.nonzero(hole)
    p = cv2.seamlessClone(np.roll(base, -hs['fill_dx'], axis=1), base, hole * 255,
                          (int((xs.min() + xs.max()) // 2), int((ys.min() + ys.max()) // 2)), cv2.NORMAL_CLONE)
    print(f'  plate: {hs["gone"]} not here yet, her spot filled from {hs["fill_dx"]} px to the right')
    return p, hole


def hero_hole(hs, shape):
    """where she stands in 00: her drawn shape (master_cut), grown to take her shadow too."""
    x0, y0, x1, y1 = hs['src_box']; _, m = master_cut(hs)
    hole = np.zeros(shape[:2], np.uint8); hole[y0:y1, x0:x1] = m
    return cv2.dilate(hole, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))


def body_mask(img, spec):
    h = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(int); lo, hi = spec['hue']
    return (h[..., 0] >= lo) & (h[..., 0] <= hi) & (h[..., 1] > spec.get('sat', 50)) & (h[..., 2] > spec.get('vmin', 60))


def hero_cut(pl, src, mv):
    """(cut-out, mask) of the hero in picture `src`; "00" is the master itself."""
    hs = pl['hero']; l = pl['path'][str(mv)]
    spec = {**hs, **{k: l[k] for k in ('hue', 'sat', 'vmin', 'open', 'grow', 'src_seed') if k in l}}
    if src == '00':
        return master_cut(hs)
    box = pl['hero']['boxes'][os.path.splitext(src)[0]]
    return box_cut(os.path.join(C, src), box, l.get('body', 0.72))


def box_cut(path, box, body=0.72, pad=40):
    """her cut-out from a Gemini picture: GrabCut inside a box drawn round her (source px).
    Her pale grey-blue is too close to the shaded grass for a colour seed alone, so: the box is
    probably her, the green grass and the warm rock are surely not, her clearly blue parts surely
    are. Then the shell is filled out to its convex hull (down to `body` of her height, above the
    feet), her white clay eyes go back in whole, and any green left on her edge is trimmed."""
    im = cv2.imread(path); x0, y0, x1, y1 = box
    y0 -= 50; y1 += 60; x0 -= 20; x1 += 20
    x0, y0 = max(0, x0 - pad), max(0, y0 - pad); x1, y1 = min(im.shape[1], x1 + pad), min(im.shape[0], y1 + pad)
    s = im[y0:y1, x0:x1].copy(); h = cv2.cvtColor(s, cv2.COLOR_BGR2HSV).astype(int)
    gc = np.full(s.shape[:2], cv2.GC_PR_BGD, np.uint8); gc[pad:-pad, pad:-pad] = cv2.GC_PR_FGD
    gc[(h[..., 0] >= 30) & (h[..., 0] <= 75) & (h[..., 1] > 45)] = cv2.GC_BGD
    blue = ((h[..., 0] >= 85) & (h[..., 0] <= 115) & (h[..., 1] > 25) & (h[..., 2] > 90)).astype(np.uint8)
    blue = cv2.morphologyEx(blue, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    blue[:pad] = 0; blue[-pad:] = 0; blue[:, :pad] = 0; blue[:, -pad:] = 0
    gc[blue > 0] = cv2.GC_FGD
    warm = ((h[..., 0] < 25) | (h[..., 0] > 130)) & (h[..., 1] > 40) & (h[..., 2] < 200)
    gc[warm & ~cv2.dilate(blue, np.ones((15, 15), np.uint8)).astype(bool)] = cv2.GC_BGD
    gc[:6] = gc[-6:] = 0; gc[:, :6] = gc[:, -6:] = 0
    cv2.grabCut(s, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 8, cv2.GC_INIT_WITH_MASK)
    m = ((gc == 1) | (gc == 3)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)); m = largest(m)

    def hull(b):
        o = np.zeros_like(m); pts = np.column_stack(np.nonzero(b))[:, ::-1].astype(np.int32)
        if len(pts) > 2: cv2.fillPoly(o, [cv2.convexHull(pts)], 1)
        return o
    ys = np.nonzero(m.any(1))[0]; top, H = ys[0], ys[-1] - ys[0]
    up = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
    n_, lab_, st_, _ = cv2.connectedComponentsWithStats(up)
    if n_ > 2:   # the feet stand apart: the shell is the biggest blob, whole
        up = (lab_ == 1 + np.argmax(st_[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
    else:        # one blob, feet and all: the shell is its part above the feet
        up[top + int(body * H):] = 0
    m |= hull(up)
    wh = cv2.morphologyEx(((h[..., 1] < 45) & (h[..., 2] > 165)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(wh)
    for j in range(1, n):
        b = (lab == j).astype(np.uint8)
        if st[j, 4] > 150 and (b & m).sum() > 0.2 * st[j, 4] and st[j, 1] < top + 0.7 * H:
            m |= hull(cv2.dilate(b, np.ones((5, 5), np.uint8)))
    green = cv2.morphologyEx(((h[..., 0] >= 35) & (h[..., 0] <= 70) & (h[..., 1] > 40)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    m &= 1 - green; m = largest(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8)))
    ff = m.copy(); cv2.floodFill(ff, np.zeros((m.shape[0] + 2, m.shape[1] + 2), np.uint8), (0, 0), 1)
    return s, m | (1 - ff)


def largest(m, keep=0.03):
    """the biggest blob, and any blob at least `keep` of its size (a foot apart from the shell)."""
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n < 2: return m
    a = st[1:, cv2.CC_STAT_AREA]
    return np.isin(lab, 1 + np.nonzero(a >= keep * a.max())[0]).astype(np.uint8)


def master_cut(hs):
    """her cut-out from the master. Her shaded right side is the colour of the ground and
    GrabCut eats it, so the shape is drawn: an ellipse for the shell, two for the feet
    (hero.shape, in src_box px), plus her two white eyes found by colour."""
    x0, y0, x1, y1 = hs['src_box']
    s = cv2.imread(crops.master(SCENE))[y0:y1, x0:x1].copy()
    sh = hs['shape']; m = np.zeros(s.shape[:2], np.uint8)
    for cx, cy, w, h, a in [sh['shell']] + sh['feet']:
        cv2.ellipse(m, ((cx, cy), (w, h), a), 1, -1)
    hsv = cv2.cvtColor(s, cv2.COLOR_BGR2HSV).astype(int)
    ex0, ey0, ex1, ey1 = sh['eyes_box']
    eyes = np.zeros_like(m); eyes[ey0:ey1, ex0:ex1] = ((hsv[..., 1] < 45) & (hsv[..., 2] > 150))[ey0:ey1, ex0:ex1]
    eyes = cv2.morphologyEx(eyes, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(eyes)
    for j in range(1, n):
        if st[j, cv2.CC_STAT_AREA] > 300:
            b = cv2.dilate((lab == j).astype(np.uint8), np.ones((5, 5), np.uint8))
            cv2.fillPoly(m, [cv2.convexHull(np.column_stack(np.nonzero(b))[:, ::-1].astype(np.int32))], 1)
    return s, m


def pick_src(pl, mv):
    """the move's own picture, or the last one before it that has come."""
    for k in range(mv, 0, -1):
        s = pl['path'][str(k)]['src']
        if s == '00' or os.path.exists(os.path.join(C, s)): return s
    return '00'


def frame(pl, base, pl_img, mv):
    l = pl['path'][str(mv)]; src = pick_src(pl, mv)
    s, m = hero_cut(pl, src, mv)
    if l.get('flip'): s, m = s[:, ::-1].copy(), m[:, ::-1].copy()
    # her colours as they are in 00
    hs = pl['hero']; rm = hero_hole(hs, base.shape) & body_mask(base, hs)
    s = leave.match(s, m, base, rm.astype(np.uint8), (m & body_mask(s, hs)).astype(np.uint8))
    h = l['h']
    if src != '00' and l.get('size', 'area') == 'area':
        # sized by area, not height: a leaning pose or a hidden foot would make her grow.
        # The master cut-out at height h covers ref_area * (h / its height)^2 px
        _, m0 = master_cut(hs); ys0 = np.nonzero(m0.any(1))[0]
        want = m0.sum() * (h / (ys0[-1] - ys0[0] + 1)) ** 2
        ys = np.nonzero(m.any(1))[0]; mh = ys[-1] - ys[0] + 1
        h = int(round(mh * np.sqrt(want / m.sum()) * l.get('scale', 1.0)))
    out = leave.lay(pl_img, s, m, l['cx'], l['by'], h, l.get('angle', 0), l.get('shadow', True))
    note = '' if src == l['src'] else f' (stand-in: {l["src"]} not here yet)'
    print(f'move {mv:02d}: {src} laid at ({l["cx"]}, {l["by"]}), {h} px tall{note}')
    return out


def build(only=None):
    pl = crops.plan(SCENE); base = cv2.imread(crops.master(SCENE))
    pl_img, _ = plate(pl, base)
    cv2.imwrite(os.path.join(C, 'plate.png'), pl_img)
    for k in sorted(pl['path'], key=int):
        mv = int(k)
        if only is not None and mv not in only: continue
        cv2.imwrite(os.path.join(F, f'{mv:02d}.png'), frame(pl, base, pl_img, mv))


def prep():
    build([7])
    crops.cut(SCENE, 'E')
    crops.cut(SCENE, 'R', '07')
    crops.sheet(SCENE)


if __name__ == '__main__':
    if sys.argv[1:2] == ['prep']: prep()
    else: build()
