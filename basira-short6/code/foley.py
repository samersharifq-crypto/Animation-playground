#!/usr/bin/env python3
"""Short 6, 3D version: the second pass of natural sound effects (foley).

Called by build3d.py: render(buf, starts) adds every event in FOLEY to the
mono buffer `buf` (48 kHz). Each event is placed relative to the start of a
shot in the final video, so the sounds follow the picture if shots move.

Recorded sources (sfx/, see sfx/SOURCES.md): creak, door, gasp, laughter,
rustle, pageturn, rock, hm, sigh, sigh2, sigh3, cup, thud, squeak.
Synthesised here: wind, leaves, forest breeze, phone slide, cloth, cutlery,
nibbling, popcorn, little paws, panting, chatter, rock scrape.

Needs numpy and scipy.
"""
import os, wave
import numpy as np
from scipy.signal import butter, sosfilt, lfilter

SR = 48000
rng = np.random.default_rng(16)


# ---------------------------------------------------------------- helpers
def load(name):
    with wave.open(os.path.join("sfx", name + ".wav")) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        if w.getnchannels() == 2:
            x = x.reshape(-1, 2).mean(1)
    return x / (np.abs(x).max() + 1e-9)


def resample(x, ratio):
    """Play x `ratio` times faster (pitch up when > 1)."""
    n = int(len(x) / ratio)
    return np.interp(np.arange(n) * ratio, np.arange(len(x)), x).astype(np.float32)


def bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "bandpass", fs=SR, output="sos"), x)


def lp(x, fc, order=2):
    return sosfilt(butter(order, fc, "lowpass", fs=SR, output="sos"), x)


def hp(x, fc, order=2):
    return sosfilt(butter(order, fc, "highpass", fs=SR, output="sos"), x)


def smooth_noise(n, rate_hz, lo=0.0, hi=1.0):
    """A slow random curve between lo and hi, `rate_hz` new values a second."""
    k = max(2, int(n / SR * rate_hz) + 2)
    pts = rng.uniform(lo, hi, k)
    return np.interp(np.linspace(0, k - 1, n), np.arange(k), pts)


def fade(x, a=0.05, b=0.1):
    x = x.copy()
    na, nb = min(len(x), int(a * SR)), min(len(x), int(b * SR))
    if na:
        x[:na] *= np.linspace(0, 1, na)
    if nb:
        x[-nb:] *= np.linspace(1, 0, nb)
    return x


def norm(x, peak=1.0):
    return x * (peak / (np.abs(x).max() + 1e-9))


def seg(x, t0, t1):
    return x[int(t0 * SR):int(t1 * SR)]


def resonator(x, f, bw):
    """Two-pole resonance at f Hz (a voice formant)."""
    r = np.exp(-np.pi * bw / SR)
    a = [1, -2 * r * np.cos(2 * np.pi * f / SR), r * r]
    return lfilter([1 - r], a, x)


# ---------------------------------------------------------------- weather
def wind(dur, strength=1.0):
    """Gusty wind: low rumble plus a wandering airy band."""
    n = int(dur * SR)
    nz = rng.standard_normal(n)
    gust = smooth_noise(n, 1.3, 0.25, 1.0) ** 1.6
    body = lp(nz, 420, 2) * 1.6
    # a band whose centre drifts, built from a few fixed bands cross-faded
    air = np.zeros(n)
    for f in (500, 800, 1200):
        air += bp(nz, f * 0.8, f * 1.25) * smooth_noise(n, 0.7, 0.0, 1.0)
    x = (body + 0.7 * air) * gust * strength
    return fade(norm(x), 0.6, 0.8)


