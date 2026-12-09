"""sfx_s2.py - Short 2 sound design: a family of synthesized sounds per scene, no music.
Times come from s2full.py (SHOTS/STARTS): when the voice is in and SHOTS is re-timed, the cues follow.
    python3 sfx_s2.py out.wav
"""
import sys, math
import numpy as np
from scipy.io import wavfile
src = open("sfx_s1.py").read()
src = src[:src.index("# ---------- the cue sheet")].replace("import s1cine as S\n", "")
exec(src)                                    # the shared palette from Short 1 (heartbeat, sparkle, swish, type_key, ...)
import s2full as F

DUR = F.DUR
L = np.zeros(t2i(DUR) + SR); R = np.zeros_like(L)
class Sh:
    """a shot's own clock: `s + u` is the new (voice-timed) moment when the shot is at its choreography time u"""
    def __init__(self, n): self.n = n
    def __add__(self, u): return F.T(self.n, u) if u >= 0 else F.T(self.n, 0) + u
    def __sub__(self, u): return self + (-u)
def S(name): return Sh(name)
def ND(name):                      # the shot's new length (for beds: ambience, hum, applause)
    i = [p[0] for p in F.PLAN].index(name); return F.ENDS[i] - F.STARTS[i] + 0.15
def add(t, x, pan=0.0):
    if isinstance(t, Sh): t = t + 0
    i = t2i(t)
    if i < 0: x = x[-i:]; i = 0
    m = min(len(x), len(L) - i)
    if m <= 0: return
    gl, gr = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)
    L[i:i + m] += x[:m] * gl * 1.414; R[i:i + m] += x[:m] * gr * 1.414

# ---------- new sounds for Short 2 ----------
def creak(dur, rate0=60, rate1=110, db=-22, f=900):       # wooden seesaw / frame hinge: a slow stick-slip click train
    n = t2i(dur); t = ts(n); rate = rate0 + (rate1 - rate0) * t / dur
    ph = np.cumsum(rate) / SR; clicks = np.diff(np.floor(ph), prepend=0) > 0
    x = clicks.astype(float) * (0.6 + 0.4 * rng.random(n))
    x = bp(x, f * 0.6, f * 1.6) + 0.5 * bp(x, f * 2.6, f * 3.4)
    return norm(x * np.sin(np.pi * t / dur) ** 0.6, db)
def wood_knock(f=140, db=-18):                            # plank / frame hits wood
    n = t2i(0.35); t = ts(n)
    return norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 18) + 0.5 * np.sin(2 * np.pi * f * 2.3 * t) * np.exp(-t * 30)
                + 0.4 * bp(noise(n), 500, 2500) * dec(n, 60), db)
def felt_thump(db=-20):                                   # a felt creature lands
    n = t2i(0.18); return norm(lp(noise(n), 350) * dec(n, 30) + 0.3 * np.sin(2 * np.pi * 110 * ts(n)) * dec(n, 25), db)
def squeak2(f=1700, up=True, db=-24):                     # creature squeak / giggle
    n = t2i(0.16); t = ts(n); fr = f * (1 + (0.6 if up else -0.4) * t / 0.16) * (1 + 0.04 * np.sin(2 * np.pi * 38 * t))
    return norm(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * t / 0.16), db)
def giggle(db=-24):
    out = np.zeros(t2i(0.5))
    for k in range(4):
        x = squeak2(1500 + 120 * k, True, 0); i = t2i(k * 0.1); out[i:i + len(x)] += x[:len(out) - i] * (1 - 0.15 * k)
    return norm(out, db)
def fall_whistle(dur=0.35, f0=2400, f1=900, db=-26):     # something dropping in from above
    n = t2i(dur); t = ts(n); f = f0 + (f1 - f0) * t / dur
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * (t / dur) ** 1.5 * fadeio(n, 0.02, 0.03), db)
def plonk(f=520, db=-20):                                 # a coloured disc lands on a seat
    n = t2i(0.45); t = ts(n)
    return norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 11) + 0.4 * np.sin(2 * np.pi * f * 2.01 * t) * np.exp(-t * 16)
                + 0.3 * lp(noise(n), 400) * dec(n, 30), db)
