"""sfx_s4.py - Short 4 sound design: a family of synthesized sounds per scene, no music (sound table in short4/PLAN.md).
Times come from s4full.py (PLAN anchored on the voice), so every cue follows the shot it belongs to.
    python3 sfx_s4.py sfx.wav [mix.wav]    (with mix.wav: the voice goes on top, effects ducked ~6 dB under the words)
"""
import sys, math
import numpy as np
from scipy.io import wavfile
src = open("sfx_s1.py").read()
exec(src[:src.index("# ---------- the cue sheet")].replace("import s1cine as S\n", ""))     # Short 1 palette
src2 = open("sfx_s2.py").read()
exec(src2[src2.index("# ---------- new sounds for Short 2"):src2.index("# ---------- the timeline")])  # Short 2 palette
import s4full as F

DUR = F.DUR
L = np.zeros(t2i(DUR) + SR); R = np.zeros_like(L)
class Sh:
    def __init__(self, n): self.n = n
    def __add__(self, u): return F.T(self.n, u) if u >= 0 else F.T(self.n, 0) + u
    def __sub__(self, u): return self + (-u)
def S(name): return Sh(name)
def ND(name):
    i = [p[0] for p in F.PLAN].index(name); return F.ENDS[i] - F.STARTS[i] + 0.15
def add(t, x, pan=0.0):
    if isinstance(t, Sh): t = t + 0
    i = t2i(t)
    if i < 0: x = x[-i:]; i = 0
    m = min(len(x), len(L) - i)
    if m <= 0: return
    gl, gr = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)
    L[i:i + m] += x[:m] * gl * 1.414; R[i:i + m] += x[:m] * gr * 1.414

# ---------- new sounds for Short 4 ----------
def partials(f, parts, dur, db):
    n = t2i(dur); t = ts(n); return norm(sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * d) for m, a, d in parts) * np.minimum(1, t / 0.003), db)
def ding(db=-17):                       # the notification: a clean two-note «di-ding» (the orange dot)
    a = partials(1319, ((1, 1, 5), (2, .25, 9), (3, .08, 14)), 0.9, 0); b = partials(1976, ((1, 1, 4), (2, .2, 8), (3, .06, 12)), 1.4, 0)
    out = np.zeros(t2i(1.6)); out[:len(a)] += a * 0.8; i = t2i(0.12); out[i:i + len(b)] += b[:len(out) - i]
    return norm(out, db)
def buzz(dur=0.45, db=-24):             # the phone vibrates on the wooden bedside table
    n = t2i(dur); t = ts(n); x = signal.square(2 * np.pi * 165 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t))
    return norm(lp(x, 900) * fadeio(n, 0.01, 0.08), db)
def rustle(dur=0.4, db=-30):            # sleeve / cushion
    n = t2i(dur); return norm(bp(noise(n), 600, 4000) * np.sin(np.pi * ts(n) / dur) ** 2, db)
def rip(db=-24):                        # the name tape is torn and stuck on
    n = t2i(0.22); t = ts(n); return norm(bp(noise(n), 1500, 7000) * (rng.random(n) > 0.4) * np.sin(np.pi * t / 0.22), db)
def pant(dur, rate=3.2, db=-27):        # a dog panting
    n = t2i(dur); t = ts(n); g = np.maximum(0, np.sin(2 * np.pi * rate * t)) ** 2
    return norm(bp(noise(n), 700, 2600) * g * fadeio(n, 0.1, 0.2) + 0.3 * bp(noise(n), 300, 700) * g, db)
def lick(db=-24):                       # a wet lick of the lips
    n = t2i(0.25); t = ts(n); fr = 500 + 900 * t / 0.25
    return norm(lp(noise(n), 1800) * np.sin(np.pi * t / 0.25) + 0.4 * np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * t / 0.25) ** 3, db)