def leaves(dur, density=55.0, size=1.0):
    """Dry leaves: many tiny crisp ticks, denser in the gusts."""
    n = int(dur * SR)
    out = np.zeros(n)
    gust = smooth_noise(n, 1.3, 0.2, 1.0)
    t = 0.0
    while t < dur:
        i = int(t * SR)
        m = int(rng.uniform(0.004, 0.02) * size * SR)
        b = rng.standard_normal(m) * np.exp(-np.arange(m) / (m / 4))
        j = min(n, i + m)
        out[i:j] += b[: j - i] * rng.uniform(0.2, 1.0) * gust[i]
        t += rng.exponential(1.0 / (density * (0.3 + gust[i])))
    return fade(norm(hp(out, 1500)), 0.3, 0.5)


def breeze(dur):
    """Soft forest air: a calm wind and a few leaves."""
    x = 0.8 * wind(dur, 0.6) + 0.25 * leaves(dur, 18, 1.4)
    return fade(lp(x, 2500), 0.8, 0.8)


# ---------------------------------------------------------------- objects
def creak(pitch=1.0, length=0.5, start=None):
    """A wooden creak cut from the recorded creaks."""
    src = CACHE["creak"]
    if start is None:
        start = rng.uniform(0.05, max(0.06, len(src) / SR - length - 0.05))
    x = seg(src, start, start + length * pitch)
    return fade(resample(x, pitch), 0.03, 0.12)


def door_creak():
    return fade(seg(CACHE["door"], 0.85, 3.7), 0.05, 0.3)


def friction(dur):
    """A phone pushed across a wooden table. Real sliding is stick-slip: many
    tiny catches, each ringing the table's wood, so the sound is a dense run
    of soft wooden ticks (not hiss). Loudness follows the hand's speed:
    a quick start, a smooth glide, a slow stop."""
    n = int(dur * SR)
    u = np.linspace(0, 1, n)
    speed = np.sin(np.pi * np.minimum(1, u * 1.15)) ** 0.8 * (1 - 0.35 * u)
    imp = np.zeros(n)
    t = 0.0
    while t < dur:
        i = int(t * SR)
        v = speed[min(i, n - 1)]
        imp[i] += rng.uniform(0.3, 1.0) * v
        t += rng.exponential(1.0 / (60 + 900 * v))   # faster = denser catches
    th = CACHE["thud"]
    ir = th[: int(0.035 * SR)] * np.exp(-np.arange(int(0.035 * SR)) / (0.008 * SR))
    x = np.convolve(imp, ir)[:n]
    x = bp(x, 120, 2400)
    # a little smooth contact noise under the ticks, low and dark
    x = norm(x) + 0.12 * norm(lp(rng.standard_normal(n), 900) * speed)
    return fade(norm(x), 0.01, 0.15)


def scrape(dur):
    """Cloth sliding down a mossy rock: rough, grainy, darker."""
    n = int(dur * SR)
    x = bp(rng.standard_normal(n), 180, 1800)
    grain = np.abs(bp(rng.standard_normal(n), 8, 40)) * 8
    env = np.minimum(1, np.linspace(0, 4, n)) * np.minimum(1, np.linspace(4, 0, n))
    return norm(x * grain * env)


def cloth(dur, busy=1.0):
    """Sheets and a blanket moving: swishes of soft broadband noise."""
    n = int(dur * SR)
    x = bp(rng.standard_normal(n), 700, 7000)
    env = smooth_noise(n, 4 * busy, 0.0, 1.0) ** 2.5
    return fade(norm(x * env), 0.1, 0.2)


def clink(f0=2200.0, decay=0.18):
    """Metal on china: a few inharmonic partials ringing out."""
    n = int(decay * 3 * SR)
    t = np.arange(n) / SR
    x = np.zeros(n)
    for k, (mul, amp) in enumerate(((1, 1), (2.76, 0.6), (5.4, 0.35), (8.93, 0.2))):
        f = f0 * mul * rng.uniform(0.98, 1.02)
        if f < SR / 2.2:
            x += amp * np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t / (decay / (1 + 0.6 * k)))
    x[:96] *= np.linspace(0, 1, 96)
    return norm(x)


