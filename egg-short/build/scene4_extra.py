"""Scene 4 fix-ups, run after `crops.py paste scene4 all`.
03: Gemini drew cartoon shake lines (pale arcs) round the laughing eggs. They are found on
the grass (green in 01, pale in 03) and inpainted away; the laugh itself stays."""
import json, os
import numpy as np
import cv2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(ROOT, 'frames', 'scene4')


def unshake(move, ref):
    p = os.path.join(F, f'{move}.png'); b = cv2.imread(p); a = cv2.imread(os.path.join(F, f'{ref}.png'))
    ha = cv2.cvtColor(a, cv2.COLOR_BGR2HSV).astype(int); hb = cv2.cvtColor(b, cv2.COLOR_BGR2HSV).astype(int)
    green = (ha[..., 0] > 25) & (ha[..., 0] < 90)
    m = green & (hb[..., 1] < ha[..., 1] - 25) & (hb[..., 2] > ha[..., 2] + 15)
    m = cv2.dilate(m.astype(np.uint8) * 255, np.ones((7, 7), np.uint8))
    cv2.imwrite(p, cv2.inpaint(b, m, 5, cv2.INPAINT_TELEA))
    print(f'{move}: {int(m.sum() // 255)} px of shake lines removed')


if __name__ == '__main__':
    if os.path.exists(os.path.join(F, '03.png')): unshake('03', '02')


def demouth(move, box):
    """Gemini gave the lilac egg a smile; these eggs have no mouth. The dark line inside the box is inpainted."""
    p = os.path.join(F, f'{move}.png'); im = cv2.imread(p)
    x0, y0, x1, y1 = box
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    bg = cv2.GaussianBlur(g, (0, 0), 9)
    m = np.zeros(g.shape, np.uint8)
    hs = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)[y0:y1, x0:x1]
    lid = (hs[..., 1] < 60) & (hs[..., 2] > 170)   # the eye lids (pale cream) stay
    d = (bg - g)[y0:y1, x0:x1]
    line = ((d > 7) & ~lid).astype(np.uint8)   # the dark crease
    n, lab, st, _ = cv2.connectedComponentsWithStats(line)
    keep = [i for i in range(1, n) if st[i, cv2.CC_STAT_WIDTH] > 30]   # the long curve, not the speckles
    m[y0:y1, x0:x1] = np.isin(lab, keep).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((21, 7), np.uint8), anchor=(3, 4))   # reaches down over the light lip under it
    cv2.imwrite(p, cv2.inpaint(im, m, 6, cv2.INPAINT_TELEA))
    print(f'{move}: mouth removed ({int(m.sum() // 255)} px)')


if __name__ == '__main__':
    import json
    ex = json.load(open(os.path.join(ROOT, 'crops', 'scene4', 'plan.json'))).get('extra', {})
    for mv, box in ex.get('demouth', {}).items():
        if os.path.exists(os.path.join(F, f'{mv}.png')): demouth(mv, box)


# ---- moves 09-12: Gemini reframed them (wider shot), so the beige egg is cut out of its
# pictures and laid into our frame on an empty plate (the method of scene3_extra.py)
C = os.path.join(ROOT, 'crops', 'scene4')


def i2_crop():
    import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import crops
    b = crops.boxes('scene4', cv2.imread(os.path.join(F, '00.png')))['I2']['crop']
    return b, 1200 / (b[3] - b[1])   # crop box in the frame, and the cut's upscale


def beige_mask(f08, b, k):
    """the beige egg in frame 08: its part of the egg_only mask saved by crops.py, as a hull."""
    em = cv2.imread(os.path.join(ROOT, 'build', 'out', 'scene4_eggmasks', '08.png'), 0)
    m = np.zeros(f08.shape[:2], np.uint8); m[b[1]:b[3], b[0]:b[2]] = em > 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    ex = json.load(open(os.path.join(C, 'plan.json')))['extra']
    sx, sy = ex['beige08_seed']
    i = lab[sy, sx]
    hull = cv2.convexHull(np.column_stack(np.nonzero(lab == i))[:, ::-1].astype(np.int32))
    m = np.zeros_like(m); cv2.fillPoly(m, [hull], 1)
    return cv2.dilate(m, np.ones((25, 25), np.uint8))


