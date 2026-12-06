"""The finishing pass over the whole film (after the ten scenes are joined):
- (off now: WORD_ON) the word «صمود» (Reem Kufi Bold, clay orange like the bird) rises letter by letter into the
  sky as the bird lifts off in scene 8, boils a little like clay, and blows away just before
  scene 9 cuts to the heap;
- a warm light from the sky (top right) while the bird climbs: hope from above against the
  glow from below;
- a few orange and cream feathers knocked loose at the lift-off, drifting down;
- a slow push-in on the hero alone (scene 6);
- «ما يُغريك اليوم… قد يكسرك غداً» over the far shot of the sea of shells (scene 9), word by word
  on torn paper strips in the channel's colours, then it crumbles and blows away on the wind;
- a gentle vignette over the film, gone once the logo's cream takes over in scene 10.

    python3 build/finish.py renders/all.mp4 renders/qishra_final.mp4

Times are read from build/out/sceneN/timing.json (assemble.py or timing_only.py), so the
word follows the scene's moves if they change.
"""
import json, os, subprocess, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
W, H, FPS, ANIM = 1080, 1920, 24, 12

WORD = 'صمود'
WORD_ON = False                   # the owner took the word out: True brings it back (and "word" in scene8.json's sound)
FONT = os.path.join(ROOT, 'assets', 'fonts', 'ReemKufi-Bold.ttf')
WORD_SIZE = 260
WORD_CY = 500                     # in the open sky, between the clouds
WORD_CX = 490                     # a little left of centre: the bird leaves by the top right
RISE = 0.55                       # the letters settle this long after lift-off (the sound's 'settle')
LETTER_GAP = 0.09                 # each letter starts this much after the one before (right to left)


def timings():
    t, out = 0.0, {}
    for i in range(1, 11):
        tm = json.load(open(os.path.join(ROOT, 'build', 'out', f'scene{i}', 'timing.json')))
        out[i] = {'start': t, 'moves': {m['move']: (t + m['start'], t + m['end']) for m in tm['moves']}}
        t += tm['duration']
    out['end'] = t
    return out


def ease_out_back(x, k=1.9):
    x = np.clip(x, 0, 1) - 1
    return 1 + (k + 1) * x ** 3 + k * x ** 2


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


# ---------- the clay word ----------
def letter_layers():
    """One RGBA clay picture per letter (right to left), each at its place in the word."""
    font = ImageFont.truetype(FONT, WORD_SIZE)
    pad = 60
    box = font.getbbox(WORD, direction='rtl', language='ar')
    tw, th = box[2] - box[0] + 2 * pad, box[3] - box[1] + 2 * pad
    org = (pad - box[0], pad - box[1])

    def mask_of(text_upto):
        im = Image.new('L', (tw, th), 0)
        ImageDraw.Draw(im).text(org, text_upto, font=font, fill=255, direction='rtl', language='ar')
        return np.asarray(im).astype(np.float32) / 255
    full = mask_of(WORD)
    # letters as the ink pieces that hold together (here «صم», «و», «د»), right to left
    nc, lab, st, _ = cv2.connectedComponentsWithStats((full > 0.5).astype(np.uint8), 8)
    big = [j for j in range(1, nc) if st[j, cv2.CC_STAT_AREA] > 400]
    near = cv2.dilate(lab.astype(np.float32), np.ones((5, 5), np.uint8))   # soft edges join their piece
    parts = []
    for j in sorted(big, key=lambda j: -(st[j, 0] + st[j, 2] / 2)):
        m = (lab == j).astype(np.float32)
        m = cv2.dilate(m, np.ones((5, 5), np.uint8)) * full
        parts.append(m)
    return full, parts, (tw, th)


