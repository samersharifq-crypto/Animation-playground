"""Foley for «نجمة الأسبوع للجميع» — no music, a sound for what happens in every scene.

Reads the film's cues (.cues.json written by record.js) for the exact frames where things land
(stamps, pins, the clip hopping card to card...), and lays a scene bed under each scene:
kids' applause, running feet with a whistle and a finish line, a school bell, the clock at night,
cushions, the hard fall, wind, a heartbeat.
usage: python3 sound.py cues.json out.wav total_seconds     (needs numpy + scipy)
"""
import json, sys, wave
import numpy as np
from scipy import signal

SR = 44100
rng = np.random.default_rng(7)
cues = json.load(open(sys.argv[1])); TOTAL = float(sys.argv[3])
N = int(SR * (TOTAL + 1))
L = np.zeros(N); R = np.zeros(N)


# ---------------------------------------------------------------- tools
def _sos(kind, f, order=2): return signal.butter(order, f, btype=kind, fs=SR, output="sos")
def bp(x, lo, hi, o=2): return signal.sosfilt(_sos("band", [lo, min(hi, SR / 2 - 100)], o), x)
def lp(x, f, o=2): return signal.sosfilt(_sos("low", f, o), x)
def hp(x, f, o=2): return signal.sosfilt(_sos("high", f, o), x)
def noise(n): return rng.standard_normal(n)
def norm(x, peak=1.0): return x / (np.abs(x).max() + 1e-9) * peak


def env(n, att, dec):
    t = np.arange(n) / SR
    return np.clip(t / max(att, 1e-4), 0, 1) * np.exp(-np.maximum(t - att, 0) / dec)


def fades(x, a=0.3, b=0.3):
    na, nb = min(len(x), int(a * SR)), min(len(x), int(b * SR))
    x[:na] *= np.linspace(0, 1, na); x[len(x) - nb:] *= np.linspace(1, 0, nb); return x


