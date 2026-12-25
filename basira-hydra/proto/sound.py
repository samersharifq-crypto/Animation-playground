"""مؤثرات ورقية فقط (بلا موسيقى وبلا تعليق بعد). python3 sound.py out.wav"""
import sys, tempfile, os, numpy as np
from scipy.io import wavfile
import basira_sound as S
from scenes import *
d = tempfile.mkdtemp(); v = os.path.join(d, "sil.wav"); wavfile.write(v, S.SR, np.zeros(S.t2i(DUR + 1), np.float32))
tl = S.Timeline(DUR, v, [], 0, 0)
for t0, _, rip in SC[1:]:
    if rip: tl.add(t0 - .03, S.tear())
tl.labels([l[2] for l in LABELS])
for t, n in COUNT: tl.add(t, S.ding(-27 if n else -22))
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
tl.add(19.0, hiss(1.1, -22)); tl.add(19.75, S.rumble(.7, -16)); tl.mix(sys.argv[1])
