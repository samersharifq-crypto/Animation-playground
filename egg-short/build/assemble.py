"""Turn a folder of hand-generated stills (one Gemini image per puppet move) into a
claymation shot: 12 fps, each still held on twos, camera locked, colours matched,
plus a little glow, gate jitter, exposure flicker and grain. Output 1080x1920.

    python3 build/assemble.py scenes/scene1.json            # frames + silent mp4 + timing
    python3 build/scene_sound.py scenes/scene1.json         # sound, then muxed into the mp4

Stills live in frames/<scene>/ and are named by move number: 00.png (the master
image), 01.png, 02.png ... Retries of the same move may sit next to it as 05b.png,
05c.png: the last one in sort order wins unless the config picks or skips one.
"""
import json, os, re, subprocess, sys, shutil
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
W, H = 1080, 1920
FPS = 12          # animation rate
OUT_FPS = 24      # file rate (each animation frame written twice)
EXT = ('.png', '.jpg', '.jpeg', '.webp')


def load_config(path):
    with open(path) as f:
        c = json.load(f)
    c.setdefault('name', os.path.splitext(os.path.basename(path))[0])
    c.setdefault('frames', os.path.join('frames', c['name']))
    c.setdefault('hold', 2)
    c.setdefault('holds', {})       # {"0": 18, "14": 10}
    c.setdefault('skip', [])        # file names to ignore
    c.setdefault('pick', {})        # {"5": "05b.png"}
    c.setdefault('ref', None)       # move number used as the camera/colour reference
    c.setdefault('colour_region', [0.0, 0.0, 1.0, 0.5])  # x0,y0,x1,y1 of the stable area
    c.setdefault('colour_strength', 0.85)
    c.setdefault('lock', True)       # false: the camera moves on purpose (scene 9 pulls back), no locking
    c.setdefault('glow', {'x': 0.93, 'y': 0.615, 'r': 0.72, 'keys': {}, 'pulse': 0.25})
    c.setdefault('jitter_px', 1.6)
    c.setdefault('flicker', 0.018)
    c.setdefault('grain', 0.022)
    c.setdefault('seed', 11)
    return c


def collect(c):
    """-> list of (move_number, path) in move order, one per move."""
    d = os.path.join(ROOT, c['frames'])
    groups = {}
    for fn in sorted(os.listdir(d)):
        if not fn.lower().endswith(EXT) or fn in c['skip']:
            continue
        m = re.match(r'\D*(\d+)', fn)
        if not m:
            print('  ignored (no number):', fn); continue
        groups.setdefault(int(m.group(1)), []).append(fn)
    out = []
    for k in sorted(groups):
        fn = c['pick'].get(str(k)) or groups[k][-1]
        if len(groups[k]) > 1:
            print(f'  move {k}: {groups[k]} -> using {fn}')
        out.append((k, os.path.join(d, fn)))
    return out


def fit_916(img):
    """centre-crop to 9:16 and resize to WxH."""
    h, w = img.shape[:2]
    if w / h > W / H:
        nw = int(round(h * W / H)); x = (w - nw) // 2; img = img[:, x:x + nw]
    else:
        nh = int(round(w * H / W)); y = (h - nh) // 2; img = img[y:y + nh]
    return cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA if img.shape[1] > W else cv2.INTER_CUBIC)


_orb = cv2.ORB_create(4000)

def align(img, ref_gray, ref_kp, ref_des):
    """similarity transform (shift/scale/rotation) of img onto the reference.
    Moving puppets fall out as RANSAC outliers; the set itself holds the camera."""
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    kp, des = _orb.detectAndCompute(g, None)
    if des is None or len(kp) < 30:
        return img, None
    matches = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(des, ref_des)
    matches = sorted(matches, key=lambda m: m.distance)[:800]
    if len(matches) < 30:
        return img, None
    src = np.float32([kp[m.queryIdx].pt for m in matches])
    dst = np.float32([ref_kp[m.trainIdx].pt for m in matches])
    M, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=3.0, maxIters=4000)
    if M is None or inl.sum() < 25:
        return img, None
    s = np.hypot(M[0, 0], M[1, 0]); ang = np.degrees(np.arctan2(M[1, 0], M[0, 0]))
    if abs(s - 1) > 0.12 or abs(ang) > 4 or abs(M[0, 2]) > W * 0.12 or abs(M[1, 2]) > H * 0.12:
        return img, None   # not trustworthy: leave it rather than wreck it
    out = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    return out, (float(M[0, 2]), float(M[1, 2]), float(s), float(ang), int(inl.sum()))


def lab_stats(img, region):
    x0, y0, x1, y1 = region
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    p = lab[int(y0 * H):int(y1 * H), int(x0 * W):int(x1 * W)].reshape(-1, 3)
    return p.mean(0), p.std(0) + 1e-3


def colour_match(img, ref_stats, region, strength):
    m, s = lab_stats(img, region)
    rm, rs = ref_stats
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB).astype(np.float32)
    gain = 1 + strength * (rs / s - 1)
    off = strength * (rm - m)
    lab = (lab - m) * gain + m + off
    return cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)


