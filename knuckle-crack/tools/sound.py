# Builds the soundtrack from the film's cues: a pulsing synth bed that goes muffled and underwater
# inside the joint, a heartbeat, the x-ray scan, sparkles, the creaking build, a dead-silent beat,
# the POP (with a bubble bloop), the stopwatch, the counter, stamps, an award chime and whooshes.
# usage: python3 sound.py cues.json out.wav
import sys, json, wave, numpy as np
C = json.load(open(sys.argv[1]))
SR, TOTAL = 44100, 56.0
N = int(SR * TOTAL); t = np.arange(N) / SR
rng = np.random.default_rng(4)
POP1, POP2 = C['pops']; S = C['scenes']

def env(a, b, fi=.05, fo=.05):  # 0..1 gate with soft edges
    return np.clip((t - a) / fi, 0, 1) * np.clip((b - t) / fo, 0, 1)
def onepole(x, cut):  # lowpass with a fixed or per-sample cutoff
    al = 1 - np.exp(-2 * np.pi * np.broadcast_to(cut, x.shape) / SR)
    y = np.empty_like(x); s = 0.0
    for k in range(len(x)): s += al[k] * (x[k] - s); y[k] = s
    return y
def place(buf, at, sig, gain=1.0):
    i = int(at * SR); j = min(len(buf), i + len(sig))
    if i < len(buf) and j > i: buf[i:j] += sig[:j - i] * gain
def tone(f0, f1, dur, decay, kind='sin'):
    n = int(dur * SR); tt = np.arange(n) / SR; f = f0 * (f1 / f0) ** (tt / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    w = np.sin(ph) if kind == 'sin' else 2 * ((ph / (2 * np.pi)) % 1) - 1
    return w * np.exp(-tt * decay)
def noise(dur): return rng.uniform(-1, 1, int(dur * SR))
def bandnoise(dur, lo, hi):
    n = noise(dur); return onepole(n, hi) - onepole(n, lo)
def reverb(x, secs=1.4, mix=.25):
    n = int(secs * SR); ir = rng.uniform(-1, 1, n) * np.exp(-np.arange(n) / SR * 4.5); ir /= np.sqrt((ir ** 2).sum())
    L = 1 << int(np.ceil(np.log2(len(x) + n)))
    wet = np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(ir, L), L)[:len(x)]
    return x + wet * mix

# ---------- music bed: A minor pulse at 100 bpm ----------
bpm = 100; beat = 60 / bpm; bar = beat * 4
prog = [(55.0, [220, 261.6, 329.6]), (43.65, [174.6, 220, 261.6]), (65.41, [196, 261.6, 329.6]), (49.0, [196, 246.9, 293.7])]
prog_major = [(65.41, [261.6, 329.6, 392]), (49.0, [196, 246.9, 293.7]), (55.0, [220, 261.6, 329.6]), (43.65, [174.6, 220, 261.6])]
bass = np.zeros(N); pad = np.zeros(N)
nbars = int(TOTAL / bar) + 1
for b in range(nbars):
    t0 = b * bar
    root, chord = (prog_major if S['myth'] <= t0 < S['outro'] else prog)[b % 4]
    for e in range(8):  # eighth-note bass pluck
        place(bass, t0 + e * beat / 2, tone(root * (2 if e % 4 == 3 else 1), root * (2 if e % 4 == 3 else 1), .28, 11, 'saw'), .5)
    n = int(bar * SR); tt = np.arange(n) / SR
    ch = sum(2 * np.abs(2 * ((f * tt) % 1) - 1) - 1 for f in chord) / 3
    ch *= np.clip(tt / .6, 0, 1) * np.clip((bar - tt) / .5, 0, 1)
    place(pad, t0, ch, .35)
bass = onepole(bass, 700)
pad = np.convolve(pad, np.ones(20) / 20, 'same')
# kick on every beat once the build starts, a sparse one elsewhere
kick = np.zeros(N); k1 = tone(120, 42, .3, 16)
for i in range(int(TOTAL / beat)):
    at = i * beat
    if (S['pull'] <= at < POP1 - .3) or (S['myth'] + 3.6 <= at < S['outro'] + 3) or i % 4 == 0: place(kick, at, k1, .7)
# levels over time
ctrl = np.arange(0, TOTAL, .01)
def lvl(x):
    if x < S['xray']: return .55
    if x < S['inside']: return .5
    if x < S['pull']: return .42
    if x < POP1 - .3: return .42 + .4 * (x - S['pull']) / (POP1 - .3 - S['pull'])
    if x < POP1 + .5: return 0
    if x < S['myth']: return .45
    if x < S['outro']: return .55
    if x < POP2 - .25: return .6
    if x < POP2 + .4: return 0
    return .6