def crunch(size=1.0):
    """A small crunch (popcorn, a nibble): a burst of crackles."""
    m = int(rng.uniform(0.02, 0.05) * size * SR)
    out = np.zeros(m + 2000)
    for _ in range(int(rng.integers(4, 10) * size)):
        i = int(rng.uniform(0, m))
        k = int(rng.uniform(0.001, 0.004) * SR)
        out[i:i + k] += rng.standard_normal(k) * np.exp(-np.arange(k) / (k / 3)) * rng.uniform(0.3, 1)
    return norm(bp(out, 1200, 7500))


def pat(thud, pitch=1.6):
    """A soft little footfall."""
    return norm(lp(resample(thud, pitch * rng.uniform(0.9, 1.1)), 1800)) * rng.uniform(0.6, 1.0)


# ---------------------------------------------------------------- voices
def breath(dur, f1, f2, f3=2600):
    """One breath (in or out): noise shaped by three formants."""
    n = int(dur * SR)
    nz = rng.standard_normal(n)
    x = resonator(nz, f1, 220) + 0.7 * resonator(nz, f2, 260) + 0.35 * resonator(nz, f3, 400)
    x += 0.25 * hp(nz, 3000)
    env = np.sin(np.pi * np.linspace(0, 1, n)) ** 1.3
    return norm(x * env)


def panting(dur, rate=1.9, deep=1.0):
    """Out-of-breath panting: short in, louder 'haa' out, at `rate` a second."""
    out = np.zeros(int((dur + 1) * SR))
    t = 0.0
    while t < dur:
        p = 1 / rate * rng.uniform(0.9, 1.1)
        inn = breath(p * 0.32, 520 / deep, 1500 / deep, 2800)
        ex = breath(p * 0.5, 760 / deep, 1250 / deep, 2500)
        i = int(t * SR)
        out[i:i + len(inn)] += 0.45 * inn
        j = int((t + p * 0.38) * SR)
        out[j:j + len(ex)] += ex * rng.uniform(0.8, 1.0)
        t += p
    return fade(norm(out[: int(dur * SR)]), 0.2, 0.6)


def voice(f0s, vowels, dur, breathy=0.15):
    """A short wordless voice: a glottal buzz through moving vowel formants.
    f0s and vowels are lists spread evenly over the duration."""
    n = int(dur * SR)
    u = np.linspace(0, 1, n)
    f0 = np.interp(u, np.linspace(0, 1, len(f0s)), f0s) * (1 + 0.012 * np.sin(2 * np.pi * 5.5 * u * dur))
    ph = np.cumsum(f0) / SR
    buzz = (ph % 1.0) * 2 - 1                      # sawtooth
    buzz = lp(buzz, 3500) + breathy * rng.standard_normal(n)
    # formants move: filter in short blocks, carrying each filter's state
    out = np.zeros(n)
    k = len(vowels)
    blk = 240
    F = np.array([VOWEL[v] for v in vowels], dtype=float)        # k x 3
    zi = [np.zeros(2) for _ in range(3)]
    for s in range(0, n, blk):
        e = min(n, s + blk)
        pos = (s / n) * (k - 1)
        a, b = int(pos), min(k - 1, int(pos) + 1)
        fr = F[a] + (F[b] - F[a]) * (pos - a)
        y = np.zeros(e - s)
        for j, (f, g, bw) in enumerate(zip(fr, (1.0, 0.55, 0.3), (90, 120, 180))):
            r = np.exp(-np.pi * bw / SR)
            yy, zi[j] = lfilter([1 - r], [1, -2 * r * np.cos(2 * np.pi * f / SR), r * r],
                                buzz[s:e], zi=zi[j])
            y += g * yy
        out[s:e] = y
    env = np.minimum(1, u * dur / 0.04) * np.minimum(1, (1 - u) * dur / 0.08)
    return norm(out * env)


