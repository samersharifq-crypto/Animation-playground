"""Scene 3, moves 5-7. Gemini reframed the camera for these (H_src05.jpg hearts,
H_src07.jpg empty edge), so nothing can be pasted as it is:
  plate: the edge with no orange egg, built from frames 00-04: the egg stood in a
         different place in each, so each pixel is taken from a frame where it was
         not covered by the egg; what none of them shows is inpainted.
  05: the hearts egg is cut out of H_src05.jpg and laid on the plate where the egg
      stood in 04, at the same size.
  06: the same cut-out, tipped forward and lifted over the drop (no Gemini picture).
  07: the plate.
  python3 build/scene3_extra.py      (after crops.py paste scene3 all)
"""
import os, json
import numpy as np, cv2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(ROOT, 'frames', 'scene3'); C = os.path.join(ROOT, 'crops', 'scene3')
P = json.load(open(os.path.join(C, 'plan.json')))['extra']
X0, Y0, X1, Y1 = P['box']            # where the orange egg moves, full-frame pixels


def eggmask(im, seed=None, lo=0, hi=12):
    """the orange egg's pixels; with seed (x, y), only the body blob nearest that point."""
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(int); h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    body = ((h <= hi) | (h >= 175)) & (h >= lo) & (s > 95) & (v > 60)
    eyes = (v > 185) & (s < 70)
    body = cv2.morphologyEx(body.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(body)
    ids = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] > 2000]
    if seed is not None and ids:
        ids = [min(ids, key=lambda i: np.hypot(st[i, 0] + st[i, 2] / 2 - seed[0], st[i, 1] + st[i, 3] / 2 - seed[1]))]
    big = np.isin(lab, ids).astype(np.uint8)
    near = cv2.dilate(big, np.ones((61, 61), np.uint8)) > 0
    m = (big > 0) | (eyes & near)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8))
    # fill holes (spots, pupils)
    ff = m.copy(); cv2.floodFill(ff, np.zeros((m.shape[0] + 2, m.shape[1] + 2), np.uint8), (0, 0), 1)
    return (m | (1 - ff)).astype(np.uint8)