def boot(db=-19):                       # old leather boot on a wooden floor
    n = t2i(0.3); t = ts(n); return norm(np.sin(2 * np.pi * 95 * t) * np.exp(-t * 26) + 0.6 * lp(noise(n), 700) * dec(n, 40) + 0.25 * bp(noise(n), 2000, 5000) * dec(n, 120), db)
def thump_tail(db=-25):                 # the tail hits the floor
    n = t2i(0.12); return norm(lp(noise(n), 260) * dec(n, 40), db)
def hand_bell(db=-18, ring=1.4):        # small brass hand bell: bright partials, shaken
    n = t2i(ring); t = ts(n); sh = 0.65 + 0.35 * np.abs(np.sin(2 * np.pi * 7 * t))
    x = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((2093, 1, 2.6), (3245, .55, 3.5), (4870, .3, 5), (6410, .15, 7)))
    return norm(x * sh * np.minimum(1, t / 0.002), db)
def bowl(db=-21):                       # a metal dog bowl set down on wood
    n = t2i(0.8); t = ts(n)
    return norm(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((830, 1, 7), (2240, .5, 10), (3900, .25, 16))) + 0.5 * lp(noise(n), 500) * dec(n, 50), db)
def drip(f=1100, db=-22):               # a drop (saliva, juice): quick falling «plip»
    n = t2i(0.14); t = ts(n); fr = f * (1 - 0.45 * t / 0.14)
    return norm(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.sin(np.pi * t / 0.14) ** 2, db)
def ratchet(dur, r0=6, r1=40, db=-24, f=2600):   # clock hands spinning: a tick train speeding up
    n = t2i(dur); t = ts(n); rate = r0 + (r1 - r0) * (t / dur) ** 1.5; ph = np.cumsum(rate) / SR
    cl_ = (np.diff(np.floor(ph), prepend=0) > 0).astype(float)
    return norm(bp(cl_, f * 0.6, f * 1.6) * fadeio(n, 0.02, 0.15), db)
def lamp_on(db=-21):                    # the signal lamp switches on: relay click + a soft warm hum note
    c = click(2200, 0); n = t2i(0.9); t = ts(n); out = np.zeros(n); out[:len(c)] += c
    out += 0.25 * np.sin(2 * np.pi * 220 * t) * np.minimum(1, t / 0.05) * np.exp(-t * 3)
    return norm(out, db)
def sip(db=-25):                        # the monkey sips through the metal tube
    n = t2i(0.5); t = ts(n); return norm(bp(noise(n), 900, 3500) * (0.5 + 0.5 * np.sin(2 * np.pi * 14 * t)) * np.sin(np.pi * t / 0.5), db)
def coo(f=520, down=False, db=-28):     # a small, soft monkey «hoo»
    n = t2i(0.32); t = ts(n); fr = f * (1 + (-0.25 if down else 0.18) * t / 0.32)
    x = np.sin(2 * np.pi * np.cumsum(fr) / SR); return norm(bp(x + 0.3 * noise(n) * 0.1, 300, 2000) * np.sin(np.pi * t / 0.32), db)
def empty_tube(db=-27):                 # nothing comes: a dry metallic tick of the valve
    n = t2i(0.06); return norm(bp(noise(n), 3000, 7000) * dec(n, 200) + 0.4 * np.sin(2 * np.pi * 1700 * ts(n)) * dec(n, 90), db)
def pen(dur, db=-31):                   # a felt pen draws the curve on paper
    n = t2i(dur); t = ts(n); return norm(bp(noise(n), 2000, 6000) * (0.7 + 0.3 * np.sin(2 * np.pi * 11 * t)) * fadeio(n, 0.05, 0.1), db)
def glide(fr, db=-27):                  # a soft tone that follows the curve's height (rises with dopamine, falls below the line)
    n = len(fr); t = ts(n); env = fadeio(n, 0.06, 0.2)
    return norm((np.sin(2 * np.pi * np.cumsum(fr) / SR) + 0.25 * np.sin(4 * np.pi * np.cumsum(fr) / SR)) * env, db)
