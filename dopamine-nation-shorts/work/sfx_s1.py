"""sfx_s1.py - Short 1 sound design: a different family of sounds for every scene, no music.
All sounds are synthesized. Times come from s1cine.py (placeholder timing until the voice is in:
when the voice arrives, the same events follow the re-timed T_* values).
    python3 sfx_s1.py out.wav
"""
import sys, math
import numpy as np
from scipy import signal
from scipy.io import wavfile
import s1cine as S

SR = 48000
rng = np.random.default_rng(7)
def t2i(t): return int(round(t * SR))
def ts(n): return np.arange(n) / SR
def norm(x, db): return x / (np.max(np.abs(x)) + 1e-9) * 10 ** (db / 20)
def bp(x, lo, hi, o=2): return signal.lfilter(*signal.butter(o, [lo / (SR / 2), hi / (SR / 2)], "band"), x)
def lp(x, hi, o=2): return signal.lfilter(*signal.butter(o, hi / (SR / 2), "low"), x)
def hp(x, lo, o=2): return signal.lfilter(*signal.butter(o, lo / (SR / 2), "high"), x)
def noise(n): return rng.standard_normal(n)
def dec(n, k, att=0.002):
    t = ts(n); a = np.minimum(1, t / max(att, 1e-4)); return a * np.exp(-t * k)
def fadeio(n, a=0.05, b=0.1):
    t = ts(n); d = n / SR; return np.clip(np.minimum(t / a, (d - t) / b), 0, 1)

# ---------- the sound palette (one family per scene) ----------
def heartbeat(db=-14, weak=False):           # hook: hungry, weak heart  |  brain: racing red heart
    n = t2i(0.5); t = ts(n); out = np.zeros(n)
    for off, a in ((0, 1.0), (0.17, 0.7)):
        i = t2i(off); m = n - i; tt = ts(m)
        out[i:] += a * np.sin(2 * np.pi * (52 - 14 * tt) * tt) * np.exp(-tt * 22) * np.minimum(1, tt / 0.004)
    if weak: out = lp(out, 120)
    return norm(out, db)
def growl(dur=1.4, db=-26):                   # empty stomach
    n = t2i(dur); t = ts(n)
    f = 70 + 25 * np.sin(2 * np.pi * 1.3 * t) + 15 * np.sin(2 * np.pi * 3.7 * t)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * t)) + 0.3 * lp(noise(n), 300)
    return norm(lp(x, 400) * fadeio(n, 0.25, 0.5), db)
def dive(dur=0.85, db=-17):                   # type flies into the lens: rising suck-in
    n = t2i(dur); t = ts(n); x = np.zeros(n); nz = noise(n)
    for s in range(0, n, 480):
        fc = 300 * (12 ** (s / n)); x[s:s + 480] = bp(nz[s:s + 480], fc * 0.6, min(fc * 1.5, 20000))
    return norm(x * (t / (n / SR)) ** 2.2, db)
def sparkle(dur=1.2, db=-25):                 # food: bright golden glitter rising
    n = t2i(dur); out = np.zeros(n)
    for k in range(26):
        i = t2i(rng.uniform(0, dur * 0.8)); f = 2200 + 2600 * i / n + rng.uniform(-200, 200); m = t2i(0.25)
        seg = np.sin(2 * np.pi * f * ts(m)) * dec(m, 18); out[i:i + m] += seg[:n - i] * rng.uniform(0.4, 1)
    return norm(out * fadeio(n, 0.05, 0.4), db)
def plate_down(db=-20):                       # food pile settling: soft thump + crumbs
    n = t2i(0.5); x = lp(noise(n), 220) * dec(n, 12) + 0.25 * bp(noise(n), 2000, 7000) * dec(n, 30)
    return norm(x, db)