def clay_shade(mask, seed):
    """Orange clay: rounded by blurring the mask into a height, lit from the top left, finger marks."""
    rng = np.random.default_rng(seed)
    h = cv2.GaussianBlur(mask, (0, 0), 9)
    nz = cv2.GaussianBlur(rng.standard_normal(mask.shape).astype(np.float32), (0, 0), 3.5)
    h = h + 0.05 * nz * mask
    gy, gx = np.gradient(h)
    nx, ny, nz_ = -gx * 22, -gy * 22, np.ones_like(h)
    nl = np.sqrt(nx ** 2 + ny ** 2 + 1)
    L = np.array([-0.5, -0.6, 0.62]); L = L / np.linalg.norm(L)                # light from the top left
    lit = (nx * L[0] + ny * L[1] + nz_ * L[2]) / nl
    lit = (lit - L[2]) * 1.6                                                 # 0 on the flat top
    top = np.array([62, 172, 250], np.float32) / 255                       # BGR, warm orange
    bot = np.array([28, 104, 222], np.float32) / 255
    yy = np.linspace(0, 1, mask.shape[0])[:, None, None]
    base = top * (1 - yy) + bot * yy
    col = base * (0.92 + 0.45 * lit[..., None])
    spec = np.clip(lit - 0.25, 0, 1) ** 2 * 1.2                              # wet shine
    col = col + spec[..., None] * np.array([0.75, 0.9, 1.0])
    col *= 1 + 0.06 * nz[..., None]
    edge = np.clip(mask - cv2.GaussianBlur(mask, (0, 0), 2.2), 0, 1)        # a darker rim
    col *= 1 - 0.5 * edge[..., None]
    return np.clip(col, 0, 1)


class Word:
    def __init__(self):
        self.full, self.parts, (self.tw, self.th) = letter_layers()
        self.shades = [clay_shade(self.full, s) for s in range(3)]       # boil: three clay states

    def draw(self, fr, t, t_in, t_out, af):
        """fr float BGR 0..1. t_in: lift-off; t_out: the word starts to blow away."""
        rng = np.random.default_rng(1000 + af)
        col = self.shades[af % 3]
        x0, y0 = WORD_CX - self.tw // 2, WORD_CY - self.th // 2
        layer = np.zeros((H, W), np.float32); paint = np.zeros((H, W, 3), np.float32)
        n = len(self.parts)
        for i, p in enumerate(self.parts):
            u = (t - t_in - i * LETTER_GAP) / (RISE - (n - 1) * LETTER_GAP * 0.5)
            if u <= 0: continue
            e = ease_out_back(u)
            dy = (1 - e) * 140                                             # rises up into place
            sy = 1 + 0.12 * np.sin(np.pi * np.clip(u * 1.3, 0, 1)) * (u < 1)   # stretch on the way up
            sx = 1 / sy
            a = smooth(u * 2.5)
            out = smooth((t - t_out - (n - 1 - i) * 0.06) / 0.45)           # blows away, left letter first
            if out >= 1: continue
            dx_o, dy_o = out * 160, -out * 220
            a *= 1 - out
            jx, jy = rng.normal(0, 1.2, 2)                                  # clay boil
            rot = rng.normal(0, 0.5) + out * 25
            M = cv2.getRotationMatrix2D((self.tw / 2, self.th / 2), rot, 1.0)
            M[:, :2] *= [[sx], [sy]]
            M[0, 2] += x0 + jx + dx_o + (1 - sx) * self.tw / 2
            M[1, 2] += y0 + jy + dy + dy_o + (1 - sy) * self.th / 2
            m = cv2.warpAffine(p, M, (W, H)) * a
            c = cv2.warpAffine(col, M, (W, H))
            layer = np.maximum(layer, m)
            paint = paint * (1 - m[..., None]) + c * m[..., None]
        if layer.max() <= 0: return fr
        sh = cv2.GaussianBlur(np.roll(np.roll(layer, 16, 0), 10, 1), (0, 0), 9)
        fr = fr * (1 - 0.45 * sh[..., None])                                 # soft shadow on the sky
        glow = cv2.GaussianBlur(layer, (0, 0), 22)
        fr = fr + glow[..., None] * np.array([0.05, 0.16, 0.30]) * (1 - fr)  # warm halo
        return fr * (1 - layer[..., None]) + paint * layer[..., None]