def put(x, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    x = x[: N - i]
    L[i:i + len(x)] += x * gain * np.cos((pan + 1) * np.pi / 4) * 1.414
    R[i:i + len(x)] += x * gain * np.sin((pan + 1) * np.pi / 4) * 1.414


def room_ir(length, damp, seed):
    r = np.random.default_rng(seed); n = int(length * SR); t = np.arange(n) / SR
    ir = lp(r.standard_normal(n) * np.exp(-t / (length / 6.5)), damp); ir[0] = 0
    return ir / np.abs(ir).sum() * 6


IR = room_ir(0.35, 4000, 1)
def verb(x, ir=IR, wet=0.2):
    y = signal.fftconvolve(x, ir)[: len(x)]
    return x * (1 - wet) + y * wet


# ---------------------------------------------------------------- sounds
def clap_one(bright=1.0):
    n = int(0.12 * SR); x = np.zeros(n)
    for j in range(rng.integers(1, 4)):
        o = int(rng.uniform(0, 0.006) * SR)
        x[o:] += noise(n - o) * env(n - o, 0.0007, rng.uniform(0.008, 0.02)) * (0.6 if j else 1)
    c = rng.uniform(900, 2200) * bright
    return bp(x, c * 0.45, c * 2.6) + 0.25 * hp(x, 3000)


def applause(t0, t1, people=18, swell=None, gain=1.0):
    """A class of kids clapping: each child has their own tempo, tone and place in the room."""
    dur = t1 - t0; seg = np.zeros((2, int((dur + 1) * SR)))
    for _ in range(people):
        rate, start, stop = rng.uniform(3.4, 5.8), rng.uniform(0, 0.5), dur - rng.uniform(0, 0.5)
        pan, loud, bright = rng.uniform(-0.85, 0.85), rng.uniform(0.4, 1), rng.uniform(1.0, 1.5)
        t = start
        while t < stop:
            a = min(1, (t - start) / 0.5) * min(1, (stop - t) / 0.6)
            if swell is not None: a *= 0.55 + 0.45 * np.exp(-((t0 + t - swell) / 1.0) ** 2)
            c = clap_one(bright) * loud * a * rng.uniform(0.7, 1)
            i = int(t * SR); e = min(len(c), seg.shape[1] - i)
            seg[0, i:i + e] += c[:e] * np.cos((pan + 1) * np.pi / 4)
            seg[1, i:i + e] += c[:e] * np.sin((pan + 1) * np.pi / 4)
            t += 1 / rate * rng.uniform(0.85, 1.15)
    for ch in range(2): seg[ch] = verb(seg[ch], room_ir(0.7, 4500, 10 + ch), 0.35)
    i = int(t0 * SR); e = min(seg.shape[1], N - i)
    L[i:i + e] += seg[0, :e] * gain * 0.35; R[i:i + e] += seg[1, :e] * gain * 0.35


def kids_cheer(t, dur=1.2, gain=1.0):
    """A short "yay!" from a few kids: bright formant-filtered voices gliding up then down."""
    n = int(dur * SR); tt = np.arange(n) / SR
    for _ in range(6):
        f0 = rng.uniform(330, 470) * (1 + 0.25 * np.sin(np.pi * np.clip(tt / dur, 0, 1)) - 0.15 * tt / dur)
        f0 *= 1 + 0.02 * np.sin(2 * np.pi * rng.uniform(5, 7) * tt)
        ph = 2 * np.pi * np.cumsum(f0) / SR
        src = signal.sawtooth(ph) + 0.15 * noise(n)
        v = bp(src, 700, 1300) * 1.0 + bp(src, 1900, 2600) * 0.6 + bp(src, 3000, 3600) * 0.25  # an open "aa/ay"
        d = rng.uniform(0, 0.15); a = env(n, 0.06, dur * 0.5)
        put(fades(norm(v * a) * rng.uniform(0.5, 1), 0.04, 0.3), t + d, gain * 0.05, rng.uniform(-0.7, 0.7))


def footstep(surface="grass"):
    n = int(0.14 * SR); tt = np.arange(n) / SR
    thump = np.sin(2 * np.pi * rng.uniform(70, 110) * tt) * np.exp(-tt / 0.025)
    if surface == "grass":
        swish = bp(noise(n), 900, 6000) * env(n, 0.006, 0.045)
        crunch = bp((rng.random(n) < 0.03) * rng.uniform(0, 1, n), 1500, 7000) * np.exp(-tt / 0.05)
        return thump * 0.7 + swish * 0.5 + crunch * 1.2
    knock = lp(noise(n), 2500) * env(n, 0.001, 0.012)
    return thump + knock * 0.8


def running(t0, t1, kids=4, pan_from=0.8, pan_to=-0.8, surface="grass", gain=1.0):
    """Several kids running: each with their own stride, left-right foot alternation, moving across."""
    for k in range(kids):
        rate = rng.uniform(5.6, 7.0); t = t0 + rng.uniform(0, 0.12); side = 1
        while t < t1:
            u = (t - t0) / max(1e-6, t1 - t0)
            pan = pan_from + (pan_to - pan_from) * u + rng.uniform(-0.15, 0.15)
            put(norm(footstep(surface)) * (0.85 if side > 0 else 1.0) * rng.uniform(0.7, 1), t, gain * 0.16, pan)
            side = -side; t += 1 / rate * rng.uniform(0.9, 1.1)
        # breath puffs
        for b in np.arange(t0 + 0.2, t1, rng.uniform(0.38, 0.5)):
            m = int(0.12 * SR)
            put(bp(noise(m), 600, 3000) * env(m, 0.02, 0.04), b, gain * 0.02, pan_from + (pan_to - pan_from) * (b - t0) / (t1 - t0))


def whistle(t, dur=0.45, gain=1.0):
    n = int(dur * SR); tt = np.arange(n) / SR
    f = 2900 * (1 + 0.035 * np.sign(np.sin(2 * np.pi * 32 * tt)))       # the pea rattling inside
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.25 * bp(noise(n), 2500, 4000)
    put(fades(x, 0.01, 0.06) * 0.09, t, gain, 0.3)


def ribbon_snap(t, gain=1.0):
    n = int(0.25 * SR)
    x = hp(noise(n), 1500) * env(n, 0.0005, 0.02) + bp(noise(n), 400, 2500) * env(n, 0.01, 0.08) * 0.5
    put(norm(verb(x)) * 0.35, t, gain)


def school_bell(t, dur=1.4, gain=1.0):
    """An electric school bell: a fast hammer on a metal dome."""
    n = int(dur * SR); tt = np.arange(n) / SR
    dome = sum(np.sin(2 * np.pi * f * tt) * a for f, a in [(1180, 1), (2950, 0.5), (4400, 0.25)])
    ham = (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 22 * tt)))
    x = dome * ham * np.clip(tt / 0.02, 0, 1) * np.clip((dur - tt) / 0.25, 0, 1)
    put(verb(x, room_ir(0.8, 5000, 4), 0.35) * 0.04, t, gain, -0.4)


