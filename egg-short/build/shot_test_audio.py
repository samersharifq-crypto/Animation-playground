"""Sound for the test shot: wind, muffled music from below, clay steps, heart pop,
whoosh, hero heartbeat. Gibberish voice clips are mixed in by ffmpeg afterwards."""
import numpy as np, wave, sys
SR = 44100; DUR = 11.0; n = int(SR * DUR)
t = np.arange(n) / SR
rng = np.random.default_rng(3)
out = np.zeros(n)
def lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.zeros_like(x); s = 0.0
    for i in range(len(x)): s = (1 - a) * x[i] + a * s; y[i] = s
    return y
def lp_fast(x, fc, passes=2):
    for _ in range(passes):
        k = max(1, int(SR / fc / 2)); x = np.convolve(x, np.ones(k) / k, 'same')
    return x
def env_at(times, vals):
    return np.interp(t, times, vals)

# wind / room tone
wind = lp_fast(rng.standard_normal(n), 300) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.13 * t))
out += 0.05 * wind / np.abs(wind).max()

# muffled party music from below (never seen): bass + chords + arp at 104 bpm
bpm = 104; beat = 60 / bpm
prog = [(55.0, [220, 277.2, 329.6]), (46.25, [185, 220, 277.2]), (36.7, [146.8, 185, 220]), (41.2, [164.8, 207.7, 246.9])]
mus = np.zeros(n)
for i in range(int(DUR / beat) + 1):
    st = i * beat; bar = (i // 4) % 4; root, ch = prog[bar]
    k0 = int(st * SR); L = int(beat * SR); k1 = min(n, k0 + L)
    if k0 >= n: break
    tt = np.arange(k1 - k0) / SR
    kick = np.sin(2 * np.pi * (50 + 60 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9)
    bass = np.sin(2 * np.pi * root * tt) * np.exp(-tt * 3)
    arp = np.sign(np.sin(2 * np.pi * ch[i % 3] * 2 * tt)) * np.exp(-tt * 6) * 0.3
    pad = sum(np.sin(2 * np.pi * f * tt) for f in ch) * 0.15
    mus[k0:k1] += 0.9 * kick + 0.6 * bass + arp + pad
mus = lp_fast(mus, 420, 3)
mus /= np.abs(mus).max()
mvol = env_at([0, 3.4, 4.5, 6.0, 6.5, 7.3, 7.9, 11], [0.10, 0.13, 0.30, 0.34, 0.45, 0.42, 0.14, 0.12])
out += mus * mvol

def place(sig, at, gain):
    k = int(at * SR); e = min(n, k + len(sig)); out[k:e] += gain * sig[:e - k]

def pat(dark=1.0):
    L = int(0.09 * SR); tt = np.arange(L) / SR
    s = np.sin(2 * np.pi * (140 * dark) * tt) * np.exp(-tt * 55) + 0.5 * lp_fast(rng.standard_normal(L), 900) * np.exp(-tt * 70)
    return s / np.abs(s).max()

# blue egg footsteps (every 4 frames from f12 to f40) and hero's steps back
for f in range(12, 42, 4): place(pat(1.0 + 0.05 * rng.standard_normal()), f / 12, 0.32)
for f in (104, 107, 110, 113): place(pat(0.85), f / 12, 0.26)

# heart pop at f54
L = int(0.12 * SR); tt = np.arange(L) / SR
pop = np.sin(2 * np.pi * (300 + 900 * tt / 0.12) * tt) * np.exp(-tt * 35)
place(pop, 54 / 12, 0.35); place(pop, 57 / 12, 0.18)

# whoosh off the edge f78 -> fading downward
L = int(1.1 * SR); tt = np.arange(L) / SR
wn = rng.standard_normal(L)
wh = lp_fast(wn, 2500, 1) - lp_fast(wn, 400, 1)
wh *= np.sin(np.pi * np.clip(tt / 1.1, 0, 1)) ** 2 * np.exp(-tt * 1.5)
place(wh / np.abs(wh).max(), 78 / 12, 0.32)

# hero heartbeat: lub at ph0, dub at ph2 (same as the picture)
def thump(g):
    L = int(0.16 * SR); tt = np.arange(L) / SR
    s = np.sin(2 * np.pi * (48 + 25 * np.exp(-tt * 25)) * tt) * np.exp(-tt * 22)
    return s * g
for f in range(60, 132):
    period = 8 if f < 92 else 5
    ph = (f - 60) % period
    g = 0.55 if f < 92 else 0.8
    if ph == 0: place(thump(1.0), f / 12, g)
    if ph == 2: place(thump(0.6), f / 12, g)

out = np.tanh(out * 1.2) * 0.85
w = wave.open(sys.argv[1], 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
