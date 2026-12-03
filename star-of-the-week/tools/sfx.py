"""Foley for «نجمة الأسبوع»: every sound is synthesised, no music.
Writes a 55 s stereo 48 kHz WAV."""
import sys
import numpy as np
import soundfile as sf
from scipy import signal

SR = 48000
DUR = 55.0
N = int(SR * DUR)
rng = np.random.default_rng(7)
L = np.zeros(N)
R = np.zeros(N)


def bp(x, lo, hi, order=2):
    sos = signal.butter(order, [lo, hi], btype="band", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


def lp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, btype="low", fs=SR, output="sos"), x)


def hp(x, f, order=2):
    return signal.sosfilt(signal.butter(order, f, btype="high", fs=SR, output="sos"), x)


def noise(n):
    return rng.standard_normal(n)


def env_ad(n, att, dec):
    t = np.arange(n) / SR
    a = np.clip(t / max(att, 1e-4), 0, 1)
    return a * np.exp(-np.maximum(t - att, 0) / dec)


def place(x, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N:
        return
    x = x[: N - i]
    gl = np.cos((pan + 1) * np.pi / 4) * np.sqrt(2)
    gr = np.sin((pan + 1) * np.pi / 4) * np.sqrt(2)
    L[i:i + len(x)] += x * gain * gl
    R[i:i + len(x)] += x * gain * gr


def room_ir(length=0.45, damp=3500, seed=1):
    r = np.random.default_rng(seed)
    n = int(length * SR)
    t = np.arange(n) / SR
    ir = r.standard_normal(n) * np.exp(-t / (length / 6.5))
    ir = lp(ir, damp)
    ir[0] = 0
    return ir / np.abs(ir).sum() * 6


IR_SMALL = room_ir(0.35, 4000, 1)
IR_CLASS = room_ir(0.6, 3500, 2)


def verb(x, ir, wet=0.25):
    y = signal.fftconvolve(x, ir)[: len(x) + len(ir)]
    out = np.zeros(len(y))
    out[: len(x)] += x
    return out * (1 - wet) + y * wet


# ---------------------------------------------------------------- sound makers

def clap(bright=1.0):
    """A single hand clap: a few fast noise bursts through a body resonance."""
    n = int(0.12 * SR)
    x = np.zeros(n)
    k = rng.integers(1, 4)
    for j in range(k):
        o = int(rng.uniform(0, 0.006) * SR)
        m = n - o
        burst = noise(m) * env_ad(m, 0.0007, rng.uniform(0.008, 0.02))
        x[o:] += burst * (0.6 if j else 1)
    c = rng.uniform(900, 2200) * bright
    x = bp(x, c * 0.45, min(c * 2.6, 15000)) + 0.25 * hp(x, 3000)
    return x


def applause(t0, t1, people=16, peak_at=None, gain=1.0):
    """Kids clapping: each child has their own tempo, timing jitter, tone, place."""
    seg = np.zeros((2, int((t1 - t0 + 1.0) * SR)))
    dur = t1 - t0
    for p in range(people):
        rate = rng.uniform(3.2, 5.6)
        start = rng.uniform(0, 0.9)
        stop = dur - rng.uniform(0, 0.7)
        pan = rng.uniform(-0.85, 0.85)
        loud = rng.uniform(0.4, 1.0)
        bright = rng.uniform(1.0, 1.5)  # children's hands are small -> brighter
        t = start
        while t < stop:
            # swell in, hold, fade out
            a = min(1, (t - start) / 0.6) * min(1, (stop - t) / 0.8)
            if peak_at is not None:
                a *= 0.65 + 0.35 * np.exp(-((t + t0 - peak_at) / 1.2) ** 2)
            c = clap(bright) * loud * a * rng.uniform(0.7, 1.0)
            i = int(t * SR)
            e = min(len(c), seg.shape[1] - i)
            gl = np.cos((pan + 1) * np.pi / 4)
            gr = np.sin((pan + 1) * np.pi / 4)
            seg[0, i:i + e] += c[:e] * gl
            seg[1, i:i + e] += c[:e] * gr
            t += 1 / rate * rng.uniform(0.85, 1.15)
    for ch in range(2):
        seg[ch] = verb(seg[ch], room_ir(0.7, 4500, 10 + ch), 0.35)[: seg.shape[1]]
    i = int(t0 * SR)
    e = min(seg.shape[1], N - i)
    L[i:i + e] += seg[0, :e] * gain
    R[i:i + e] += seg[1, :e] * gain


def pencil(t0, dur, gain=1.0, pan=0.0, crayon=False):
    """Graphite (or wax crayon) dragged over paper in back-and-forth strokes."""
    n = int(dur * SR)
    x = noise(n)
    # paper tooth: fast random grain modulation
    grain = np.abs(lp(noise(n), 180)) ** 1.4
    grain /= grain.max() + 1e-9
    x *= 0.35 + grain
    if crayon:
        x = bp(x, 700, 5000) * 0.9
    else:
        x = bp(x, 1800, 9000) + 0.3 * bp(x, 5000, 12000)
    # strokes
    envs = np.zeros(n)
    t = 0
    while t < dur:
        sl = rng.uniform(0.08, 0.32)
        gap = rng.uniform(0.01, 0.12)
        a, b = int(t * SR), int(min(t + sl, dur) * SR)
        m = b - a
        if m > 10:
            w = np.sin(np.linspace(0, np.pi, m)) ** 0.6
            # speed changes inside a stroke change the pitch of the grain a bit
            envs[a:b] = w * rng.uniform(0.5, 1.0)
        t += sl + gap
        if rng.random() < 0.12:
            t += rng.uniform(0.15, 0.4)  # lift the pencil
    x *= envs
    x = verb(x, IR_SMALL, 0.12)[:n]
    place(x / (np.abs(x).max() + 1e-9) * 0.5, t0, gain, pan)


def paper_rip(t, dur=0.42, gain=1.0, pan=0.0):
    n = int(dur * SR)
    x = noise(n)
    # crackle: fibres snapping
    crack = (rng.random(n) < 0.004).astype(float) * rng.uniform(0.5, 1.5, n)
    crack = lp(crack, 6000)
    am = np.abs(lp(noise(n), 60)) + 0.2
    x = bp(x * am, 900, 7000) + crack * 3
    shape = np.minimum(1, np.arange(n) / (0.03 * SR)) * np.linspace(1, 0.25, n) ** 1.3
    x *= shape
    x = verb(x, IR_SMALL, 0.2)[:n]
    place(x / (np.abs(x).max() + 1e-9) * 0.5, t, gain, pan)


def paper_slide(t, dur=0.22, gain=1.0, pan=0.0):
    """A paper card being laid down: a short brush then a soft tap."""
    n = int(dur * SR)
    x = bp(noise(n), 1200, 6000) * np.sin(np.linspace(0, np.pi, n)) ** 1.5 * 0.5
    tap = lp(noise(int(0.04 * SR)), 1800) * env_ad(int(0.04 * SR), 0.001, 0.008)
    i = int(n * 0.75)
    x[i:i + len(tap)] += tap[: n - i] * 1.2
    place(x / (np.abs(x).max() + 1e-9) * 0.16, t, gain, pan)


def foil_pop(t, gain=1.0, pan=0.0):
    """A small foil-paper star landing: crinkle + tiny tick."""
    n = int(0.16 * SR)
    cr = (rng.random(n) < 0.03).astype(float) * rng.uniform(0.3, 1, n)
    cr = hp(cr, 3000) * env_ad(n, 0.002, 0.05)
    tick = bp(noise(n), 2500, 8000) * env_ad(n, 0.0005, 0.006)
    x = cr * 2 + tick
    place(x / (np.abs(x).max() + 1e-9) * 0.2, t, gain, pan)


def thud(t, f=90, dur=0.35, gain=1.0, pan=0.0, soft=False, grit=0.0):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    body = np.sin(2 * np.pi * f * tt * (1 + 0.6 * np.exp(-tt / 0.03))) * np.exp(-tt / (dur / 4))
    knock = lp(noise(n), 900 if soft else 2500) * env_ad(n, 0.001, 0.02 if soft else 0.01)
    x = body * 0.8 + knock * (0.6 if soft else 1.0)
    if soft:
        x = lp(x, 500)
    if grit:
        g = (rng.random(n) < 0.01).astype(float) * rng.uniform(0.2, 1, n)
        g = bp(g, 1500, 7000) * np.exp(-tt / 0.35)
        x += g * grit
    x = verb(x, IR_SMALL, 0.2)[:n]
    place(x / (np.abs(x).max() + 1e-9) * 0.28, t, gain, pan)


def stamp(t, gain=1.0, pan=0.0):
    """Rubber stamp: wooden knock + rubbery thump on paper."""
    thud(t, f=140, dur=0.25, gain=0.8 * gain, pan=pan)
    n = int(0.05 * SR)
    k = bp(noise(n), 1500, 5000) * env_ad(n, 0.0005, 0.006)
    place(k * 0.2, t, gain, pan)


def tick(t, gain=1.0, pan=0.0, wood=True, f=None):
    n = int(0.06 * SR)
    tt = np.arange(n) / SR
    f = f or (1800 if wood else 4200)
    x = np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.006) + 0.5 * bp(noise(n), 2000, 8000) * np.exp(-tt / 0.003)
    place(x * 0.12, t, gain, pan)