def tick(t, gain=1.0, pan=0.0, f=1800):
    n = int(0.06 * SR); tt = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.006) + 0.5 * bp(noise(n), 2000, 8000) * np.exp(-tt / 0.003)
    put(x * 0.12, t, gain, pan)


def clock(t0, t1, gain=1.0, pan=0.5):
    k = 0
    for t in np.arange(t0, t1, 0.5):
        tick(t, gain, pan, 2500 if k % 2 else 2100); k += 1


def metronome(t0, t1, gain=1.0):
    k = 0
    for t in np.arange(t0, t1, 0.45):
        tick(t, gain, -0.3, 1500 if k % 2 else 1750); k += 1


def thud(t, f=90, dur=0.35, gain=1.0, pan=0.0, soft=False, grit=0.0):
    n = int(dur * SR); tt = np.arange(n) / SR
    body = np.sin(2 * np.pi * f * tt * (1 + 0.6 * np.exp(-tt / 0.03))) * np.exp(-tt / (dur / 4))
    x = body * 0.8 + lp(noise(n), 900 if soft else 2500) * env(n, 0.001, 0.02 if soft else 0.01) * (0.6 if soft else 1)
    if soft: x = lp(x, 500)
    if grit: x += bp((rng.random(n) < 0.01) * rng.uniform(0.2, 1, n), 1500, 7000) * np.exp(-tt / 0.35) * grit
    put(norm(verb(x)) * 0.3, t, gain, pan)


def stamp(t, gain=1.0, pan=0.0):
    thud(t, 140, 0.25, 0.8 * gain, pan)
    n = int(0.05 * SR); put(bp(noise(n), 1500, 5000) * env(n, 0.0005, 0.006) * 0.2, t, gain, pan)


def pin(t, gain=1.0, pan=0.0):
    n = int(0.08 * SR); tt = np.arange(n) / SR
    x = np.sin(2 * np.pi * 5200 * tt) * np.exp(-tt / 0.012) * 0.5 + bp(noise(n), 3000, 10000) * np.exp(-tt / 0.003)
    put(x * 0.25, t, gain, pan)
    m = int(0.25 * SR); put(bp(noise(m), 300, 2500) * np.sin(np.linspace(0, np.pi, m)) * 0.05, t - 0.2, gain, pan)


def clip(t, gain=1.0, pan=0.0):
    for k, dt in enumerate((0, 0.035)):
        n = int(0.04 * SR); tt = np.arange(n) / SR
        x = bp(noise(n), 2500, 9000) * np.exp(-tt / 0.004) + np.sin(2 * np.pi * (3100 - 900 * k) * tt) * np.exp(-tt / 0.01) * 0.4
        put(x * 0.22, t + dt, gain * (1 if k == 0 else 0.6), pan)


