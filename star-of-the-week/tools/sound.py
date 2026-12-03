"""Paper foley for «نجمة الأسبوع للجميع» — no music, only the sounds of the paper world.

Reads the film's cues (.cues.json written by record.js) and synthesises each sound:
rips between scenes, stamps, claps, the clip's tick, cushions, the hard fall, a heartbeat at the end.
usage: python3 sound.py cues.json out.wav total_seconds
"""
import json, sys, wave
import numpy as np

SR = 44100
rng = np.random.default_rng(7)


def env(n, a=0.002, d=0.15):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)


def noise(n):
    return rng.standard_normal(n)


def add(*xs):
    n = max(len(x) for x in xs); out = np.zeros(n)
    for x in xs: out[:len(x)] += x
    return out


def lp(x, k):
    """one-pole low-pass; k in 0..1 (smaller = darker)"""
    y = np.empty_like(x); acc = 0.0
    for i, v in enumerate(x):
        acc += k * (v - acc); y[i] = acc
    return y


def hp(x, k):
    return x - lp(x, k)


def tone(f, n, decay):
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * np.exp(-t / decay)


def rip(dur=0.45):
    n = int(SR * dur); x = noise(n)
    crackle = (rng.random(n) < 0.02) * rng.standard_normal(n) * 3
    shape = np.sin(np.linspace(0, np.pi, n)) ** 0.6
    return hp(x * 0.6 + crackle, 0.25) * shape * 0.5


def stamp():
    n = int(SR * 0.35)
    body = tone(70, n, 0.08) * 1.4 + tone(140, n, 0.04) * 0.5
    slap = hp(noise(n), 0.3) * env(n, 0.0005, 0.012) * 0.9
    return (body + slap) * 0.8


def clap():
    n = int(SR * 0.12)
    return hp(noise(n), 0.35) * env(n, 0.0005, 0.02) * 0.6


def tick():
    n = int(SR * 0.06)
    return (tone(2600, n, 0.008) + tone(1300, n, 0.01) * 0.5 + hp(noise(n), 0.5) * env(n, 0.0002, 0.003)) * 0.45


def clip():
    n = int(SR * 0.08)
    return (tone(900, n, 0.015) * 0.4 + hp(noise(n), 0.4) * env(n, 0.0003, 0.006)) * 0.5


def whoosh(dur=0.4):
    n = int(SR * dur)
    return lp(noise(n), 0.08) * np.sin(np.linspace(0, np.pi, n)) ** 2 * 1.2


def slide():
    n = int(SR * 0.35)
    return hp(lp(noise(n), 0.2), 0.05) * np.sin(np.linspace(0, np.pi, n)) * 0.45


def flip():
    n = int(SR * 0.22)
    flutter = 0.5 + 0.5 * np.sin(np.linspace(0, 40, n))
    return hp(noise(n), 0.2) * flutter * np.sin(np.linspace(0, np.pi, n)) * 0.35


def pop():
    n = int(SR * 0.12)
    f = np.linspace(500, 180, n)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.04) * 0.5


def glint():
    n = int(SR * 0.9)
    out = np.zeros(n)
    for k, f in enumerate([2093, 2637, 3136, 4186]):
        d = int(SR * 0.05 * k)
        out[d:] += tone(f, n - d, 0.25)[: n - d] * 0.12
    return out


def dull():
    n = int(SR * 0.6)
    f = np.linspace(330, 150, n)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.01, 0.22) * 0.35


def thud_soft():
    n = int(SR * 0.35)
    return (lp(noise(n), 0.04) * 3 + tone(90, n, 0.06)) * env(n, 0.004, 0.08) * 0.7


def thud_hard():
    n = int(SR * 0.8)
    return (tone(55, n, 0.18) * 1.6 + tone(110, n, 0.05) + hp(noise(n), 0.3) * env(n, 0.0003, 0.03) * 1.2) * 0.9


