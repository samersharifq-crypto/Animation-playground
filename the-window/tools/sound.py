"""Foley for THE WINDOW (no music): footsteps from the drawings, a clock that speeds up, the car, a party through
a wall, a heartbeat when he sees himself, wind in the chase, and the shutters closing.  usage: sound.py cues.json out.wav"""
import sys, json, wave
import numpy as np
C = json.load(open(sys.argv[1])); SR = 44100; N = int(C['total'] * SR)
out = np.zeros((N, 2)); rng = np.random.default_rng(4)
def put(t, s, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N or i < 0: return
    s = s[:N - i] * g; out[i:i + len(s), 0] += s * (1 - pan); out[i:i + len(s), 1] += s * (1 + pan)
def env(n, a, d): x = np.arange(n) / SR; return np.minimum(x / a, 1) * np.exp(-x / d)
def noise(dur, lo, hi):
    n = int(dur * SR); f = np.fft.rfft(rng.standard_normal(n)); fr = np.fft.rfftfreq(n, 1 / SR)
    f[(fr < lo) | (fr > hi)] = 0; x = np.fft.irfft(f, n); return x / (np.abs(x).max() + 1e-9)
def thump(f=55, d=.16): n = int(.5 * SR); x = np.arange(n) / SR; return np.sin(2 * np.pi * f * x * (1 + .6 * np.exp(-x / .03))) * env(n, .004, d)
def tick(hi=False): n = int(.06 * SR); return noise(.06, 1500 if hi else 1100, 7000) * env(n, .0006, .008)
def step(kind): d = [.09, .12, .08][kind - 1]; n = int(d * SR); return noise(d, 150, 2200) * env(n, .002, d / 4) + .5 * thump(70 + 30 * kind, .04)[:n]
def whoosh(d=1.0): n = int(d * SR); x = np.linspace(0, 1, n); return noise(d, 200, 3000) * np.sin(np.pi * x) ** 2
def creak(d=1.6):
    n = int(d * SR); x = np.arange(n) / SR; f = 170 + 80 * np.sin(x * 5)
    return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * .1 * np.sin(np.pi * x / d) ** 2 * (.5 + .5 * np.sin(x * 43)) + noise(d, 300, 1500) * .1 * np.sin(np.pi * x / d)
x = np.arange(N) / SR
f0, f1 = C['freeze']; c0, c1 = C['chase']
tone = np.interp(x, [0, 2, f0, f0 + .4, f1, f1 + .3, c1, C['slam'], C['total']], [.3, .6, .6, 0, 0, .8, 1, .4, 0])
air = noise(C['total'], 80, 700)[:N] * .03
wind = noise(C['total'], 300, 4000)[:N] * np.interp(x, [c0, c1, c1 + 1], [0, .22, 0]) * (x >= c0)
for ch in (0, 1): out[:, ch] += air * tone + wind
for k in range(4): put(.2 + k * .8, thump(52), .8); put(.44 + k * .8, thump(44, .12), .5)              # a heartbeat in the dark
for k in range(5): put(f0 + .3 + k * .72, thump(50), .9); put(f0 + .54 + k * .72, thump(42, .12), .55)  # and when he sees himself
t, k = 5.6, 0                                                                                            # the clock speeds up
while t < c1:
    if not (f0 + .3 < t < f1): put(t, tick(k % 2), .1 + .18 * (t - 5.6) / (c1 - 5.6), pan=(.3 if k % 2 else -.3))
    t += np.interp(t, [5.6, 21, 32, 36, 46], [.9, .6, .35, .25, .1]); k += 1
for t, kind in C['steps']: put(t, step(kind), [.35, .55, .4][kind - 1])
for t in C['swaps']: put(t - .3, whoosh(.6), .35)
a, b = C['car']; n = int((b - a) * SR); xx = np.arange(n) / SR
put(a, (np.sin(2 * np.pi * (48 + 6 * xx) * xx) * .5 + noise(b - a, 60, 400)[:n] * .5) * np.minimum(1, np.minimum(xx / .3, (b - a - xx) / .4)), .35)
t = C['party'][0]
while t < C['party'][1]: put(t, thump(58, .12), .5); put(t + .19, noise(.05, 4000, 9000) * env(int(.05 * SR), .001, .01), .15); t += .385
put(C['door'], creak(1.0), .4); put(C['open'], creak(1.8), .45); put(C['close'], creak(1.6), .5)
put(C['slam'], thump(46, .6), 1.0); put(C['slam'], noise(.35, 150, 2500) * env(int(.35 * SR), .002, .08), .7)
out = np.tanh(out * 1.2) * .85
w = wave.open(sys.argv[2], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
