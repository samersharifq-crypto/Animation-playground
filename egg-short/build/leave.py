"""An egg leaves the clifftop: the scene 4 method (scene4_extra.py, moves 09-12), made general.

Gemini keeps the frame for a step or two, then pulls the camera back when the egg reaches
the rim. So, for each egg that goes:
  - its first move(s) are pasted as usual with crops.py (egg_only);
  - the rim moves (hearts, leap) are cut out of Gemini's reframed pictures (GrabCut seeded
    with the egg's colour) and laid on the rim, at the terracotta's spot of scene 3;
  - the empty frame is Gemini's own "The <colour> egg is gone" picture, made on the same
    close-up, aligned with SIFT and used only where the egg stood (the rest of our frame stays).

The whole scene is built in move order with one command, because the next egg's chain is
cut from the frame the last one left (crops.py cut <scene> <chain> <frame>):
  python3 build/leave.py scene5

crops/<scene>/plan.json, "leave": a list, one per egg, in the order they go:
  {"chain": "L",                 the crops.py chain of this egg (its first moves)
   "last": 1,                    the last pasted move: the egg is found there (its saved
                                 egg_only mask) and the empty plate fills where it stood
   "seed": [x, y],               a point on the egg in that frame (full-frame px)
   "gone_in": "L_in.png",        the close-up Gemini was given for the empty picture
   "gone": "L_gone.jpg",         Gemini's empty picture (no plate until it is there)
   "hue": [148, 171], "sat": 20, "vmin": 95,     the egg's body colour, for the cut-out
   "bgd": [[h0, h1, smin, vmin], ...],           other colours in Gemini's picture that
                                                 are surely not the egg (grass is built in)
   "lay": {"2": {"src": "L_src02.jpg", "box": [x0, y0, x1, y1] or null, "cx": 1120,
                 "by": 1650, "h": 330, "angle": 0, "shadow": true}, "3": {...}},
   "empty": 4,                   the move that shows the plate (the egg is gone)
   "fill_dx": 230}               instead of Gemini's empty picture: the set this far to the right
                                 (when Gemini moved another egg into the hole, as in scene 5's O_gone.jpg)
   "at": [x0, y0, x1, y1]        a box round the egg in frame `last` when it is found by colour
"""
import json, os, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import crops

ROOT = os.path.dirname(HERE)


def crop_box(scene, chain):
    """the chain's close-up box in the frame, and the close-up's upscale (as crops.cut makes it)."""
    b = crops.boxes(scene, cv2.imread(crops.master(scene)))[chain]['crop']
    return b, max(1.0, 1200 / (b[3] - b[1]))


def hull_at(scene, chain, move, seed, spec=None):
    """the egg in frame `move`: the blob of its egg_only mask (saved by crops.py) under
    `seed`, filled out to its convex hull and grown a little. Without a saved mask (the egg
    never moved), it is found by its colour in the frame."""
    f = cv2.imread(os.path.join(crops.fdir(scene), f'{move:02d}.png'))
    (x0, y0, x1, y1), _ = crop_box(scene, chain)
    mp = os.path.join(ROOT, 'build', 'out', scene + '_eggmasks', f'{move:02d}.png')
    m = np.zeros(f.shape[:2], np.uint8)
    if os.path.exists(mp):
        m[y0:y1, x0:x1] = cv2.imread(mp, 0) > 0
    else:
        hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV).astype(int)
        lo, hi = spec['hue']
        body = (hsv[..., 0] >= lo) & (hsv[..., 0] <= hi) & (hsv[..., 1] > spec.get('sat', 50)) & (hsv[..., 2] > spec.get('vmin', 60))
        bx = spec.get('at', [x0, y0, x1, y1])   # a box round the egg in that frame (its ground is the same colour)
        m[bx[1]:bx[3], bx[0]:bx[2]] = body[bx[1]:bx[3], bx[0]:bx[2]]
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    i = lab[seed[1], seed[0]]
    if i == 0:   # the seed fell in a gap (a pupil): the nearest blob
        i = 1 + int(np.argmin([np.hypot(st[j, 0] + st[j, 2] / 2 - seed[0], st[j, 1] + st[j, 3] / 2 - seed[1]) for j in range(1, n)]))
    hull = cv2.convexHull(np.column_stack(np.nonzero(lab == i))[:, ::-1].astype(np.int32))
    m = np.zeros_like(m); cv2.fillPoly(m, [hull], 1)
    if not os.path.exists(mp):   # found by colour: the legs and feet under it are reached for too
        lg = spec.get('legs', 90); m = cv2.dilate(m, np.ones((lg, 1), np.uint8), anchor=(0, lg - 1))
    return cv2.dilate(m, np.ones((25, 25), np.uint8))


