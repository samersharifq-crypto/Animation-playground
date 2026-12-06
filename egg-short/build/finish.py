"""The finishing pass over the whole film (after the ten scenes are joined):
- (off now: WORD_ON) the word «صمود» (Reem Kufi Bold, clay orange like the bird) rises letter by letter into the
  sky as the bird lifts off in scene 8, boils a little like clay, and blows away just before
  scene 9 cuts to the heap;
- a warm light from the sky (top right) while the bird climbs: hope from above against the
  glow from below;
- a few orange and cream feathers knocked loose at the lift-off, drifting down;
- a slow push-in on the hero alone (scene 6);
- «ما يُغريك اليوم… قد يكسرك غداً» over the far shot of the sea of shells (scene 9);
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
LINES = ['ما  يُغريك  اليوم…', 'قد  يكسرك  غداً']    # two spaces: Kufi words sit close
LINE_FONT = os.path.join(ROOT, 'assets', 'fonts', 'ReemKufi-Bold.ttf')
LINE_SIZE = 112
LINE_Y = [1050, 1205]                                # over the sea of shells, clear of the phone's buttons
LINE_GAP = 0.9                                       # the second line comes this long after the first


class Sentence:
    def __init__(self):
        font = ImageFont.truetype(LINE_FONT, LINE_SIZE)
        self.lines = []
        for txt, cy in zip(LINES, LINE_Y):
            im = Image.new('L', (W, 260), 0)
            ImageDraw.Draw(im).text((W // 2, 130), txt, font=font, fill=255, anchor='mm', direction='rtl', language='ar')
            m = np.asarray(im).astype(np.float32) / 255
            self.lines.append((m, cy - 130))
        self.col = np.array([220, 236, 246], np.float32) / 255           # BGR cream, the logo's paper

    def draw(self, fr, t, t_in, t_out):
        for i, (m, y0) in enumerate(self.lines):
            u = (t - t_in - i * LINE_GAP) / 0.55
            if u <= 0: continue
            a = smooth(u) * (1 - smooth((t - t_out) / 0.35))
            if a <= 0: continue
            dy = int(round((1 - smooth(u)) * 28))                        # rises a little into place
            full = np.zeros((H, W), np.float32)
            y = y0 + dy; full[max(0, y):y + m.shape[0]] = m[max(0, -y):H - y]
            back = cv2.GaussianBlur(full, (0, 0), 38)                    # a soft dark bed under the words
            fr = fr * (1 - 0.65 * a * np.clip(back * 2.2, 0, 1)[..., None])
            sh = cv2.GaussianBlur(np.roll(full, 5, 0), (0, 0), 4)
            fr = fr * (1 - 0.6 * a * sh[..., None])
            fr = fr * (1 - a * full[..., None]) + self.col * (a * full)[..., None]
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


def main(src, dst):
    T = timings()
    s8, s9 = T[8], T[9]
    t_in = s8['moves'][5][0]                         # the bird lifts off
    t_out = s9['start'] - 0.3                        # the word blows away before scene 9 cuts to the heap
    word = Word() if WORD_ON else None
    sentence = Sentence()
    l_in = s9['moves'][21][0]                        # the far shot of the heap, once it has settled
    l_out = T[10]['start']                           # fades as the shells go soft into the logo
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
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                            '-r', str(FPS), '-i', '-', '-i', src, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264',
                            '-preset', 'slow', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'copy',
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

        if l_in <= t <= l_out + 0.4:
            fr = sentence.draw(fr, t, l_in, l_out)

        v = 1 - smooth((t - vig_off) / 0.5)
        if v > 0: fr = fr * (1 - v + v * VIG)

        enc.stdin.write((np.clip(fr, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
        fi += 1
        if fi % 120 == 0: print(f'  {fi}/{n}', flush=True)
    enc.stdin.close(); enc.wait(); dec.wait()
    print('->', dst, fi, 'frames')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
