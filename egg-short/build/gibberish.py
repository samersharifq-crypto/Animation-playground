"""Made-up egg voices, synthesised (no recordings): small, high, silly creatures that talk in
nonsense syllables, giggle, go "oooh" at the glow and "wheee!" as they leap.

    import gibberish
    clip = gibberish.say('laugh', voice='egg_a', dur=0.6, seed=3)    # float mono, SR 44100

kinds: chat (nonsense talk), laugh (he-he-ha), ooh (wonder: the hearts), wee (the leap),
huh (puzzled, rising: "eh?"). voices: egg_a, egg_b, egg_c (three pitches), chorus (all three).

How: a buzzy glottal source (harmonics of a wobbling pitch) shaped by vowel formants,
syllable by syllable (FFT filtering), with consonants as clicks, bursts and nasal hums.
Formants are set higher than a grown-up's, for a small body.
"""
import numpy as np

SR = 44100
VOWELS = {   # F1, F2, F3 (Hz), small-creature scale
    'a': (950, 1550, 3100), 'e': (620, 2300, 3300), 'i': (380, 2900, 3700),
    'o': (620, 1050, 3000), 'u': (420, 950, 2800), 'ee': (330, 3000, 3800)}
VOICES = {'egg_a': 430, 'egg_b': 520, 'egg_c': 360}


def _source(f0, rng):
    """band-limited buzz on the pitch curve f0 (Hz per sample)."""
    ph = 2 * np.pi * np.cumsum(f0) / SR
    out = np.zeros(len(f0))
    for k in range(1, 40):
        amp = 1 / k ** 1.45 * (k * f0 < 8000)
        out += amp * np.sin(k * ph)
    out += 0.04 * rng.standard_normal(len(f0))   # a little breath
    return out


def _formant(x, vowel, nasal=False):
    F = np.fft.rfftfreq(len(x), 1 / SR); X = np.fft.rfft(x)
    env = np.full(len(F), 0.02)
    for f, g, bw in zip(VOWELS[vowel], (1.0, 0.7, 0.35), (110, 140, 220)):
        env += g / (1 + ((F - f) / bw) ** 2)
    if nasal: env *= 1 / (1 + (F / 600) ** 2) * 2 + 0.05
    return np.fft.irfft(X * env, len(x))


def _syllable(cons, vowel, f0a, f0b, dur, rng, vib=6.0):
    n = int(dur * SR); t = np.arange(n) / SR
    f0 = np.linspace(f0a, f0b, n) * (1 + 0.025 * np.sin(2 * np.pi * vib * t)) * (1 + 0.006 * rng.standard_normal(n).cumsum() / np.sqrt(np.arange(1, n + 1)))
    v = _formant(_source(f0, rng), vowel)
    env = np.minimum(1, t / 0.012) * np.minimum(1, (dur - t) / 0.035).clip(0)
    v *= env
    if cons in 'bp':     # lips: a short gap, then a puff
        g = int(0.018 * SR); v[:g] *= np.linspace(0, 1, g) ** 3
        b = int(0.008 * SR); v[g:g + b] += 0.4 * rng.standard_normal(b) * np.hanning(b)
    elif cons in 'tk':   # a click of noise up high
        b = int(0.015 * SR); nz = rng.standard_normal(b); nz -= np.convolve(nz, np.ones(6) / 6, 'same')
        v = np.concatenate([nz * np.hanning(b) * 0.5, v])
    elif cons in 'mn':   # a short nasal hum first
        m = int(0.05 * SR); hum = _formant(_source(np.full(m, f0a), rng), 'u', nasal=True) * np.hanning(m)
        v = np.concatenate([hum * 0.8, v])
    elif cons == 'h':    # breathy onset (giggles)
        b = int(0.03 * SR); nz = rng.standard_normal(b); v = np.concatenate([_formant(nz, vowel) * np.hanning(b) * 0.6, v])
    elif cons == 'w':    # glide in from u
        m = int(0.06 * SR); v[:m] = v[:m] * np.linspace(0.3, 1, m)
    return v / (np.abs(v).max() + 1e-9)


