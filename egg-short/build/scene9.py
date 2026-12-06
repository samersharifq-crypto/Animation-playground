"""Scene 9, the pull-back: the camera moves back in three steps from the empty rim (scene 8's
last frame) and shows, below and around the clifftop, a huge heap of faded broken eggshells
that never ends. The orange bird circles over it, sad, then rises and leaves the frame.

The wider views come from Gemini, one step at a time. For each step a canvas is made: the
last view, shrunk by `step.scale` and set into a frame whose border is a blurred, darker
stretch of it (Z1_in.png), or plain white (Z1_in_white.png). Gemini fills the border. Its
picture is locked onto the canvas (SIFT, only the sharp middle) and the middle is put back
with our own pixels, so every level holds the one before it exactly: L1.png, L2.png, L3.png.
step.mode "cut" (used): each step back is a cut to Gemini's whole picture (Gemini redraws
the clifftop, so our own middle never meets its border cleanly), and inside each shot the
camera keeps easing back a little (push 1 -> 0, drift). step.mode "zoom": a smooth zoom
between the levels with our pixels kept in the middle and soft edges (soft, soft_bottom).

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


def scrub(img, fixes):
    """take out things Gemini added that must not be there (Z2: tiny people on the heap).
    Each fix: box [x0, y0, x1, y1] in the picture's own px; with dx, dy the box is covered by
    the patch that far away (soft edge), without them it is inpainted."""
    img = img.copy()
    for f in fixes:
        x0, y0, x1, y1 = f['box']
        if 'dx' in f:
            src = img[y0 + f.get('dy', 0):y1 + f.get('dy', 0), x0 + f['dx']:x1 + f['dx']].astype(np.float32)
            m = np.zeros((y1 - y0, x1 - x0), np.float32); e = max(3, (x1 - x0) // 8)
            m[e:-e, e:-e] = 1; m = cv2.GaussianBlur(m, (0, 0), e / 2)[..., None]
            img[y0:y1, x0:x1] = (src * m + img[y0:y1, x0:x1] * (1 - m)).astype(np.uint8)
        else:
            m = np.zeros(img.shape[:2], np.uint8); m[y0:y1, x0:x1] = 255
            img = cv2.inpaint(img, m, 7, cv2.INPAINT_TELEA)
    return img


def find_prev(img, prev, guess, native):
    """where the last view sits in Gemini's picture (already W x H): scale s and top-left o.
    Gemini often reframes the canvas a little, so this is measured, not assumed. SIFT on the
    last view shrunk to about its size there (guess), RANSAC similarity, no rotation kept."""
    H, W = prev.shape[:2]
    r = min(1.0, native / W)   # match at Gemini's own resolution: upscaled pictures match badly
    img = cv2.resize(img, (int(W * r), int(H * r)), interpolation=cv2.INTER_AREA)
    k = guess * r * 1.1
    small = cv2.resize(prev, (int(W * k), int(H * k)), interpolation=cv2.INTER_AREA)
    sift = cv2.SIFT_create(8000)
    k1, d1 = sift.detectAndCompute(cv2.cvtColor(small, cv2.COLOR_BGR2GRAY), None)
    k2, d2 = sift.detectAndCompute(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), None)
    if d1 is None or d2 is None: return None, 0
    ms = [a for a, b in cv2.BFMatcher().knnMatch(d1, d2, k=2) if a.distance < 0.8 * b.distance]
    if len(ms) < 8: return None, len(ms)
    M, inl = cv2.estimateAffinePartial2D(np.float32([k1[m.queryIdx].pt for m in ms]),
                                         np.float32([k2[m.trainIdx].pt for m in ms]),
                                         method=cv2.RANSAC, ransacReprojThreshold=2.5, maxIters=8000)
    if M is None: return None, 0
    sc = np.hypot(M[0, 0], M[1, 0]) * k / r
    return (float(sc), np.array([M[0, 2], M[1, 2]], float) / r), int(inl.sum())


def level(prev, pl, n):
    """level n: Gemini's wider picture with our last view set back in where Gemini put it.
    -> (picture, (s, o), real?)"""
    H, W = prev.shape[:2]; s0, o0 = geom(pl, W, H)
    src = crops.find(C, f'Z{n}')
    if not src:
        print(f'level {n}: Z{n} has not come, the blurred canvas stands in (preview)')
        return canvas(prev, pl)[0], (s0, o0), False
    raw = scrub(cv2.imread(src), pl.get('scrub', {}).get(os.path.basename(src), []))
    if raw.shape[1] < W * 0.5: print(f'level {n}: {os.path.basename(src)} is only {raw.shape[1]} px wide: ask for the full size')
    img = cv2.resize(crops.fit(raw, raw.shape[1], int(round(raw.shape[1] * H / W))), (W, H), interpolation=cv2.INTER_CUBIC)
    g = pl.get('levels', {}).get(str(n))
    if g:   # set by hand in plan.json
        geo, pts = (g['s'], np.array(g['o'], float)), -1
    else:
        geo, pts = find_prev(img, prev, s0, raw.shape[1])
        if geo is None or pts < 8:
            if pl['step'].get('mode', 'cut') != 'cut':
                print(f'level {n}: {os.path.basename(src)} would not lock ({pts} points): the canvas stands in'); return canvas(prev, pl)[0], (s0, o0), False
            # a cut needs no lock: Gemini redrew it all. Taken whole, colours eased halfway to ours
            print(f'level {n}: {os.path.basename(src)} redrawn by Gemini ({pts} points): taken whole, as a cut')
            a = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32); b = cv2.cvtColor(prev, cv2.COLOR_BGR2LAB).astype(np.float32)
            a = a + 0.5 * (b.reshape(-1, 3).mean(0) - a.reshape(-1, 3).mean(0))
            return cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR), (s0, o0), True
    s, o = geo
    print(f'level {n}: {os.path.basename(src)} locked on {pts} points, our view at {s:.3f} of the width, top-left ({o[0] / W:.3f}, {o[1] / H:.3f})'
          + ('' if pts < 0 or pts >= 25 else '  (weak: check it)'))
    M = np.float32([[s, 0, o[0]], [0, s, o[1]]])
    ours = cv2.warpAffine(prev, M, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
    inner = cv2.warpAffine(np.ones((H, W), np.float32), M, (W, H))
    # colours as ours, measured on the middle
    a = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32); b = cv2.cvtColor(ours, cv2.COLOR_BGR2LAB).astype(np.float32)
    sel = inner > 0.99
    a = (a - a[sel].mean(0)) * (b[sel].std(0) / (a[sel].std(0) + 1e-3)) + b[sel].mean(0)
    k = pl['step'].get('fade', 0.0)   # the heap a little paler than the clifftop
    if k:
        a[..., 1:] = 128 + (a[..., 1:] - 128) * (1 - k * (1 - inner[..., None]))
    img = cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)
    if pl['step'].get('mode', 'cut') == 'cut':   # Gemini's whole picture: a cut, no seam to hide
        return img, (s, o), True
    fe = max(2.0, pl['step'].get('feather', 0.025) * W * s)
    m = cv2.GaussianBlur(cv2.erode(inner, np.ones((int(fe * 2) | 1,) * 2, np.uint8)), (0, 0), fe / 2)[..., None]
    return (ours * m + img * (1 - m)).astype(np.uint8), (s, o), True


def levels(pl, base):
    L, G = [base], [None]
    for n in range(1, N + 1):
        ln, geo, ok = level(L[-1], pl, n)
        if ok:   # a real level: keep it, and make the canvas for the next step (unless its picture came)
            cv2.imwrite(os.path.join(C, f'L{n}.png'), ln)
            if n < N and not crops.find(C, f'Z{n + 1}'):
                for white, suf in ((False, ''), (True, '_white')):
                    cv2.imwrite(os.path.join(C, f'Z{n + 1}_in{suf}.png'), canvas(ln, pl, white)[0])
        L.append(ln); G.append(geo)
    return L, G


def edge_mask(h, w, f, fb):
    """1 inside, falling smoothly to 0 at the sides: f = the soft band as a fraction of the
    width (top, left, right), fb the band at the bottom as a fraction of the height."""
    y = np.arange(h, dtype=np.float32)[:, None]; x = np.arange(w, dtype=np.float32)[None, :]
    def ramp(d, band): return np.ones_like(d) if band <= 0 else np.clip(d / band, 0, 1) ** 2 * (3 - 2 * np.clip(d / band, 0, 1))
    m = ramp(x, f * w) * ramp(w - 1 - x, f * w) * ramp(y, f * w) * ramp(h - 1 - y, fb * h)
    e = max(1, int(w * 0.004)); m[:e] = m[-e:] = 0; m[:, :e] = m[:, -e:] = 0
    return m


def view(L, G, z, soft=None):
    """the camera at level z (0 = scene 8's last frame, N = the widest), as a frame.
    G[n] = (s, o): level n-1 sits in level n at scale s, top-left o.
    soft = (side, bottom): how soft the edge of each nearer view is once the camera has
    moved off it (Gemini never draws the border to meet ours exactly); it grows from 0 as the
    camera leaves a level, so a still camera on a level shows that level as it is."""
    side, bottom = soft or (0.0, 0.0)
    H, W = L[0].shape[:2]
    # T_n: level n px -> level N px, p -> a_n p + b_n
    T = [None] * (N + 1); T[N] = (1.0, np.zeros(2))
    for n in range(N - 1, -1, -1):
        a, b = T[n + 1]; s, o = G[n + 1]; T[n] = (a * s, a * o + b)
    f = min(int(np.floor(z)), N - 1); c = f + 1; t = z - f
    pf, pc = T[f][1], T[c][1]; sf, sc = W * T[f][0], W * T[c][0]
    sz = sf * (sc / sf) ** t; pos = pf + (sz - sf) / (sc - sf) * (pc - pf)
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
        g = float(np.clip((z - n) / 0.6, 0, 1))
        m = edge_mask(img.shape[0], img.shape[1], side * g, bottom * g)
        m = cv2.GaussianBlur(cv2.warpAffine(m, M, (W, H)), (0, 0), 1.0)[..., None]
        out = layer * m + out * (1 - m)
    return np.clip(out, 0, 255).astype(np.uint8)


def view_cut(L, G, n, push, drift):
    """cut mode: level n whole, pushed in by push * drift (0 = as it is) towards where the
    nearer view sits in it, so the camera keeps easing back through each shot."""
    H, W = L[0].shape[:2]; k = 1 + push * drift
    if n > 0: s, o = G[n]; c = o + s * np.array([W / 2, H / 2])
    else: c = np.array([W / 2, H / 2])
    w, h = W / k, H / k
    x0 = float(np.clip(c[0] - w / 2, 0, W - w)); y0 = float(np.clip(c[1] - h / 2, 0, H - h))
    M = np.float32([[k, 0, -x0 * k], [0, k, -y0 * k]])
    return cv2.warpAffine(L[n], M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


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
    L, G = levels(pl, base)
    for k in sorted(pl['moves'], key=int):
        mv = pl['moves'][k]
        if pl['step'].get('mode', 'cut') == 'cut':
            out = view_cut(L, G, int(mv['z']), mv.get('push', 0), pl['step'].get('drift', 0.06))
        else:
            out = view(L, G, mv['z'], (pl['step'].get('soft', 0.08), pl['step'].get('soft_bottom', 0.18)))
        b = mv.get('bird')
        if b and b['by'] > 0:   # by <= 0: it has left the frame
            s, m = bird(b.get('src', 'S1'))
            if b.get('flip'): s, m = s[:, ::-1].copy(), m[:, ::-1].copy()
            out = leave.lay(out, s, m, b['cx'], b['by'], b['h'], b.get('angle', 0), False)
        cv2.imwrite(os.path.join(F, f'{int(k):02d}.png'), out)
        print(f"move {int(k):02d}: camera at {mv['z']:.2f}, push {mv.get('push', 0):.2f}" + (f", bird {b.get('src', 'S1')} at ({b['cx']}, {b['by']}) {b['h']} px" if b else ''))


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