VOWEL = {"a": (750, 1250, 2600), "e": (480, 1850, 2600), "i": (300, 2200, 2900),
         "o": (500, 900, 2400), "u": (330, 800, 2300), "m": (260, 1000, 2200)}


def chatter(dur, voices=4):
    """Friends talking at a table: overlapping wordless syllables, muffled."""
    n = int(dur * SR)
    out = np.zeros(n + SR)
    for v in range(voices):
        base = (115, 125, 205, 225)[v % 4] * rng.uniform(0.95, 1.05)
        t = rng.uniform(0, 0.6)
        while t < dur:
            words = int(rng.integers(3, 8))
            for _ in range(words):
                d = rng.uniform(0.09, 0.2)
                vs = list(rng.choice(list("aeiou"), 2))
                f = base * rng.uniform(0.9, 1.25)
                syl = voice([f, f * rng.uniform(0.85, 1.1)], vs, d, 0.25)
                i = int(t * SR)
                out[i:i + len(syl)] += syl * rng.uniform(0.5, 1.0)
                t += d + rng.uniform(0.01, 0.05)
            t += rng.uniform(0.4, 1.4)
    x = lp(out[:n], 2200) * smooth_noise(n, 0.8, 0.6, 1.0)
    return fade(norm(x), 0.4, 0.6)


def mouse_squeak(happy=False):
    """A short, high mouse chirp; `happy` rises at the end."""
    out = []
    for p in range(int(rng.integers(2, 4))):
        d = rng.uniform(0.05, 0.09) * (1.3 if happy else 1)
        t = np.arange(int(d * SR)) / SR
        f0 = rng.uniform(3600, 4600)
        shape = (t / d) * 0.35 if happy else 0.18 * np.sin(np.pi * t / d)
        f = f0 * (1 + shape) * (1 + 0.02 * np.sin(2 * np.pi * 38 * t))
        ph = 2 * np.pi * np.cumsum(f) / SR
        env = np.sin(np.pi * t / d) ** 1.5
        out.append(env * (np.sin(ph) + 0.25 * np.sin(2 * ph)))
        out.append(np.zeros(int(rng.uniform(0.03, 0.06) * SR)))
    return norm(np.concatenate(out), 0.8)