def rattle(db=-14):                           # cage: wire bars shaken onto a steel table
    n = t2i(0.7); out = np.zeros(n)
    for k in range(14):
        i = t2i(k * 0.035 + rng.uniform(0, 0.01)); m = t2i(0.12); tt = ts(m)
        f = rng.uniform(1800, 4200)
        seg = (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 2.76 * tt)) * np.exp(-tt * 40)
        out[i:i + m] += seg[:n - i] * np.exp(-k * 0.18)
    clank = lp(noise(n), 900) * dec(n, 25)
    return norm(out + 0.8 * clank, db)
def fluoro(dur, db=-32):                      # lab tube hum + buzz
    n = t2i(dur); t = ts(n)
    x = 0.6 * np.sin(2 * np.pi * 100 * t) + 0.25 * np.sin(2 * np.pi * 200 * t) + 0.15 * bp(noise(n), 3000, 6000) * (0.5 + 0.5 * np.sin(2 * np.pi * 120 * t))
    return norm(x * fadeio(n, 0.15, 0.2), db)
def type_key(db=-19):                         # typewriter key
    n = t2i(0.07); x = bp(noise(n), 1500, 6000) * dec(n, 90) + 0.6 * lp(noise(n), 500) * dec(n, 60)
    return norm(x, db + rng.uniform(-2, 1))
def marker(dur=0.35, db=-22):                 # highlighter swipe
    n = t2i(dur); t = ts(n); x = bp(noise(n), 2500, 7000) * (0.7 + 0.3 * np.sin(2 * np.pi * 37 * t))
    return norm(x * fadeio(n, 0.03, 0.08), db)
def watch_tick(db=-22, tock=False):           # pocket watch
    n = t2i(0.05); f = 3100 if not tock else 2600
    return norm(np.sin(2 * np.pi * f * ts(n)) * dec(n, 160) + 0.4 * bp(noise(n), 4000, 9000) * dec(n, 300), db)
def stop_clunk(db=-20):                       # the watch stops dead
    n = t2i(0.35); return norm(lp(noise(n), 600) * dec(n, 30) + 0.4 * np.sin(2 * np.pi * 180 * ts(n)) * dec(n, 25), db)
def step(db=-22):                             # leather shoe on lab floor
    n = t2i(0.14); return norm(lp(noise(n), 700) * dec(n, 45) + 0.3 * bp(noise(n), 1500, 4000) * dec(n, 80), db + rng.uniform(-1.5, 1))
def pencil(dur=0.6, db=-30):                  # pencil scratch on the clipboard
    n = t2i(dur); t = ts(n); x = bp(noise(n), 3000, 8000) * (np.abs(np.sin(2 * np.pi * 6 * t)) ** 2)
    return norm(x * fadeio(n, 0.02, 0.1), db)
def hmm(db=-26):                              # curious: a little rising boop
    n = t2i(0.35); t = ts(n); f = 330 * (1 + 0.5 * t / 0.35)
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.35), db)
def swish(dur=0.5, db=-21):                   # scene wipe
    n = t2i(dur); x = np.zeros(n); nz = noise(n)
    for s in range(0, n, 480):
        fc = 600 + 2600 * math.sin(math.pi * s / n); x[s:s + 480] = bp(nz[s:s + 480], fc * 0.6, fc * 1.4)
    return norm(x * np.sin(np.linspace(0, np.pi, n)) ** 2, db)
def spoon_clink(db=-21):                      # metal spoon
    n = t2i(0.7); t = ts(n)
    return norm(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((2950, 1, 9), (4630, .5, 13), (6900, .25, 18))), db)
def chew(db=-20):                             # wet little crunch
    n = t2i(0.12); return norm(bp(noise(n), 800, 4000) * dec(n, 35) * (0.5 + 0.5 * (noise(n) > 0.8)), db + rng.uniform(-2, 1))
def bliss(dur=1.0, db=-21):                   # «واستمتعت»: warm rising chime-swell (single tone, not music)
    n = t2i(dur); t = ts(n)
    x = sum(a * np.sin(2 * np.pi * f * (1 + 0.04 * t) * t) for f, a in ((880, 1), (1320, .5), (2640, .25)))
    return norm(x * np.minimum(1, t / 0.08) * np.exp(-t * 2.5), db)