def tick(db=-26, f=2200):                                 # the countdown: a soft desk-clock tick
    n = t2i(0.04); return norm(np.sin(2 * np.pi * f * ts(n)) * dec(n, 220) + 0.3 * bp(noise(n), 3000, 7000) * dec(n, 400), db)
def ting(f=1760, dur=1.6, db=-22):                        # the white screen: a single clear glass tone
    n = t2i(dur); t = ts(n)
    return norm(sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * d) for m, a, d in ((1, 1, 2.2), (2.76, .3, 4), (5.4, .12, 7))), db)
def air(dur, lo=300, hi=3000, db=-38):                    # room tone / open air
    n = t2i(dur); return norm(bp(noise(n), lo, hi) * fadeio(n, 0.3, 0.3), db)
def crinkle(dur=0.8, db=-24):                             # crumpled paper
    n = t2i(dur); out = np.zeros(n)
    for k in range(60):
        i = t2i(rng.uniform(0, dur * 0.95)); m = t2i(rng.uniform(0.004, 0.02))
        out[i:i + m] += bp(noise(m), 1500, 9000)[:n - i] * rng.uniform(0.2, 1)
    return norm(out * fadeio(n, 0.05, 0.2), db)
def click(f=3000, db=-22):                                # optician lens click
    n = t2i(0.05); return norm(bp(noise(n), f * 0.7, f * 1.5) * dec(n, 260) + 0.5 * np.sin(2 * np.pi * f * 0.4 * ts(n)) * dec(n, 120), db)
def blink(db=-28):                                        # a soft wet blink
    n = t2i(0.09); return norm(lp(noise(n), 900) * np.sin(np.pi * ts(n) / 0.09), db)
def bloop(f=380, db=-24):                                 # a circle absorbed into the head
    n = t2i(0.25); t = ts(n); fr = f * (1 + 1.2 * t / 0.25)
    return norm(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * t / 0.25) ** 2, db)
def traffic(dur, db=-32):                                 # night street: distant traffic + a wet tyre hiss
    n = t2i(dur); t = ts(n); x = lp(noise(n), 250) + 0.4 * bp(noise(n), 800, 3000) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.4 * t))
    return norm(x * fadeio(n, 0.2, 0.2), db)
def chirp(db=-30):                                        # a bird
    out = np.zeros(t2i(0.3)); base = rng.uniform(3200, 4800)
    for k in range(rng.integers(2, 4)):
        m = t2i(0.06); t = ts(m); f = base * (1 + 0.35 * np.sin(np.pi * t / 0.06)); i = t2i(k * 0.08)
        out[i:i + m] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.06)
    return norm(out, db + rng.uniform(-4, 0))
def crickets(dur, db=-34):
    n = t2i(dur); t = ts(n); g = (np.sin(2 * np.pi * 32 * t) > 0.3) * (np.sin(2 * np.pi * 0.9 * t) > -0.2)
    x = np.sin(2 * np.pi * 4600 * t) * g + 0.6 * np.sin(2 * np.pi * 5200 * t) * (np.sin(2 * np.pi * 29 * t + 1) > 0.4) * (np.sin(2 * np.pi * 0.7 * t + 2) > 0)
    return norm(lp(x, 7000) * fadeio(n, 0.3, 0.3), db)
def tap(db=-22):                                          # pointer stick on the chart
    n = t2i(0.08); return norm(bp(noise(n), 800, 3500) * dec(n, 120) + 0.4 * np.sin(2 * np.pi * 420 * ts(n)) * dec(n, 80), db)
def gloop(dur=1.2, db=-26):                               # the spirit-level bubble wobbling to the middle
    n = t2i(dur); t = ts(n); f = 600 + 160 * np.exp(-t * 2.5) * np.sin(2 * np.pi * 3 * t)
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2) * np.minimum(1, t / 0.02), db)
def shop_bell(db=-20):                                    # small bell over the shop door
    n = t2i(1.2); t = ts(n); out = np.zeros(n)
    for off in (0, 0.09, 0.2):
        i = t2i(off); tt = ts(n - i)
        out[i:] += sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-tt * d) for f, a, d in ((2637, 1, 4), (3951, .5, 6), (5274, .3, 9)))
    return norm(out, db)
