"""Scene 8, the bird goes to the rim and flies up: it steps out of its shell, stands at the
rim and looks down into the glow (its eyes stay round: no hearts), looks up, spreads its
wings, lifts off and flies up and away.

Gemini drew the rim afresh (closer, from another side) for every move after the first, so
every move is cut-and-lay: the bird is cut out of Gemini's picture (GrabCut seeded with its
orange) and laid on the plate, which is 00 with the bird taken out by B_gone.jpg (the shell
pieces stay where they were). The last flight pictures are laid again higher up, like a
puppet lifted on its wire, and the last frame is the plate alone.

  python3 build/scene8.py          # crops/scene8/plate.png, frames/scene8/01.png ...

Settings: crops/scene8/plan.json "path" (per move: src, cx, by = bottom centre in the frame,
h = height in px of the cut-out, angle, flip; src "plate" = no bird).
"""
import os, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import crops, leave

SCENE = 'scene8'
C, F = crops.cdir(SCENE), crops.fdir(SCENE)


def orange(im):
    h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(int)
    return ((h[..., 0] >= 4) & (h[..., 0] <= 26) & (h[..., 1] > 100) & (h[..., 2] > 90)).astype(np.uint8)


def bird_hole(base):
    """where the bird stands in 00 (its orange, eyes and all), grown a little."""
    m = cv2.morphologyEx(orange(base), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    b = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)
    near = cv2.dilate(b, np.ones((121, 121), np.uint8))   # wing tips apart from the body
    for j in range(1, n):
        if st[j, 4] > 40 and (near & (lab == j)).any(): b |= (lab == j).astype(np.uint8)
    hull = np.zeros_like(b); pts = np.column_stack(np.nonzero(b))[:, ::-1].astype(np.int32)
    cv2.fillPoly(hull, [cv2.convexHull(pts)], 1)
    return cv2.dilate(hull, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))


def cut(path, box=None, pad=40):
    """the bird out of a Gemini picture: GrabCut round its biggest orange blob. Surely the bird:
    its orange; surely not: green grass, and anything far from the orange. Its white eyes (and
    black pupils, as holes) come back by filling the holes of the mask."""
    im = cv2.imread(path); o = cv2.morphologyEx(orange(im), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    if box:   # only the orange inside the box drawn round the bird (the glow below is orange too)
        k = im.shape[1] / 1499; bx = [int(v * k) for v in box]
        keep = np.zeros_like(o); keep[bx[1]:bx[3], bx[0]:bx[2]] = 1; o &= keep
    n, lab, st, _ = cv2.connectedComponentsWithStats(o)
    i = 1 + np.argmax(st[1:, 4]); x, y, w, h = st[i, :4]
    x0, y0 = max(0, x - pad), max(0, y - pad); x1, y1 = min(im.shape[1], x + w + pad), min(im.shape[0], y + h + pad)
    s = im[y0:y1, x0:x1].copy(); hs = cv2.cvtColor(s, cv2.COLOR_BGR2HSV).astype(int)
    core = (lab[y0:y1, x0:x1] == i).astype(np.uint8)
    gc = np.full(s.shape[:2], cv2.GC_PR_BGD, np.uint8)
    near = cv2.dilate(core, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
    gc[near > 0] = cv2.GC_PR_FGD
    eyes = ((hs[..., 1] < 50) & (hs[..., 2] > 170)).astype(np.uint8) & cv2.dilate(core, np.ones((61, 61), np.uint8))
    gc[eyes > 0] = cv2.GC_PR_FGD
    gc[cv2.erode(core, np.ones((5, 5), np.uint8)) > 0] = cv2.GC_FGD
    gc[(hs[..., 0] >= 35) & (hs[..., 0] <= 80) & (hs[..., 1] > 40)] = cv2.GC_BGD
    gc[cv2.dilate(near, np.ones((41, 41), np.uint8)) == 0] = cv2.GC_BGD   # far from the bird: never it
    gc[:4] = gc[-4:] = 0; gc[:, :4] = gc[:, -4:] = 0
    cv2.grabCut(s, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    m = ((gc == 1) | (gc == 3)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    if n > 1: m = (lab == 1 + np.argmax(st[1:, 4])).astype(np.uint8)   # no flying dust
    ff = m.copy(); cv2.floodFill(ff, np.zeros((m.shape[0] + 2, m.shape[1] + 2), np.uint8), (0, 0), 1)
    return s, m | (1 - ff)


def build():
    pl = crops.plan(SCENE); base = cv2.imread(crops.master(SCENE))
    hole = bird_hole(base)
    plate = leave.empty_plate(SCENE, 'B', base, hole, 'B_in.png', 'B_gone.jpg')
    cv2.imwrite(os.path.join(C, 'plate.png'), plate)
    rm = (hole & orange(base)).astype(np.uint8)
    for k in sorted(pl['path'], key=int):
        l = pl['path'][k]; mv = int(k)
        if l['src'] == 'plate':
            out = plate; print(f'move {mv:02d}: the plate, no bird')
        else:
            s, m = cut(os.path.join(C, l['src']), pl.get('boxes', {}).get(l['src']))
            if l.get('flip'): s, m = s[:, ::-1].copy(), m[:, ::-1].copy()
            s = leave.match(s, m, base, rm, (m & orange(s)).astype(np.uint8))   # its orange as it is in 00
            out = leave.lay(plate, s, m, l['cx'], l['by'], l['h'], l.get('angle', 0), l.get('shadow', True))
            print(f'move {mv:02d}: {l["src"]} laid at ({l["cx"]}, {l["by"]}), {l["h"]} px tall')
        cv2.imwrite(os.path.join(F, f'{mv:02d}.png'), out)


if __name__ == '__main__':
    build()