def curve_tone(name, mode_fn, p0, p1, u0, u1, db=-27):
    """the tone for a curve drawn between shot times u0..u1 while its progress goes p0..p1; mode_fn(p) = height 0..1 (-1 below)"""
    a, b = F.T(name, u0), F.T(name, u1); n = t2i(b - a); us = np.linspace(u0, u1, n)
    p = p0 + (p1 - p0) * np.array([eio_(min(1, u / (u1 if u1 else 1))) for u in us]) if False else np.linspace(p0, p1, n)
    h = np.array([mode_fn(q) for q in p]); fr = 420 * 2 ** (1.3 * h)
    add(a, glide(fr, db), 0.0)
def reels(dur, stops, db=-22):          # slot reels spinning: fast clicks, each reel stops with a clunk
    n = t2i(dur); t = ts(n); out = np.zeros(n)
    for k, st in enumerate(stops):
        m = t2i(st); ph = np.cumsum(np.full(m, 26 + 4 * k)) / SR; cl_ = (np.diff(np.floor(ph), prepend=0) > 0).astype(float)
        out[:m] += bp(cl_, 1800 + 300 * k, 4200) * 0.8
        c = thock(260 - 30 * k, 0); i = m; out[i:i + len(c)] += c[:n - i] * 1.2
    return norm(out, db)
def coins(db=-20, k=14):                # coins pouring into the tray
    out = np.zeros(t2i(1.2))
    for j in range(k):
        f = rng.uniform(3000, 5200); x = partials(f, ((1, 1, 30), (1.5, .4, 40), (2.7, .2, 55)), 0.25, 0) * rng.uniform(0.4, 1)
        i = t2i(j * 0.05 + rng.uniform(0, 0.03)); out[i:i + len(x)] += x[:len(out) - i]
    return norm(out, db)
def lose_tock(db=-20):                  # the loss: a dull wooden «tock» and a small falling tone
    a = thock(150, 0); n = t2i(0.6); t = ts(n); out = np.zeros(n); out[:len(a)] += a
    out += 0.3 * np.sin(2 * np.pi * np.cumsum(500 * (1 - 0.4 * t / 0.6)) / SR) * np.exp(-t * 5)
    return norm(out, db)
def lever_pull(db=-20):                 # the slot lever: a metal ratchet going down, then a spring back
    return norm(np.concatenate([ratchet(0.35, 20, 45, 0, 3000), np.zeros(t2i(0.05)), wood_knock(200, 0)[:t2i(0.2)]]), db)
def metro(dur, db=-31):                 # metro carriage: low rumble + rail clacks
    n = t2i(dur); t = ts(n); x = lp(noise(n), 160) + 0.25 * bp(noise(n), 400, 1200)
    for k in range(int(dur / 0.9) + 1):
        i = t2i(0.3 + k * 0.9); c = lp(noise(t2i(0.08)), 600) * dec(t2i(0.08), 40) * 3; x[i:i + len(c)] += c[:n - i]
    return norm(x * fadeio(n, 0.2, 0.2), db)
def screen_tap(db=-23):                 # a finger taps the glass
    n = t2i(0.05); return norm(bp(noise(n), 1500, 5000) * dec(n, 220) + 0.5 * np.sin(2 * np.pi * 600 * ts(n)) * dec(n, 150), db)
def run_step(db=-21):                   # a running step on the corridor floor
    n = t2i(0.18); t = ts(n); return norm(np.sin(2 * np.pi * 110 * t) * np.exp(-t * 35) + 0.6 * bp(noise(n), 300, 2500) * dec(n, 50), db)