# ---------------------------------------------------------------- the events
# (shot index in build3d.SHOTS, seconds after that shot starts in the video,
#  kind, length or argument, gain dB)
FOLEY = [
    # 1. 0:15 autumn gate: wind and falling leaves
    (3, -0.3, "wind", 5.3, -9),
    (3, -0.2, "leaves", 5.1, -16),
    # 2. 0:17 the calendar pages fly off
    (4, 0.5, "pageturn", 1.05, -4),
    (4, 1.45, "pageturn", 0.95, -5),
    (4, 2.4, "pageturn", 1.1, -9),
    (4, 3.35, "pageturn", 1.0, -4),
    # 3. 0:30 the old mouse in its rocking chair
    *[(7, 0.35 + k * 1.1, "rock_creak", 0.9 + 0.12 * (k % 2), -7) for k in range(4)],
    # 4. 0:43 the bill: paper unrolling and piling, the creature's voice
    (10, 0.3, "rustle", 0, -12),
    (10, 1.5, "pageturn", 0.85, -15),
    (10, 2.3, "pageturn", 0.8, -15),
    (10, 0.45, "hm", 1.35, -10),              # an embarrassed little hum
    (10, 2.0, "sigh", 1.3, -11),              # a squeaky sigh
    (10, 3.35, "hm", 1.7, -12),               # a muffled whimper under the pile
    # 5. 0:46 the phone pushed across the wooden table
    (11, 0.35, "slide", 1.75, -17),
    (11, 2.08, "tap", 0, -22),
    # 6. 0:52 creatures on the seesaw: giggles, popcorn, creaks
    (12, 0.3, "giggles", 3.3, -13),
    (12, 0.45, "seesaw_creak", 0.85, -14),
    (12, 1.65, "seesaw_creak", 0.95, -15),
    (12, 2.8, "seesaw_creak", 0.8, -15),
    (12, 0.4, "popcorn", 3.0, -17),
    # 7. 0:56 the mug comes down hard on the table
    (13, 3.52, "mug", 0, -6),
    # 8. 0:59 Sami sits up on the bed
    (14, 0.3, "cloth", 2.2, -15),
    (14, 0.85, "bed_creak", 0.75, -17),
    (14, 1.7, "bed_creak", 0.7, -18),
    (14, 2.6, "cloth", 1.2, -21),
    # 9. 1:03 the mouse pushes the phone and squeaks
    (15, 0.6, "squeak", 0, -9),
    (15, 1.75, "squeak", 0, -10),
    (15, 2.65, "squeak", 0, -9),
    # 10. 1:05 the stone lands on the seesaw, it tips, then tips back
    (16, 0.88, "stone", 0, -5),
    (16, 0.95, "seesaw_creak", 0.8, -11),
    (16, 2.2, "seesaw_creak", 0.9, -13),
    # 11. 1:08 the creatures step off and walk away
    (17, 0.45, "seesaw_creak", 1.0, -14),
    (17, 1.3, "seesaw_creak", 0.9, -15),
    (17, 0.4, "paws", 5.3, -18),
    (17, 1.0, "hm", 1.3, -15),
    (17, 2.0, "hm", 1.5, -14),                # the one who waves
    (17, 3.0, "sigh", 1.35, -16),
    (17, 4.5, "hm", 1.25, -16),
    # 12. 1:15 the mouse climbs on, the seesaw settles, a happy squeak
    (18, 1.9, "seesaw_creak", 1.1, -17),
    (18, 2.9, "happy_squeak", 0, -10),
    (18, 3.9, "happy_squeak", 0, -11),
    # 13. 1:23 the scientists, out of breath on the roof
    (20, 0.2, "pant_old", 3.9, -18),
    (20, 0.45, "pant_young", 3.7, -20),
    (20, 1.0, "sigh2", 0.92, -14),
    (20, 2.7, "sigh3", 1.08, -15),
    # 14. 1:25 the scientists burst into the dinner
    (21, -0.25, "door", 0, -14),
    (21, 0.35, "gasp", 0, -15),
    (21, 0.4, "chatter", 5.3, -21),
    (21, 3.7, "laughter", 0, -17),
    (21, 0.5, "cutlery", 5.2, -19),
    (21, 0.6, "nibble", 5.0, -17),
    # 15. 1:32 the forest: a breeze, the scientists slide off the rock
    (22, -0.3, "breeze", 5.8, -14),
    (22, 1.7, "scrape", 1.2, -14),
    (22, 1.75, "gasp_short", 0, -17),
    (22, 2.95, "land", 0, -10),
]

CACHE = {}