def clip_snap(t, gain=1.0, pan=0.0):
    """Wooden clothes-peg / metal clip: two clicks close together."""
    for k, dt in enumerate((0, 0.035)):
        n = int(0.04 * SR)
        tt = np.arange(n) / SR
        x = bp(noise(n), 2500, 9000) * np.exp(-tt / 0.004)
        x += np.sin(2 * np.pi * (3100 - 900 * k) * tt) * np.exp(-tt / 0.01) * 0.4
        place(x * 0.22, t + dt, gain * (1 if k == 0 else 0.6), pan)


def pin_click(t, gain=1.0, pan=0.0):
    n = int(0.08 * SR)
    tt = np.arange(n) / SR
    x = np.sin(2 * np.pi * 5200 * tt) * np.exp(-tt / 0.012) * 0.5
    x += bp(noise(n), 3000, 10000) * np.exp(-tt / 0.003)
    place(x * 0.25, t, gain, pan)
    # cloth rub as the badge is pressed on
    m = int(0.25 * SR)
    c = bp(noise(m), 300, 2500) * np.sin(np.linspace(0, np.pi, m)) * 0.05
    place(c, t - 0.2, gain, pan)


def whoosh(t, dur=0.5, gain=1.0, pan=0.0, lo=300, hi=2500):
    n = int(dur * SR)
    x = noise(n)
    out = np.zeros(n)
    steps = 24
    for k in range(steps):
        a, b = k * n // steps, (k + 1) * n // steps
        fr = k / (steps - 1)
        c = lo + (hi - lo) * np.sin(np.pi * fr)
        out[a:b] = bp(x[max(0, a - 2000):b], c * 0.6, c * 1.6)[-(b - a):]
    out *= np.sin(np.linspace(0, np.pi, n)) ** 2
    place(out / (np.abs(out).max() + 1e-9) * 0.12, t, gain, pan)