def wrapper(dur=0.5, db=-24): return crinkle(dur, db)
def sand(dur=0.4, db=-24):                                # sand spray
    n = t2i(dur); return norm(bp(noise(n), 1500, 8000) * (rng.random(n) > 0.6) * dec(n, 6, 0.01), db)
def murmur(dur, db=-32):                                  # friends' voices going away (formant babble, no words)
    n = t2i(dur); t = ts(n); out = np.zeros(n)
    for k in range(4):
        f0 = rng.uniform(110, 220); fr = f0 * (1 + 0.15 * np.sin(2 * np.pi * rng.uniform(2, 4) * t + k))
        src_ = signal.sawtooth(2 * np.pi * np.cumsum(fr) / SR) * (np.sin(2 * np.pi * rng.uniform(3, 5) * t + k) > 0)
        out += bp(src_, 400, 1200) + 0.5 * bp(src_, 1800, 2600)
    return norm(lp(out, 2500) * fadeio(n, 0.2, 0.6), db)
def door_close(db=-18):
    n = t2i(0.6); t = ts(n)
    return norm(lp(noise(n), 300) * dec(n, 14) + 0.7 * np.sin(2 * np.pi * 85 * t) * np.exp(-t * 16) + 0.3 * bp(noise(n), 2000, 5000) * dec(n, 90), db)
def door_creak(dur=1.2, db=-26): return creak(dur, 30, 70, db, f=650)
def tv_off(db=-20):                                       # old TV: the picture collapses with a falling whine, then a click
    n = t2i(0.8); t = ts(n); f = 4000 * np.exp(-t * 4) + 200
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3) * 0.6 + bp(noise(n), 2000, 8000) * np.exp(-t * 9) * 0.5
    i = t2i(0.55); x[i:i + t2i(0.04)] += click(2400, 0)[:t2i(0.04)] * 0.8
    return norm(x, db)
def fridge(dur, db=-36):                                  # the empty room after: low hum
    n = t2i(dur); t = ts(n); return norm((np.sin(2 * np.pi * 58 * t) + 0.3 * np.sin(2 * np.pi * 116 * t) + 0.2 * lp(noise(n), 200)) * fadeio(n, 0.3, 0.3), db)
def jar_clink(db=-24):
    n = t2i(0.4); t = ts(n); return norm(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((3400, 1, 14), (5100, .5, 18), (7300, .3, 25))), db)
def applause(dur, db=-20, fade_out=0.3):
    n = t2i(dur); out = np.zeros(n); m = t2i(0.03)
    for k in range(int(dur * 70)):
        i = t2i(rng.uniform(0, dur - 0.04)); out[i:i + m] += bp(noise(m), 900, 5000) * dec(m, 140) * rng.uniform(0.3, 1)
    return norm(out * fadeio(n, 0.1, fade_out), db)
def low_drop(db=-17):                                     # the fall after the high: a soft sub hit going down
    n = t2i(1.2); t = ts(n); f = 90 * np.exp(-t * 0.8)
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.5) + 0.3 * lp(noise(n), 200) * dec(n, 6), db)
def wheels(dur, db=-26):                                  # suitcase wheels on the platform
    n = t2i(dur); t = ts(n); x = lp(noise(n), 500) * (0.7 + 0.3 * (np.sin(2 * np.pi * 7 * t) > 0.9))
    return norm(x * fadeio(n, 0.1, 0.5), db)
def drain(dur=1.2, db=-24):                               # the pink drains away: a falling soft shimmer
    n = t2i(dur); out = np.zeros(n)
    for k in range(18):
        i = t2i(k * dur / 20); m = t2i(0.2); f = 3200 * (0.5 ** (k / 10))
        out[i:i + m] += (np.sin(2 * np.pi * f * ts(m)) * dec(m, 16))[:n - i] * (1 - k / 20)
    return norm(out, db)
def page(db=-24):                                         # a page turns
    n = t2i(0.35); t = ts(n); x = bp(noise(n), 1200, 7000) * np.sin(np.pi * t / 0.35) ** 2 * (0.6 + 0.4 * np.sin(2 * np.pi * 25 * t))
    return norm(x, db)
def boom_soft(db=-20):                                    # the logo band opens
    n = t2i(0.9); t = ts(n); return norm(np.sin(2 * np.pi * 60 * t) * np.exp(-t * 4) + 0.3 * lp(noise(n), 150) * dec(n, 5), db)

