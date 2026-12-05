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


def cut(scene):
    im = cv2.imread(master(scene))
    os.makedirs(cdir(scene), exist_ok=True)
    for name, b in boxes(scene, im).items():
        x0, y0, x1, y1 = b['crop']
        c = im[y0:y1, x0:x1]
        s = max(1.0, 1200 / c.shape[0])
        c = cv2.resize(c, None, fx=s, fy=s, interpolation=cv2.INTER_LANCZOS4)
        p = os.path.join(cdir(scene), f'{name}_in.png')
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
    pl = plan(scene); name = pl['moves'][str(move)]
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
    tx0, ty0, tx1, ty1 = b['target']
    tgt = np.zeros((h, w), np.float32)
    tgt[max(0, ty0 - y0):ty1 - y0, max(0, tx0 - x0):tx1 - x0] = 1
    tgt = cv2.GaussianBlur(tgt, (0, 0), 10)
    m = cv2.GaussianBlur(np.minimum(m, tgt), (0, 0), 6)[..., None]
    out = base.copy()
    out[y0:y1, x0:x1] = (ed * m + base[y0:y1, x0:x1] * (1 - m)).astype(np.uint8)
    dst = os.path.join(fdir(scene), f'{move:02d}.png')
    cv2.imwrite(dst, out)
    print(f'move {move:02d} ({name}){"" if ok else " [not aligned]"}: changed {float((m > 0.5).mean()) * 100:.1f}% of the close-up -> {dst}')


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
    if cmd == 'cut': cut(scene)
    elif cmd == 'sheet': sheet(scene)
    elif cmd == 'paste':
        if a[2] == 'all':
            for k in sorted(plan(scene)['moves'], key=int):
                if find(cdir(scene), f'{int(k):02d}'): paste(scene, k)
        else: paste(scene, a[2])
    else: sys.exit(__doc__)