# ---------- the line over the far shot of the shells (scene 9) ----------
# The channel's text look (the torn-paper shorts): each word on a torn strip of paper, ink
# #1d1a17 on cream #fbf7ee, the key words on terracotta #c8553d with cream ink. Words slap in one
# by one; once the line is whole it holds, then crumbles and blows away on the wind.
LINES = [[('ما', 0), ('يُغريك', 1), ('اليوم…', 0)], [('قد', 0), ('يكسرك', 1), ('غداً', 0)]]   # (word, key word)
LINE_FONT = os.path.join(ROOT, 'assets', 'fonts', 'ReemKufi-Bold.ttf')
LINE_SIZE = 58
LINE_Y = [1000, 1095]                                # over the sea of shells, clear of the phone's buttons
WORD_STEP = 0.16                                     # one word after another
LINE_PAUSE = 0.2                                     # a breath before the second line
HOLD = 0.8                                           # whole, before the wind takes it
CRUMBLE = 0.9                                        # the wind eats it from right to left in this long
INK, CREAM, TERRA = (np.array(c, np.float32) / 255 for c in [(23, 26, 29), (238, 247, 251), (61, 85, 200)])   # BGR


def strip_sprite(word, key, font, seed):
    """an RGBA (float) torn strip of paper with the word on it."""
    r = np.random.default_rng(seed)
    bb = font.getbbox(word, direction='rtl', language='ar')
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    px, py = int(LINE_SIZE * 0.3), int(LINE_SIZE * 0.16)
    w, h = tw + 2 * px, th + 2 * py
    im = Image.new('L', (w, h), 0)
    ImageDraw.Draw(im).text((px - bb[0], py - bb[1]), word, font=font, fill=255, direction='rtl', language='ar')
    ink = np.asarray(im).astype(np.float32) / 255
    paper = np.zeros((h, w), np.uint8)                                   # torn edges: wobbly polygon
    n = 18
    top = [(x, r.uniform(0, 4)) for x in np.linspace(0, w - 1, n)]
    right = [(w - 1 - r.uniform(0, 5), y) for y in np.linspace(0, h - 1, 5)]
    bot = [(x, h - 1 - r.uniform(0, 4)) for x in np.linspace(w - 1, 0, n)]
    left = [(r.uniform(0, 5), y) for y in np.linspace(h - 1, 0, 5)]
    cv2.fillPoly(paper, [np.array(top + right + bot + left, np.int32)], 255, cv2.LINE_AA)
    paper = paper.astype(np.float32) / 255
    grain = 1 + 0.05 * cv2.GaussianBlur(r.standard_normal((h, w)).astype(np.float32), (0, 0), 0.8)
    bg, fg = (TERRA, CREAM) if key else (CREAM, INK)
    rgb = bg * grain[..., None]
    rgb = rgb * (1 - ink[..., None]) + fg * ink[..., None]
    return np.dstack([rgb, paper])