def thock(f=180, db=-20):                     # swap words: low wooden knock
    n = t2i(0.25); t = ts(n)
    return norm(np.sin(2 * np.pi * f * t) * np.exp(-t * 28) + 0.3 * bp(noise(n), 400, 2000) * dec(n, 70), db)
def reverse_swell(dur=0.9, db=-19):           # «الرغبة»: air sucked in, then a soft hit
    n = t2i(dur); t = ts(n); x = bp(noise(n), 400, 5000) * (t / (n / SR)) ** 3
    m = t2i(0.4); hit = lp(noise(m), 300) * dec(m, 10)
    out = np.concatenate([x, hit]); return norm(out, db)
def gasp_up(db=-23):                          # amazed face: quick rising "oh!" tone
    n = t2i(0.3); t = ts(n); f = 500 + 900 * t / 0.3
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.3) ** 0.7, db)
def lock(db=-12):                             # key: ratchet turn + heavy lock clunk
    n = t2i(0.6); out = np.zeros(n)
    for k in range(5):
        i = t2i(k * 0.045); m = t2i(0.03); out[i:i + m] += bp(noise(m), 2500, 7000) * dec(m, 200) * 0.6
    i = t2i(0.27); m = n - i; out[i:] += (lp(noise(m), 500) * dec(m, 18) + 0.8 * np.sin(2 * np.pi * 140 * ts(m)) * dec(m, 22))
    out[i:] += 0.5 * bp(noise(m), 1500, 5000) * dec(m, 60)
    return norm(out, db)
def push_whoosh(db=-20): return swish(0.45, db)
def whistle(db=-21):                          # line-up: referee whistle (pea trill)
    n = t2i(0.55); t = ts(n); f = 2900 * (1 + 0.03 * np.sign(np.sin(2 * np.pi * 28 * t)))
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * fadeio(n, 0.02, 0.12) + 0.08 * bp(noise(n), 2000, 5000), db)
def drop(f=150, db=-18):                      # an item lands on the track
    n = t2i(0.3); t = ts(n)
    return norm(np.sin(2 * np.pi * f * (1 - 0.3 * t) * t) * np.exp(-t * 20) + 0.4 * bp(noise(n), 600, 3000) * dec(n, 50), db)
def hammer(db=-12):                           # strength tester: mallet slam
    n = t2i(0.5); t = ts(n)
    return norm(lp(noise(n), 400) * dec(n, 22) + 0.9 * np.sin(2 * np.pi * 70 * t) * np.exp(-t * 14) + 0.3 * bp(noise(n), 1000, 4000) * dec(n, 70), db)
def puck(rise, db=-22):                       # puck zips up the rail
    n = t2i(rise); t = ts(n); f = 400 + 1800 * (t / rise)
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4 + bp(noise(n), 1500, 6000) * 0.6, db) * fadeio(n, 0.01, 0.05)
def bell(db=-16):
    n = t2i(1.4); t = ts(n)
    return norm(sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, a, d in ((987, 1, 2.5), (2470, .6, 4), (3950, .3, 6), (5400, .2, 9))), db)
def shatter(db=-10):                          # the bell breaks
    n = t2i(1.6); out = bp(noise(n), 2000, 12000) * dec(n, 5) * 0.6
    for k in range(40):
        i = t2i(rng.uniform(0, 1.2) ** 1.5); m = t2i(0.06); f = rng.uniform(3000, 9000)
        out[i:i + m] += np.sin(2 * np.pi * f * ts(m)) * dec(m, 70) * rng.uniform(0.2, 0.8)
    m = t2i(0.8); out[:m] += 1.4 * lp(noise(m), 200) * dec(m, 6)
    return norm(out, db)