def glow_curve(c, moves, n_frames, starts):
    """per-animation-frame glow strength: keyframes by move number, plus a slow pulse."""
    g = c['glow']
    keys = {int(k): v for k, v in g.get('keys', {}).items()}
    if not keys:
        keys = {moves[0]: 0.35}
    kt = sorted((starts[moves.index(k)], v) for k, v in keys.items() if k in moves)
    base = np.interp(np.arange(n_frames), [t for t, _ in kt], [v for _, v in kt])
    pulse = 1 + g.get('pulse', 0.25) * np.sin(2 * np.pi * np.arange(n_frames) / FPS / 1.7)
    return base * pulse


def main(cfg_path):
    c = load_config(cfg_path)
    rng = np.random.default_rng(c['seed'])
    items = collect(c)
    if not items:
        sys.exit('no stills found in ' + c['frames'])
    print(f"{c['name']}: {len(items)} stills")

    imgs = []
    for k, p in items:
        im = cv2.imread(p, cv2.IMREAD_COLOR)
        if im is None:
            sys.exit('cannot read ' + p)
        imgs.append(fit_916(im))
    moves = [k for k, _ in items]
    ri = moves.index(c['ref']) if c['ref'] in moves else 0
    ref = imgs[ri]
    rg = cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY)
    rkp, rdes = _orb.detectAndCompute(rg, None)
    ref_stats = lab_stats(ref, c['colour_region'])

    fixed, report = [], []
    for k, im in zip(moves, imgs):
        a, info = align(im, rg, rkp, rdes) if im is not ref and c['lock'] else (im, (0, 0, 1, 0, -1))
        if c['colour_strength']: a = colour_match(a, ref_stats, c['colour_region'], c['colour_strength'])
        fixed.append(a)
        report.append({'move': k, 'align': info})
        print(f'  move {k:>2}: ' + ('camera locked' if info and info[4] < 0 else
              f'shift {info[0]:+.1f},{info[1]:+.1f}px scale {info[2]:.3f} rot {info[3]:+.2f}° ({info[4]} pts)' if info else
              'ALIGN FAILED, left as is: check this image'))

    # timeline
    holds = [int(c['holds'].get(str(k), c['hold'])) for k in moves]
    starts = list(np.cumsum([0] + holds[:-1]))
    n = int(sum(holds))
    glow = glow_curve(c, moves, n, starts)

    # glow field (warm pink core with a golden centre)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    gx, gy, gr = c['glow']['x'] * W, c['glow']['y'] * H, c['glow']['r'] * W
    d = np.sqrt((xx - gx) ** 2 + ((yy - gy) * 1.3) ** 2)
    g1 = np.clip(1 - d / gr, 0, 1) ** 2.2
    GLOW = np.dstack([g1 * 0.42, g1 * 0.47, g1 * 1.0]) + np.dstack([g1 ** 3 * 0.35, g1 ** 3 * 0.75, g1 ** 3 * 1.0])  # BGR
    # optional second light, warm gold (scene 7: the light out of her cracked shell)
    lc = c.get('light')
    if lc:
        light = glow_curve({'glow': lc}, moves, n, starts)
        d = np.sqrt((xx - lc['x'] * W) ** 2 + ((yy - lc['y'] * H) * lc.get('squash', 1.0)) ** 2)
        l1 = np.clip(1 - d / (lc['r'] * W), 0, 1) ** 2.0
        LIGHT = np.dstack([l1 * 0.35, l1 * 0.72, l1 * 1.0]) + np.dstack([l1 ** 4 * 0.2, l1 ** 4 * 0.35, l1 ** 4 * 0.45])  # BGR

    out_dir = os.path.join(ROOT, 'build', 'out', c['name'])
    shutil.rmtree(out_dir, ignore_errors=True); os.makedirs(out_dir)
    grain_tiles = [rng.standard_normal((H // 2, W // 2)).astype(np.float32) for _ in range(6)]
    f = 0
    for k, im, h in zip(moves, fixed, holds):
        base = im.astype(np.float32) / 255
        for j in range(h):
            fr = base + GLOW * glow[f] * 0.5 * (1 - base)          # screen-ish add
            if lc: fr = fr + LIGHT * light[f] * 0.6 * (1 - fr)
            fr *= 1 + c['flicker'] * rng.standard_normal()
            gt = cv2.resize(grain_tiles[f % 6], (W, H), interpolation=cv2.INTER_LINEAR)
            fr += c['grain'] * gt[..., None] * (0.5 + 0.5 * fr)
            dx, dy = rng.normal(0, c['jitter_px'], 2)
            M = np.float32([[1.012, 0, dx - W * 0.006], [0, 1.012, dy - H * 0.006]])   # tiny zoom hides edges
            fr = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            cv2.imwrite(os.path.join(out_dir, f'f{f:04d}.png'), (np.clip(fr, 0, 1) * 255).astype(np.uint8))
            f += 1

    timing = {'name': c['name'], 'fps': FPS, 'frames': n, 'duration': n / FPS,
              'moves': [{'move': k, 'start': s / FPS, 'end': (s + h) / FPS} for k, s, h in zip(moves, starts, holds)],
              'report': report}
    with open(os.path.join(out_dir, 'timing.json'), 'w') as fh:
        json.dump(timing, fh, indent=1)

    silent = os.path.join(out_dir, 'silent.mp4')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', str(FPS), '-i', os.path.join(out_dir, 'f%04d.png'),
                    '-r', str(OUT_FPS), '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p',
                    '-movflags', '+faststart', silent], check=True)
    print(f"-> {n} frames, {n / FPS:.2f}s, {silent}")


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'scenes', 'scene1.json'))
