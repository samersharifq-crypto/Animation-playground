"""Scene 9, the pull-back: the camera moves back in three steps from the empty rim (scene 8's
last frame) and shows, below and around the clifftop, a huge heap of faded broken eggshells
that never ends. The orange bird circles over it, sad, then rises and leaves the frame.

The wider views come from Gemini, one step at a time. For each step a canvas is made: the
last view, shrunk by `step.scale` and set into a frame whose border is a blurred, darker
stretch of it (Z1_in.png), or plain white (Z1_in_white.png). Gemini fills the border. Its
picture is locked onto the canvas (SIFT, only the sharp middle) and the middle is put back
with our own pixels, so every level holds the one before it exactly: L1.png, L2.png, L3.png.
The camera then zooms smoothly between the levels (a motion-control dolly), each drawing on
twos like the rest of the film.

  python3 build/scene9.py prep     # frames/scene9/00.png, crops/scene9/Z1_in.png (+ white)
  python3 build/scene9.py          # levels from what has come, the next canvas, frames 01 ...

A level whose picture has not come yet is its blurred canvas, so the whole scene can be
timed and heard before Gemini's pictures come (preview only).

Bird: cut out of S1 / S2 (sad gliding / wings up, from Gemini on B06) or B06 until they
come, and laid on each frame in frame px ("moves" in crops/scene9/plan.json: z = camera
level 0..3, bird = src, cx, by, h, flip, angle).
"""
import os, shutil, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import crops, leave
import scene8

SCENE = 'scene9'
C, F = crops.cdir(SCENE), crops.fdir(SCENE)
N = 3   # pull-back steps


def plan(): return crops.plan(SCENE)


def clean(im):
    """scene 8's frames carry a bright junk line on the last rows and column: repeat the row/column above it."""
    im = im.copy(); im[-7:] = im[-8]; im[:, -2:] = im[:, -3:-2]
    return im


def geom(pl, W, H):
    s = pl['step']['scale']; ox, oy = pl['step']['at']
    return s, np.array([ox * W, oy * H])


def canvas(prev, pl, white=False):
    """the last view shrunk into a frame of the same size; the border to be filled by Gemini."""
    H, W = prev.shape[:2]; s, o = geom(pl, W, H)
    small = cv2.resize(prev, (int(round(W * s)), int(round(H * s))), interpolation=cv2.INTER_AREA)
    h, w = small.shape[:2]; x0, y0 = int(round(o[0])), int(round(o[1]))
    if white:
        out = np.full_like(prev, 255)
    else:   # the picture stretched out by mirroring, blurred and a little darker
        big = cv2.copyMakeBorder(small, y0, H - y0 - h, x0, W - x0 - w, cv2.BORDER_REFLECT)
        out = (cv2.GaussianBlur(big, (0, 0), W * 0.03) * 0.8).astype(np.uint8)
    out[y0:y0 + h, x0:x0 + w] = small
    return out, (x0, y0, x0 + w, y0 + h)


def lock_into(img, can, rect, pad=0.06):
    """Gemini's picture similarity-locked onto the canvas, on the sharp middle only."""
    H, W = can.shape[:2]; img = crops.fit(img, W, H)
    x0, y0, x1, y1 = rect; p = int(pad * (x1 - x0))
    mk = np.zeros((H, W), np.uint8); mk[y0 + p:y1 - p, x0 + p:x1 - p] = 255
    sift = cv2.SIFT_create(6000)
    k1, d1 = sift.detectAndCompute(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), None)
    k2, d2 = sift.detectAndCompute(cv2.cvtColor(can, cv2.COLOR_BGR2GRAY), mk)
    if d1 is None or d2 is None: return img, 0
    ms = [a for a, b in cv2.BFMatcher().knnMatch(d1, d2, k=2) if a.distance < 0.75 * b.distance]
    if len(ms) < 12: return img, len(ms)
    M, inl = cv2.estimateAffinePartial2D(np.float32([k1[m.queryIdx].pt for m in ms]),
                                         np.float32([k2[m.trainIdx].pt for m in ms]),
                                         method=cv2.RANSAC, ransacReprojThreshold=4.0)
    if M is None: return img, 0
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), int(inl.sum())


def level(prev, pl, n):
    """level n: Gemini's wider picture with our last view set back into its middle."""
    can, rect = canvas(prev, pl)
    src = crops.find(C, f'Z{n}')
    if not src:
        print(f'level {n}: Z{n} has not come, the blurred canvas stands in (preview)')
        return can, False
    img, pts = lock_into(cv2.imread(src), can, rect)
    print(f'level {n}: {os.path.basename(src)} locked on {pts} points' + ('' if pts >= 25 else '  (weak: check it)'))
    x0, y0, x1, y1 = rect
    inner = np.zeros(can.shape[:2], np.float32); inner[y0:y1, x0:x1] = 1
    # colours as ours, measured on the middle
    a = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32); b = cv2.cvtColor(can, cv2.COLOR_BGR2LAB).astype(np.float32)
    sel = inner > 0
    a = (a - a[sel].mean(0)) * (b[sel].std(0) / (a[sel].std(0) + 1e-3)) + b[sel].mean(0)
    k = pl['step'].get('fade', 0.0)   # the heap a little paler than the clifftop
    if k:
        a[..., 1:] = 128 + (a[..., 1:] - 128) * (1 - k * (1 - inner[..., None]))
    img = cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    fe = pl['step'].get('feather', 0.025) * (x1 - x0)
    m = cv2.GaussianBlur(cv2.erode(inner, np.ones((int(fe * 2) | 1,) * 2, np.uint8)), (0, 0), fe / 2)[..., None]
    return (can * m + img * (1 - m)).astype(np.uint8), True