def crowd(dur, db=-19):                       # cheering crowd
    n = t2i(dur); t = ts(n); out = np.zeros(n)
    for k in range(10):
        f0 = rng.uniform(300, 900); m = bp(noise(n), f0, f0 * 3) * (0.6 + 0.4 * np.sin(2 * np.pi * rng.uniform(2, 6) * t + rng.uniform(0, 6)))
        out += m
    for k in range(10):                       # whistles and "woo"s
        i = t2i(rng.uniform(0, dur - 0.5)); m = t2i(0.4); f = rng.uniform(1500, 2600) * (1 + 0.3 * np.sin(np.pi * ts(m) / 0.4))
        out[i:i + m] += 0.6 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * ts(m) / 0.4)
    return norm(out * fadeio(n, 0.08, 0.6), db)
def yell(db=-18):                             # the scientist shouts with joy: formant "hey!"
    n = t2i(0.55); t = ts(n); f0 = 180 * (1 + 0.25 * np.sin(np.pi * t / 0.55))
    src = signal.sawtooth(2 * np.pi * np.cumsum(f0) / SR)
    x = bp(src, 600, 1000) + 0.7 * bp(src, 1100, 1600) + 0.2 * bp(noise(n), 2000, 5000)
    return norm(x * np.sin(np.pi * t / 0.55) ** 0.5, db)
def carnival(dur, db=-33):                    # distant fairground air
    n = t2i(dur); t = ts(n); x = lp(noise(n), 600) * 0.6 + bp(noise(n), 800, 2500) * 0.25 * (0.6 + 0.4 * np.sin(2 * np.pi * 0.7 * t))
    return norm(x * fadeio(n, 0.4, 0.4), db)
def drone(dur, db=-24):                       # brain: dark rising pressure
    n = t2i(dur); t = ts(n); f = 48 + 10 * t / dur
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.5 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR) + 0.4 * lp(noise(n), 200)
    return norm(x * np.minimum(1, t / (dur * 0.5)) * fadeio(n, 0.05, 0.1), db)
def sting(db=-15):                            # «ثمن»: low hit + high ring
    n = t2i(1.6); t = ts(n)
    return norm(lp(noise(n), 160) * dec(n, 5) + 0.8 * np.sin(2 * np.pi * 55 * t) * np.exp(-t * 3) + 0.3 * np.sin(2 * np.pi * 1760 * t) * np.exp(-t * 4), db)
def pop(db=-22):
    n = t2i(0.1); return norm(lp(noise(n), 1800) * dec(n, 50) + 0.3 * bp(noise(n), 2500, 6000) * dec(n, 120), db)
def land(db=-20):                             # mouse lands on the ب
    n = t2i(0.2); return norm(lp(noise(n), 350) * dec(n, 30), db)
def squeak(db=-22):                           # mouse squeak
    n = t2i(0.18); t = ts(n); f = 3200 + 1400 * np.sin(np.pi * t / 0.18)
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / 0.18), db)
def boing_up(db=-21):                         # the jump
    n = t2i(0.35); t = ts(n); f = 250 * (1 + 3 * t / 0.35)
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 6), db)
def roar(dur=0.75, db=-9):                    # big mouse roar into the lens
    n = t2i(dur); t = ts(n); f0 = 110 * (1 + 0.6 * t / dur) + 15 * np.sin(2 * np.pi * 23 * t)
    src = signal.sawtooth(2 * np.pi * np.cumsum(f0) / SR) * (0.7 + 0.3 * noise(n))
    x = bp(src, 300, 900) + 0.8 * bp(src, 1200, 2800) + 0.6 * lp(noise(n), 250)
    return norm(np.tanh(3 * x) * np.minimum(1, t / 0.04), db)

def wind(dur, db=-34):                        # hook: open misty field, light wind
    n = t2i(dur); t = ts(n); x = np.zeros(n); nz = noise(n)
    for s0 in range(0, n, 960):
        fc = 500 + 350 * math.sin(2 * math.pi * 0.35 * s0 / SR) + 150 * math.sin(2 * math.pi * 1.1 * s0 / SR)
        x[s0:s0 + 960] = bp(nz[s0:s0 + 960], fc * 0.5, fc * 1.6)
    return norm(lp(x, 2500) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.4 * t)) * fadeio(n, 0.3, 0.4), db)