def whoosh(t, dur=0.5, gain=1.0, pan=0.0, lo=300, hi=2500):
    n = int(dur * SR); x = noise(n); out = np.zeros(n); steps = 24
    for k in range(steps):
        a, b = k * n // steps, (k + 1) * n // steps; c = lo + (hi - lo) * np.sin(np.pi * k / (steps - 1))
        out[a:b] = bp(x[max(0, a - 2000):b], c * 0.6, c * 1.6)[-(b - a):]
    put(norm(out * np.sin(np.linspace(0, np.pi, n)) ** 2) * 0.12, t, gain, pan)


def rip(t, dur=0.42, gain=1.0, pan=0.25):
    n = int(dur * SR)
    crack = lp((rng.random(n) < 0.004) * rng.uniform(0.5, 1.5, n), 6000)
    x = bp(noise(n) * (np.abs(lp(noise(n), 60)) + 0.2), 900, 7000) + crack * 3
    x *= np.minimum(1, np.arange(n) / (0.03 * SR)) * np.linspace(1, 0.25, n) ** 1.3
    put(norm(verb(x)) * 0.4, t, gain, pan)


def paper(t, dur=0.25, gain=1.0, pan=0.0):
    n = int(dur * SR)
    x = bp(noise(n), 1200, 6000) * np.sin(np.linspace(0, np.pi, n)) ** 1.5 * 0.5
    tap = lp(noise(int(0.04 * SR)), 1800) * env(int(0.04 * SR), 0.001, 0.008); i = int(n * 0.75)
    x[i:i + len(tap)] += tap[: n - i] * 1.2
    put(norm(x) * 0.16, t, gain, pan)


def foil(t, gain=1.0, pan=0.0):
    n = int(0.16 * SR)
    cr = hp((rng.random(n) < 0.03) * rng.uniform(0.3, 1, n), 3000) * env(n, 0.002, 0.05)
    put(norm(cr * 2 + bp(noise(n), 2500, 8000) * env(n, 0.0005, 0.006)) * 0.2, t, gain, pan)


def glint(t, gain=1.0):
    for k in range(7):
        tick(t + k * 0.045 + rng.uniform(0, 0.02), 0.5 * gain * (1 - k / 9), rng.uniform(-0.3, 0.3), rng.uniform(5000, 7500))


def dull(t, gain=1.0):
    n = int(0.6 * SR); f = np.linspace(330, 150, n)
    put(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.01, 0.22) * 0.12, t, gain)


def pencil(t0, dur, gain=1.0, pan=0.0, crayon=False):
    n = int(dur * SR); grain = np.abs(lp(noise(n), 180)) ** 1.4; grain /= grain.max()
    x = noise(n) * (0.35 + grain)
    x = bp(x, 700, 5000) * 0.9 if crayon else bp(x, 1800, 9000) + 0.3 * bp(x, 5000, 12000)
    e = np.zeros(n); t = 0
    while t < dur:
        sl = rng.uniform(0.08, 0.32); a, b = int(t * SR), int(min(t + sl, dur) * SR)
        if b - a > 10: e[a:b] = np.sin(np.linspace(0, np.pi, b - a)) ** 0.6 * rng.uniform(0.5, 1)
        t += sl + rng.uniform(0.01, 0.12) + (rng.uniform(0.15, 0.4) if rng.random() < 0.12 else 0)
    put(norm(verb(x * e)) * 0.45, t0, gain, pan)


def bubble_pops(t0, t1, gain=1.0):
    for t in np.sort(rng.uniform(t0, t1, 14)):
        n = int(0.03 * SR); tt = np.arange(n) / SR
        put(hp(noise(n), 1500) * np.exp(-tt / 0.003) * 0.25, t, gain * rng.uniform(0.5, 1), rng.uniform(-0.6, 0.6))


def giggle(t, gain=1.0):
    """A child's little laugh: short "ha-ha-ha" bursts falling in pitch."""
    for k in range(4):
        n = int(0.11 * SR); tt = np.arange(n) / SR
        f0 = (520 - 40 * k) * (1 - 0.1 * tt / 0.11)
        v = signal.sawtooth(2 * np.pi * np.cumsum(f0) / SR) + 0.6 * noise(n)
        v = bp(v, 800, 1400) + 0.6 * bp(v, 2000, 2800)
        put(norm(v * env(n, 0.01, 0.04)) * 0.07, t + k * 0.15, gain, 0.1)


