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
    return leave.cut_egg(os.path.join(C, src), l.get('box'), spec)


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
    out = leave.lay(pl_img, s, m, l['cx'], l['by'], l['h'], l.get('angle', 0), l.get('shadow', True))
    note = '' if src == l['src'] else f' (stand-in: {l["src"]} not here yet)'
    print(f'move {mv:02d}: {src} laid at ({l["cx"]}, {l["by"]}), {l["h"]} px{note}')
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