def footsteps_grass(t0, t1, rate=7.0, gain=1.0):
    t = t0
    while t < t1:
        n = int(0.09 * SR)
        x = bp(noise(n), 400, 4000) * env_ad(n, 0.004, 0.03)
        x += (rng.random(n) < 0.02) * rng.uniform(0, 1, n) * np.exp(-np.arange(n) / SR / 0.04) * 0.6
        place(x * 0.1 * rng.uniform(0.6, 1), t, gain, rng.uniform(-0.6, 0.6))
        t += 1 / rate * rng.uniform(0.6, 1.3)


def room_tone(t0, t1, gain=1.0, lo=60, hi=900):
    n = int((t1 - t0) * SR)
    x = bp(noise(n), lo, hi) * 0.02
    fade = int(0.4 * SR)
    x[:fade] *= np.linspace(0, 1, fade)
    x[-fade:] *= np.linspace(1, 0, fade)
    place(x, t0, gain, 0)
    y = bp(noise(n), lo, hi) * 0.02
    y[:fade] *= np.linspace(0, 1, fade)
    y[-fade:] *= np.linspace(1, 0, fade)
    i = int(t0 * SR)
    R[i:i + n] += (y - x) * 0.5 * gain  # decorrelate a little


def wind(t0, t1, gain=1.0):
    n = int((t1 - t0) * SR)
    x = noise(n)
    am = lp(np.abs(noise(n)), 0.6)
    am = am / am.max()
    x = bp(x, 150, 1200) * (0.4 + am)
    fade = int(0.6 * SR)
    x[:fade] *= np.linspace(0, 1, fade)
    x[-fade:] *= np.linspace(1, 0, fade)
    place(x / np.abs(x).max() * 0.06, t0, gain, 0)