def echo(x, delay=0.16, fb=0.45, k=5, hi=2500):   # the long corridor
    out = np.zeros(len(x) + t2i(delay * k)); out[:len(x)] += x; y = x
    for j in range(1, k + 1):
        y = lp(y, hi) * fb; i = t2i(delay * j); out[i:i + len(y)] += y
    return out
def water(dur, db=-26):                 # icy water moving in a bucket
    n = t2i(dur); t = ts(n); x = bp(noise(n), 400, 2500) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 1.7 * t))) + 0.4 * lp(noise(n), 300)
    return norm(x * fadeio(n, 0.15, 0.3), db)
def ice(db=-25):                        # ice cubes knock together
    return partials(rng.uniform(2600, 3600), ((1, 1, 40), (2.3, .5, 55), (4.1, .25, 70)), 0.2, db)
def plunge(db=-20):                     # the hand goes into the icy water
    n = t2i(0.8); t = ts(n); x = lp(noise(n), 1200) * dec(n, 6, 0.03) + 0.5 * bp(noise(n), 2000, 6000) * dec(n, 14)
    for k in range(6):
        b = drip(rng.uniform(700, 1400), 0) * 0.4; i = t2i(0.2 + k * 0.08); x[i:i + len(b)] += b[:n - i]
    return norm(x, db)
def bark(db=-20):                       # a small friendly dog bark (formant burst, not a voice)
    n = t2i(0.16); t = ts(n); f0 = 520 * (1 - 0.3 * t / 0.16); src_ = signal.sawtooth(2 * np.pi * np.cumsum(f0) / SR)
    x = bp(src_, 700, 1500) + 0.6 * bp(src_, 1800, 2800) + 0.3 * bp(noise(n), 1000, 4000)
    return norm(x * np.sin(np.pi * t / 0.16) ** 0.7, db)
def patter(dur, db=-25):                # little dog paws running
    n = t2i(dur); out = np.zeros(n)
    for k in range(int(dur / 0.09)):
        c = lp(noise(t2i(0.04)), 1500) * dec(t2i(0.04), 120); i = t2i(k * 0.09 + rng.uniform(0, 0.02)); out[i:i + len(c)] += c[:n - i]
    return norm(out, db)
def clock_tock(db=-28):                 # old wall clock in the 1900 lab
    return watch_tick(db, True)

# ---------- the timeline (each cue has a reason) ----------
s = S("ding")                  # the notification in the dark: the phone buzzes on the table, the dot rings «di-ding»
add(s + 0.33, buzz(0.45, -23), 0.1); add(s + 0.35, ding(-16), 0.15)
s = S("reach")                 # the hand goes for the phone: a sleeve rustle
add(s + 0.0, rustle(0.45, -28), 0.2)
s = S("facedown")              # on the sofa, phone face down: a cushion settles, the phone is put down
add(s + 0.05, rustle(0.5, -31), -0.2); add(s + 0.3, thock(300, -30), 0.1)
s = S("brainjoy")              # the brain lights up before reading: a warm rising swell and glitter
add(s + 0.2, bliss(1.3, -22)); add(s + 0.35, sparkle(1.0, -28))
s = S("century")               # 1900 corridor: the photo frame drops in on its cord, knocks the wall, swings
add(s - 0.05, fall_whistle(0.3, 1700, 700, -31)); add(s + 0.33, wood_knock(115, -20), -0.1); add(s + 0.38, creak(1.0, 40, 80, -28, 700), -0.1)
s = S("pavlov")                # Pavlov's notebook: a wall clock ticks, the quill scratches, the name tape is torn and stuck
for k in range(int(ND("pavlov") / 0.5)): add(s + 0.05 + k * 0.5, clock_tock(-30 + (k % 2) * -3), -0.5)
add(s + 0.2, pencil(1.0, -26), 0.2); add(s + 0.5, rip(-25), 0.0)
s = S("dogrest")               # the dog resting: slow panting
add(s, pant(ND("dogrest"), 2.4, -29), 0.0)
s = S("doglick")               # it raises its head and licks its lips
add(s + 0.2, lick(-24), 0.0); add(s, pant(ND("doglick"), 3.0, -31))
s = S("steps")                 # the boots of whoever feeds them, on the wooden floor
for k in range(int(ND("steps") / 0.35) + 1): add(s + 0.05 + k * 0.35, boot(-20 - (k % 2) * 2), -0.6 + 1.2 * k / 7)
s = S("dogexcited")            # the dog jumps up: tail thumps, fast panting, the bowl is set down
for k in range(4): add(s + 0.05 + k * 0.17, thump_tail(-24), -0.3)
add(s, pant(ND("dogexcited"), 4.5, -27)); add(s + 0.22, bowl(-22), 0.3)
s = S("bell")                  # «صوتًا»: the small brass bell rings
add(s + 0.3, hand_bell(-18, 1.4), 0.0)
s = S("bellbowl")              # bell → bowl → bell → bowl
for k in range(4):
    if k % 2 == 0: add(s + k * 0.4, hand_bell(-21, 0.5), 0.0)
    else: add(s + k * 0.4, bowl(-23), 0.0)
