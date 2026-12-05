"""Crop-edit-paste. Gemini ignores small changes on small eggs in a full 9:16 frame
and hands back the same picture, so it gets a close-up of the egg instead, where
the egg is big and the change is obvious. The edited close-up is then aligned and
blended back into the full frame, only inside the egg's own target area.

The plan lives in crops/<scene>/plan.json:
  "chains": {"A": {"target": [x0, y0, x1, y1]}, ...}   fractions of the master frame
  "moves":  {"2": "A", "10": "A", ...}                 which chain each move edits

  python3 build/crops.py cut scene1          # writes crops/scene1/A_in.png, B_in.png ...
  # in Gemini, one chat per chain, upload A_in.png and apply that chain's moves in
  # order; save each result as crops/scene1/02.png, 10.png ...
  python3 build/crops.py paste scene1 02     # -> frames/scene1/02.png (on top of the previous move)
  python3 build/crops.py paste scene1 all    # every move that has a result, in order
  python3 build/crops.py cut scene4 I2 06    # one chain, cut from frames/scene4/06 (a fresh chat)
  python3 build/crops.py cut scene5 O 05 O_05_in.png   # the same, under another name
  python3 build/crops.py sheet scene1        # contact sheet with the chains drawn on
"""
import json, os, re, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EXT = ('.png', '.jpg', '.jpeg', '.webp')
ASPECT = 3 / 4   # w/h of the close-ups: a ratio Gemini keeps


def fdir(scene): return os.path.join(ROOT, 'frames', scene)
def cdir(scene): return os.path.join(ROOT, 'crops', scene)


def find(d, stem):
    for e in EXT:
        p = os.path.join(d, stem + e)
        if os.path.exists(p): return p
    return None


def master(scene):
    p = find(fdir(scene), '00')
    if not p: sys.exit('no 00 master in frames/' + scene)
    return p


def plan(scene):
    return json.load(open(os.path.join(cdir(scene), 'plan.json')))


def boxes(scene, im):
    """target and crop boxes in pixels for each chain."""
    H, W = im.shape[:2]
    out = {}
    for name, ch in plan(scene)['chains'].items():
        x0, y0, x1, y1 = ch['target']
        t = [x0 * W, y0 * H, x1 * W, y1 * H]
        cx, cy = (t[0] + t[2]) / 2, (t[1] + t[3]) / 2
        h = max((t[3] - t[1]) * 1.3, (t[2] - t[0]) * 1.25 / ASPECT)
        w = h * ASPECT
        h, w = min(h, H), min(w, W)
        c0x = int(np.clip(cx - w / 2, 0, W - w)); c0y = int(np.clip(cy - h / 2, 0, H - h))
        out[name] = {'target': [int(v) for v in t], 'crop': [c0x, c0y, c0x + int(w), c0y + int(h)]}
    return out


def cut(scene, only=None, frame=None, out=None):
    """close-ups of every chain from the master; or of one chain from a later frame
    (a fresh Gemini chat that starts from the last good frame, e.g. cut scene4 I2 06).
    out: another file name for it (cut scene5 O 05 O_05_in.png), so <chain>_in.png stays."""
    im = cv2.imread(master(scene))
    src = cv2.imread(find(fdir(scene), frame)) if frame else im
    os.makedirs(cdir(scene), exist_ok=True)
    for name, b in boxes(scene, im).items():
        if only and name != only: continue
        if not only and plan(scene)['chains'][name].get('fresh'): continue
        x0, y0, x1, y1 = b['crop']
        c = src[y0:y1, x0:x1]
        s = max(1.0, 1200 / c.shape[0])
        c = cv2.resize(c, None, fx=s, fy=s, interpolation=cv2.INTER_LANCZOS4)
        p = os.path.join(cdir(scene), out or f'{name}_in.png')
        cv2.imwrite(p, c)
        print(f'{name}: {c.shape[1]}x{c.shape[0]} -> {p}')


def prev_frame(scene, move):
    best = None
    for fn in os.listdir(fdir(scene)):
        m = re.match(r'(\d+)\.', fn)
        if m and fn.lower().endswith(EXT) and int(m.group(1)) < move:
            if best is None or int(m.group(1)) > best[0]: best = (int(m.group(1)), fn)
    return os.path.join(fdir(scene), best[1])