def gravel(t, dur=0.8, gain=1.0):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    g = (rng.random(n) < 0.006).astype(float) * rng.uniform(0.2, 1, n)
    g = bp(g, 1200, 8000) * np.exp(-tt / 0.25)
    place(g / (np.abs(g).max() + 1e-9) * 0.18, t, gain, 0.1)


def sparkle(t, gain=1.0):
    """Paper-foil glint for the logo star: tiny high ticks, no melody."""
    for k in range(7):
        tick(t + k * 0.045 + rng.uniform(0, 0.02), 0.5 * gain * (1 - k / 9),
             rng.uniform(-0.3, 0.3), wood=False, f=rng.uniform(5000, 7500))


# ---------------------------------------------------------------- the cue sheet

# torn-paper transitions between scenes
for t in (3.05, 11.05, 14.7, 19.55, 24.65, 27.95, 31.95, 36.05, 39.95, 43.05, 46.55, 50.05, 52.75, 54.75):
    paper_rip(t - 0.12, gain=0.9, pan=0.25)

# word cards appearing
for t in (0.25, 3.3, 6.2, 11.2, 12.45, 15.0, 16.8, 19.7, 23.0, 24.8, 26.3, 28.2, 32.7, 34.3,
          36.2, 37.0, 38.5, 40.2, 43.5, 46.7, 48.7, 50.2, 51.8):
    paper_slide(t - 0.08, gain=0.8, pan=rng.uniform(-0.2, 0.2))

# 1) intro: stamp, foil stars raining in
stamp(1.0, gain=0.9, pan=-0.3)
for t in (1.35, 1.45, 1.6, 1.72, 1.85, 1.95, 2.1, 2.2, 2.35, 2.5, 2.62, 2.8):
    foil_pop(t, gain=rng.uniform(0.6, 1.0), pan=rng.uniform(-0.7, 0.7))
whoosh(2.3, 0.7, 0.6, 0, 200, 1200)

# 2) classroom: tone, clock, applause, pin
room_tone(3.1, 11.1, 1.0)
for k in range(16):
    tick(3.5 + k * 0.5, 0.35, 0.55, wood=True, f=2400 if k % 2 else 2100)
applause(6.25, 10.95, people=18, peak_at=9.6, gain=1.1)
pin_click(9.35, 1.0, 0.0)

# 3) drawing on paper: pencil
pencil(11.25, 3.3, gain=1.0, pan=-0.15)

