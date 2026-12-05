"""Crop-edit-paste: Gemini ignores small changes on small eggs in a full 9:16 frame,
so it gets a close-up crop of the egg instead, where the egg is big and the change
is obvious. The edited crop is then aligned and blended back into the full frame.

  # 1) cut a close-up around a box (x0 y0 x1 y1 as fractions of the frame) from the
  #    latest still (or --from NN) and save it as crops/<scene>/NN_in.png
  python3 build/crops.py cut scene1 02 0.70 0.45 0.98 0.75

  # 2) edit crops/<scene>/02_in.png in Gemini, save the result as crops/<scene>/02_out.png

  # 3) paste it back: writes frames/<scene>/02.png
  python3 build/crops.py paste scene1 02

Boxes used for each move are remembered in crops/<scene>/boxes.json, so paste
needs only the move number.
"""
import json, os, re, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EXT = ('.png', '.jpg', '.jpeg', '.webp')


def frames_dir(scene): return os.path.join(ROOT, 'frames', scene)
def crops_dir(scene):
    d = os.path.join(ROOT, 'crops', scene); os.makedirs(d, exist_ok=True); return d


def latest(scene, before=None):
    best = None
    for fn in sorted(os.listdir(frames_dir(scene))):
        m = re.match(r'(\d+)', fn)
        if m and fn.lower().endswith(EXT):
            k = int(m.group(1))
            if before is None or k < before:
                if best is None or k >= best[0]: best = (k, fn)
    if not best: sys.exit('no stills in frames/' + scene)
    return os.path.join(frames_dir(scene), best[1])


def cut(scene, move, x0, y0, x1, y1, src=None):
    move = int(move)
    path = os.path.join(frames_dir(scene), src) if src else latest(scene, before=move)
    im = cv2.imread(path); H, W = im.shape[:2]
    box = [int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H)]
    # square-ish, at least 512 px, so Gemini sees a proper close-up
    c = im[box[1]:box[3], box[0]:box[2]]
    scale = max(1.0, 1024 / max(c.shape[:2]))
    big = cv2.resize(c, None, fx=scale, fy=scale, interpolation=cv2.INTER_LANCZOS4)
    out = os.path.join(crops_dir(scene), f'{move:02d}_in.png')
    cv2.imwrite(out, big)
    bj = os.path.join(crops_dir(scene), 'boxes.json')
    boxes = json.load(open(bj)) if os.path.exists(bj) else {}
    boxes[f'{move:02d}'] = {'src': os.path.basename(path), 'box': box}
    json.dump(boxes, open(bj, 'w'), indent=1)
    print(f'{os.path.basename(path)} -> {out}  ({big.shape[1]}x{big.shape[0]})')


def paste(scene, move):
    move = int(move); key = f'{move:02d}'
    cd = crops_dir(scene)
    info = json.load(open(os.path.join(cd, 'boxes.json')))[key]
    base = cv2.imread(os.path.join(frames_dir(scene), info['src']))
    x0, y0, x1, y1 = info['box']; w, h = x1 - x0, y1 - y0
    orig = base[y0:y1, x0:x1]
    outp = [f for f in os.listdir(cd) if f.startswith(key + '_out') and f.lower().endswith(EXT)]
    if not outp: sys.exit(f'put the Gemini result in crops/{scene}/{key}_out.png')
    ed = cv2.imread(os.path.join(cd, sorted(outp)[-1]))
    # Gemini may return another size or aspect: fit, then lock it onto the original crop
    ed = cv2.resize(ed, (w, h), interpolation=cv2.INTER_AREA)
    orb = cv2.ORB_create(3000)
    g1, g2 = cv2.cvtColor(ed, cv2.COLOR_BGR2GRAY), cv2.cvtColor(orig, cv2.COLOR_BGR2GRAY)
    k1, d1 = orb.detectAndCompute(g1, None); k2, d2 = orb.detectAndCompute(g2, None)
    if d1 is not None and d2 is not None:
        ms = sorted(cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(d1, d2), key=lambda m: m.distance)[:500]
        if len(ms) >= 20:
            M, inl = cv2.estimateAffinePartial2D(np.float32([k1[m.queryIdx].pt for m in ms]),
                                                 np.float32([k2[m.trainIdx].pt for m in ms]),
                                                 method=cv2.RANSAC, ransacReprojThreshold=3.0)
            if M is not None and inl.sum() >= 15 and abs(np.hypot(M[0, 0], M[1, 0]) - 1) < 0.15:
                ed = cv2.warpAffine(ed, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    # match colour to the untouched crop, so the patch does not show
    la, lb = cv2.cvtColor(ed, cv2.COLOR_BGR2LAB).astype(np.float32), cv2.cvtColor(orig, cv2.COLOR_BGR2LAB).astype(np.float32)
    la = (la - la.mean((0, 1))) * (lb.std((0, 1)) / (la.std((0, 1)) + 1e-3)) + lb.mean((0, 1))
    ed = cv2.cvtColor(np.clip(la, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    # blend only where it changed, with soft edges that never reach the crop border
    diff = cv2.GaussianBlur(np.abs(ed.astype(np.float32) - orig.astype(np.float32)).max(2), (0, 0), 3)
    m = np.clip((diff - 10) / 25, 0, 1)
    m = cv2.dilate(m, np.ones((15, 15), np.uint8))
    m = cv2.GaussianBlur(m, (0, 0), 8)
    edge = np.ones((h, w), np.float32); b = max(8, min(w, h) // 12)
    edge[:b] = edge[-b:] = 0; edge[:, :b] = edge[:, -b:] = 0
    m = np.minimum(m, cv2.GaussianBlur(edge, (0, 0), b / 2))[..., None]
    out = base.copy()
    out[y0:y1, x0:x1] = (ed * m + orig * (1 - m)).astype(np.uint8)
    dst = os.path.join(frames_dir(scene), f'{key}.png')
    cv2.imwrite(dst, out)
    print(f'-> {dst}  (changed area {float((m > 0.5).mean()) * 100:.1f}% of the crop)')


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    if a[0] == 'cut':
        src = None
        if '--from' in a: i = a.index('--from'); src = a[i + 1]; a = a[:i] + a[i + 2:]
        cut(a[1], a[2], *map(float, a[3:7]), src=src)
    elif a[0] == 'paste':
        paste(a[1], a[2])
    else:
        sys.exit(__doc__)