def fit(img, w, h):
    """aspect-preserving resize + centre crop to w x h (Gemini may change the aspect)."""
    s = max(w / img.shape[1], h / img.shape[0])
    r = cv2.resize(img, (int(round(img.shape[1] * s)), int(round(img.shape[0] * s))), interpolation=cv2.INTER_AREA)
    x = (r.shape[1] - w) // 2; y = (r.shape[0] - h) // 2
    return r[y:y + h, x:x + w]


def lock(ed, orig):
    """similarity-align the edited close-up onto the untouched one."""
    orb = cv2.ORB_create(4000)
    k1, d1 = orb.detectAndCompute(cv2.cvtColor(ed, cv2.COLOR_BGR2GRAY), None)
    k2, d2 = orb.detectAndCompute(cv2.cvtColor(orig, cv2.COLOR_BGR2GRAY), None)
    if d1 is None or d2 is None: return ed, False
    ms = sorted(cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(d1, d2), key=lambda m: m.distance)[:600]
    if len(ms) < 20: return ed, False
    M, inl = cv2.estimateAffinePartial2D(np.float32([k1[m.queryIdx].pt for m in ms]),
                                         np.float32([k2[m.trainIdx].pt for m in ms]),
                                         method=cv2.RANSAC, ransacReprojThreshold=3.0)
    if M is None or inl.sum() < 15 or abs(np.hypot(M[0, 0], M[1, 0]) - 1) > 0.2: return ed, False
    h, w = orig.shape[:2]
    return cv2.warpAffine(ed, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), True