# ---------- the timeline (each cue has a reason) ----------
s = S("hook")                  # the stare: almost silence, a soft tick per count so the eye stays still
add(s, air(ND("hook"), 200, 1200, -44))
for k in range(10): add(F.WT[10 + k] - 0.02, tick(-25 - k * 0.3), 0.0)
s = S("blank")                 # the white screen: one clear tone, then nothing (the pink appears in your eye)
add(s, ting(1568, 2.4, -24)); add(s, air(ND("blank"), 2000, 8000, -48))
s = S("paper")                 # crumpled paper: crinkle as it fades in
add(s, crinkle(1.0, -25), -0.2); add(s + 0.9, sparkle(0.8, -30), 0.2)
s = S("eye")                   # the eye: soft blink
add(s, air(ND("eye"), 300, 2000, -40)); add(s + 0.55, blink(-24)); add(s + 0.78, blink(-28))
s = S("chair")                 # optician: lens clicks
add(s + 0.15, click(2800, -23), 0.3); add(s + 0.45, click(3400, -25), 0.3); add(s + 0.9, click(2600, -26), 0.25)
s = S("frames")                # gold frames on the wood wall: drop, knock, hinge creak; the title lands
add(s - 0.05, fall_whistle(0.3, 1800, 700, -30)); add(s + 0.33, wood_knock(120, -19), -0.1); add(s + 0.4, creak(1.0, 40, 80, -27, 700), -0.1)
add(s + 1.05, fall_whistle(0.3, 1600, 600, -30), 0.3); add(s + 1.43, wood_knock(105, -19), 0.3); add(s + 1.5, creak(1.0, 35, 75, -27, 620), 0.3)
add(s + 1.35, low_drop(-21))
s = S("haze")                  # the head: air, two circles absorbed
add(s, air(ND("haze"), 400, 4000, -36)); add(s + 0.95, bloop(420, -24), -0.2); add(s + 1.15, bloop(330, -25), -0.1)
s = S("street")                # night street: traffic, a passer-by whooshes past the lens
add(s, traffic(ND("street"), -31)); add(s + 0.3, swish(0.8, -24), 0.4); add(s + 0.2, giggle(-34))
s = S("park")                  # dusk park: wind and birds; the seesaw drops and creaks; the discs land
add(s, wind(ND("park"), -33)); [add(s + t, chirp(), p) for t, p in ((0.3, -0.6), (1.4, 0.5), (2.9, -0.3), (4.6, 0.6))]
add(s + 0.62, wood_knock(95, -17)); add(s + 0.7, creak(1.1, 70, 40, -25), 0.0)
add(s + 2.1, fall_whistle(0.45, 2000, 900, -29), 0.3); add(s + 2.55, plonk(620, -20), 0.35); add(s + 2.6, sparkle(0.9, -29), 0.3)
add(s + 3.7, fall_whistle(0.45, 1700, 700, -29), -0.3); add(s + 4.15, plonk(440, -20), -0.35); add(s + 4.2, sparkle(0.9, -29), -0.3)
s = S("lecture")               # lecture hall: hum, the pointer taps the chart
add(s, fluoro(ND("lecture"), -38)); add(s + 0.5, tap(-22), -0.2); add(s + 0.75, tap(-25), -0.2); add(s + 2.05, tap(-22), -0.3); add(s + 2.0, swish(0.5, -30))
s = S("level")                 # the spirit level settles: a knock, the bubble wobbles to the middle
add(s + 0.12, wood_knock(180, -21)); add(s + 0.2, gloop(1.4, -25)); add(s + 1.2, sparkle(0.6, -31))
s = S("shop")                  # sweet shop: door bell, wrapper
add(s, shop_bell(-23), 0.4); add(s + 0.6, wrapper(0.6, -25), -0.1)
s = S("bliss")                 # bliss: warm swell + glitter
add(s, bliss(1.4, -22)); add(s + 0.1, sparkle(1.2, -27))
s = S("candy")                 # the candy falls, the plank tips with a knock and a creak
add(s, fall_whistle(0.55, 2600, 900, -28), 0.3); add(s + 0.55, wood_knock(150, -18), 0.3); add(s + 0.58, creak(0.7, 90, 50, -25), 0.2)
add(s + 0.62, sparkle(0.9, -29), 0.3); add(s, wind(ND("candy"), -36))
s = S("hole")                  # the eyes in the sand; a creature pops out
add(s, wind(ND("hole"), -36)); add(s + 0.05, squeak2(1300, True, -30)); add(s + 0.9, pop(-21)); add(s + 0.9, sand(0.6, -24))
s = S("jump")                  # two creatures land on the pain end; the plank levels
add(s, wind(ND("jump"), -36)); add(s + 0.2, fall_whistle(0.3, 2200, 1000, -30), -0.3); add(s + 0.5, felt_thump(-19), -0.3); add(s + 0.52, squeak2(1900, True, -27), -0.3)
add(s + 0.55, creak(0.6, 40, 90, -26), 0); add(s + 0.85, fall_whistle(0.3, 2000, 900, -30), -0.1); add(s + 1.15, felt_thump(-20), -0.1)
s = S("night")                 # night park: crickets; one laughs; the pile slams the pain end, the candy flies
add(s, crickets(ND("night"), -34)); add(s + 0.35, giggle(-25), 0.5)
add(s + 0.4, creak(0.6, 50, 100, -26)); add(s + 1.3, fall_whistle(0.3, 2000, 700, -28), -0.2)
add(s + 1.6, felt_thump(-17), -0.3); add(s + 1.85, wood_knock(80, -15), -0.3); add(s + 1.85, sand(0.7, -22), -0.3)
add(s + 1.88, swish(0.5, -24), 0.6); add(s + 1.9, creak(0.8, 120, 50, -24))
s = S("door")                  # the friends walk out: voices go away, the door creaks and shuts
add(s, murmur(ND("door"), -31), 0.1); add(s + 0.2, door_creak(1.3, -28), 0.2); add(s + 1.75, door_close(-21), 0.2)
s = S("party")                 # after the party: muffled chatter, balloons drift
add(s, lp(murmur(ND("party"), -32), 700)); add(s + 0.3, squeak2(900, False, -33), 0.5); add(s + 0.8, squeak2(800, False, -34), -0.5)
s = S("tv")                    # the last episode: the old TV switches off, then the room hums
add(s, air(0.5, 2000, 7000, -36)); add(s + 0.5, tv_off(-21)); add(s + 1.3, fridge(max(0.5, F.ENDS[[p[0] for p in F.PLAN].index("tv")] - (s + 1.3)), -36)); add(s + 2.2, low_drop(-25))
s = S("counter")               # the counter: a jar clinks; the creatures were waiting behind the jars and giggle
add(s + 0.4, jar_clink(-25), -0.3); add(s + 1.3, squeak2(1600, True, -27), 0.5); add(s + 1.6, giggle(-25), 0.3)
s = S("office")                # the researchers typing
for k in range(10): add(s + 0.3 + k * 0.12 + rng.uniform(0, 0.03), type_key(-23), 0.1)
s = S("typed")                 # the name types itself, then the highlighter
for k in range(14): add(s + 0.15 + k * 0.07, type_key(-21), 0.0)
add(s + 1.3, sparkle(0.3, -34)); add(s + 1.35, marker(0.4, -22))
s = S("stage")                 # warm stage: applause rises, a glitter on the candy
add(s, applause(ND("stage"), -21, 0.05)); add(s + 0.2, sparkle(1.0, -28))
s = S("cold")                  # the same stage, cold: the applause dies, a low drop
add(s, applause(1.0, -23, 0.8)); add(s, low_drop(-18)); add(s + 0.5, wind(ND("cold"), -36))
s = S("sunrise")               # morning: birds; the plank comes back level by itself, a slow creak
add(s, air(ND("sunrise"), 300, 2500, -38)); [add(s + t, chirp(), p) for t, p in ((0.15, -0.5), (0.55, 0.4), (1.2, -0.2), (1.6, 0.6))]
add(s + 0.2, creak(1.6, 25, 45, -28))
s = S("station")               # they leave on their own: suitcase wheels, a distant train hiss
add(s, wheels(ND("station"), -27), 0.2); add(s, air(ND("station"), 150, 800, -38)); add(s + 1.0, squeak2(1500, False, -33), 0.6)
s = S("fade")                  # the pink drains away
add(s + 0.3, drain(1.2, -25)); add(s, air(ND("fade"), 300, 2500, -40))
s = S("library")               # «لكن…»: a book slides, the question hangs
add(s + 0.1, page(-26), -0.3); add(s + 0.9, low_drop(-25))
s = S("reading")               # again and again: a page, then a creature pops up at every «مرّة», each higher
add(s + 0.1, page(-26)); add(s, fridge(ND("reading"), -40))
for i, t0 in enumerate(F.READ_T): add(s + t0, pop(-21 + i), (-0.4, 0.5, 0.3, -0.6)[i]); add(s + t0, squeak2(1300 + 260 * i, True, -29), 0)

