"""Foley for THE WINDOW, no music: a wooden latch and air when the window opens, birds, paper footsteps from the
drawings, a wooden clock that speeds up, the car, a party through a wall, a heartbeat when he sees himself,
wind in the chase, and the shutters banging shut.  usage: sound.py cues.json out.wav"""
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
def tone(f, d, decay, parts=((1, 1), (2, .35), (3, .12), (4.2, .06))):
    n = int(d * SR); x = np.arange(n) / SR
    return sum(a * np.sin(2 * np.pi * f * m * x) * np.exp(-x * m / decay) for m, a in parts) * np.minimum(x / .004, 1)
def bell(f, d=4.0): return tone(f, d, 2.2, ((1, 1), (2.76, .4), (5.4, .2), (.5, .5)))
def thump(f=55, d=.16): n = int(.5 * SR); x = np.arange(n) / SR; return np.sin(2 * np.pi * f * x * (1 + .4 * np.exp(-x / .03))) * env(n, .006, d)
def tick(hi=False): n = int(.05 * SR); x = np.arange(n) / SR; return (np.sin(2 * np.pi * (1350 if hi else 1050) * x) * .6 + noise(.05, 800, 3000) * .4) * env(n, .0005, .007)
def step(kind): d = [.08, .1, .07][kind - 1]; n = int(d * SR); return noise(d, 300, 2600) * env(n, .003, d / 4) * .8 + .25 * thump(90, .03)[:n]
def flutter(d=.5): n = int(d * SR); x = np.linspace(0, 1, n); return noise(d, 1500, 7000) * np.sin(np.pi * x) ** 2 * (.6 + .4 * np.sin(x * 90))
def air(d=2.0): n = int(d * SR); x = np.linspace(0, 1, n); return noise(d, 200, 1800) * np.sin(np.pi * x) ** 1.5
def chirp(f0=3200):
    n = int(.11 * SR); x = np.arange(n) / SR; f = f0 + 1600 * np.sin(np.pi * x / .11)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * x / .11) ** 2
def birds(t0, t1, g=.08):
    t = t0
    while t < t1:
        f0 = rng.uniform(2600, 3800)
        for k in range(rng.integers(2, 5)): put(t + k * .14, chirp(f0 * (1 + .06 * k)), g, pan=rng.uniform(-.6, .6))
        t += rng.uniform(.9, 2.2)

x = np.arange(N) / SR
f0, f1 = C['freeze']; c0, c1 = C['chase']
room = noise(C['total'], 60, 500)[:N] * .025 * np.interp(x, [0, 2, f0, f0 + .4, f1, f1 + .3, c1, C['slam'], C['total']], [.2, .6, .6, 0, 0, .7, .8, .3, 0])
wind = noise(C['total'], 300, 3500)[:N] * np.interp(x, [c0, c0 + 2, c1, c1 + 1.5], [0, .1, .17, 0]) * (x >= c0)
for ch in (0, 1): out[:, ch] += room + wind

# the birth: a wooden latch, the shutters swinging open, air coming in
def latch(): n = int(.12 * SR); return noise(.12, 600, 5000) * env(n, .001, .015) + .4 * thump(160, .03)[:n]
put(C['open'] - .05, latch(), .35); put(C['open'] + .1, air(2.2), .14); put(C['open'] + 1.3, thump(110, .05), .22); put(C['open'] + 1.45, thump(95, .05), .18)
birds(1.6, 5.2, .035); birds(5.8, 21, .06)
put(C['door'], tone(220, .3, .05, ((1, 1), (3.1, .4))) + noise(.3, 400, 3000)[:int(.3 * SR)] * env(int(.3 * SR), .002, .03), .25)
put(C['door'] + .3, air(1.2), .15)
# the clock: wooden, and faster and faster (it stops when he sees himself)
t, k = 5.6, 0
while t < c1:
    if not (f0 + .3 < t < f1): put(t, tick(k % 2), .05 + .12 * (t - 5.6) / (c1 - 5.6), pan=(.3 if k % 2 else -.3))
    t += np.interp(t, [5.6, 21, 32, 36, 46], [.9, .6, .35, .25, .12]); k += 1
for t, kind in C['steps']: put(t, step(kind), [.22, .32, .24][kind - 1])
for t in C['swaps']: put(t - .2, flutter(.5), .3)
a, b = C['car']; n = int((b - a) * SR); xx = np.arange(n) / SR
put(a, (np.sin(2 * np.pi * (52 + 5 * xx) * xx) * .4 + noise(b - a, 60, 350)[:n] * .6) * np.minimum(1, np.minimum(xx / .4, (b - a - xx) / .5)), .22)
t = C['party'][0]
while t < C['party'][1]: put(t, thump(60, .1), .3); t += .385
# he sees himself: everything drops away, a heartbeat
for k in range(5): put(f0 + .3 + k * .75, thump(48, .14), .55); put(f0 + .52 + k * .75, thump(42, .1), .32)
# the end: the shutters bang shut, then only the wind dying away
put(C['close'], air(1.4), .1); put(C['slam'] - .04, latch(), .3); put(C['slam'], thump(70, .18), .6); put(C['slam'] + .09, thump(85, .1), .3)
put(C['slam'] + .2, noise(3.5, 150, 1200) * np.linspace(1, 0, int(3.5 * SR)) ** 2, .06)

# the end: a new morning, birds; he looks up into the light; the shutters swing closed and the film starts again
y0, yturn, yclose = C['youth']
birds(y0 + .2, C['total'] - .3, .05); put(yturn - .1, air(1.6), .16); put(yclose, air(.6), .08); put(C['total'] - .08, latch(), .2)

out = np.tanh(out * 1.1) * .9
w = wave.open(sys.argv[2], 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