def empty_plate(scene, chain, base, hole, gone_in, gone):
    """`base` with the egg (`hole`) taken out: Gemini's empty picture `gone`, made from the
    close-up `gone_in`, aligned onto it (SIFT) and laid in only over the hole."""
    C = crops.cdir(scene)
    b, k = crop_box(scene, chain)
    ref = cv2.imread(os.path.join(C, gone_in)); E = cv2.imread(os.path.join(C, gone))
    sift = cv2.SIFT_create(6000)
    k1, d1 = sift.detectAndCompute(cv2.cvtColor(E, cv2.COLOR_BGR2GRAY), None)
    k2, d2 = sift.detectAndCompute(cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY), None)
    g = [a for a, c in cv2.BFMatcher().knnMatch(d1, d2, k=2) if a.distance < 0.75 * c.distance]
    M, inl = cv2.estimateAffinePartial2D(np.float32([k1[a.queryIdx].pt for a in g]), np.float32([k2[a.trainIdx].pt for a in g]),
                                         method=cv2.RANSAC, ransacReprojThreshold=4)
    print(f'  {gone}: {int(inl.sum())} SIFT points hold')
    S = np.array([[1 / k, 0, b[0]], [0, 1 / k, b[1]], [0, 0, 1]]) @ np.vstack([M, [0, 0, 1]])
    W = cv2.warpAffine(E, S[:2], (base.shape[1], base.shape[0]), flags=cv2.INTER_CUBIC)
    # colour: Gemini's picture matched to ours on a ring round the hole
    ring = (cv2.dilate(hole, np.ones((41, 41), np.uint8)) > 0) & (hole == 0)
    W = np.clip(W.astype(np.float32) + (base[ring].astype(np.float32).mean(0) - W[ring].astype(np.float32).mean(0)), 0, 255)
    mf = cv2.GaussianBlur(hole.astype(np.float32), (0, 0), 4)[..., None]
    return (W * mf + base * (1 - mf)).astype(np.uint8)


