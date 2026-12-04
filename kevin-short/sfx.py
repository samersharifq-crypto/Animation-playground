"""Placeholder foley for the full Short (scene 0 from sfx0.py + scenes 1-5). Mixed under the voice later."""
import numpy as np, wave, subprocess, os
import short as K
SR = 44100; n = int(K.END * SR); out = np.zeros(n); rng = np.random.default_rng(2)
def add(t, sig, g=1.0):
    i = int(t * SR); j = min(n, i + len(sig))
    if i < n: out[i:j] += g * sig[:j - i]
def env(L, a=0.005, d=0.15):
    t = np.arange(int(L * SR)) / SR; return np.minimum(t / a, 1) * np.exp(-t / d)
def tone(f, L, a=0.005, d=0.15):
    t = np.arange(int(L * SR)) / SR; return np.sin(2 * np.pi * f * t) * env(L, a, d)
def noise(L, a=0.002, d=0.05, lp=1):
    x = rng.standard_normal(int(L * SR))
    if lp > 1: x = np.convolve(x, np.ones(lp) / lp, "same")
    return x * env(L, a, d)
def thud(t, g=1.0): add(t, tone(65, .4, .003, .1), g); add(t, noise(.08, .001, .02, 10), .5 * g)
def pop(t, g=.6, f=900): add(t, tone(f, .12, .001, .03) * np.linspace(1.3, .7, int(.12 * SR)), g)
def tick(t, g=.4): add(t, noise(.03, .0003, .006, 1), g)
def whoosh(t, L=.5, g=.4):
    x = noise(L, L * .45, 10, 30); w = np.sin(np.linspace(0, np.pi, len(x))); add(t, x * w, g)
def hum(t0, t1, f=60, g=.12):
    t = np.arange(int((t1 - t0) * SR)) / SR
    add(t0, np.sin(2 * np.pi * f * t) * np.minimum(t / .4, 1) * np.minimum((t[-1] - t) / .4, 1), g)
def glass(t, g=.6):
    for k in range(6): add(t + k * .02, tone(2400 + 700 * k, .5, .001, .08), g / (k + 1))
    add(t, noise(.3, .001, .06, 1), g * .5)

# scene 0: reuse sfx0
subprocess.run(["python3", "sfx0.py"], check=True)
w = wave.open("sfx0.wav"); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2)[:, 0] / 32767; w.close()
add(0, a * np.minimum(1, np.linspace(40, 0, len(a))), 1.0); os.remove("sfx0.wav")

S1, S2, S3, S4, S5 = K.S1, K.S2, K.S3, K.S4, K.S5
# scene 1
whoosh(S1 - .1, .5, .35); tick(S1 + .4); tick(S1 + .7); tick(S1 + 1.0)        # notebook + pencil
hum(S1 + 1.55, S1 + 3.1, 110, .05)                                                # clinic room tone
whoosh(S1 + 3.0, .4, .3)
for k in range(18): tick(K.LEVEL_T0 + k * 1.2 / 18, .35); pop(K.LEVEL_T0 + k * 1.2 / 18, .08, 1200 + 40 * k)
for _, ts in K.SLOTS: thud(ts + .28, .7); thud(ts + .42, .9); add(ts + .42, noise(.1, .001, .03, 3), .5)
whoosh(S1 + 8.9, .8, .5)
# scene 2
hum(S2, S2 + 2.7, 55, .08); add(S2 + 1.9 + .75, tone(600, .1, .001, .02), .2)    # sweat drip
whoosh(S2 + 3.6, .6, .5)
for i in range(9): pop(S2 + 3.7 + i * .08, .35, 700 + 60 * i)
thud(S2 + 4.5, 1.2)                                                                # drawer slam
for _, ts in K.TOUR: pop(ts, .4, 500)
for k in range(5): tick(S2 + 6.8 + k * .35, .2)                                    # tiptoe
glass(K.CRACK_T, .9); whoosh(K.HEAL_T, .9, .3)
# scene 3
for i, (_, ts) in enumerate(K.YES): pop(ts, .5, 700 + 200 * i); add(ts, tone(1400 + 200 * i, .3, .002, .1), .15)
for k in range(10): pop(K.YES[2][1] + .35 + k * .12, .25, 400 + 90 * (k % 5))     # gift rain
for k in range(16): tick(S3 + 1 + k * .5, .15)                                     # clock
# scene 4: silence at the freeze, then a falling drain tone
add(K.FREEZE, noise(.05, .0005, .01, 1), .6)
t = np.arange(int(1.1 * SR)) / SR
add(K.DRAIN, np.sin(2 * np.pi * np.cumsum(300 * np.exp(-t * 2)) / SR) * np.exp(-t * 1.5), .3)
hum(S4 + 5.6, S4 + 7.6, 48, .08)
add(S4 + 7.6, tone(220, 1.2, .3, .6), .15)                                         # blue moment
# scene 5
for k in range(8): pop(K.BURST + k * .05, .35, 600 + 80 * k)
t0 = S5 + 2.6                                                                      # alarm
for k in range(int(.9 / .06)): add(t0 + k * .06, tone(2600, .05, .001, .02), .3)
thud(t0 + .9, .6)
whoosh(S5 + 4.6, 1.2, .5)
hum(S5 + 6.0, S5 + 8.2, 70, .08)
for k in range(6): tick(S5 + 6.8 + k * .2, .25)                                     # windows click off
thud(K.LA_T + .3, 1.4)                                                              # «لا» lands
add(K.LOGO_T + .5, tone(880, .6, .002, .25), .2); pop(K.LOGO_T + 1.1, .5, 1000)    # dot rolls in
add(K.LOGO_T + .9, tone(440, 2.0, .3, 1.0) + tone(660, 2.0, .3, 1.0) * .6, .12)
out = out / max(1e-6, np.abs(out).max()) * .8
st = (np.stack([out, out], 1) * 32767).astype(np.int16)
w = wave.open("sfx.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close()