def wind(t0, t1, gain=1.0):
    n = int((t1 - t0) * SR); am = lp(np.abs(noise(n)), 0.6); am /= am.max()
    put(fades(norm(bp(noise(n), 150, 1200) * (0.4 + am)) * 0.07, 0.6, 0.6), t0, gain)


def room_tone(t0, t1, gain=1.0, lo=60, hi=900):
    n = int((t1 - t0) * SR)
    put(fades(bp(noise(n), lo, hi) * 0.02, 0.3, 0.3), t0, gain, -0.3)
    put(fades(bp(noise(n), lo, hi) * 0.02, 0.3, 0.3), t0, gain, 0.3)


def murmur(t0, t1, gain=1.0):
    """Kids chattering far off in a classroom: babble-like band-limited voiced noise."""
    n = int((t1 - t0) * SR); x = np.zeros(n)
    for _ in range(8):
        tt = np.arange(n) / SR; f0 = rng.uniform(280, 420) * (1 + 0.1 * lp(noise(n), 3) * 40)
        v = signal.sawtooth(2 * np.pi * np.cumsum(f0) / SR)
        syl = np.clip(lp(noise(n), 5) * 30, 0, 1)                         # syllables on and off
        x += bp(v, 500, 2500) * syl
    put(fades(norm(lp(x, 2200)) * 0.03, 0.5, 0.5), t0, gain)


def heart(t, gain=1.0):
    n = int(0.5 * SR); tt = np.arange(n) / SR
    a = np.sin(2 * np.pi * 50 * tt) * np.exp(-tt / 0.07) * 1.4
    b = np.zeros(n); d = int(SR * 0.16); b[d:] = (np.sin(2 * np.pi * 46 * tt) * np.exp(-tt / 0.08))[: n - d]
    put((a + b) * 0.35, t, gain)


def gravel(t, dur=0.8, gain=1.0):
    n = int(dur * SR); tt = np.arange(n) / SR
    put(norm(bp((rng.random(n) < 0.006) * rng.uniform(0.2, 1, n), 1200, 8000) * np.exp(-tt / 0.25)) * 0.18, t, gain, 0.1)


# ---------------------------------------------------------------- the frame-exact hits from the film
HITS = {
    "stamp": stamp, "pin": pin, "clip": clip, "tick": lambda t, v: tick(t, v * 0.6, -0.1, 1600),
    "glint": glint, "dull": dull, "whoosh": lambda t, v: whoosh(t, 0.5, v), "yank": lambda t, v: whoosh(t, 0.5, 1.4 * v),
    "slide": lambda t, v: paper(t, 0.3, v), "tape": lambda t, v: paper(t, 0.2, 0.7 * v), "paper": paper,
    "flip": lambda t, v: paper(t, 0.18, v, rng.uniform(-0.4, 0.4)), "pop": foil, "confetti": lambda t, v: [foil(t + k * 0.06, v, rng.uniform(-0.7, 0.7)) for k in range(8)],
    "thud_soft": lambda t, v: thud(t, 60, 0.45, 0.7 * v, soft=True), "cushion": lambda t, v: thud(t, rng.uniform(55, 80), 0.3, 0.5 * v, rng.uniform(-0.6, 0.6), soft=True),
    "thud_hard": lambda t, v: (thud(t, 48, 0.6, 1.1 * v, grit=1.5), gravel(t + 0.02)),
    "crack": lambda t, v: gravel(t, 0.5, v), "dust": lambda t, v: wind(t, t + 1.2, 0.6 * v),
    "curtain": lambda t, v: whoosh(t, 0.9, v, 0, 200, 1200), "heart": heart, "fall": lambda t, v: whoosh(t, 0.7, v, 0, 600, 2600),
    "flicker": lambda t, v: tick(t, v, 0, 900), "wrap": lambda t, v: bubble_pops(t, t + 0.8, v),
}
for e in cues["sfx"]:
    fn = HITS.get(e["type"])
    if fn: fn(e["t"], e.get("v", 1))