s = S("outro")                 # the band opens, the ب lands; the creatures hang on it and tip it, let go, it swings back
add(s, boom_soft(-21)); add(s + 0.15, wood_knock(120, -20))
for k, (hx, t0, t1) in enumerate(F.HANG):
    pan = -0.5 + 0.15 * k
    add(s + t0 - 0.32, fall_whistle(0.32, 2200 - 200 * k, 900, -29), pan)
    add(s + t0, felt_thump(-21), pan); add(s + t0 + 0.02, squeak2(1700 + 150 * k, True, -26), pan)
    add(s + t1, squeak2(1900 - 100 * k, False, -26), pan); add(s + t1 + 0.05, fall_whistle(0.45, 1400, 300, -30), pan)
# the ب's creak follows its swing: louder and faster when it moves
io = len(F.PLAN) - 1; s0 = F.STARTS[io]; n = t2i(F.DUR - s0)
vel = np.array([abs(F.tilt(F.old_u(io, s0 + i / SR))[1]) * 1.28 for i in range(0, n, 10)])
vel = np.interp(np.arange(n), np.arange(0, n, 10), vel)
rate = 25 + 2.5 * vel; ph = np.cumsum(rate) / SR; cl_ = (np.diff(np.floor(ph), prepend=0) > 0) * (0.6 + 0.4 * rng.random(n))
cr = bp(cl_, 550, 1400) + 0.5 * bp(cl_, 2300, 3000); cr *= np.clip(vel / 40, 0, 1) ** 0.8
add(s0, norm(cr, -24), 0.0)
add(s + F.O_EYE, pop(-22)); add(s + F.O_EYE + 0.05, sparkle(0.6, -30))
add(s + F.O_WORD, ting(1318, 1.6, -26))