def render(buf, starts):
    for name in ("creak", "door", "gasp", "laughter", "rustle", "pageturn", "rock",
                 "hm", "sigh", "sigh2", "sigh3", "cup", "thud"):
        CACHE[name] = load(name)
    C = CACHE

    def put(x, t, g):
        i = int(t * SR)
        if i < 0:
            x, i = x[-i:], 0
        if i >= len(buf):
            return
        x = x[: len(buf) - i] * 10 ** (g / 20)
        buf[i:i + len(x)] += x.astype(np.float32)

    for shot, dt, kind, arg, g in FOLEY:
        t = starts[shot] + dt
        if kind == "wind":
            put(wind(arg), t, g)
        elif kind == "leaves":
            put(leaves(arg), t, g)
        elif kind == "breeze":
            put(breeze(arg), t, g)
        elif kind == "pageturn":
            put(resample(C["pageturn"], arg), t, g)
        elif kind == "rustle":
            put(fade(C["rustle"], 0.05, 0.4), t, g)
        elif kind == "rock_creak":                 # chair rocking: one creak per swing
            put(creak(arg, 0.45), t, g)
            put(norm(lp(resample(C["thud"], 1.8), 1200)) * 0.5, t + 0.3, g - 6)
        elif kind == "seesaw_creak":
            put(creak(arg, 0.7), t, g)
        elif kind == "bed_creak":
            put(lp(creak(arg, 0.5), 2500), t, g)
        elif kind == "hm":
            put(resample(C["hm"], arg), t, g)
        elif kind == "sigh":
            put(resample(C["sigh"], arg), t, g)
        elif kind in ("sigh2", "sigh3"):
            put(resample(C[kind], arg), t, g)
        elif kind == "slide":
            put(friction(arg), t, g)
        elif kind == "tap":
            put(norm(lp(resample(C["thud"], 2.2), 3000)), t, g)
        elif kind == "giggles":                    # a crowd laugh, small and quick
            x = resample(C["laughter"], 1.45)[: int(arg * SR)]
            put(fade(norm(bp(x, 300, 5000)), 0.15, 0.6), t, g)
        elif kind == "popcorn":
            s = 0.0
            while s < arg:
                put(crunch(1.2), t + s, g + rng.uniform(-4, 0))
                s += rng.uniform(0.25, 0.7)
        elif kind == "mug":                        # heavy ceramic on wood
            put(norm(lp(C["thud"], 900)), t, g)
            put(norm(hp(C["cup"], 600)), t + 0.005, g - 4)
            put(clink(1650, 0.12), t + 0.01, g - 12)
        elif kind == "cloth":
            put(cloth(arg), t, g)
        elif kind == "squeak":
            put(mouse_squeak(False), t, g)
        elif kind == "happy_squeak":
            put(mouse_squeak(True), t, g)
        elif kind == "stone":
            put(norm(C["rock"]), t, g)
            put(norm(lp(C["thud"], 700)), t + 0.004, g - 2)
        elif kind == "paws":                       # five creatures walking off
            for c in range(5):
                s = rng.uniform(0, 0.4)
                while s < arg:
                    put(pat(C["thud"], rng.uniform(1.5, 2.0)), t + s, g + rng.uniform(-5, 0))
                    s += rng.uniform(0.28, 0.38)
        elif kind == "pant_old":
            put(panting(arg, 1.7, 1.15), t, g)
        elif kind == "pant_young":
            put(panting(arg, 2.1, 0.92), t, g)
        elif kind == "door":
            put(door_creak(), t, g)
        elif kind == "gasp":
            put(fade(norm(lp(seg(C["gasp"], 0.15, 1.5), 4000)), 0.02, 0.4), t, g)
        elif kind == "gasp_short":
            put(fade(norm(lp(seg(C["gasp"], 0.15, 0.9), 4000)), 0.02, 0.3), t, g)
        elif kind == "chatter":
            put(chatter(arg), t, g)
        elif kind == "laughter":
            put(fade(norm(lp(C["laughter"], 3500)), 0.1, 1.0), t, g)
        elif kind == "cutlery":
            s = 0.0
            while s < arg:
                f = rng.choice([1800, 2300, 2900, 3400])
                put(clink(f * rng.uniform(0.95, 1.05), rng.uniform(0.08, 0.16)), t + s, g + rng.uniform(-6, 0))
                s += rng.uniform(0.3, 0.9)
        elif kind == "nibble":
            s = 0.0
            while s < arg:
                for k in range(int(rng.integers(3, 6))):
                    put(crunch(0.4), t + s + k * 0.075, g + rng.uniform(-4, 0))
                s += rng.uniform(0.6, 1.1)
        elif kind == "scrape":
            put(scrape(arg), t, g)
        elif kind == "land":                       # two bodies land on twigs and leaves
            for k, dt2 in enumerate((0.0, 0.09)):
                put(norm(lp(C["thud"], 600)), t + dt2, g - 3 * k)
                put(leaves(0.35, 220, 1.2), t + dt2, g - 6)
        else:
            raise ValueError(kind)