def paste(scene, move):
    move = int(move)
    pl = plan(scene)
    if str(move) in pl.get('transplants', {}):
        return transplant(scene, move, pl['transplants'][str(move)], pl)
    name = pl['moves'][str(move)]
    m0 = cv2.imread(master(scene))
    b = boxes(scene, m0)[name]
    x0, y0, x1, y1 = b['crop']; w, h = x1 - x0, y1 - y0
    orig = m0[y0:y1, x0:x1]
    src = find(cdir(scene), f'{move:02d}')
    if not src: sys.exit(f'no Gemini result crops/{scene}/{move:02d}.png')
    ed, ok = lock(fit(cv2.imread(src), w, h), orig)
    # colour: match the edited close-up to the master close-up
    la = cv2.cvtColor(ed, cv2.COLOR_BGR2LAB).astype(np.float32)
    lb = cv2.cvtColor(orig, cv2.COLOR_BGR2LAB).astype(np.float32)
    la = (la - la.mean((0, 1))) * (lb.std((0, 1)) / (la.std((0, 1)) + 1e-3)) + lb.mean((0, 1))
    ed = cv2.cvtColor(np.clip(la, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    # mask: what changed, kept inside the chain's target area, soft edges
    base = cv2.imread(prev_frame(scene, move))
    if base.shape != m0.shape: base = cv2.resize(base, (m0.shape[1], m0.shape[0]))
    prev = base[y0:y1, x0:x1]
    # changed against the master OR against the previous frame (so a foot raised in
    # an earlier move is cleared when it comes down)
    d0 = np.abs(ed.astype(np.float32) - orig.astype(np.float32)).max(2)
    d1 = np.abs(ed.astype(np.float32) - prev.astype(np.float32)).max(2)
    diff = cv2.GaussianBlur(np.maximum(d0, d1), (0, 0), 3)
    m = np.clip((diff - 12) / 25, 0, 1)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
    m = cv2.dilate(m, np.ones((19, 19), np.uint8))
    if pl['chains'][name].get('egg_only'):
        # take only the egg (body colour, legs, eyes, hearts) from Gemini, old or new place,
        # so the set round it (rim, cliff) never changes from frame to frame
        lo, hi = pl['chains'][name]['egg_only']
        smin = pl['chains'][name].get('sat', 70)   # body saturation floor (beige ~85, terracotta 70)
        vmin = pl['chains'][name].get('vmin', 60)  # body brightness floor (lilac 95: the pink drop is darker)
        def eggpix(im):
            hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(int); hh, ss, vv = hsv[..., 0], hsv[..., 1], hsv[..., 2]
            body = (hh >= lo) & (hh <= hi) & (ss > smin) & (vv > vmin)
            legs = (hh >= 6) & (hh <= 26) & (ss > 30) & (ss < 160) & (vv > 70)
            eyes = (vv > 190) & (ss < 60)
            hearts = ((hh < 6) | (hh > 170)) & (ss > 130) & (vv > 90)
            e = (body | legs | eyes | hearts).astype(np.uint8)
            e = cv2.morphologyEx(e, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
            near = cv2.dilate(body.astype(np.uint8), np.ones((121, 121), np.uint8)) > 0   # parts must sit by the body
            return (e > 0) & near
        # where the egg was: the egg taken at this chain's last move (saved), else found in the master
        mdir = os.path.join(ROOT, 'build', 'out', scene + '_eggmasks'); os.makedirs(mdir, exist_ok=True)
        done = [int(k) for k, v in pl['moves'].items() if v == name and int(k) < move and os.path.exists(os.path.join(mdir, f'{int(k):02d}.png'))]
        was = eggpix(orig)   # every place the egg has been in this chain so far
        for k in done: was |= cv2.imread(os.path.join(mdir, f'{k:02d}.png'), 0) > 0
        now = eggpix(ed)
        cv2.imwrite(os.path.join(mdir, f'{move:02d}.png'), now.astype(np.uint8) * 255)
        keep = cv2.dilate(now.astype(np.uint8), np.ones((25, 25), np.uint8)) | cv2.dilate(was.astype(np.uint8), np.ones((41, 41), np.uint8))
        keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((31, 31), np.uint8))
        m = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 4)
        gy = pl['chains'][name].get('ground_y')
        if gy is not None:
            # the ground never changes: below ground_y the frame is one fixed ground (the
            # master with the egg's first feet painted out), plus the egg's feet of this move
            gl = max(int(gy - y0), 0)
            gp = pl['chains'][name].get('ground_plate')   # the empty ground, made once (see HANDOFF)
            g0 = cv2.imread(os.path.join(cdir(scene), gp))[y0:y1, x0:x1] if gp else orig.copy()
            # the feet: whatever in Gemini's picture differs from the ground, close to the egg
            dg = np.abs(ed.astype(np.float32) - g0.astype(np.float32)).max(2)
            hv = cv2.cvtColor(ed, cv2.COLOR_BGR2HSV).astype(int)
            bod = ((hv[..., 0] >= lo) & (hv[..., 0] <= hi) & (hv[..., 1] > 70) & (hv[..., 2] > 60)).astype(np.uint8)
            bod = cv2.morphologyEx(bod, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
            # legs hang under the body: the zone reaches down from it, not out to the sides
            near = (cv2.dilate(now.astype(np.uint8), np.ones((41, 41), np.uint8)) |
                    cv2.dilate(bod, np.ones((260, 61), np.uint8), anchor=(30, 259))) > 0
            feet = ((cv2.GaussianBlur(dg, (0, 0), 2) > 28) & near & (hv[..., 2] > 85) & (hv[..., 1] < 170)) | now
            feet = cv2.morphologyEx(feet.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
            n_, lab_, st_, _ = cv2.connectedComponentsWithStats(feet)
            feet = np.isin(lab_, [i for i in range(1, n_) if st_[i, cv2.CC_STAT_AREA] > 300]).astype(np.uint8)
            feet = cv2.GaussianBlur(cv2.dilate(feet, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 1.5)
            gm = np.zeros_like(m); gm[gl:] = 1; gm = cv2.GaussianBlur(gm, (0, 0), 6)
            prev[:] = (g0 * gm[..., None] + prev * (1 - gm[..., None])).astype(np.uint8)
            base[y0:y1, x0:x1] = prev
            m = m * (1 - gm) + feet * gm
    tx0, ty0, tx1, ty1 = b['target']
    if 'paste_target' in pl['chains'][name]:   # paste area wider than the target the close-up was cut round
        H0, W0 = m0.shape[:2]; pt = pl['chains'][name]['paste_target']
        tx0, ty0, tx1, ty1 = int(pt[0] * W0), int(pt[1] * H0), int(pt[2] * W0), int(pt[3] * H0)
    tgt = np.zeros((h, w), np.float32)
    tgt[max(0, ty0 - y0):ty1 - y0, max(0, tx0 - x0):tx1 - x0] = 1
    fe = pl['chains'][name].get('feather', 10)   # soft edge of the target area, pixels
    tgt = cv2.GaussianBlur(tgt, (0, 0), fe)
    for ex in pl['chains'][name].get('exclude', []):   # eggs beside the target that must not change
        ex = [ex[0] * m0.shape[1] - x0, ex[1] * m0.shape[0] - y0, ex[2] * m0.shape[1] - x0, ex[3] * m0.shape[0] - y0]
        em = np.zeros((h, w), np.float32)
        cv2.ellipse(em, (int((ex[0] + ex[2]) / 2), int((ex[1] + ex[3]) / 2)), (int((ex[2] - ex[0]) / 2), int((ex[3] - ex[1]) / 2)), 0, 0, 360, 1, -1)
        tgt = tgt * (1 - cv2.GaussianBlur(em, (0, 0), 3))
    m = cv2.GaussianBlur(np.minimum(m, tgt), (0, 0), min(6, fe))[..., None]
    out = base.copy()
    out[y0:y1, x0:x1] = (ed * m + base[y0:y1, x0:x1] * (1 - m)).astype(np.uint8)
    dst = os.path.join(fdir(scene), f'{move:02d}.png')
    cv2.imwrite(dst, out)
    print(f'move {move:02d} ({name}){"" if ok else " [not aligned]"}: changed {float((m > 0.5).mean()) * 100:.1f}% of the close-up -> {dst}')


def egg_mask(H, W, box):
    """egg-shaped mask on a body box: a bit wider below the middle than above."""
    x0, y0, x1, y1 = box
    cx, rx = (x0 + x1) / 2, (x1 - x0) / 2
    pts = []
    for u in np.linspace(-1, 1, 120):
        half = rx * np.sqrt(max(0.0, 1 - u * u)) * (1 + 0.12 * u) / 1.12 * 0.99
        pts.append((cx + half, y0 + (u + 1) / 2 * (y1 - y0)))
    pts = pts + [(2 * cx - x, y) for x, y in reversed(pts)]
    m = np.zeros((H, W), np.float32)
    cv2.fillPoly(m, [np.int32(pts)], 1)
    return m


def transplant(scene, move, spec, pl):
    m0 = cv2.imread(master(scene)); H, W = m0.shape[:2]
    base = spec.get('base')   # build on this move's frame instead of the previous one
    out = cv2.imread(os.path.join(fdir(scene), f'{int(base):02d}.png') if base is not None else prev_frame(scene, move))
    if out.shape != m0.shape: out = cv2.resize(out, (W, H))
    if 'clear' in spec:       # take an egg off the drop: refill its ovals column by column
        cm = np.zeros((H, W), np.uint8)
        for cx, cy, ax, ay in spec['clear']:   # ovals round the egg, its eyes and its legs
            cv2.ellipse(cm, (cx, cy), (ax, ay), 0, 0, 360, 255, -1)
        ys, xs = np.nonzero(cm); x0, x1 = xs.min(), xs.max() + 1
        cm[:, :spec.get('clear_x0', 0)] = 0
        hsv = cv2.cvtColor(out, cv2.COLOR_BGR2HSV).astype(int)
        other = (hsv[..., 0] <= 22) & (hsv[..., 1] > 120) & (hsv[..., 2] > 90)   # the orange egg next door stays
        other = cv2.morphologyEx(other.astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)) > 0
        other[:, spec.get('other_x1', W):] = False   # only the egg beside the hole, not the hearts
        other |= (hsv[..., 0] >= 35) & (hsv[..., 0] <= 85) & (hsv[..., 1] > 50)   # the clay grass of the rim stays too
        cm[other] = 0
        # fill each row between the drop just left and just right of the hole (the drop
        # changes going down, hardly across); a side that is another egg is not used
        # the drop is a smooth wash: darker going down, pinker to the right. Model it from a
        # clean column left of the hole and one at the right edge, rows with no clean pixel
        # filled from the rows round them, and lay the model over the hole and well past it
        f = out.astype(np.float32)
        bad = other | (cm > 0)
        ys = np.nonzero(cm.any(1))[0]; ya, yb = max(ys.min() - 60, 0), min(ys.max() + 60, H - 1)
        xs = np.nonzero(cm.any(0))[0]; xa, xb = xs.min(), min(xs.max(), W - 1)
        hh, ss, vv = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        voidlike = (vv < 150) & ~((hh >= 4) & (hh <= 28) & (ss > 60))   # dark wash, not lit clay
        def column(x0_, x1_):
            prof = np.full((H, 3), np.nan, np.float32)
            for y in range(ya, yb + 1):
                ok = ~bad[y, x0_:x1_] & voidlike[y, x0_:x1_]
                if ok.sum() >= 3: prof[y] = np.median(f[y, x0_:x1_][ok], axis=0)
            rows = np.arange(H); good = ~np.isnan(prof[:, 0])
            for ch in range(3): prof[:, ch] = np.interp(rows, rows[good], prof[good, ch])
            return cv2.GaussianBlur(prof[:, None, :], (1, 0), sigmaX=0.1, sigmaY=12)[:, 0, :]
        R = column(max(W - 9, xb + 1), W) if xb < W - 4 else column(W - 9, W)
        # the left side is darker by a steady factor: measure it where the left is clean
        lk = []
        for y in range(ya, yb + 1):
            ok = ~bad[y, max(xa - 14, 0):xa] & voidlike[y, max(xa - 14, 0):xa]
            if ok.sum() >= 5: lk.append(np.median(f[y, max(xa - 14, 0):xa][ok], axis=0) / np.maximum(R[y], 1))
        k = np.clip(np.median(lk, axis=0), 0.3, 1.2) if lk else np.ones(3, np.float32)
        t = np.clip((np.arange(W) - xa) / max(W - 1 - xa, 1), 0, 1)[None, :, None]
        model = R[:, None, :] * (k[None, None, :] * (1 - t) + t)
        model = model + np.random.default_rng(1).normal(0, 2.0, f.shape)
        if spec.get('plate'):   # the empty set itself (assets): its drop, matched to the frame round the hole
            pl_ = cv2.imread(os.path.join(ROOT, spec['plate'])).astype(np.float32)
            if pl_.shape != f.shape: pl_ = cv2.resize(pl_, (W, H))
            ring = (cv2.dilate(cm, np.ones((41, 41), np.uint8)) > 0) & (cm == 0) & ~other & voidlike
            if ring.sum() > 200:
                pl_ = (pl_ - pl_[ring].mean(0)) * (f[ring].std(0) / (pl_[ring].std(0) + 1e-3)) + f[ring].mean(0)
            model = pl_
        other = cv2.dilate(cv2.morphologyEx(other.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)), np.ones((5, 5), np.uint8)) > 0
        wide = cv2.dilate(cm, np.ones((51, 51), np.uint8)).astype(np.float32) / 255
        wide[:max(ys.min() - 4, 0)] = 0   # not up into the haze: its edge is the set's own
        wide[other] = 0
        wide = np.maximum(cv2.GaussianBlur(wide, (0, 0), 10), cm / 255.0)
        wide[other] = 0
        wide = cv2.GaussianBlur(wide, (0, 0), 1.5)
        mm = wide[..., None]
        for cx, cy, ax, ay in spec.get('keep', []):   # an egg beside the hole stays as it was
            km = np.zeros((H, W), np.float32); cv2.ellipse(km, (cx, cy), (ax, ay), 0, 0, 360, 1, -1)
            mm = mm * (1 - cv2.GaussianBlur(km, (0, 0), 1.5)[..., None])
        out = np.clip(model * mm + f * (1 - mm), 0, 255).astype(np.uint8)
    if not spec.get('eggs'):
        dst = os.path.join(fdir(scene), f'{move:02d}.png'); cv2.imwrite(dst, out)
        return print(f'move {move:02d} (cleared) -> {dst}')
    src = cv2.imread(os.path.join(cdir(scene), spec['src']))
    for name in spec['eggs']:
        e = pl['transplants']['eggs'][name]
        sb, db = e['src'], e['dst']
        sx = (db[2] - db[0]) / (sb[2] - sb[0]); sy = (db[3] - db[1]) / (sb[3] - sb[1])
        M = np.float32([[sx, 0, db[0] - sx * sb[0]], [0, sy, db[1] - sy * sb[1]]])
        wsrc = cv2.warpAffine(src, M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
        mask = egg_mask(H, W, db)
        for b in e.get('extra_src', []):   # eyes that stick out of the body
            p0 = M @ np.float32([b[0], b[1], 1]); p1 = M @ np.float32([b[2], b[3], 1])
            cv2.ellipse(mask, (int((p0[0] + p1[0]) / 2), int((p0[1] + p1[1]) / 2)), (int((p1[0] - p0[0]) / 2), int((p1[1] - p0[1]) / 2)), 0, 0, 360, 1, -1)
        if e['mode'] == 'eyes':
            x0, y0, x1, y1 = e['eyes_dst']; ov = np.zeros((H, W), np.float32)
            cv2.ellipse(ov, ((x0 + x1) // 2, (y0 + y1) // 2), ((x1 - x0) // 2, (y1 - y0) // 2), 0, 0, 360, 1, -1)
            mask = np.minimum(mask, cv2.GaussianBlur(ov, (0, 0), 6))
        # colour: match the egg to the same egg in the master (not when it moved: match false)
        body = np.zeros((H, W), np.uint8)
        cv2.ellipse(body, ((db[0] + db[2]) // 2, (db[1] + db[3]) // 2), ((db[2] - db[0]) * 4 // 10, (db[3] - db[1]) * 4 // 10), 0, 0, 360, 1, -1)
        la = cv2.cvtColor(wsrc, cv2.COLOR_BGR2LAB).astype(np.float32)
        lb = cv2.cvtColor(m0, cv2.COLOR_BGR2LAB).astype(np.float32)
        sel = body > 0
        if e.get('match', True):
            la = (la - la[sel].mean(0)) * (lb[sel].std(0) / (la[sel].std(0) + 1e-3)) + lb[sel].mean(0)
            wsrc = cv2.cvtColor(np.clip(la, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
        mask = cv2.GaussianBlur(mask, (0, 0), 1.5)[..., None]
        out = (wsrc * mask + out * (1 - mask)).astype(np.uint8)
    dst = os.path.join(fdir(scene), f'{move:02d}.png')
    cv2.imwrite(dst, out)
    print(f'move {move:02d} (transplant {", ".join(spec["eggs"])}) -> {dst}')


def sheet(scene):
    im = cv2.imread(master(scene)).copy()
    for name, b in boxes(scene, im).items():
        cv2.rectangle(im, tuple(b['crop'][:2]), tuple(b['crop'][2:]), (255, 255, 255), 3)
        cv2.rectangle(im, tuple(b['target'][:2]), tuple(b['target'][2:]), (0, 0, 255), 4)
        cv2.putText(im, name, (b['target'][0] + 10, b['target'][1] + 50), cv2.FONT_HERSHEY_SIMPLEX, 1.8, (0, 0, 255), 5)
    p = os.path.join(cdir(scene), 'sheet.jpg')
    cv2.imwrite(p, cv2.resize(im, None, fx=0.5, fy=0.5)); print(p)


if __name__ == '__main__':
    a = sys.argv[1:]
    if len(a) < 2: sys.exit(__doc__)
    cmd, scene = a[0], a[1]
    if cmd == 'cut': cut(scene, *a[2:5])
    elif cmd == 'sheet': sheet(scene)
    elif cmd == 'paste':
        if a[2] == 'all':
            pl = plan(scene)
            ks = set(pl['moves']) | {k for k in pl.get('transplants', {}) if k.isdigit()}
            for k in sorted(ks, key=int):
                if k in pl.get('transplants', {}) or find(cdir(scene), f'{int(k):02d}'): paste(scene, k)
        else: paste(scene, a[2])
    else: sys.exit(__doc__)
