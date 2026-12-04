"""Synthesised placeholder foley for scene 0 (replaced/mixed with the voice later)."""
import numpy as np, wave
import scene0 as S
SR = 44100; n = int(S.DUR * SR); out = np.zeros(n); rng = np.random.default_rng(1)
def add(t, sig, g=1.0):
    i = int(t * SR); j = min(n, i + len(sig)); out[i:j] += g * sig[:j - i]
def env(L, a=0.005, d=0.15):
    t = np.arange(int(L * SR)) / SR; return np.minimum(t / a, 1) * np.exp(-t / d)
def tone(f, L, a=0.005, d=0.15):
    t = np.arange(int(L * SR)) / SR; return np.sin(2 * np.pi * f * t) * env(L, a, d)
def noise(L, a=0.002, d=0.05, lp=1):
    x = rng.standard_normal(int(L * SR))
    if lp > 1: x = np.convolve(x, np.ones(lp) / lp, "same")
    return x * env(L, a, d)
for t in [0.05, 0.6]:                                # heartbeat
    add(t, tone(55, .3, .01, .09), .9); add(t + .18, tone(50, .3, .01, .08), .6)
add(S.T_GULP, tone(140, .25, .01, .06) * np.linspace(1.4, .6, int(.25 * SR)), .6)   # gulp
add(S.T_GULP + .05, noise(.12, .005, .04, 40), .5)
add(S.T_LA, tone(70, .5, .003, .12), 1.0); add(S.T_LA, noise(.08, .001, .02, 8), .5)  # stamp
for k in range(4):                                   # pencil ticks
    add(S.C0 + k * 3 / S.FPS, noise(.05, .0005, .012, 2), .55)
t = np.arange(int((S.E0 - S.D0 + .3) * SR)) / SR     # night hum
add(S.D0, (np.sin(2 * np.pi * 62 * t) + .4 * np.sin(2 * np.pi * 93 * t)) * np.minimum(t / .5, 1) * np.minimum((t[-1] - t) / .3, 1), .18)
L = S.T_CLICK - 5.6; add(5.6, noise(L, .1, 10, 25) * np.minimum(np.linspace(0, 1, int(L * SR)) * 3, 1), .35)  # drawer slide
add(S.T_CLICK, noise(.04, .0005, .008, 1), 1.0); add(S.T_CLICK, tone(1800, .05, .0005, .01), .3)  # click
t = np.arange(int((S.END - S.T_CLICK) * SR)) / SR    # red hum swell
add(S.T_CLICK, (np.sin(2 * np.pi * 48 * t) + .5 * np.sin(2 * np.pi * 72 * t + np.sin(t * 9))) * np.minimum(t / .8, 1), .28)
out = out / max(1e-6, np.abs(out).max()) * .8
st = (np.stack([out, out], 1) * 32767).astype(np.int16)
w = wave.open("sfx0.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