def cut_egg(path, box, spec):
    """the egg out of a reframed Gemini picture: GrabCut seeded with its body colour."""
    src = cv2.imread(path)
    x0, y0, x1, y1 = box or (0, 0, src.shape[1], src.shape[0])
    s = src[y0:y1, x0:x1].copy()
    hsv = cv2.cvtColor(s, cv2.COLOR_BGR2HSV).astype(int); hh, ss, vv = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    lo, hi = spec['hue']
    gc = np.full(s.shape[:2], cv2.GC_PR_BGD, np.uint8)
    body = ((hh >= lo) & (hh <= hi) & (ss > spec.get('sat', 50)) & (vv > max(spec.get('vmin', 60), 60))).astype(np.uint8)
    body = cv2.morphologyEx(body, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(body)
    if spec.get('src_seed'):   # [x, y] in the source picture: the blob nearest it
        sx, sy = spec['src_seed'][0] - x0, spec['src_seed'][1] - y0
        i = 1 + int(np.argmin([np.hypot(st[j, 0] + st[j, 2] / 2 - sx, st[j, 1] + st[j, 3] / 2 - sy) for j in range(1, n)]))
    else:
        i = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
    body = (lab == i).astype(np.uint8)
    gc[cv2.dilate(body, np.ones((61, 61), np.uint8)) > 0] = cv2.GC_PR_FGD
    gc[cv2.erode(body, np.ones((15, 15), np.uint8)) > 0] = cv2.GC_FGD
    gc[(hh >= 30) & (hh <= 90) & (ss > 40)] = cv2.GC_BGD                 # grass
    # other eggs, the drop: only outside the body's own outline, so its eyes and hearts stay
    hull = np.zeros_like(body); cv2.fillPoly(hull, [cv2.convexHull(np.column_stack(np.nonzero(body))[:, ::-1].astype(np.int32))], 1)
    hull = cv2.dilate(hull, np.ones((15, 15), np.uint8))
    for h0, h1, smin, vmin in spec.get('bgd', []):
        gc[(hh >= h0) & (hh <= h1) & (ss > smin) & (vv > vmin) & (hull == 0)] = cv2.GC_BGD
    # the clay eyes (pale cream) and heart pupils (red) on the body: sure egg, GrabCut drops them otherwise
    near = cv2.dilate(hull, np.ones((31, 31), np.uint8)) > 0
    eyes = (vv > 165) & (hh >= 8) & (hh <= 35) & (ss < 150) & spec.get('eyes', True)   # off for the cream egg: its eyes are its body colour
    hearts = ((hh < 8) | (hh > 172)) & (ss > 120) & (vv > 80)
    eh = cv2.morphologyEx(((eyes | hearts) & near).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n2, lab2, st2, _ = cv2.connectedComponentsWithStats(eh)
    # the shell alone: thin joins to pale ground of the same colour are opened apart first
    sh_ = cv2.morphologyEx(body, cv2.MORPH_OPEN, np.ones((spec.get('open', 5), spec.get('open', 5)), np.uint8))
    n3, lab3, st3, _ = cv2.connectedComponentsWithStats(sh_)
    face = (lab3 == 1 + int(np.argmax(st3[1:, cv2.CC_STAT_AREA]))).astype(np.uint8) if n3 > 1 else body.copy()
    by_ = np.nonzero(body.any(1))[0]; eye_lo = by_[0] + 0.75 * (by_[-1] - by_[0])   # eyes sit high on the shell
    for j in range(1, n2):   # the blobs that touch the body
        if st2[j, cv2.CC_STAT_AREA] > 150 and st2[j, 1] + st2[j, 3] / 2 < eye_lo and (cv2.dilate((lab2 == j).astype(np.uint8), np.ones((9, 9), np.uint8)) & body).any():
            gc[cv2.morphologyEx((lab2 == j).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)) > 0] = cv2.GC_FGD
            face |= (lab2 == j).astype(np.uint8)
    gc[:6] = gc[-6:] = cv2.GC_BGD; gc[:, :6] = gc[:, -6:] = cv2.GC_BGD
    cv2.grabCut(s, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
    m = ((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    m = (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    # the shell and its eyes are one convex lump: the eyes' shaded halves and the hearts go back in
    fh = np.zeros_like(m); cv2.fillPoly(fh, [cv2.convexHull(np.column_stack(np.nonzero(face))[:, ::-1].astype(np.int32))], 1)
    if spec.get('open'):   # nothing outside the shell's outline, but for the legs under it
        ys, xs = np.nonzero(fh); H_, W_ = ys.max() - ys.min(), xs.max() - xs.min()
        g_ = spec.get('grow', 9); zone = cv2.dilate(fh, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (g_, g_)))   # GrabCut may add the shaded side
        zone[int(ys.min() + 0.6 * H_):int(ys.max() + 0.45 * H_), max(0, int(xs.min() - 0.3 * W_)):int(xs.max() + 0.3 * W_)] = 1
        m &= zone
    m |= fh
    ff = m.copy(); cv2.floodFill(ff, np.zeros((m.shape[0] + 2, m.shape[1] + 2), np.uint8), (0, 0), 1)
    return s, m | (1 - ff)


def lay(base, img, m, cx, by, height, angle=0.0, shadow=True):
    """put the cut-out so its bottom centre sits at (cx, by), body height `height` px."""
    ys, xs = np.nonzero(m); k = height / (ys.max() - ys.min() + 1)
    img = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    mf = cv2.resize(m.astype(np.float32), None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    if angle:
        h, w = mf.shape; R = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
        c, s_ = abs(R[0, 0]), abs(R[0, 1]); nw, nh = int(h * s_ + w * c), int(h * c + w * s_)
        R[0, 2] += nw / 2 - w / 2; R[1, 2] += nh / 2 - h / 2
        img = cv2.warpAffine(img, R, (nw, nh), flags=cv2.INTER_CUBIC); mf = cv2.warpAffine(mf, R, (nw, nh))
    ys, xs = np.nonzero(mf > 0.5)
    ox = int(cx - (xs.min() + xs.max()) / 2); oy = int(by - ys.max())
    out = base.astype(np.float32); H, W = out.shape[:2]

    def put(layer, alpha):
        h, w = alpha.shape
        a0x, a0y = max(ox, 0), max(oy, 0); a1x, a1y = min(ox + w, W), min(oy + h, H)
        a = alpha[a0y - oy:a1y - oy, a0x - ox:a1x - ox][..., None]
        out[a0y:a1y, a0x:a1x] = layer[a0y - oy:a1y - oy, a0x - ox:a1x - ox] * a + out[a0y:a1y, a0x:a1x] * (1 - a)
    if shadow:   # soft contact shadow under the feet
        sh = np.zeros_like(mf)
        cv2.ellipse(sh, (int((xs.min() + xs.max()) / 2), int(ys.max()) - 4), (int((xs.max() - xs.min()) * 0.45), 14), 0, 0, 360, 0.55, -1)
        put(np.zeros_like(img, np.float32), cv2.GaussianBlur(sh, (0, 0), 7))
    put(img.astype(np.float32), cv2.GaussianBlur(mf, (0, 0), 1.2))
    return np.clip(out, 0, 255).astype(np.uint8)


def match(img, m, ref, rm, sm=None):
    """the cut-out's colours (LAB mean and spread) matched to the egg as it is in our frame;
    sm: the cut-out's pixels to measure on (default all of it)."""
    a = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32); b = cv2.cvtColor(ref, cv2.COLOR_BGR2LAB).astype(np.float32)
    sa, sb = (m if sm is None else sm) > 0, rm > 0
    a = (a - a[sa].mean(0)) * (b[sb].std(0) / (a[sa].std(0) + 1e-3)) + b[sb].mean(0)
    return cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)


def build(scene):
    pl = crops.plan(scene); C, F = crops.cdir(scene), crops.fdir(scene)
    todo = {}   # move -> what makes it
    for k in pl['moves']:
        if crops.find(C, f'{int(k):02d}'): todo[int(k)] = ('paste', None)
    for sp in pl.get('leave', []):
        if not sp.get('fill_dx') and not os.path.exists(os.path.join(C, sp['gone'])): continue   # no plate yet: stop at this egg
        for k, l in sp.get('lay', {}).items():
            if os.path.exists(os.path.join(C, l['src'])): todo[int(k)] = ('lay', (sp, l))
        todo[sp['empty']] = ('empty', (sp, None))
    plates = {}
    for mv in sorted(todo):
        kind, (sp, l) = todo[mv][0], (todo[mv][1] or (None, None))
        if kind == 'paste':
            if pl['chains'][pl['moves'][str(mv)]].get('fresh') and not os.path.exists(os.path.join(C, pl['moves'][str(mv)] + '_in.png')):
                print(f'move {mv:02d}: {pl["moves"][str(mv)]}_in.png not cut yet'); continue
            crops.paste(scene, mv); continue
        key = sp['chain']
        if key not in plates:
            base = cv2.imread(os.path.join(F, f'{sp["last"]:02d}.png'))
            hole = hull_at(scene, sp['chain'], sp['last'], sp['seed'], sp)
            if sp.get('fill_dx'):   # no usable Gemini picture: the set fill_dx px to the right, blended in (Poisson)
                ys, xs = np.nonzero(hole)
                pl_ = cv2.seamlessClone(np.roll(base, -sp['fill_dx'], axis=1), base, hole * 255,
                                        (int((xs.min() + xs.max()) // 2), int((ys.min() + ys.max()) // 2)), cv2.NORMAL_CLONE)
            else:
                pl_ = empty_plate(scene, sp['chain'], base, hole, sp['gone_in'], sp['gone'])
            plates[key] = (pl_, base, hole)
        plate, base, hole = plates[key]
        if kind == 'empty':
            cv2.imwrite(os.path.join(F, f'{mv:02d}.png'), plate); print(f'move {mv:02d} ({key} gone): the empty plate')
            continue
        s, m = cut_egg(os.path.join(C, l['src']), l.get('box'), {**sp, **{k: l[k] for k in ('hue', 'sat', 'vmin', 'open', 'grow') if k in l}})   # a move may set its own colour limits
        hb = cv2.cvtColor(base, cv2.COLOR_BGR2HSV).astype(int); lo, hi = sp['hue']
        rm = hole & (hb[..., 0] >= lo) & (hb[..., 0] <= hi) & (hb[..., 1] > sp.get('sat', 50)) & (hb[..., 2] > sp.get('vmin', 60))
        hs = cv2.cvtColor(s, cv2.COLOR_BGR2HSV).astype(int)   # the body only on both sides, not the eyes and feet
        sm = m & (hs[..., 0] >= lo) & (hs[..., 0] <= hi) & (hs[..., 1] > sp.get('sat', 50)) & (hs[..., 2] > sp.get('vmin', 60))
        if sp.get('match', True): s = match(s, m, base, rm, sm)
        cv2.imwrite(os.path.join(F, f'{mv:02d}.png'), lay(plate, s, m, l['cx'], l['by'], l['h'], l.get('angle', 0), l.get('shadow', True)))
        print(f'move {mv:02d} ({key}): cut out of {l["src"]}, laid at ({l["cx"]}, {l["by"]}), {l["h"]} px')


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    build(sys.argv[1])