# the cuts: a whisper of air on each defocus
for k in range(3, len(F.STARTS)): add(F.STARTS[k] - 0.08, swish(0.18, -38), 0)

M = np.stack([L, R], 1)[:t2i(DUR)]
M = M / max(1e-9, np.abs(M).max()) * 0.9
wavfile.write(sys.argv[1] if len(sys.argv) > 1 else "sfx_s2.wav", SR, M.astype(np.float32))
if len(sys.argv) > 2:      # python3 sfx_s2.py sfx.wav mix.wav : voice on top, effects ~6 dB lower under the words
    import subprocess, os
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", sys.argv[1], "-af", "loudnorm=I=-25:TP=-3:LRA=11", "-ar", "48000", "_fx.wav"], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "voice3/voice_timed.wav", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "1", "_vo.wav"], check=True)
    _, fx = wavfile.read("_fx.wav"); _, vo = wavfile.read("_vo.wav"); fx = fx.astype(np.float64); vo = vo.astype(np.float64)
    if fx.ndim == 1: fx = np.stack([fx, fx], 1)
    N = max(len(fx), len(vo)); fx = np.pad(fx, ((0, N - len(fx)), (0, 0))); vo = np.pad(vo, (0, N - len(vo)))
    env = np.abs(vo); k = int(0.25 * SR); env = np.convolve(env, np.ones(k) / k, "same")
    on = np.clip(env / (np.percentile(env[env > 1e-4], 60) + 1e-9), 0, 1)
    mix = fx * (10 ** (-6 * on / 20))[:, None] + vo[:, None]
    wavfile.write(sys.argv[2], SR, (mix / max(1, np.abs(mix).max() / 0.98)).astype(np.float32))
    os.remove("_fx.wav"); os.remove("_vo.wav")