def empty_plate():
    """frame 08 with the beige egg taken out: Gemini's I2_empty.jpg (made from I2_08_in.png)
    is aligned onto the close-up and fills only where the beige egg stood."""
    import crops
    f08 = cv2.imread(os.path.join(F, '08.png')); b, k = i2_crop()
    ref = cv2.imread(os.path.join(C, 'I2_08_in.png')); E = cv2.imread(os.path.join(C, 'I2_empty.jpg'))
    sift = cv2.SIFT_create(6000)
    k1, d1 = sift.detectAndCompute(cv2.cvtColor(E, cv2.COLOR_BGR2GRAY), None)
    k2, d2 = sift.detectAndCompute(cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY), None)
    g = [a for a, c in cv2.BFMatcher().knnMatch(d1, d2, k=2) if a.distance < 0.75 * c.distance]
    M, _ = cv2.estimateAffinePartial2D(np.float32([k1[a.queryIdx].pt for a in g]), np.float32([k2[a.trainIdx].pt for a in g]),
                                       method=cv2.RANSAC, ransacReprojThreshold=4)
    S = np.array([[1 / k, 0, b[0]], [0, 1 / k, b[1]], [0, 0, 1]]) @ np.vstack([M, [0, 0, 1]])
    W = cv2.warpAffine(E, S[:2], (f08.shape[1], f08.shape[0]), flags=cv2.INTER_CUBIC)
    m = beige_mask(f08, b, k)
    # colour: Gemini's picture matched to ours on a ring round the hole
    ring = (cv2.dilate(m, np.ones((41, 41), np.uint8)) > 0) & (m == 0)
    W = np.clip(W.astype(np.float32) + (f08[ring].astype(np.float32).mean(0) - W[ring].astype(np.float32).mean(0)), 0, 255)
    mf = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 4)[..., None]
    return (W * mf + f08 * (1 - mf)).astype(np.uint8), m


def cut_egg(name, box):
    """the beige egg out of a reframed Gemini picture: GrabCut seeded with its colour."""
    src = cv2.imread(os.path.join(C, name)); x0, y0, x1, y1 = box
    s = src[y0:y1, x0:x1].copy()
    hsv = cv2.cvtColor(s, cv2.COLOR_BGR2HSV).astype(int); hh, ss, vv = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    gc = np.full(s.shape[:2], cv2.GC_PR_BGD, np.uint8)
    body = ((hh >= 8) & (hh <= 24) & (ss > 50) & (vv > 110)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(body)
    body = (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
    gc[cv2.dilate(body, np.ones((61, 61), np.uint8)) > 0] = cv2.GC_PR_FGD
    gc[cv2.erode(body, np.ones((15, 15), np.uint8)) > 0] = cv2.GC_FGD
    gc[((hh >= 30) & (hh <= 90) & (ss > 40))] = cv2.GC_BGD                 # grass
    gc[((hh >= 120) & (hh <= 170) & (ss > 15) & (vv > 100))] = cv2.GC_BGD  # the lilac egg
    gc[:6] = gc[-6:] = cv2.GC_BGD; gc[:, :6] = gc[:, -6:] = cv2.GC_BGD
    cv2.grabCut(s, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    m = ((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    m = (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    ff = m.copy(); cv2.floodFill(ff, np.zeros((m.shape[0] + 2, m.shape[1] + 2), np.uint8), (0, 0), 1)
    return s, m | (1 - ff)


def moves_09_12():
    import scene3_extra as s3
    ex = json.load(open(os.path.join(C, 'plan.json')))['extra']
    pl, hole = empty_plate()
    f08 = cv2.imread(os.path.join(F, '08.png'))
    ref = f08.copy(); rm = beige_mask(f08, *i2_crop()) & (cv2.cvtColor(f08, cv2.COLOR_BGR2HSV)[..., 1] > 60)
    for mv in ('09', '10', '11'):
        e = ex['m' + mv]
        s, m = cut_egg(e['src'], e['box'])
        s = s3.match(s, m, ref, rm)
        cv2.imwrite(os.path.join(F, mv + '.png'), s3.lay(pl, s, m, e['cx'], e['by'], e['h'], e.get('angle', 0), e.get('shadow', True)))
    cv2.imwrite(os.path.join(F, '12.png'), pl)
    print('09-11 laid on the empty plate, 12 = the plate')


if __name__ == '__main__':
    import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    if os.path.exists(os.path.join(C, 'I2_empty.jpg')) and os.path.exists(os.path.join(F, '08.png')): moves_09_12()