# 4) cork board: metronome, clip moving card to card, gears
room_tone(14.7, 19.6, 0.7)
for k in range(10):
    tick(15.0 + k * 0.5, 0.7, -0.1, wood=True, f=1500 if k % 2 else 1700)
for t in (15.45, 16.45, 17.45, 18.45):
    whoosh(t - 0.25, 0.3, 0.5, 0.3, 600, 2500)
    clip_snap(t, 0.9, 0.2)
for k in range(9):
    tick(15.2 + k * 0.5, 0.15, -0.5, wood=False, f=900)  # gear teeth

# 5) next week, next kid: stamps, the row slides along
room_tone(19.6, 24.7, 0.9)
stamp(20.05, 1.0, -0.2)
stamp(23.55, 0.9, 0.3)
for t in (20.9, 21.9, 22.9, 23.9):
    whoosh(t, 0.45, 0.6, 0.0, 250, 1500)

# 6) everyone wins: running on grass, trophies pop up
footsteps_grass(24.8, 26.6, 9, 0.9)
for t in (25.55, 25.7, 25.85, 26.0, 26.15):
    foil_pop(t, 0.8, rng.uniform(-0.6, 0.6))
wind(26.5, 28.0, 0.5)

# 7) late night drawing: crayon, clock, then he falls asleep
room_tone(28.0, 32.0, 0.6, 40, 400)
for k in range(7):
    tick(28.3 + k * 0.5, 0.5, -0.5, wood=True, f=2600 if k % 2 else 2300)
pencil(28.4, 2.4, gain=0.85, pan=-0.2, crayon=True)
tick(31.9, 0.0)

# 8) the same star: pin, lowered drawing
room_tone(32.0, 36.1, 0.8)
pin_click(33.05, 0.9, 0.1)
whoosh(34.45, 0.6, 0.55, -0.2, 200, 1000)
paper_slide(34.9, 0.3, 0.7, -0.3)

# 9) the doctor: notebook, cushions pile up
thud(36.55, f=120, dur=0.25, gain=0.5, pan=0.2)   # book lands
for t in (37.35, 37.6, 37.85, 38.05, 38.3, 38.55, 38.8, 39.05):
    thud(t, f=rng.uniform(55, 80), dur=0.3, gain=rng.uniform(0.35, 0.55), pan=rng.uniform(-0.7, 0.7), soft=True)
foil_pop(38.75, 0.7, -0.5)
foil_pop(39.35, 0.7, 0.5)

# 10) playground: falls on cushions, cushions fly away
footsteps_grass(40.1, 40.45, 8, 0.8)
thud(40.55, f=60, dur=0.45, gain=0.7, soft=True)
for t in (41.85, 42.0, 42.15, 42.3):
    whoosh(t, 0.4, 0.6, rng.uniform(-0.5, 0.5), 300, 1800)

# 11) hard ground: the real fall
wind(43.1, 46.6, 1.0)
whoosh(43.45, 0.4, 0.6, 0.3, 300, 1600)
thud(43.9, f=48, dur=0.6, gain=1.1, grit=1.5)
gravel(43.92, 0.9, 1.0)

# 12) empty classroom, dull star on the floor
room_tone(46.6, 50.1, 0.8, 50, 500)
for k in range(6):
    tick(47.0 + k * 0.5, 0.25, 0.5, wood=True, f=2100)

# 13) close-up: near silence
room_tone(50.1, 52.8, 0.5, 40, 300)

# 14) logo
thud(52.95, f=70, dur=0.5, gain=0.5, soft=True)
sparkle(53.0, 0.8)

# ---------------------------------------------------------------- master
mix = np.stack([L, R], 1)
mix = hp(mix.T, 30).T
peak = np.abs(mix).max()
mix = mix / peak * 0.89  # about -1 dBFS
fade = int(0.5 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
sf.write(sys.argv[1] if len(sys.argv) > 1 else "foley.wav", mix.astype(np.float32), SR, subtype="PCM_24")
print("ok", peak)