s = S("enough")                # the bell alone: the dog drools — a ring, a drip, a glint
add(s, hand_bell(-22, 1.2), 0.35); add(s + 1.0, drip(900, -24), 0.1); add(s + 0.4, sparkle(0.9, -30), 0.35)
s = S("ninety")                # ninety years: the clock hands spin faster and faster, a whoosh of time
add(s, ratchet(ND("ninety") - 0.1, 6, 45, -24)); add(s + 0.2, swish(1.0, -28)); add(s + F.PLAN[13][1] - 0.05, stop_clunk(-24))
s = S("scientist")             # the 1990s lab: fluorescent hum, a few keys on the keyboard
add(s, fluoro(ND("scientist"), -36)); [add(s + 0.3 + k * 0.16, type_key(-27), 0.3) for k in range(4)]
s = S("inside")                # the camera dives into the brain
add(s + 0.3, dive(0.9, -21))
s = S("monkey")                # the monkey lab: a soft «hoo», waiting
add(s + 0.4, coo(560, False, -28), -0.3); add(s, air(ND("monkey"), 200, 1500, -42))
s = S("light")                 # «ضوءٍ صغير»: the lamp clicks on
add(s + 0.35, lamp_on(-20), 0.35); add(s + 0.45, sparkle(0.6, -31), 0.35)
s = S("curvejuice")            # the curve: a pen on paper and a tone that rises on the juice; the drop falls
dj = F.PLAN[18][1]
add(s, pen(dj * 0.85, -31)); curve_tone("curvejuice", lambda p: float(np.exp(-((p - F.XJ) / 0.06) ** 2)), 0, 1, 0.0, dj * 0.85)
add(s + dj * 0.55, drip(1200, -22))
s = S("drink")                 # the monkey sips the juice, happy
add(s, sip(-24), -0.2); add(s + 0.1, coo(640, False, -30), -0.3)
s = S("learn")                 # «تتعلّم»: the lamp comes on before the juice
add(s + 0.5, lamp_on(-21), 0.35)
s = S("curvelight")            # the peak moves to the light: the tone rises earlier
dl = F.PLAN[21][1]
add(s, pen(dl * 0.8, -31)); curve_tone("curvelight", lambda p: float(np.exp(-((p - F.XL) / 0.06) ** 2)), 0, 1, 0.0, dl * 0.8)
add(s + 0.35, sparkle(0.6, -30), -0.3)
s = S("before")                # the arrow drawn from the light to the juice, the drop arrives late
add(s + 0.2, marker(0.6, -25)); add(s + 0.65, drip(1100, -24), 0.2)
s = S("nojuice")               # «لم تأتِ»: the lamp, the valve ticks dry, the monkey is puzzled
add(s + 0.1, lamp_on(-22), 0.35); add(s + 0.6, empty_tube(-24), 0.3); add(s + 0.85, empty_tube(-26), 0.3); add(s + 1.1, coo(520, True, -27), -0.3)
s = S("curvedown")             # below the line: the tone falls under the normal level; the creatures pull it down
dd_ = F.PLAN[24][1]
def miss_h(p): return float(np.exp(-((p - F.XL) / 0.06) ** 2) - 0.62 * np.exp(-((p - F.XJ - 0.03) / 0.06) ** 2) * (p > F.XJ - 0.06))
add(s, pen(dd_ * 0.7, -32)); curve_tone("curvedown", miss_h, 0.55, 1.0, 0.0, dd_ * 0.7)
add(s + 0.3, felt_thump(-21), 0.2); add(s + 0.33, squeak2(1500, False, -27), 0.2); add(s + 0.4, creak(0.7, 60, 30, -27, 800), 0.2); add(s + 0.45, low_drop(-21))
s = S("empty")                 # the cold room: nothing on the phone, a hollow drop
add(s + 0.1, low_drop(-22)); add(s, air(ND("empty"), 150, 900, -40))
s = S("craving")               # «الرغبة»: a slow, wanting heartbeat
add(s + 0.15, heartbeat(-21)); add(s + 0.75, heartbeat(-23))
s = S("stranger")              # «والأغرب؟»: crumpled paper, a rising questioning boop
add(s, crinkle(0.6, -26)); add(s + 0.25, hmm(-23))
s = S("unsure")                # an old casino: distant machine chimes, low murmur
add(s, lp(murmur(ND("unsure"), -34), 900)); [add(s + t, partials(rng.uniform(1500, 2500), ((1, 1, 6), (2, .3, 9)), 0.8, -33), p) for t, p in ((0.3, -0.6), (1.1, 0.6), (1.8, -0.4))]
s = S("spin")                  # the reels: a win (coins pour), then a loss (a dull tock)
add(s, reels(1.0, [0.45, 0.63, 0.81], -22)); add(s + 0.95, coins(-20), 0.1); add(s + 1.0, sparkle(0.8, -28), 0.1)
add(s + 1.2, reels(1.0, [0.45, 0.63, 0.81], -22)); add(s + 2.05, lose_tock(-20))
s = S("dome")                  # the dome: the tone rises to its top at fifty per cent, then comes down
dm = F.PLAN[30][1]
add(s, pen(dm * 0.8, -32)); curve_tone("dome", lambda p: 4 * p * (1 - p), 0, 1, 0.0, dm * 0.8, -28); add(s + 1.2, sparkle(0.8, -29))
s = S("fifty")                 # «٥٠٪»: the number lands, glitter
add(s, pop(-20)); add(s + 0.05, bliss(1.2, -25)); add(s + 0.1, sparkle(1.2, -28))
s = S("lever")                 # «آلة القمار»: the lever is pulled, the reels start
add(s + 0.3, lever_pull(-19), 0.3); add(s + 0.75, reels(ND("lever") - 0.8, [ND("lever") - 0.85] * 3, -25), 0.0)
s = S("metro")                 # the morning metro: rumble and rails — and the notification again (2nd «di-ding»)
add(s, metro(ND("metro"), -30)); add(s + 0.25, ding(-20), 0.2); add(s + 0.4, swish(0.7, -28), -0.5)
s = S("dozens")                # dozens of times: three quick taps on the screen, office / sofa / bed
dz = F.PLAN[34][1]
for k in range(3): add(s + k * dz / 3 + 0.1, screen_tap(-21), 0.1 * (k - 1)); add(s + k * dz / 3 + 0.18, screen_tap(-24), 0.1 * (k - 1))
s = S("chase")                 # chasing the dot down a long corridor: running steps with an echo
nst = int(ND("chase") / 0.39) + 1
for k in range(nst): add(s + k * 0.39, echo(run_step(-21)), (-0.2, 0.2)[k % 2])
s = S("maybe")                 # «ربّما»: steps go on, the dot rings away down the corridor
for k in range(int(ND("maybe") / 0.39) + 1): add(s + k * 0.39, echo(run_step(-23 - k)), (-0.2, 0.2)[k % 2])
add(s + 0.5, echo(partials(1976, ((1, 1, 4), (2, .2, 8)), 1.0, -24), 0.2, 0.5, 6, 4000), 0.0)
s = S("pain")                  # «الألم»: a cold tiled room, ice knocking in the bucket
add(s, water(ND("pain"), -32)); [add(s + 0.3 + k * 0.45 + rng.uniform(0, 0.1), ice(-25 - (k % 3)), rng.uniform(-0.4, 0.4)) for k in range(int(ND("pain") / 0.45))]
s = S("road")                  # the hand goes into the icy water
add(s + 0.15, plunge(-20)); add(s, water(ND("road"), -31)); add(s + 0.6, ice(-26), 0.3)
s = S("outro")                 # the band opens; the dot above the ب rings (3rd «di-ding»); the eye under the ب flashes (soft pings); wordmark
add(s, boom_soft(-22)); add(s + 0.5, ding(-18), 0.25)
add(s + F.O_EYE, pop(-22)); add(s + F.O_EYE + 0.05, sparkle(0.6, -30)); add(s + F.O_WORD, ting(1318, 1.6, -26))
for k, b in enumerate(F.BLINKS):          # the dot under the ب flashes: a small soft ping on each flash, fading away
    if b < F.O_END + 1.5: add(s + b, partials(1976, ((1, 1, 9), (2, .2, 14)), 0.5, -29 - 1.5 * k), 0.0)

