# Foley for «لا أحد مجنون» (no music, the documentary style in STYLE.md):
# a low room tone, soft whooshes on cuts, pins pushed into cork, pen on paper,
# the scratch-card, paper slides, coins, lottery balls, rain, spotlight clunks,
# low hits on the key words, then the narration (audio/voice.m4a) on top, foley ducked under it.
# usage: python3 sound.py cues.json out.wav
import sys, json, wave, numpy as np
from scipy.signal import lfilter, butter

cues = json.load(open(sys.argv[1]))
SR, TOTAL = 44100, float(cues['total'])
N = int(SR * TOTAL)
t = np.arange(N) / SR
rng = np.random.default_rng(1950)
mix = np.zeros((N, 2))

def add(sig, at, gain=1.0, pan=0.0):
    i = int(max(0, at) * SR)
    if i >= N: return
    sig = sig[: N - i]
    mix[i:i + len(sig), 0] += sig * gain * (1 - max(0, pan))
    mix[i:i + len(sig), 1] += sig * gain * (1 + min(0, pan))

def lp(x, cut, o=2): b, a = butter(o, cut / (SR / 2)); return lfilter(b, a, x)
def hp(x, cut, o=2): b, a = butter(o, cut / (SR / 2), 'high'); return lfilter(b, a, x)
def bp(x, lo, hi, o=2): b, a = butter(o, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, x)
def noise(d): return rng.uniform(-1, 1, int(d * SR))
def tt(d): return np.arange(int(d * SR)) / SR

def whoosh(d=.7):
    x = tt(d); s = bp(noise(d), 250, 1800)
    return s * np.sin(np.pi * x / d) ** 3 * 2.0
def pin():                       # a push-pin into cork: tick + small thump
    x = tt(.18)
    return hp(noise(.18), 2500) * np.exp(-x * 120) * .9 + np.sin(2 * np.pi * 170 * x) * np.exp(-x * 40) * .6
def pen(d):                      # felt pen on paper: band noise with stroke rhythm
    x = tt(d); s = bp(noise(d), 1500, 6000)
    strokes = .55 + .45 * np.abs(np.sin(2 * np.pi * (3.2 + rng.uniform(0, 1.5)) * x))
    return s * strokes * np.minimum(1, x / .03) * np.minimum(1, (d - x) / .06) * .9
def scratch(d):                  # coin scraping a scratch card
    x = tt(d); s = bp(noise(d), 2200, 9000)
    am = .3 + .7 * (np.sin(2 * np.pi * 7 * x) > -.2)
    return s * am * np.minimum(1, x / .05) * np.minimum(1, (d - x) / .1) * 1.1
def paper(d=.5):                 # a sheet sliding onto a table
    x = tt(d); s = bp(noise(d), 600, 5000)
    return s * np.sin(np.pi * np.clip(x / d, 0, 1)) ** 2 * np.exp(-x * 2) * 1.2 + np.sin(2 * np.pi * 90 * x) * np.exp(-((x - d * .8) * 40) ** 2) * .5
def coin():
    x = tt(.6); f0 = rng.uniform(2800, 4200)
    s = sum(np.sin(2 * np.pi * f0 * r * x) * np.exp(-x * k) for r, k in [(1, 9), (1.47, 14), (2.31, 20)])
    return s * .35 + hp(noise(.6), 3000) * np.exp(-x * 90) * .5
def ball():                      # plastic ball bouncing
    x = tt(.12); return np.sin(2 * np.pi * rng.uniform(500, 800) * x) * np.exp(-x * 60) * .7 + hp(noise(.12), 1500) * np.exp(-x * 150) * .4
def clunk():                     # spotlight switched on
    x = tt(1.4)
    s = hp(noise(1.4), 800) * np.exp(-x * 60) * 1.2 + np.sin(2 * np.pi * 60 * x) * np.exp(-x * 4) * .5
    hum = np.sin(2 * np.pi * 120 * x) * .08 * np.minimum(1, x / .2) * np.exp(-x * 1.2)
    return s + hum
def hit():                       # low documentary hit
    x = tt(2.2); f = 48 * np.exp(-x * 1.5) + 34
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 2.2) * 1.2 + lp(noise(2.2), 900) * np.exp(-x * 6) * .7
def boom():                      # the zoom into the pupil
    x = tt(2.5); return lp(noise(2.5), 200, 4) * np.minimum(1, x / 1.0) * np.exp(-np.maximum(0, x - 1.0) * 2.5) * 3.5

for at in cues['cuts'][1:]: add(whoosh(), at - .35, .18, pan=rng.uniform(-.3, .3))
for at in cues['pin']: add(pin(), at, .5)
for at, d in cues['pen']: add(pen(d), at, .2, pan=rng.uniform(-.2, .2))
for at, d in cues['scratch']: add(scratch(d), at, .22)
for at in cues['paper']: add(paper(), at, .3, pan=rng.uniform(-.3, .3))
for at in cues['coins']:
    for k in range(3): add(coin(), at + k * rng.uniform(.05, .14), .22, pan=rng.uniform(-.5, .5))
b0, bd = cues['balls']
for k in range(22): add(ball(), b0 + rng.uniform(0, bd), .3, pan=rng.uniform(-.7, .7))
r0, rd = cues['rain']
x = tt(rd); rain = hp(lp(noise(rd), 6000), 400) * np.minimum(1, x / .4) * np.minimum(1, (rd - x) / .3)
add(rain * .22, r0); add(lp(noise(rd), 120, 4) * 1.5 * np.minimum(1, x / .4) * np.minimum(1, (rd - x) / .3), r0, .3)   # storm rumble
for at in cues['spot']: add(clunk(), at, .45)
for at in cues['hit']: add(hit(), at, .5)
for at in cues['boom']: add(boom(), at - 1.0, .5)

# room tone: a quiet low air bed so cuts never fall into dead silence
room = lp(noise(TOTAL), 350, 2) * .06 + hp(lp(noise(TOTAL), 4000), 1500) * .006
mix[:, 0] += room; mix[:, 1] += np.roll(room, 2000)

fade = np.clip((TOTAL - t) / 1.4, 0, 1) * np.clip(t / .3, 0, 1)
mix *= fade[:, None]
mix = np.tanh(mix / max(1e-6, np.abs(mix).max()) * 1.2) * .7

# the narration (audio/voice.m4a: cleaned, breaths removed, already placed on the film's clock)
import os, subprocess
vpath = os.path.join(os.path.dirname(__file__), '..', 'audio', 'voice.m4a')
if os.path.exists(vpath):
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', vpath, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    v = np.frombuffer(raw, np.float32)[:N]; v = np.pad(v, (0, N - len(v)))
    k = int(.25 * SR); env = np.convolve(np.abs(v), np.ones(k) / k, mode='same')
    duck = 1 - .55 * np.clip(env / .03, 0, 1)           # foley sits ~7 dB lower under the voice
    mix *= (.5 * duck)[:, None]
    mix += v[:, None] * .95
    mix = np.tanh(mix / .98) * .98
with wave.open(sys.argv[2], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype('<i2').tobytes())