def plate():
    order = P.get("order", [4, 0, 3, 2, 1])   # the frame the egg left last is tried first
    frames = [cv2.imread(os.path.join(F, f"{i:02d}.png")) for i in order]
    out = frames[0].copy(); todo = np.zeros(out.shape[:2], bool); todo[Y0:Y1, X0:X1] = True
    sub = lambda a: a[Y0:Y1, X0:X1]
    seed = (P['seed'][0] - X0, P['seed'][1] - Y0)
    masks = [cv2.dilate(eggmask(sub(f), seed), np.ones((P['grow'], P['grow']), np.uint8)) > 0 for f in frames]
    left = np.ones(masks[0].shape, bool); acc = sub(out).copy()
    for f, m in zip(frames, masks):
        take = left & ~m
        acc[take] = sub(f)[take]; left &= ~take
    hole = left.astype(np.uint8) * 255
    # the hole (behind the egg in every frame). Grass: clay copied from fill_dx to the
    # right, so the rim keeps its texture. Drop (dark wash): each row drawn across from
    # the clean wash just left and right of the hole.
    if P.get('fill') == 'membrane':
        # a smooth membrane from the hole's border inwards (Poisson fill), plus clay grain
        # the drop above the rim first: each row drawn across from the clean wash beside it
        hsv = cv2.cvtColor(acc, cv2.COLOR_BGR2HSV).astype(int)
        voidlike = (hsv[..., 2] < 140) & ~((hsv[..., 0] >= 28) & (hsv[..., 0] <= 95) & (hsv[..., 1] > 35)) & ~left
        f = acc.astype(np.float32); done = np.zeros_like(left)
        (ax, ay), (bx, by) = P['rim_line']   # the grass top, a line across the hole (full-frame px)
        yy, xx = np.mgrid[0:left.shape[0], 0:left.shape[1]]
        above = (yy + Y0) < ay + (xx + X0 - ax) * (by - ay) / (bx - ax)
        for y in np.nonzero((left & above).any(1))[0]:
            xs = np.nonzero(left[y] & above[y])[0]
            L = [x for x in range(xs.min() - 1, max(xs.min() - 60, 0), -1) if voidlike[y, x]][:8]
            R = [x for x in range(xs.max() + 1, min(xs.max() + 60, f.shape[1])) if voidlike[y, x]][:8]
            if not L and not R: continue
            cl = np.median(f[y, L], 0) if L else np.median(f[y, R], 0); cr = np.median(f[y, R], 0) if R else cl
            xl = np.mean(L) if L else xs.min(); xr = np.mean(R) if R else xs.max()
            t = np.clip((xs - xl) / max(xr - xl, 1), 0, 1)[:, None]
            f[y, xs] = cl * (1 - t) + cr * t; done[y, xs] = True
        f = np.where(done[..., None], cv2.GaussianBlur(f, (0, 0), 5), f)
        acc = np.clip(f + np.random.default_rng(4).normal(0, 1.5, f.shape) * done[..., None], 0, 255).astype(np.uint8)
        hole = ((left & ~done).astype(np.uint8)) * 255
        hb = cv2.dilate(hole, np.ones((9, 9), np.uint8))
        ys_, xs_ = np.nonzero(hb); bx0, by0, bx1, by1 = xs_.min() - 3, ys_.min() - 3, xs_.max() + 4, ys_.max() + 4
        bx0, by0 = max(bx0, 1), max(by0, 1); bx1, by1 = min(bx1, acc.shape[1] - 1), min(by1, acc.shape[0] - 1)
        sdx = P.get('fill_dx', 150)   # the clay texture: the rim fill_dx to the right, blended in (Poisson)
        patch = acc[by0:by1, bx0 + sdx:bx1 + sdx].copy()
        mk = hb[by0:by1, bx0:bx1].copy(); mk[0] = mk[-1] = 0; mk[:, 0] = mk[:, -1] = 0
        cen = ((bx0 + bx1) // 2, (by0 + by1) // 2)
        filled = cv2.seamlessClone(patch, acc, mk, cen, cv2.NORMAL_CLONE)
        grain = cv2.GaussianBlur(np.random.default_rng(3).normal(0, 0, acc.shape[:2]).astype(np.float32), (0, 0), 1.6)[..., None]
        filled = np.clip(filled.astype(np.float32) + grain * (hb[..., None] > 0), 0, 255).astype(np.uint8)
        acc = np.where(hb[..., None] > 0, filled, acc)
    else:
        dx = P.get('fill_dx', 150)
        sh = np.roll(acc, -dx, axis=1); shm = np.roll(left, -dx, axis=1)
        hsv = cv2.cvtColor(acc, cv2.COLOR_BGR2HSV).astype(int)
        shh = np.roll(hsv, -dx, axis=1)
        green = (shh[..., 0] >= 28) & (shh[..., 0] <= 95) & (shh[..., 1] > 35) & ~shm
        rim = np.zeros_like(left); rim[P['rim_y'] - Y0:] = True   # the grass top lies below this row
        use = left & rim & ~shm
        acc[use] = sh[use]
        voidlike = (hsv[..., 2] < 140) & ~((hsv[..., 0] >= 28) & (hsv[..., 0] <= 95) & (hsv[..., 1] > 35)) & ~left
        f = acc.astype(np.float32); W_ = acc.shape[1]
        for y in np.nonzero((left & ~use).any(1))[0]:
            xs = np.nonzero(left[y] & ~use[y])[0]
            L = [x for x in range(xs.min() - 1, max(xs.min() - 60, 0), -1) if voidlike[y, x]][:8]
            R = [x for x in range(xs.max() + 1, min(xs.max() + 60, W_)) if voidlike[y, x]][:8]
            if not L and not R: continue
            cl = np.median(f[y, L], 0) if L else np.median(f[y, R], 0)
            cr = np.median(f[y, R], 0) if R else cl
            xl = np.mean(L) if L else xs.min(); xr = np.mean(R) if R else xs.max()
            t = np.clip((xs - xl) / max(xr - xl, 1), 0, 1)[:, None]
            f[y, xs] = cl * (1 - t) + cr * t
            use[y, xs] = True
        f = np.where(use[..., None] & ~rim[..., None], cv2.GaussianBlur(f, (0, 0), 6), f)   # the wash is smooth
        f += np.random.default_rng(3).normal(0, 1.8, f.shape) * use[..., None]
        acc = np.clip(f, 0, 255).astype(np.uint8)
        rest = left & ~use
        acc = cv2.inpaint(acc, rest.astype(np.uint8) * 255, 9, cv2.INPAINT_TELEA)
    hm = cv2.GaussianBlur(cv2.dilate(hole, np.ones((5, 5), np.uint8)).astype(np.float32) / 255, (0, 0), 5)[..., None]
    sm = cv2.GaussianBlur(acc, (0, 0), 1.0)
    acc = (sm * hm * 0.5 + acc * (1 - hm * 0.5)).astype(np.uint8)
    # soften the seams between the frames the pixels came from
    soft = cv2.GaussianBlur((cv2.dilate(masks[0].astype(np.uint8), np.ones((9, 9), np.uint8))).astype(np.float32), (0, 0), 3)[..., None]
    out[Y0:Y1, X0:X1] = (acc * soft + sub(frames[0]) * (1 - soft)).astype(np.uint8)
    cv2.imwrite(os.path.join(C, 'plate.png'), out)
    print('plate: %.1f%% of the box inpainted' % (left.mean() * 100))
    return out


def cutout(src_name, sb):
    """the egg out of Gemini's picture: GrabCut inside the box, seeded with the
    egg's colour (sure) and the box border (background)."""
    src = cv2.imread(os.path.join(C, src_name))
    x0, y0, x1, y1 = sb
    s = src[y0:y1, x0:x1].copy()
    gc = np.full(s.shape[:2], cv2.GC_PR_BGD, np.uint8)
    core = cv2.erode(eggmask(s, P['src05_seed']), np.ones((25, 25), np.uint8))
    gc[core > 0] = cv2.GC_FGD
    hsv = cv2.cvtColor(s, cv2.COLOR_BGR2HSV).astype(int)
    probable = ((hsv[..., 0] <= 16) | (hsv[..., 0] >= 170)) & (hsv[..., 1] > 50) & (hsv[..., 2] > 70)
    gc[probable & (core == 0)] = cv2.GC_PR_FGD
    grass = (hsv[..., 0] >= 30) & (hsv[..., 0] <= 90) & (hsv[..., 1] > 40)
    gc[grass] = cv2.GC_BGD
    for bx0, by0, bx1, by1 in P.get('src05_bg', []):   # other eggs in the box
        gc[by0 - y0:by1 - y0, bx0 - x0:bx1 - x0] = cv2.GC_BGD
    for cx, cy, r in P.get('src05_fg', []):   # an eye in shadow, too dark for the colour test
        cv2.circle(gc, (cx - x0, cy - y0), r, int(cv2.GC_FGD), -1)
    gc[:6] = gc[-6:] = cv2.GC_BGD; gc[:, :6] = gc[:, -6:] = cv2.GC_BGD
    bg, fg = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    cv2.grabCut(s, gc, None, bg, fg, 6, cv2.GC_INIT_WITH_MASK)
    m = ((gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m)
    m = (lab == max(range(1, n), key=lambda i: st[i, cv2.CC_STAT_AREA])).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    ff = m.copy(); cv2.floodFill(ff, np.zeros((m.shape[0] + 2, m.shape[1] + 2), np.uint8), (0, 0), 1)
    m = m | (1 - ff)
    # the top of the shell runs into the egg behind it: draw it as the oval fitted to the body
    cs, _ = cv2.findContours(cv2.dilate(eggmask(s, P['src05_seed']), np.ones((9, 9), np.uint8)), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    el = cv2.fitEllipse(max(cs, key=cv2.contourArea))
    ov = np.zeros_like(m); cv2.ellipse(ov, el, 1, -1)
    cy = int(el[0][1]); m[:cy] &= ov[:cy]
    yt = np.nonzero(m.any(1))[0][0] + P.get('top_round', 25)   # the flat cut, rounded off
    ovs = cv2.erode(ov, np.ones((25, 25), np.uint8)); m[:yt] = ovs[:yt]
    return s, m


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
    out = base.astype(np.float32)
    H, W = out.shape[:2]
    def put(layer, alpha):
        h, w = alpha.shape
        a0x, a0y = max(ox, 0), max(oy, 0); a1x, a1y = min(ox + w, W), min(oy + h, H)
        a = alpha[a0y - oy:a1y - oy, a0x - ox:a1x - ox][..., None]
        L = layer[a0y - oy:a1y - oy, a0x - ox:a1x - ox]
        out[a0y:a1y, a0x:a1x] = L * a + out[a0y:a1y, a0x:a1x] * (1 - a)
    if shadow:   # soft contact shadow under the feet
        sh = np.zeros_like(mf); hh = sh.shape[0]
        cv2.ellipse(sh, (int((xs.min() + xs.max()) / 2), int(ys.max()) - 4), (int((xs.max() - xs.min()) * 0.45), 14), 0, 0, 360, 0.55, -1)
        sh = cv2.GaussianBlur(sh, (0, 0), 7)
        put(np.zeros_like(img, np.float32), sh)
    # colour: match the cut-out's body to the orange egg in frame 04
    put(img.astype(np.float32), cv2.GaussianBlur(mf, (0, 0), 1.2))
    return np.clip(out, 0, 255).astype(np.uint8)


def match(img, m, ref, rm):
    a = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32); b = cv2.cvtColor(ref, cv2.COLOR_BGR2LAB).astype(np.float32)
    sa, sb = m > 0, rm > 0
    a = (a - a[sa].mean(0)) * (b[sb].std(0) / (a[sa].std(0) + 1e-3)) + b[sb].mean(0)
    return cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)


if __name__ == '__main__':
    pl = plate()
    f4 = cv2.imread(os.path.join(F, '04.png'))
    e4 = eggmask(f4[Y0:Y1, X0:X1], (P['seed'][0] - X0, P['seed'][1] - Y0)); ys, xs = np.nonzero(e4)
    cx4, top4 = X0 + (xs.min() + xs.max()) / 2, Y0 + ys.min()
    s, m = cutout('H_src05.jpg', P['src05'])
    s = match(s, m, f4[Y0:Y1, X0:X1], e4)
    e5 = P['m05']
    cv2.imwrite(os.path.join(F, '05.png'), lay(pl, s, m, cx4 + e5['dx'], P['feet_y'], e5['h'], e5.get('angle', 0)))
    e6 = P['m06']
    if e6.get('src'):
        # Gemini's own leap (H_src06.jpg): it lines up with H04_in.png, but its rim is
        # drawn smaller, so only the egg is taken, moved by (dx, dy) to clear our rim
        import crops
        ref = cv2.imread(os.path.join(C, 'H04_in.png'))
        al, ok = crops.lock(crops.fit(cv2.imread(os.path.join(C, e6['src'])), ref.shape[1], ref.shape[0]), ref)
        em = eggmask(al, tuple(e6['seed']))
        em = cv2.morphologyEx(em, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
        # the heart eyes at the front are too small and soft for the colour test: take the
        # outline (convex hull) of the egg, legs and eyes together
        hsv = cv2.cvtColor(al, cv2.COLOR_BGR2HSV).astype(int)
        near = cv2.dilate(em, np.ones((41, 41), np.uint8)) > 0
        eyes = ((hsv[..., 2] > 150) & (hsv[..., 1] < 90)) | (((hsv[..., 0] < 8) | (hsv[..., 0] > 170)) & (hsv[..., 1] > 120))
        em = em | (eyes & near).astype(np.uint8)
        cs, _ = cv2.findContours(em, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        em = np.zeros_like(em); cv2.fillPoly(em, [cv2.convexHull(np.vstack(cs))], 1)
        em = cv2.erode(em, np.ones((5, 5), np.uint8))
        cx0, cy0, cx1, cy1 = P['h04_box']; k = (cx1 - cx0) / ref.shape[1]
        M = np.float32([[k, 0, cx0 + e6['dx']], [0, k, cy0 + e6['dy']]])
        Hh, Ww = pl.shape[:2]
        wi = cv2.warpAffine(al, M, (Ww, Hh), flags=cv2.INTER_CUBIC)
        wm = cv2.GaussianBlur(cv2.warpAffine(em.astype(np.float32), M, (Ww, Hh)), (0, 0), 1.5)[..., None]
        wi = match(wi, (wm[..., 0] > 0.5).astype(np.uint8), f4[Y0:Y1, X0:X1], e4) if False else wi
        cv2.imwrite(os.path.join(F, '06.png'), (wi * wm + pl * (1 - wm)).astype(np.uint8))
    else:
        cv2.imwrite(os.path.join(F, '06.png'), lay(pl, s, m, cx4 + e6['dx'], P['feet_y'] + e6['dy'], e6['h'], e6['angle'], shadow=False))
    cv2.imwrite(os.path.join(F, '07.png'), pl)
    print('egg in 04: centre x %d, top %d' % (cx4, top4))
    print('wrote frames/scene3/05.png 06.png 07.png')