# ---------- the cue sheet ----------
L = np.zeros((t2i(S.DUR_NEW) + SR, 2))
def nd(a, b): return S.new_t(b) - S.new_t(a)     # new length of an old span
def add(t, x, pan=0.0):
    t = S.new_t(t); i = t2i(t)
    if i >= len(L) or t < 0: return
    x = x[:len(L) - i]; l, r = math.cos((pan + 1) * math.pi / 4), math.sin((pan + 1) * math.pi / 4)
    L[i:i + len(x), 0] += x * l * 1.41; L[i:i + len(x), 1] += x * r * 1.41

# 1 hook — misty field wind; hunger: weak slow heart, a stomach growl, then the type sucks into the lens
for k in range(4): add(0.25 + k * 0.75, heartbeat(-17 - k, weak=True))
add(0.9, growl(1.3))
add(0.0, wind(nd(0, S.T_FOOD) + 0.2))
add(2.25, dive(0.85))
# 1b food — golden glitter, the pile settles
add(S.T_FOOD, plate_down()); add(S.T_FOOD + 0.05, sparkle(1.3))
add(S.T_FOOD + 1.95, swish(0.45, -24))
# 2 cage — tube hum, the cage clanks onto the steel table
add(S.T_CAGE, fluoro(nd(S.T_CAGE, S.T_SCI))); add(S.T_CAGE + 0.02, rattle())
# 2b lab sheet — typewriter + highlighter
L2 = S.L2
for k in range(len(L2)):
    tk = S.T_LAB + 0.1 + 1.3 * k / len(L2)
    if L2[k] != " ": add(tk, type_key(), pan=rng.uniform(-0.3, 0.3))
add(S.T_LAB + 1.55, marker(0.35))
add(S.T_LAB + S.LAB_LEN - 0.55, swish(0.5, -25))
# 3 «فتوقّفت» — the pocket watch ticks… then stops dead; footsteps; pencil; curious "hm"
for k in range(2):
    add(S.T_SCI + k * 0.5, watch_tick(tock=k % 2 == 1))
add(S.T_SCI + 1.0, stop_clunk())
for k in range(4): add(S.T_SCI + 1.6 + k * 0.32, step(), pan=0.2 - k * 0.1)
add(S.T_SCI + 2.3, pencil(0.45))
add(S.T_SCI + 2.8, hmm())
add(S.T_SPOON - 0.35, swish(nd(S.T_SPOON - 0.35, S.T_SPOON + 0.35), -20))
# 3b spoon — spoon clinks, chewing, bliss swell
add(S.T_SPOON + 0.3, spoon_clink(-20))
add(S.T_SPOON + S.SP_WIDE + 0.4, spoon_clink(-17), pan=0.3)
for k in range(6): add(S.T_SPOON + S.SP_ATE + 0.05 + k * 0.17, chew())
add(S.T_SPOON + S.SP_JOY, bliss(1.1))
# 3c swap — one wooden knock per word, air rising into «الرغبة», then the amazed "oh!"
for k, (w, t0) in enumerate(S.SW[:4]): add(S.T_SWAP + t0, thock([200, 150, 240, 130][k]))
add(S.T_SWAP + S.SW[4][1] - 0.8, reverse_swell(0.8))
add(S.T_SWAP + S.SW[4][1] + S.SW_AMAZE, gasp_up())
add(S.T_KEY - 0.5, swish(0.5, -24))
# 4 key — ratchet + lock clunk, then the push whoosh
add(S.T_KEY + 0.35, lock())
add(S.T_KEY + 1.3, push_whoosh())
# 4c line-up — whistle, the scientist leaves, five items land on the start line
add(S.T_LINE + 0.15, whistle())
add(S.T_LINE + S.LN_RACE - 0.15, swish(0.4, -26), )
for i in range(5):
    t0 = S.LN_RACE + i * 0.28; add(S.T_LINE + t0 + 0.35, drop([170, 140, 190, 120, 210][i]), pan=(S.RACE[i][2] - 540) / 700)