L = np.interp(t, ctrl, [lvl(x) for x in ctrl]); L = onepole(L, 8)
music = (bass * .5 + pad * .5 + kick * .55) * L
# inside the joint the music goes muffled: crossfade to a lowpassed copy
inside = np.clip((t - S['inside']) / .6, 0, 1) * np.clip((S['myth'] - t) / .2, 0, 1)
music = music * (1 - inside) + onepole(music, 650) * 1.4 * inside

fx = np.zeros(N)
# underwater room tone and a heartbeat while inside
rum = onepole(noise(TOTAL)[:N], 140) * 3
fx += rum * inside * .25
lub = tone(62, 40, .18, 18) * .9; dub = tone(55, 36, .16, 20) * .6
x = S['inside'] + .3
while x < S['myth']:
    if not (POP1 - .3 < x < POP1 + .4): place(fx, x, lub, .5); place(fx, x + .28, dub, .5)
    x += .95 if x < S['pull'] else .7
# whooshes on the big moves
def whoosh(at, dur=.7, g=.5):
    n = bandnoise(dur, 300, 3500); tt = np.arange(len(n)) / SR; e = np.sin(np.pi * np.clip(tt / dur, 0, 1)) ** 2
    place(fx, at - dur * .5, n * e, g)
for at, d in [(S['inside'] + .4, 1.2), (S['myth'], .6), (48.5, .7), (S['outro'], .6)]: whoosh(at, d)
# x-ray scan: a rising glassy sweep
sc = tone(300, 1800, 2.6, .2) * .25 + tone(600, 3600, 2.6, .2) * .08
sc *= np.sin(np.pi * np.linspace(0, 1, len(sc))) ** .5
place(fx, 5.5, sc, .35)
# sparkles as the gas appears
for k in range(40):
    at = 13.8 + rng.uniform(0, 5.4); f = rng.uniform(2200, 5200)
    place(fx, at, tone(f, f * 1.02, .18, 28), .06)
# creaking build: a rising tone and a bandpassed creak that tightens
d = POP1 - .3 - 19.8
rise = tone(70, 230, d, 0) * np.linspace(0, 1, int(d * SR)) ** 2 * .35
place(fx, 19.8, rise)
cr = bandnoise(d, 500, 1400); tt = np.arange(len(cr)) / SR
cr *= (.5 + .5 * np.sin(2 * np.pi * (6 + 16 * tt / d) * tt)) * (tt / d) ** 1.5
place(fx, 19.8, cr, .55)
# THE POP: a sharp click, a hollow knock, a low thump and a bubble bloop, with a room tail
def pop():
    c = bandnoise(.02, 1200, 9000) * np.exp(-np.arange(int(.02 * SR)) / SR * 220)
    knock = tone(1500, 380, .06, 60)
    thump = tone(140, 42, .45, 9)
    bloop = tone(700, 240, .3, 10) * (1 + .3 * np.sin(2 * np.pi * 30 * np.arange(int(.3 * SR)) / SR))
    out = np.zeros(int(.6 * SR))
    out[:len(c)] += c * 1.6; out[:len(knock)] += knock * .9; out[:len(thump)] += thump * .9
    out[int(.04 * SR):int(.04 * SR) + len(bloop)] += bloop * .35
    return out
popbus = np.zeros(N)
place(popbus, POP1, pop(), 1.0); place(popbus, POP2, pop(), 1.0)
# stopwatch ticks
x = 31.9
while x < 36.6: place(fx, x, bandnoise(.012, 2500, 7000), .35); x += .125
place(fx, 36.6, tone(1760, 1760, .9, 5) * .3 + tone(2637, 2637, .9, 7) * .15)
# the counter: accelerating clicks with tiny cracks
x = 41.4; step = .14
while x < 46.4:
    place(fx, x, bandnoise(.01, 1800, 6000), .22); x += step; step = max(.045, step * .97)
# stamps and the award chime
for at in (47.0, 47.45):
    place(fx, at, tone(110, 55, .35, 12), .8); place(fx, at, bandnoise(.06, 200, 2500) * np.exp(-np.arange(int(.06 * SR)) / SR * 50), .6)
for i, f in enumerate([1046.5, 1318.5, 1568, 2093]):
    place(fx, 48.6 + i * .09, tone(f, f, 1.6, 3) + .3 * tone(f * 2.01, f * 2.01, 1.6, 6), .12)
# end hit
place(fx, 54.8, tone(80, 38, 2.2, 2.2), .6)

mix = music * .55 + reverb(fx, 1.2, .2) * .8 + reverb(popbus, 1.6, .35) * 1.1
mix *= np.clip((TOTAL - t) / 1.2, 0, 1) * np.clip(t / .05, 0, 1)
mix = np.tanh(mix * 1.1)
mix = mix / np.abs(mix).max() * .89
# slight stereo width: the pad leans left, the bass and pops stay centred
side = np.convolve(pad * L * .08, np.ones(30) / 30, 'same')
st = np.stack([mix + side, mix - side], 1); st = np.clip(st, -1, 1)
with wave.open(sys.argv[2], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype('<i2').tobytes())