def levels(pl, base):
    L = [base]
    for n in range(1, N + 1):
        ln, ok = level(L[-1], pl, n)
        if ok:   # a real level: keep it, and make the canvas for the next step (unless its picture came)
            cv2.imwrite(os.path.join(C, f'L{n}.png'), ln)
            if n < N and not crops.find(C, f'Z{n + 1}'):
                for white, suf in ((False, ''), (True, '_white')):
                    cv2.imwrite(os.path.join(C, f'Z{n + 1}_in{suf}.png'), canvas(ln, pl, white)[0])
        L.append(ln)
    return L


def view(L, pl, z):
    """the camera at level z (0 = scene 8's last frame, N = the widest), as a frame."""
    H, W = L[0].shape[:2]; s, o = geom(pl, W, H)
    # T_n: level n px -> level N px, p -> a_n p + b_n
    T = [None] * (N + 1); T[N] = (1.0, np.zeros(2))
    for n in range(N - 1, -1, -1):
        a, b = T[n + 1]; T[n] = (a * s, a * o + b)
    f = min(int(np.floor(z)), N - 1); c = f + 1; t = z - f
    size = lambda zz: W * s ** (N - zz)
    pf, pc = T[f][1], T[c][1]; sf, sc = size(f), size(c)
    sz = size(z); pos = pf + (sz - sf) / (sc - sf) * (pc - pf)
    out = np.zeros_like(L[0], np.float32); k0 = W / sz
    for n in range(N, -1, -1):
        a, b = T[n]; k = a * k0
        if k * W < 40: continue
        img = L[n]
        if k < 1:   # shrink first, so the warp does not alias
            img = cv2.resize(img, (max(1, int(W * k)), max(1, int(H * k))), interpolation=cv2.INTER_AREA)
            kk = W * k / img.shape[1]; k_eff = kk
        else: k_eff = k
        M = np.float32([[k_eff, 0, (b[0] - pos[0]) * k0], [0, k_eff, (b[1] - pos[1]) * k0]])
        layer = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)
        if n == N: out = layer.astype(np.float32); continue
        m = np.zeros(img.shape[:2], np.float32); e = max(1, int(img.shape[1] * 0.004)); m[e:-e, e:-e] = 1
        m = cv2.GaussianBlur(cv2.warpAffine(m, M, (W, H)), (0, 0), 1.0)[..., None]
        out = layer * m + out * (1 - m)
    return np.clip(out, 0, 255).astype(np.uint8)


_birds = {}

def bird(src):
    """the bird cut out of a Gemini picture (S1, S2, or B06 until they come), coloured as in scene 8."""
    name = src if crops.find(C, src) else 'B06'
    if name in _birds: return _birds[name]
    pl = plan()
    if name == 'B06':
        s, m = scene8.cut(os.path.join(crops.cdir('scene8'), 'B06.jpg'), crops.plan('scene8')['boxes']['B06.jpg'])
    else:
        s, m = scene8.cut(crops.find(C, name), pl.get('boxes', {}).get(name))
    ref = cv2.imread(os.path.join(crops.fdir('scene8'), '06.png'))
    rm = scene8.orange(ref); rm[int(rm.shape[0] * 0.7):] = 0
    s = leave.match(s, m, ref, rm, (m & scene8.orange(s)).astype(np.uint8))
    _birds[name] = (s, m); return s, m


def build():
    pl = plan(); base = clean(cv2.imread(crops.master(SCENE)))
    L = levels(pl, base)
    for k in sorted(pl['moves'], key=int):
        mv = pl['moves'][k]; out = view(L, pl, mv['z'])
        b = mv.get('bird')
        if b and b['by'] > 0:   # by <= 0: it has left the frame
            s, m = bird(b.get('src', 'S1'))
            if b.get('flip'): s, m = s[:, ::-1].copy(), m[:, ::-1].copy()
            out = leave.lay(out, s, m, b['cx'], b['by'], b['h'], b.get('angle', 0), False)
        cv2.imwrite(os.path.join(F, f'{int(k):02d}.png'), out)
        print(f"move {int(k):02d}: camera at {mv['z']:.2f}" + (f", bird {b.get('src', 'S1')} at ({b['cx']}, {b['by']}) {b['h']} px" if b else ''))


def prep():
    os.makedirs(F, exist_ok=True); os.makedirs(C, exist_ok=True)
    shutil.copy(os.path.join(crops.fdir('scene8'), '09.png'), os.path.join(F, '00.png'))
    shutil.copy(os.path.join(crops.cdir('scene8'), 'B06.jpg'), os.path.join(C, 'S_in.jpg'))
    base = clean(cv2.imread(os.path.join(F, '00.png'))); pl = plan()
    can, _ = canvas(base, pl); wh, _ = canvas(base, pl, white=True)
    cv2.imwrite(os.path.join(C, 'Z1_in.png'), can); cv2.imwrite(os.path.join(C, 'Z1_in_white.png'), wh)
    print('frames/scene9/00.png, crops/scene9/Z1_in.png, Z1_in_white.png, S_in.jpg')


if __name__ == '__main__':
    prep() if sys.argv[1:] == ['prep'] else build()