# ---------------------------------------------------------------- scene beds
for t in (3.0, 11.0, 14.6, 19.5, 24.6, 28.0, 31.8, 36.0, 39.8, 43.0, 46.5, 50.0, 52.6, TOTAL - 0.45):
    rip(t - 0.05, gain=0.8)                                   # the torn-paper cut between scenes

# hook (0–3): stars multiplied by the stamp
whoosh(2.3, 0.7, 0.6, 0, 200, 1200)

# 1 · نجمة الأسبوع (3–11): a school bell, the class, applause swelling when the star is pinned
school_bell(3.15, 1.3, 0.9)
room_tone(3.0, 11.0); murmur(3.2, 5.4, 1.0)
clock(3.5, 11.0, 0.35, 0.55)
applause(5.25, 9.1, people=16, gain=0.85)
applause(9.4, 10.95, people=22, swell=9.7, gain=1.25)
kids_cheer(9.45, 1.1, 1.0)

# 2a (11–14.6): the drawings — a pencil on paper
pencil(11.2, 3.2, 0.8, -0.15)

# 2b (14.6–19.5): cork board, the metronome keeps time
room_tone(14.6, 19.5, 0.7); metronome(14.8, 19.4, 0.7)

# 3a (19.5–24.6): stamp after stamp down the row
room_tone(19.5, 24.6, 0.9)

# 3b (24.6–28): the race — whistle, running feet left to right, the ribbon snaps, a cheer that fizzles
whistle(24.62, 0.45)
running(24.75, 26.35, kids=4, pan_from=0.85, pan_to=-0.85)
ribbon_snap(25.55)
kids_cheer(25.65, 0.8, 0.7)
wind(26.5, 28.0, 0.5)

# 4a (28–31.8): night, the clock ticks while he colours, then a yawn
room_tone(28.0, 31.8, 0.6, 40, 400); clock(28.2, 31.8, 0.55, -0.5)
pencil(28.5, 2.4, 0.85, -0.2, crayon=True)
whoosh(31.0, 0.8, 0.35, 0, 150, 600)

# 4b (31.8–36): the same dull star
room_tone(31.8, 36.0, 0.8)

# 5a (36–39.8): padding piles up
room_tone(36.0, 39.8, 0.6)

# 5b (39.8–43): he runs, trips onto the cushions and laughs
running(39.85, 40.7, kids=1, pan_from=-0.4, pan_to=0.2, gain=1.2)
giggle(41.0, 1.0)

# 5c (43–46.5): the hard ground — running, then the real fall, wind
running(42.95, 43.75, kids=1, pan_from=-0.4, pan_to=0.1, surface="hard", gain=1.2)
wind(43.1, 46.6, 1.0)

# 6a (46.5–50): empty classroom at dusk, the clock slower and quieter
room_tone(46.5, 50.0, 0.8, 50, 500); clock(46.8, 49.9, 0.3, 0.5)

# 6b (50–52.6): near silence, the heartbeat (from the cues)
room_tone(50.0, 52.6, 0.5, 40, 300)

# ---------------------------------------------------------------- master
mix = np.stack([L, R])[:, : int(SR * TOTAL)]
mix = hp(mix, 30)
# level by the loud parts, not the single loudest click, then a soft limiter keeps the peaks round
mix = mix / np.percentile(np.abs(mix), 99.95) * 0.55
mix = np.tanh(mix * 1.3) / np.tanh(1.3) * 0.9
f = int(0.4 * SR); mix[:, -f:] *= np.linspace(1, 0, f)
with wave.open(sys.argv[2], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix.T * 32767).astype(np.int16).tobytes())
print("foley ok")