for k in range(1, len(F.STARTS)): add(F.STARTS[k] - 0.08, swish(0.18, -38), 0)     # a whisper of air on each defocus cut

M = np.stack([L, R], 1)[:t2i(DUR)]
M = M / max(1e-9, np.abs(M).max()) * 0.9
wavfile.write(sys.argv[1] if len(sys.argv) > 1 else "sfx_s4.wav", SR, M.astype(np.float32))
if len(sys.argv) > 2:
    import subprocess, os
    sr0, v = wavfile.read("voice4/voice_timed.wav"); v = v.astype(np.float64)
    g = t2i(F.GAP_AT)                                      # the voice after LEAD, with GAP s of silence before «بصيرة»
    v = np.concatenate([np.zeros(t2i(F.LEAD)), v[:g], np.zeros(t2i(F.GAP)), v[g:]])
    wavfile.write("_v.wav", SR, v.astype(np.float32))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", sys.argv[1], "-af", "loudnorm=I=-25:TP=-3:LRA=11", "-ar", "48000", "_fx.wav"], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "_v.wav", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "1", "_vo.wav"], check=True)
    _, fx = wavfile.read("_fx.wav"); _, vo = wavfile.read("_vo.wav"); fx = fx.astype(np.float64); vo = vo.astype(np.float64)
    if fx.ndim == 1: fx = np.stack([fx, fx], 1)
    N = max(len(fx), len(vo)); fx = np.pad(fx, ((0, N - len(fx)), (0, 0))); vo = np.pad(vo, (0, N - len(vo)))
    env = np.abs(vo); k = int(0.25 * SR); env = np.convolve(env, np.ones(k) / k, "same")
    on = np.clip(env / (np.percentile(env[env > 1e-4], 60) + 1e-9), 0, 1)
    mix = fx * (10 ** (-6 * on / 20))[:, None] + vo[:, None]
    wavfile.write(sys.argv[2], SR, (mix / max(1, np.abs(mix).max() / 0.98)).astype(np.float32))
    for f in ("_v.wav", "_fx.wav", "_vo.wav"): os.remove(f)
