"""Foley for THE WINDOW (no music): a heartbeat, a clock that speeds up, paper cards popping up and
falling flat, the sky sliding past, shutters, and a low room tone.  usage: sound.py cues.json out.wav"""
import sys, json, wave
import numpy as np
C = json.load(open(sys.argv[1])); SR = 44100; N = int(C['total'] * SR)
out = np.zeros((N, 2)); rng = np.random.default_rng(4)
def put(t, s, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    s = s[:N - i] * g; out[i:i + len(s), 0] += s * (1 - pan) / 2 * 2 ** .5; out[i:i + len(s), 1] += s * (1 + pan) / 2 * 2 ** .5
def env(n, a, d): x = np.arange(n) / SR; return np.minimum(x / a, 1) * np.exp(-x / d)
def noise(dur, lo, hi):
    n = int(dur * SR); f = np.fft.rfft(rng.standard_normal(n)); fr = np.fft.rfftfreq(n, 1 / SR)
    f[(fr < lo) | (fr > hi)] = 0; x = np.fft.irfft(f, n); return x / (np.abs(x).max() + 1e-9)
def thump(f=55, d=.16): n = int(.5 * SR); x = np.arange(n) / SR; return np.sin(2 * np.pi * f * x * (1 + .6 * np.exp(-x / .03))) * env(n, .004, d)
def tick(hi=False): n = int(.06 * SR); return noise(.06, 1800 if hi else 1200, 7000) * env(n, .0006, .008) + .4 * np.sin(2 * np.pi * (2400 if hi else 1900) * np.arange(n) / SR) * env(n, .0005, .006)
def flap(d=.22, lo=500, hi=6000): n = int(d * SR); return noise(d, lo, hi) * env(n, .01, d / 3)
def whoosh(d=1.4): n = int(d * SR); x = np.linspace(0, 1, n); return noise(d, 150, 2600) * np.sin(np.pi * x) ** 2
def creak(d=1.8):
    n = int(d * SR); x = np.arange(n) / SR; f = 180 + 90 * np.sin(x * 5) + 40 * rng.standard_normal(n).cumsum() / 200
    return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .12 * np.sin(np.pi * x / d) ** 2 * (.5 + .5 * np.sin(x * 43)) + noise(d, 300, 1500) * .1 * np.sin(np.pi * x / d)
sil0, sil1 = C['silence']
# room tone and a low drone that swells toward the sunset and drops out for the two hands
x = np.arange(N) / SR
tone = np.interp(x, [0, 3, 25, 36, sil0, sil0 + .5, sil1, sil1 + 1.5, 47, C['total']], [0, .5, .7, 1, 1, 0, 0, .7, .5, 0])
drone = (np.sin(2 * np.pi * 55 * x) + .5 * np.sin(2 * np.pi * 82.5 * x + np.sin(x * .3)) + .3 * np.sin(2 * np.pi * 110.4 * x)) * .05
air = noise(C['total'], 80, 900)[:N] * .025
for ch in (0, 1): out[:, ch] += (drone + air) * tone
# heartbeat in the dark, and again on the glass
for t0, n_, g in ((0.15, 4, .9), (sil0 + .9, 3, .55)):
    for k in range(n_): put(t0 + k * .78, thump(52), g); put(t0 + k * .78 + .24, thump(44, .12), g * .6)
# the clock: one tick a second at five, four a second by the time he turns
tk = C['ticks']; t = tk[0][0]; k = 0
while t < sil0:
    put(t, tick(k % 2), .16 + .22 * (t - tk[0][0]) / (sil0 - tk[0][0]), pan=(.25 if k % 2 else -.25)); t += np.interp(t, tk[0], tk[1]); k += 1
# the party: a muffled kick through the wall
t = C['party'][0]
while t < C['party'][1]: put(t, thump(58, .12), .55); t += .385
for t in C['pops']: put(t, flap(.16, 900, 8000), .5); put(t + .05, thump(120, .05), .25)
for t in C['falls']: put(t, flap(.3, 200, 3000), .7); put(t, thump(70, .09), .5)
for t in C['sheets']: put(t - .35, flap(.3, 2000, 9000), .3); put(t, flap(.08, 600, 5000), .45)
for t in C['whoosh']: put(t, whoosh(), .32)
for t in C['cuts']: put(t - .05, thump(38, .35), .8); put(t, flap(.12, 100, 1200), .5)
put(C['open'], creak(2.2), .55); put(C['close'], creak(2.5), .5)
put(C['turn'], whoosh(1.1), .4); put(C['turn'] + 1.15, thump(60, .2), .5)
for t in C['hand']: put(t, thump(90, .07), .45)
put(C['slam'], thump(48, .5), 1.0); put(C['slam'], flap(.35, 150, 2500), .8)
out = np.tanh(out * 1.3) * .85
w = wave.open(sys.argv[2], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
