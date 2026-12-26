"""مؤثرات vidIQ مركّبة على لحظات film.py. python3 sfx.py out.wav voice.wav
الأصوات في ../sfx (الأسماء الأصلية في LIST.tsv). p(اسم، زمن الضربة على الشاشة، مستوى، بداية المقطع، طوله…)."""
import sys, os, numpy as np, soundfile as sf
from scipy import signal
from film import *
SR = 48000; D0 = os.path.join(D, "../sfx"); OUT = np.zeros((int(SR * FULL), 2)); R = np.random.default_rng(4)
@functools.lru_cache(None)
def wav(n): x, sr = sf.read(f"{D0}/{n}.flac", always_2d=True); return x.mean(1)
def p(n, t, db, a=0., d=None, hit=0., rate=1., pan=0., fi=.004, fo=.08, lp=0, hp=0, loop=False, at=None):
    """t وقت الضربة، hit موضعها داخل المقطع (بعد a)، rate نغمة وسرعة، pan من -1 إلى 1 (أو زوج: من، إلى)."""
    t = VT(t) if at is None else at; x = wav(n)[int(a * SR):]
    if loop:
        need = int(d * SR * rate) + SR; k = int(.4 * SR); y = x.copy(); r = np.linspace(0, 1, k)
        while len(y) < need: y[-k:] = y[-k:] * np.sqrt(1 - r) + x[:k] * np.sqrt(r); y = np.concatenate([y, x[k:]])
        x = y
    if d: x = x[:int(d * SR * rate)]
    if rate != 1: x = np.interp(np.arange(0, len(x) - 1, rate), np.arange(len(x)), x)
    if lp: x = signal.sosfilt(signal.butter(2, lp, "low", fs=SR, output="sos"), x)
    if hp: x = signal.sosfilt(signal.butter(2, hp, "high", fs=SR, output="sos"), x)
    x = x.copy(); k = max(1, int(.05 * SR)); e = np.sqrt(np.convolve(x ** 2, np.ones(k) / k, "same").max() + 1e-12); x *= 10 ** (db / 20) / e
    f = min(int(fi * SR), len(x) // 2); g = min(int(fo * SR), len(x) // 2); x[:f] *= np.linspace(0, 1, f); x[len(x) - g:] *= np.linspace(1, 0, g) ** 1.5
    i = int((t - hit / rate) * SR)
    if i < 0: x = x[-i:]; i = 0
    x = x[:len(OUT) - i]; q = np.linspace(*pan, len(x)) if isinstance(pan, tuple) else pan; th = (np.asarray(q) * .7 + 1) * math.pi / 4
    OUT[i:i + len(x), 0] += x * np.cos(th) * 1.414; OUT[i:i + len(x), 1] += x * np.sin(th) * 1.414
bed = lambda n, t0, t1, db, **k: p(n, t0, db, d=VT(t1) - VT(t0), loop=True, fi=k.pop("fi", .35), fo=k.pop("fo", .4), **k)
def tear(t, db=-23, i=0): p(*(("tear2", t + .02, db, .26, .5), ("tear1", t, db, .3, .55), ("tear1", t, db, 1.75, .6))[i % 3], pan=(.7, -.6), rate=1 + .06 * (i % 2))
def cut(t, pan=0, big=0.):                    # سيف: هواء ثم حدّ ثم لحم ثم ثقل
    p("curtain", t, -26, .55, .45, hit=.3, rate=1.7, pan=(pan - .6, pan + .5)); p("metalwhoosh", t, -17 + big, hit=.1, pan=pan); p("slice1", t, -17 + big, .1, .22, hit=.03, rate=.85, pan=pan)
    p("splat", t + .02, -18 + big, rate=.8, pan=pan); p("boom2", t, -16 + big, hit=.05)
HS = (("hiss1", .85, .7), ("hiss2", 1.0, .8), ("hiss1", 1.7, .6), ("hiss2", 2.2, .7))
def hiss(t, pan=0, db=-24, i=0, rate=1.): n, a, d = HS[i % 4]; p(n, t, db, a, d, pan=pan, rate=rate, fi=.03, fo=.35, hp=300, lp=8500)

for i, (t0, _, rip) in enumerate(SC[1:]):
    if rip: tear(t0, i=i)
# ---- الافتتاح: الفم ينقضّ
p("dino", 0, -15, .3, .75, at=0, rate=.85, fo=.3); p("beast", 0, -19, 1.0, .7, at=0, fo=.3); p("curtain", 0, -22, .4, .5, at=.05, rate=1.4)
# ---- ١: الضربة الأولى والوحش
p("metalwhoosh", 0, -16, hit=.1); p("slice1", .01, -16, .1, .25, hit=.03, rate=.85); p("splat", .03, -17, rate=.8); p("boom1", 0, -14, .0, .9)
p("squish2", .3, -21, .1, .7, rate=.85); hiss(.42, -.5, -21, 0); hiss(.55, .5, -22, 1)
bed("swamp", 1.4, 6.2, -33, a=.3); bed("insects", 1.4, 6.2, -38)
p("splash", 1.6, -26, rate=.8, pan=.3); p("beast", 2.05, -20, .7, 1.5, hit=.45, rate=.85, fi=.15, fo=.5); p("popb", 2.25, -25, pan=.5); p("growl2", 3.4, -20, .1, 1.1, hit=.5, rate=.9, fi=.2, fo=.3)
# ---- ٢: رأس فرأسان
p("growl2", 4.35, -23, .9, .5, rate=1.15, fi=.05); p("cloth", CUT2 - .3, -26, rate=.8); cut(CUT2, 0, 1); p("dino", CUT2 + .05, -23, .9, .5, rate=1.35, pan=(0, -.9), fo=.3)
p("squish1", 5.0, -21, .1, .55, rate=.8, fi=.1); p("crumple", 5.1, -25, .2, .4, rate=.8); p("splat", SPLIT - .17, -19, rate=.7); p("boom2", SPLIT, -14, rate=.9); p("squish2", SPLIT + .02, -21, .1, .5, rate=.7); hiss(SPLIT + .17, -.8, -19, 0); hiss(SPLIT + .3, .8, -19, 1, 1.1)
# ---- ٣: العاصفة، والأربعة، ثم الحصار
bed("rain", 6.1, 8.95, -35, lp=5200); p("thunder2", 6.15, -21, 0, 2.0, lp=4000, fo=1.)
for i, q in enumerate(CUT3): cut(q, (-.5, .5)[i]); p("squish1", 7.02 + .12 * i, -23, .1, .4, rate=.8, pan=(-.5, .5)[i]); p("splat", 7.13 + .12 * i, -20, rate=.7, pan=(-.5, .5)[i])
p("thunder1", 7.42, -15, 0, 1.2, fo=.6)
for i, (dt, pn) in enumerate(((7.47, -.9), (7.53, -.2), (7.59, .2), (7.65, .9))): hiss(dt, pn, -21, i, .9 + .07 * i)
p("dino", 7.95, -17, .55, 1.0, hit=.05, rate=.85, fo=.4); p("boom1", 8.25, -16)
for i in range(4): hiss(8.2 + i * .1, (-.9, .9, -.6, .6)[i], -21, i, 1.1)
p("curtain", 9.2, -20, .1, 1.5, hit=.75, rate=1.1, pan=(0, -.5)); bed("swamp", 9.3, 11.3, -32, a=.3)
p("beast", 9.85, -21, 1.0, 1.0, hit=.1, rate=.75, fi=.1, fo=.5); p("thunder1", 10.5, -18, 0, 1.0, fo=.5); hiss(10.85, .6, -25, 3)
p("heart", 11.3, -17, .47, 1.2, rate=.95); p("breath", 11.75, -23, .72, .5, rate=.9); p("breath", 12.15, -24, 1.6, .3, rate=.85); bed("rain", 11.2, 13.6, -38, lp=2500)
p("lion", 12.42, -17, .05, .95, rate=1.12, fo=.4); p("boom2", 12.42, -18); p("thunder2", 12.95, -25, 0, 1., lp=2500, fo=.7)
# ---- ٤: يولاوس والنار
p("run", 13.46, -20, 3.9, .55, pan=(-.7, .5), rate=1.15); p("splash", 13.6, -27, rate=1.2); p("splash", 13.85, -27, rate=1.3, pan=.4); bed("firebed", 13.42, 14.05, -34, pan=(-.6, .5))
p("firewhoosh1", FIRE, -13, .15, 1.6, hit=.12, fo=.8); p("boom1", FIRE, -17); bed("firebed", FIRE, 18.2, -30, fi=.05); bed("crackle", FIRE, 18.7, -25, fi=.05)
for i, q in enumerate(FIRECUTS):
    g = i == 3; cut(q, (-.15, .15)[i % 2], .5 * i); hiss(q + .03, (-.7, .7)[i % 2], -24, i, 1.25)
    p("firewhoosh2", q + .24, -18, .55, .8, hit=.2, rate=1.1, fo=.3); p("quench", q + .26, -24, 1.42, .38 if not g else .8, fo=.3, rate=1.05)
p("dino", 17.7, -18, .8, 1.3, rate=.72, fo=.9); p("quench", 16.62, -25, 1.6, .35, fo=.2); p("quench", 17.3, -25, 1.8, .35, fo=.2)
for j in range(9): p("quench", 18.17 + j * .035, -33, 1.45, .3, rate=1.5, fo=.2, pan=(j - 4) / 5)
bed("swamp", 18.1, 20.1, -34, a=.3); p("growl2", 19.0, -20, .3, 1.0, rate=.6, fi=.15, fo=.9); p("crumple", 19.25, -29, .2, .6, rate=.6, lp=3500); p("boom2", 19.82, -22, rate=.7)
# ---- ٥: يدك… جوال
bed("firebed", 20.1, 21.55, -31); p("heart", 20.95, -23, .47, .9, rate=.8); p("tear1", SWAP - .1, -17, .3, 1.0, pan=(-.3, .6), rate=.9); p("boom2", SWAP, -20)
bed("city", 21.5, 25.75, -34, lp=1800); p("cloth", 21.95, -25, rate=.7, pan=(.6, .3)); p("chirp", 22.33, -20, pan=.2); p("vibrate", 22.36, -25, .05, .26, pan=.2)
p("cloth", TURN, -23, rate=.8); p("lamp", TURN + .1, -25); p("drawer", 24.0, -22, .15, .72, hit=.56); p("vibrate", BACK + .02, -20, .05, .28, pan=-.4)
for i, (q, n) in enumerate(NOTE[1:]): p("chirp", q, -20 + i, rate=1 + .1 * i, pan=-.4 + .2 * i); p("popb", q, -24, rate=1 + .08 * i, pan=-.3)
p("pileup", 24.95, -21, pan=(-.6, .3)); p("pileup", 25.2, -23, rate=1.12, pan=(-.2, .8)); p("vibrate", 24.85, -23, .7, .8, pan=-.4)
# ---- ٦: المختبر والدب
p("cassette", 25.8, -23, .9, .2, pan=-.5); p("cassette", 25.73, -26, 0, .1); bed("city", 25.6, 41.2, -40, lp=900); bed("clock", 25.7, 31.45, -23, a=.02, pan=.3, fi=.02); p("typing", 26.27, -27, 0, .45)
for i in range(4): p("popb", 26.92 + i * .125, -23, rate=.9 + .08 * i, pan=(-.6, .6, -.5, .5)[i])
p("murmur", 26.95, -31, .3, .8, fi=.1, fo=.3, lp=1500); p("cloth", 27.7, -28, rate=.7)
p("bell", BEARS[0], -18); p("inflate", BEARS[0], -24, rate=.8)
for i, q in enumerate(BEARS): p("snow", q + .02, -21, 1.2, .3, rate=1 + .05 * (i % 3), pan=max(-1, min(1, (BP[i][0] - 540) / 420)))
for i, q in enumerate(BEARS[1:]): p("bell", q, -23 + .5 * i, 0, .5, rate=1 + .06 * i, pan=(BP[i + 1][0] - 540) / 500)
for i, (a, b) in enumerate(HYD): p("glitch", a, -15); p("glitch", b, -20); hiss(a, (-.6, .6)[i], -18, i, 1.1); p("growl2", a, -20, .4, .25)
# ---- ٧: السيارة الحمراء
bed("clock", 31.5, 34.8, -29, a=.02, pan=.3, fi=.1)
for i in range(5): p("popb", 32.25 if i == 0 else 32.33 + i * .13, -23, rate=1.05 + .1 * i, pan=(0, -.4, .5, -.4, .5)[i])
p("horn", 32.6, -22, rate=1.25); p("toycar", 32.65, -27, .9, .8, fi=.05, fo=.3, rate=1.2); p("toycar", 33.42, -21, 1.4, 1.35, fi=.25, fo=.35, rate=1.1, pan=(1, -1)); p("horn", 34.0, -26, rate=1.3)
# ---- ٨: السيف وحده لا يكفي… بل النار
bed("city", 34.8, 37.35, -34, lp=1800); p("vibrate", 35.0, -26, .05, .28); p("unsheath", 35.7, -22, 0, .5, pan=.3); cut(SLICE, .5, -2)
p("chirp", SLICE + .2, -19, pan=.1); p("chirp", SLICE + .36, -19, rate=1.12, pan=.7); p("cloth", 36.85, -25, rate=.6)
p("firewhoosh1", NAR, -14, .15, 1.2, hit=.12, fo=.6); bed("crackle", NAR, 38.7, -28, fi=.03); p("boom2", NAR, -18)
p("page", BOOK + .05, -20, .75, .8, pan=(.4, -.3)); p("sparkle", BOOK + .1, -26, rate=.85)
bed("firebed", BOOK, 40.75, -37); p("lamp", 38.7, -17, pan=.4); p("sparkle", 38.75, -25)
for i in (0, 1): p("tear2", RIPB + i * .17, -19, .26, .55, rate=1.1 + .1 * i, pan=.4 + .4 * i)
p("page", 39.2, -26, 1.0, .4); p("cloth", 39.72, -24, rate=.7); p("squeak", 39.9, -25, 0, .2); p("squeak", 40.08, -27, 0, .2, rate=1.1)
# ---- ٩: الشاشة المطفأة، والسؤال، والشعار
p("lamp", 40.95, -20); p("powerdown", 40.95, -28, .2, 1.4, rate=.8, fo=.7); bed("city", 41.0, 44.1, -34, lp=1200); p("heart", 41.75, -23, .47, 1.0, rate=.85)
hiss(EYE2, -.8, -18, 0); hiss(EYE2 + .1, .8, -18, 1, 1.1); p("growl2", EYE2, -18, .3, .9, rate=.85, fo=.4); p("boom2", EYE2, -15); p("squish2", EYE2, -24, .1, .5)
bed("firebed", 43.7, 45.6, -31, pan=.5); hiss(43.95, -.7, -27, 3); p("inflate", 44.0, -22); p("popb", 44.05, -23); p("typing", 44.2, -25, .1, 1.1, fo=.2)
p("unsheath", 0, -27, 0, .45, at=E1T - .05); hiss(45.6, -.4, -25, 0); p("logo", 0, -19, at=E1T, fo=.4); p("popb", 0, -24, at=E1T + .12)
p("curtain", 0, -24, .4, .9, hit=.4, at=E2T + .1, pan=(.5, -.4)); p("sparkle", 0, -25, at=E2T + .3)
p("page", 0, -21, .75, .5, at=E3T - .1); p("cloth", 0, -23, at=E3T + .05, rate=.8); p("popb", 0, -22, at=E3T + .16); p("boom2", 0, -21, at=E3T + .32); p("lamp", 0, -24, at=E3T + .55); bed("city", 46.0, 47.6, -42, lp=900)
p("riser", 47.98, -23, .3, 1.55, hit=1.4, fi=.3, fo=.05)

x = signal.sosfilt(signal.butter(2, 35, "high", fs=SR, output="sos"), OUT, axis=0)
v = sf.read(sys.argv[2])[0]; v = np.pad(v, (0, max(0, len(x) - len(v))))[:len(x)]
k = int(.03 * SR); e = np.sqrt(np.convolve(v ** 2, np.ones(k) / k, "same")); g = np.clip(e / .03, 0, 1)   # المؤثرات تنخفض تحت الكلام وتعود في الفراغ
q = g[::480]; h = np.zeros(len(q)); c = 0.
for i in range(len(q)): c = max(q[min(len(q) - 1, i + 6)], c * .955); h[i] = c
h = np.interp(np.arange(len(x)), np.arange(len(q)) * 480, signal.lfilter([.35], [1, -.65], h)).clip(0, 1); duck = 10 ** (-(1.5 + 12.5 * h) / 20)
x = np.tanh(x * 1.2) / 1.2 * duck[:, None]; f = int(.12 * SR); x[-f:] *= np.linspace(1, 0, f)[:, None]
sf.write(sys.argv[1], (x + v[:, None]).astype(np.float32), SR, subtype="FLOAT"); a = h > .6
print("sfx under voice %.1f dB, in gaps %.1f, voice %.1f" % tuple(20 * np.log10(z.std()) for z in (x[a], x[~a], v[a])))