add(S.T_TRK - 0.5, swish(0.5, -23))
# 5 carnival — fair air; each machine: mallet, puck zip, bell for the higher ones; last one shatters
add(S.T_TRK, carnival(nd(S.T_TRK, S.T_END) + 0.3))
for i in range(5):
    a = S.T_TRK + (S.ARR[i] if i < 4 else S.HIT4)
    add(S.T_TRK + S.ARR[i] - 0.25, pop(-26))                                  # the substance pops onto the platform
    add(a - 0.02, hammer())
    add(a, puck(0.5 if i < 4 else 0.3, -22 + i))
    if i >= 2 and i < 4: add(a + 0.45, bell(-24 + 3 * (i - 2)))
add(S.T_TRK + S.HIT4 + 0.22, shatter())
add(S.T_TRK + S.HIT4 + 0.22, bell(-14))
add(S.T_TRK + S.CHEER, crowd(db=-24, dur=nd(S.T_TRK + S.CHEER, S.T_END) + 0.2))
add(S.T_TRK + S.CHEER + S.CH_CROWD, yell())
# 6 brain — dark drone; heartbeat on every red flash; sting on «ثمن»; the dive
add(S.T_END + 0.6, drone(nd(S.T_END + 0.6, S.T_OUT), -31))
for t0, amp in ((1.25, 0.35), (1.62, 0.45), (1.95, 0.6), (2.22, 0.7), (2.35, 1.0), (2.75, 0.85)):
    add(S.T_END + t0, heartbeat(-31 + 12 * amp))
add(S.T_END + S.END_DIVE - 0.4, sting(-20))
add(S.T_END + S.END_DIVE, dive(nd(S.T_END + S.END_DIVE, S.T_OUT), -18))
# 7 outro — the band snaps in, mouse lands, word pops, squeak, jump, roar into the lens
add(S.T_OUT, swish(0.35, -24))
add(S.T_OUT + S.O_LAND, land()); add(S.T_OUT + S.O_EYE, pop(-21)); add(S.T_OUT + S.O_WORD, pop(-23))
add(S.T_OUT + S.O_CROUCH - 0.15, squeak())
add(S.T_OUT + S.O_JUMP, boing_up())
add(S.T_OUT + S.O_FACE, squeak(-20))
add(S.T_OUT + S.O_OPEN, roar(nd(S.T_OUT + S.O_OPEN, S.DUR) + 0.1))

# room tone + gentle master
L += np.stack([norm(lp(noise(len(L)), 900), -56)] * 2, 1)
L = L[:t2i(S.DUR_NEW)]
n = t2i(0.3); L[-n:] *= np.linspace(1, 0, n)[:, None]
L = 0.97 * np.tanh(L / 0.97)
wavfile.write(sys.argv[1] if len(sys.argv) > 1 else "sfx_s1.wav", SR, L.astype(np.float32))
# voice on top: effects sit under it (ducked ~7 dB while a word is spoken), no music
if len(sys.argv) > 2:
    _, v = wavfile.read("voice1/voice_timed.wav"); v = v.astype(np.float64)[:len(L)]
    v = np.pad(v, (0, len(L) - len(v)))
    e = np.convolve(np.abs(v), np.ones(t2i(0.12)) / t2i(0.12), mode="same")
    duck = 1 - 0.55 * np.clip(e / 0.03, 0, 1)
    duck = np.convolve(duck, np.ones(t2i(0.08)) / t2i(0.08), mode="same")
    SFX_GAIN = 10 ** (11 / 20)
    M = v[:, None] + L * SFX_GAIN * duck[:, None]
    M = 0.97 * np.tanh(M / 0.97)
    wavfile.write(sys.argv[2], SR, M.astype(np.float32))
print("peak", np.max(np.abs(L)), "dur", len(L) / SR)