class Sentence:
    def __init__(self):
        font = ImageFont.truetype(LINE_FONT, LINE_SIZE)
        r = np.random.default_rng(21)
        self.words = []                                                  # (sprite, cx, cy, angle, start)
        t = 0.0; gap = LINE_SIZE * 0.14
        for li, (line, cy) in enumerate(zip(LINES, LINE_Y)):
            sp = [strip_sprite(wd, k, font, 50 + 10 * li + j) for j, (wd, k) in enumerate(line)]
            total = sum(x.shape[1] for x in sp) + gap * (len(sp) - 1)
            x = W / 2 + total / 2                                        # right to left
            for x_sp in sp:
                cx = x - x_sp.shape[1] / 2; x -= x_sp.shape[1] + gap
                self.words.append((x_sp, cx, cy + r.uniform(-4, 4), r.uniform(-2.5, 2.5), t)); t += WORD_STEP
            t += LINE_PAUSE
        self.built = t - WORD_STEP + 0.25                                # the last word has landed
        self.whole = self.layer(1e9)
        # the crumble: the strips break into little flakes of paper (4 px), right side first
        a = self.whole[..., 3]
        ys, xs = np.nonzero(cv2.resize(a, (W // 4, H // 4), interpolation=cv2.INTER_AREA) > 0.25)
        x0, x1 = xs.min(), xs.max()
        self.fy, self.fx = ys * 4, xs * 4
        self.fc = cv2.resize(self.whole[..., :3], (W // 4, H // 4), interpolation=cv2.INTER_AREA)[ys, xs]
        nz = r.uniform(0, 1, len(xs))
        self.fd = (1 - (xs - x0) / max(1, x1 - x0)) * 0.75 + nz * 0.25   # when each flake leaves (0..1)
        self.fv = np.stack([r.uniform(-560, -220, len(xs)), r.uniform(-260, -20, len(xs))], 1)   # wind: left and up
        self.fp = r.uniform(0, 6.3, len(xs))
        self.cell_t = np.full((H // 4, W // 4), 9.0, np.float32)
        self.cell_t[ys, xs] = self.fd

    def layer(self, t):
        out = np.zeros((H, W, 4), np.float32)
        for sp, cx, cy, ang, st in self.words:
            u = (t - st) / 0.22
            if u <= 0: continue
            sc = 1 + 0.25 * (1 - smooth(u))                              # slaps down onto the shot
            a = smooth(u * 1.5)
            M = cv2.getRotationMatrix2D((sp.shape[1] / 2, sp.shape[0] / 2), ang, sc)
            M[0, 2] += cx - sp.shape[1] / 2; M[1, 2] += cy - sp.shape[0] / 2
            wsp = cv2.warpAffine(sp, M, (W, H), flags=cv2.INTER_LINEAR)
            al = wsp[..., 3:4] * a
            out[..., :3] = out[..., :3] * (1 - al) + wsp[..., :3] * al
            out[..., 3:4] = out[..., 3:4] * (1 - al) + al
        return out

    def draw(self, fr, t, t_in):
        lt = t - t_in
        c0 = self.built + HOLD                                           # the wind starts here
        if lt < c0:
            L = self.layer(lt)
        else:
            k = (lt - c0) / CRUMBLE
            gone = cv2.resize((self.cell_t < k).astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST)
            L = self.whole.copy(); L[..., 3] *= 1 - gone
        if L[..., 3].max() > 0:
            al = L[..., 3:4]
            sh = cv2.GaussianBlur(np.roll(np.roll(L[..., 3], 7, 0), 3, 1), (0, 0), 5)[..., None]
            fr = fr * (1 - 0.35 * sh)
            fr = fr * (1 - al) + L[..., :3] * al
        if lt >= c0:                                                     # the flakes on the wind
            dt = (lt - c0) - self.fd * CRUMBLE
            on = (dt > 0) & (dt < 0.9)
            if on.any():
                d = dt[on]; v = self.fv[on]; ph = self.fp[on]
                x = self.fx[on] + v[:, 0] * d - 260 * d * d + 22 * np.sin(7 * d + ph)
                y = self.fy[on] + v[:, 1] * d - 60 * d * d + 18 * np.cos(6 * d + ph)
                a = (1 - smooth(d / 0.9)) * 0.95
                size = np.where(d < 0.3, 4, np.where(d < 0.6, 3, 2))
                col = self.fc[on]
                for s_ in (4, 3, 2):
                    m = size == s_
                    if not m.any(): continue
                    for oy in range(s_):
                        for ox in range(s_):
                            xi = (x[m] + ox).astype(int); yi = (y[m] + oy).astype(int)
                            ok = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H)
                            aa = a[m][ok][:, None]
                            fr[yi[ok], xi[ok]] = fr[yi[ok], xi[ok]] * (1 - aa) + col[m][ok] * aa
        return fr


# ---------- feathers ----------
class Feathers:
    def __init__(self, t0, x, y, n=16, seed=3):
        r = np.random.default_rng(seed)
        self.t0 = t0
        self.p = [dict(x=x + r.normal(0, 25), y=y + r.normal(0, 20), vx=r.normal(0, 140), vy=r.uniform(-260, -60),
                       ph=r.uniform(0, 6.3), sw=r.uniform(1.5, 3), L=r.uniform(14, 26),
                       c=(0.30, 0.62, 0.96) if r.random() < 0.6 else (0.80, 0.90, 0.97), life=r.uniform(1.4, 2.2))
                  for _ in range(n)]

    def draw(self, fr, t):
        dt = t - self.t0
        if dt < 0: return fr
        img = np.zeros_like(fr); al = np.zeros(fr.shape[:2], np.float32)
        for q in self.p:
            if dt > q['life']: continue
            drag = (1 - np.exp(-dt * 3)) / 3                               # quick burst, then slow fall
            x = q['x'] + q['vx'] * drag + 18 * np.sin(q['sw'] * dt * 2 + q['ph'])
            y = q['y'] + q['vy'] * drag + 70 * dt ** 1.4
            ang = 35 * np.sin(q['sw'] * dt * 2 + q['ph'])
            a = 1 - smooth((dt - q['life'] + 0.5) / 0.5)
            cv2.ellipse(img, (int(x), int(y)), (int(q['L']), int(q['L'] * 0.32)), ang, 0, 360, q['c'], -1, cv2.LINE_AA)
            cv2.ellipse(al, (int(x), int(y)), (int(q['L']), int(q['L'] * 0.32)), ang, 0, 360, a, -1, cv2.LINE_AA)
        al = cv2.GaussianBlur(al, (0, 0), 0.8)[..., None]
        return fr * (1 - al) + img * al


def sentence_sound(sentence, l_in, dur, path, sr=44100):
    """a dry paper slap as each word lands, and a papery gust as the wind takes the line (no echo)."""
    import wave
    rng = np.random.default_rng(9); n = int(dur * sr); out = np.zeros((n, 2))
    def lp(x, k): return np.convolve(x, np.ones(k) / k, 'same')
    def put(sig, t, g, pan):
        k = int(t * sr); e = min(n, k + len(sig))
        if k >= n: return
        out[k:e, 0] += sig[:e - k] * g * np.sqrt(0.5 * (1 - pan)); out[k:e, 1] += sig[:e - k] * g * np.sqrt(0.5 * (1 + pan))
    for i, (sp, cx, cy, ang, st) in enumerate(sentence.words):
        L = int(0.07 * sr); tt = np.arange(L) / sr
        nz = rng.standard_normal(L); sl = (nz - lp(nz, 6)) * np.exp(-tt * 70) + 0.6 * np.sin(2 * np.pi * 170 * tt) * np.exp(-tt * 60)
        put(sl / np.abs(sl).max(), l_in + st + 0.08, 0.16, (cx - W / 2) / W)
    c0 = l_in + sentence.built + HOLD; L = int((CRUMBLE + 0.9) * sr); tt = np.arange(L) / sr
    nz = rng.standard_normal(L)
    gust = (lp(nz, 3) - lp(nz, 40)) * np.sin(np.pi * np.clip(tt / (CRUMBLE + 0.9), 0, 1)) ** 1.5
    gust *= 1 + 0.5 * (rng.random(L) < 0.002).astype(float).cumsum() % 2           # crackles of paper
    put(gust / np.abs(gust).max(), c0, 0.13, 0.0)
    for i in range(14):                                                             # bits tearing off
        L2 = int(0.02 * sr); t2 = np.arange(L2) / sr; c = rng.standard_normal(L2) * np.exp(-t2 * 250)
        put(c - lp(c, 5), c0 + rng.uniform(0, CRUMBLE), 0.06, rng.uniform(-0.6, 0.2))
    with wave.open(path, 'wb') as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(sr)
        wf.writeframes((np.clip(out, -1, 1) * 32767).astype(np.int16).tobytes())


def main(src, dst):
    T = timings()
    s8, s9 = T[8], T[9]
    t_in = s8['moves'][5][0]                         # the bird lifts off
    t_out = s9['start'] - 0.3                        # the word blows away before scene 9 cuts to the heap
    word = Word() if WORD_ON else None
    sentence = Sentence()
    l_in = s9['moves'][20][0] + 0.1                  # the far shot of the heap
    l_end = l_in + sentence.built + HOLD + CRUMBLE + 1.0
    feathers = Feathers(t_in + 0.05, 935, 1060)

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.47) / (H * 0.6)) ** 2)
    VIG = (1 - 0.30 * np.clip(r, 0, 1.5) ** 2.4)[..., None].astype(np.float32)
    d = np.sqrt((xx - W * 0.92) ** 2 + (yy + H * 0.08) ** 2)                # sun light, top right
    ang = np.arctan2(yy + H * 0.08, xx - W * 0.92)
    SUN = (np.clip(1 - d / (W * 1.25), 0, 1) ** 1.8)[..., None] * np.array([0.35, 0.72, 1.0], np.float32)

    def sun_k(t):
        return 0.26 * smooth((t - t_in + 0.25) / 0.7) * (1 - smooth((t - s9['start'] - 0.6) / 1.2))

    s6, s10 = T[6], T[10]
    vig_off = s10['start'] + 0.4

    n = int(round(T['end'] * FPS))
    extra = os.path.join(ROOT, 'build', 'out', 'finish_sound.wav')
    sentence_sound(sentence, l_in, T['end'] + 0.5, extra)
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                            '-r', str(FPS), '-i', '-', '-i', src, '-i', extra,
                            '-filter_complex', '[1:a][2:a]amix=inputs=2:duration=first:normalize=0[a]',
                            '-map', '0:v', '-map', '[a]', '-c:v', 'libx264',
                            '-preset', 'slow', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                            '-movflags', '+faststart', '-shortest', dst], stdin=subprocess.PIPE)
    fi = 0
    while True:
        raw = dec.stdout.read(W * H * 3)
        if len(raw) < W * H * 3: break
        t = fi / FPS; af = fi * ANIM // FPS
        fr = np.frombuffer(raw, np.uint8).reshape(H, W, 3).astype(np.float32) / 255

        if s6['start'] <= t < T[7]['start']:                                # slow push-in on her, alone
            u = (t - s6['start']) / (T[7]['start'] - s6['start'])
            z = 1 + 0.045 * smooth(u)
            M = np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H * 0.62 * (1 - z)]])
            fr = cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

        k = sun_k(t)
        if k > 0.002:
            rays = 0.75 + 0.25 * np.sin(ang * 18 + t * 0.6) * np.sin(ang * 7 - t * 0.4)
            fr = fr + SUN * (k * rays)[..., None] * (1 - fr)
        if t_in - 0.1 <= t <= t_in + 2.5:
            fr = feathers.draw(fr, t)
        if word and t_in <= t <= t_out + 0.8:
            fr = word.draw(fr, t, t_in, t_out, af)

        if l_in <= t <= l_end:
            fr = sentence.draw(fr, t, l_in)

        v = 1 - smooth((t - vig_off) / 0.5)
        if v > 0: fr = fr * (1 - v + v * VIG)

        enc.stdin.write((np.clip(fr, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
        fi += 1
        if fi % 120 == 0: print(f'  {fi}/{n}', flush=True)
    enc.stdin.close(); enc.wait(); dec.wait()
    print('->', dst, fi, 'frames')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