def crack():
    n = int(SR * 0.4)
    snaps = (rng.random(n) < 0.004) * rng.standard_normal(n) * 6
    return hp(snaps + noise(n) * 0.2, 0.4) * env(n, 0.001, 0.12) * 0.6


def dust():
    n = int(SR * 1.2)
    return lp(noise(n), 0.05) * np.exp(-np.linspace(0, 4, n)) * 0.9


def cushion():
    n = int(SR * 0.25)
    return lp(noise(n), 0.03) * env(n, 0.006, 0.06) * 2.0


def wrap():
    n = int(SR * 0.5)
    pops = (rng.random(n) < 0.003) * rng.standard_normal(n) * 4
    return hp(pops, 0.5) * 0.5


def heart():
    n = int(SR * 0.5)
    a = tone(50, n, 0.07) * 1.4
    b = np.zeros(n); d = int(SR * 0.16); b[d:] = tone(46, n - d, 0.08)[: n - d]
    return (a + b) * 0.7


def wind(dur=3.0):
    n = int(SR * dur)
    return lp(noise(n), 0.01) * np.sin(np.linspace(0, np.pi, n)) * 1.6


def scribble():
    n = int(SR * 0.22)
    grain = (0.5 + 0.5 * np.sin(np.linspace(0, 60, n))) ** 2
    return hp(noise(n), 0.45) * grain * np.sin(np.linspace(0, np.pi, n)) * 0.18


def fall():
    n = int(SR * 0.7)
    f = np.linspace(1800, 700, n)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.linspace(0, np.pi, n)) * 0.08 + whoosh(0.7) * 0.4


SOUNDS = {
    "rip": rip, "stamp": stamp, "clap": clap, "tick": tick, "clip": clip, "whoosh": whoosh, "slide": slide,
    "flip": flip, "pop": pop, "pin": stamp, "glint": glint, "dull": dull, "confetti": lambda: add(flip() * 1.5, pop()),
    "tape": lambda: slide() * 0.7, "run": lambda: sum(np.pad(thud_soft() * 0.25, (int(SR * 0.13 * i), int(SR * 0.13 * (12 - i))))
                                                        for i in range(12)),
    "ribbon": rip, "flicker": lambda: tick() * 1.3, "scribble": scribble, "yawn": lambda: whoosh(0.8) * 0.5,
    "paper": slide, "thud_soft": thud_soft, "cushion": cushion, "wrap": wrap, "giggle": lambda: pop() * 0.6,
    "yank": lambda: whoosh(0.5) * 1.4, "thud_hard": thud_hard, "crack": crack, "dust": dust, "wind": wind,
    "curtain": lambda: slide() * 1.6, "heart": heart, "fall": fall, "slap": lambda: clap() * 0.7,
}


def main():
    cues = json.load(open(sys.argv[1])); total = float(sys.argv[3])
    out = np.zeros(int(SR * (total + 1)))
    room = lp(noise(len(out)), 0.02) * 0.05                                  # a quiet paper room tone
    out += room
    events = list(cues["sfx"])
    # a rip at every scene change, read from the label times is not enough: use fixed scene starts
    for t in [3.0, 11.0, 14.6, 19.5, 24.6, 28.0, 31.8, 36.0, 39.8, 43.0, 46.5, 50.0, 52.6, total - 0.45]:
        events.append({"t": t, "type": "rip", "v": 0.9})
    for e in events:
        fn = SOUNDS.get(e["type"])
        if not fn: continue
        s = fn() * e.get("v", 1)
        i = int(e["t"] * SR)
        if i >= len(out): continue
        s = s[: len(out) - i]; out[i:i + len(s)] += s
    out = out[: int(SR * total)]
    out /= max(1e-6, np.abs(out).max()) / 0.85
    st = np.stack([out, out * 0.97], axis=1)
    with wave.open(sys.argv[2], "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    main()
