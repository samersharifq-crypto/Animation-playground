"""مؤثرات ورقية فقط (بلا موسيقى وبلا تعليق بعد). python3 sound.py out.wav"""
import sys, tempfile, os, numpy as np
from scipy.io import wavfile
import basira_sound as S
from film import *; DUR = FULL
d = tempfile.mkdtemp(); v = os.path.join(d, "sil.wav"); wavfile.write(v, S.SR, np.zeros(S.t2i(DUR + 1), np.float32))
tl = S.Timeline(DUR, v, [], 0, 0)
for t0, _, rip in SC[1:]:
    if rip: tl.add(t0 - .03, S.tear())
tl.labels([l[2] for l in LABELS])
for t, n in COUNT[:-1]: tl.add(t, S.ding(-27 if n else -22))
def cut(t, big=1.):                      # ضربة سيف: هواء ثم رنّة ثم ورق يُقص
    if t > .3: tl.add(t - .3, S.whoosh(.4, -19))
    tl.add(max(0, t - .02), S.clink(-22) * big); tl.add(max(0, t - .01), S.tear(.22) * 1.6); tl.add(max(0, t), S.rumble(.5, -17))
def hiss(dur, db):
    n = S.t2i(dur); return S.norm(S.bandnoise(n, 2500, 9000) * S.env(n, .05, dur, 3.5), db)
def fire(dur, db=-30):
    n = S.t2i(dur); x = S.lownoise(n, 500) * .7; k = np.zeros(n); i = S.rng.integers(0, n, int(dur * 16)); k[i] = S.rng.uniform(-1, 1, len(i))
    k = np.convolve(k, np.exp(-np.linspace(0, 6, 300)) * S.rng.standard_normal(300), "same"); return S.norm((S.norm(x, -12) + S.norm(k, -2)) * S._fade(n, dur, .3, .5), db)
cut(.02, 1.4)
for q in (CUT2, *CUT3, *FIRECUTS): cut(q)
for q in (.3, SPLIT, 7.33, 7.5): tl.add(q, S.tear(.3) * 1.3); tl.add(q + .05, hiss(.7, -23))
for q in (1.5, 3.1, 8.0, 8.3, 11.3): tl.add(q, hiss(.8, -26))
tl.add(1.4, S.water(4.6, -32)); tl.add(9.2, S.water(2.0, -33)); tl.add(6.1, S.rumble(2.8, -18)); tl.add(7.95, S.rumble(1.2, -14))
tl.add(EYE, S.whoosh(.75, -19)); tl.add(12.42, S.rumble(.9, -17))
for i in range(4): tl.add(13.45 + i * .125, S.shuffle(-23))
tl.add(FIRE, S.whoosh(.5, -14)); tl.add(FIRE, S.rumble(1.2, -13)); tl.add(FIRE, fire(5.0, -20))
for q in FIRECUTS: tl.add(q + .25, hiss(.5, -17))
tl.add(19.0, hiss(1.1, -22)); tl.add(19.75, S.rumble(.7, -16))
# ---- الجزء الحديث
tl.add(20.0, fire(1.5, -26)); tl.add(SWAP - .02, S.tear(.45) * 1.8); tl.add(SWAP, S.rumble(.7, -16)); tl.add(21.83, S.whoosh(.5, -22)); tl.add(22.3, S.tear(.4))
tl.add(22.4, S.hum(3.2, -36)); tl.add(23.42, S.whoosh(.35, -24)); tl.add(24.08, S.whoosh(.3, -24))
for i, (q, _) in enumerate(NOTE): tl.add(q, S.ding(-19)); tl.add(q, S.zap(-30))
for i in range(8): tl.add(24.42 + i * .1, S.pop(-24))
for i in range(11): tl.add(25.7 + i * .5, S.tick(-27))                      # ساعة المختبر
for q in BEARS: tl.add(q, S.pop(-20)); tl.add(q, S.clink(-22))              # الجرس
for a, b in HYD: tl.add(a, S.zap(-19)); tl.add(a, hiss(.35, -17))
for i in range(8): tl.add(32.33 if i == 0 else 32.42 + i * .17, S.pop(-24))
tl.add(32.5, S.ding(-22)); tl.add(32.6, S.shuffle(-26)); tl.add(33.1, S.shuffle(-28))
tl.add(34.75, S.hum(2.4, -36)); cut(SLICE); tl.add(SLICE + .12, S.tear(.25)); tl.add(36.75, S.whoosh(.4, -24))
tl.add(NAR, S.whoosh(.5, -14)); tl.add(NAR, S.rumble(1.1, -14)); tl.add(NAR, fire(1.6, -20)); tl.add(BOOK, S.shuffle(-18)); tl.add(BOOK + .1, S.tear(.2) * .7); tl.add(38.0, S.ding(-24))
for i in (0, .17): tl.add(RIPB + i, S.tear(.35) * 1.5)
tl.add(40.8, S.drone(2.8, -28)); tl.add(EYE2, hiss(1.0, -20)); tl.add(EYE2, S.rumble(.9, -17)); tl.add(43.8, S.tear(.3)); tl.add(43.85, hiss(.6, -22)); tl.add(44.0, S.ding(-22))
tl.add(45.8, S.pop(-20)); tl.add(46.1, S.shuffle(-22)); tl.add(46.15, S.ding(-22))
for q in (16.62, 17.3): tl.add(q, S.whoosh(.3, -20)); tl.add(q, hiss(.5, -18))
for i in range(4): tl.add(26.92 + i * .125, S.pop(-22))
tl.add(33.42, S.whoosh(1.2, -25)); tl.add(39.67, S.shuffle(-20))
tl.mix(sys.argv[1])