def _join(parts, gaps):
    out = []
    for p, g in zip(parts, gaps):
        out += [p, np.zeros(int(max(0, g) * SR))]
    return np.concatenate(out) if out else np.zeros(1)


def _voice(kind, f0, dur, rng):
    if kind == 'chat':
        cons, vows = 'bnpmtkl', ['a', 'e', 'i', 'o', 'u', 'a', 'o']
        parts, gaps, t = [], [], 0
        while t < dur:
            d = rng.uniform(0.07, 0.15); up = rng.uniform(0.85, 1.35)
            parts.append(_syllable(rng.choice(list(cons)), rng.choice(vows), f0 * up, f0 * up * rng.uniform(0.85, 1.2), d, rng))
            g = rng.choice([0.0, 0.0, 0.02, 0.1]); gaps.append(g); t += d + g
        return _join(parts, gaps)
    if kind == 'laugh':
        parts, gaps, t, i = [], [], 0, 0
        while t < dur:
            d = 0.075; k = 1.35 - 0.4 * min(1, t / max(dur, 0.2))   # high giggles sinking
            parts.append(_syllable('h', 'ee' if i % 3 else 'e', f0 * k * 1.05, f0 * k * 0.95, d, rng, vib=9)); gaps.append(0.03)
            t += d + 0.03; i += 1
        return _join(parts, gaps)
    if kind == 'ooh':
        return np.concatenate([
            _syllable('w', 'u', f0 * 0.95, f0 * 1.3, dur * 0.45, rng, vib=5), _syllable('', 'o', f0 * 1.3, f0 * 1.05, dur * 0.55, rng, vib=5)])
    if kind == 'wee':
        return np.concatenate([_syllable('w', 'ee', f0 * 1.1, f0 * 1.9, dur * 0.6, rng, vib=7), _syllable('', 'ee', f0 * 1.9, f0 * 1.3, dur * 0.4, rng, vib=7)])
    if kind == 'huh':
        return np.concatenate([_syllable('h', 'e', f0 * 0.95, f0 * 0.9, 0.08, rng), _syllable('', 'e', f0 * 0.9, f0 * 1.5, dur - 0.08, rng)])
    raise ValueError(kind)


def say(kind, voice='egg_a', dur=0.5, seed=0):
    rng = np.random.default_rng(seed)
    names = list(VOICES) if voice == 'chorus' else [voice]
    out = None
    for j, nm in enumerate(names):
        x = _voice(kind, VOICES.get(nm, 430) * rng.uniform(0.97, 1.03), dur, rng)
        if out is None: out = x
        else:   # the chorus: each voice a little late
            k = int(rng.uniform(0.02, 0.08) * SR); x = np.concatenate([np.zeros(k), x])
            m = max(len(out), len(x)); out = np.pad(out, (0, m - len(out))) + np.pad(x, (0, m - len(x)))
    out = out[:int((dur + 0.15) * SR)]
    f = min(len(out) // 4, int(0.02 * SR)); out[-f:] *= np.linspace(1, 0, f)
    return out / (np.abs(out).max() + 1e-9)


if __name__ == '__main__':   # a test reel: build/out/gibberish_test.wav
    import os, wave
    seq = [('chat', 'egg_a', 1.2), ('chat', 'egg_b', 1.0), ('huh', 'egg_c', 0.4), ('ooh', 'egg_b', 0.7),
           ('wee', 'egg_a', 0.7), ('laugh', 'egg_c', 0.8), ('laugh', 'chorus', 0.8)]
    x = np.concatenate([np.concatenate([say(k, v, d, i), np.zeros(int(0.3 * SR))]) for i, (k, v, d) in enumerate(seq)])
    p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'build', 'out', 'gibberish_test.wav')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with wave.open(p, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 0.8 * 32767).astype(np.int16).tobytes())
    print(p)
