"""Sound for one assembled scene, placed on the move timings that assemble.py wrote.
No narration and no score: wind, the muffled music from below the edge, clay foley,
gibberish egg voices (the pitched-up recordings in egg-voice-tests/) and the hero's heart.

    python3 build/scene_sound.py scenes/scene1.json
"""
import json, os, subprocess, sys, wave
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gibberish

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
VOICES = os.path.join(os.path.dirname(ROOT), 'egg-voice-tests')
SR = 44100


def lp(x, fc, passes=2):
    for _ in range(passes):
        k = max(1, int(SR / fc / 2)); x = np.convolve(x, np.ones(k) / k, 'same')
    return x


def load_voice(name):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(VOICES, name + '.m4a'),
                          '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def main(cfg_path):
    cfg = json.load(open(cfg_path))
    name = cfg.get('name', os.path.splitext(os.path.basename(cfg_path))[0])
    snd = cfg.get('sound', {})
    out_dir = os.path.join(ROOT, 'build', 'out', name)
    tm = json.load(open(os.path.join(out_dir, 'timing.json')))
    at = {m['move']: m['start'] for m in tm['moves']}
    end = {m['move']: m['end'] for m in tm['moves']}
    DUR = tm['duration'] + 0.4
    n = int(SR * DUR); t = np.arange(n) / SR
    rng = np.random.default_rng(5)
    L = np.zeros(n); R = np.zeros(n)

    def place(sig, when, gain, pan=0.0):
        k = int(when * SR)
        if k >= n: return
        e = min(n, k + len(sig)); s = sig[:e - k] * gain
        L[k:e] += s * np.sqrt(0.5 * (1 - pan)); R[k:e] += s * np.sqrt(0.5 * (1 + pan))

    # wind on the clifftop
    w = lp(rng.standard_normal(n), 300) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.13 * t))
    w2 = lp(rng.standard_normal(n), 300) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t + 1))
    wk = snd.get('wind', {'0': 1.0})   # wind loudness by move (scene 9: the space opens up)
    wk = sorted((at[int(k)], v) for k, v in wk.items() if int(k) in at)
    wv = lp(np.interp(t, [x for x, _ in wk], [v for _, v in wk]), 3, 1)
    L += 0.05 * wv * w / np.abs(w).max(); R += 0.05 * wv * w2 / np.abs(w2).max()

    # muffled party music from below the edge (never seen), right of frame
    bpm = 104; beat = 60 / bpm
    prog = [(55.0, [220, 277.2, 329.6]), (46.25, [185, 220, 277.2]), (36.7, [146.8, 185, 220]), (41.2, [164.8, 207.7, 246.9])]
    mus = np.zeros(n)
    for i in range(int(DUR / beat) + 1):
        k0 = int(i * beat * SR); k1 = min(n, k0 + int(beat * SR))
        if k0 >= n: break
        root, ch = prog[(i // 4) % 4]; tt = np.arange(k1 - k0) / SR
        mus[k0:k1] += (0.9 * np.sin(2 * np.pi * (50 + 60 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 9)
                       + 0.6 * np.sin(2 * np.pi * root * tt) * np.exp(-tt * 3)
                       + 0.3 * np.sign(np.sin(2 * np.pi * ch[i % 3] * 2 * tt)) * np.exp(-tt * 6)
                       + 0.15 * sum(np.sin(2 * np.pi * f * tt) for f in ch))
    mus = lp(mus, 420, 3); mus /= np.abs(mus).max()
    mk = sorted((at[int(k)], v) for k, v in snd.get('music', {'0': 0.12}).items() if int(k) in at)
    mvol = np.interp(t, [x for x, _ in mk], [v for _, v in mk])
    mvol = lp(mvol, 4, 1)  # no zipper
    if snd.get('music_cut') in at:   # the music stops dead on this move (scene 6: she closes her eyes)
        k = int((at[snd['music_cut']] + snd.get('music_cut_at', 0.0)) * SR); fk = int(0.03 * SR)
        mvol[k:k + fk] *= np.linspace(1, 0, len(mvol[k:k + fk])); mvol[k + fk:] = 0
    if not snd.get('music_on', False): mvol[:] = 0   # the film has no music now (the owner's call): set music_on to bring it back
    L += mus * mvol * 0.75; R += mus * mvol * 1.1

    # whispering: two eggs lean together, short gibberish bursts, breathy and quiet
    whisper = [m for m in snd.get('whisper', []) if m in at]
    if whisper:
        va, vb = load_voice('egg_b'), load_voice('egg_c')
        for i, m in enumerate(whisper):
            src = va if i % 2 == 0 else vb
            span = end[m] - at[m] + 0.25
            s0 = int(rng.uniform(0, max(1, len(src) - span * SR)))
            clip = src[s0:s0 + int(span * SR)]
            clip = clip - lp(clip, 900, 1)                      # thin it out
            clip = 0.6 * clip + 0.4 * lp(rng.standard_normal(len(clip)), 4000, 1) * np.abs(lp(clip, 30, 1)) * 8  # breath
            env = np.sin(np.pi * np.linspace(0, 1, len(clip))) ** 0.6
            place(clip * env / (np.abs(clip).max() + 1e-6), at[m] + 0.04, 0.16, pan=0.25)

    # laughing: gibberish laugh bursts on the laugh moves; each one comes back from below the
    # edge as an echo (later, darker, quieter, from the right where the drop is)
    ec = snd.get('echo', {})
    echo_on = snd.get('echo_on', False)   # no echoes in the film now (the owner's call): set echo_on to bring them back
    for j, lg in enumerate(snd.get('laugh', [])):
        m = lg['move']
        if m not in at: continue
        span = lg.get('len', end[m] - at[m] + 0.2)
        if lg.get('recorded'):   # the old way: the owner's own voice, pitched up (egg-voice-tests/)
            src = load_voice(lg.get('voice', 'egg_a'))
            k0 = int(lg.get('from', 0.1) * SR); clip = src[k0:k0 + int(span * SR)].copy()
            if lg.get('ha', True):   # chop it into ha-ha-ha pulses
                tt = np.arange(len(clip)) / SR
                clip *= 0.35 + 0.65 * np.clip(np.sin(2 * np.pi * lg.get('rate', 6.5) * tt), 0, 1) ** 0.7
        else:   # made-up creature giggles (build/gibberish.py)
            clip = gibberish.say('laugh', lg.get('voice', 'egg_a'), span, seed=100 + j)
        fl = min(len(clip) // 4, int(0.06 * SR)); clip[:fl] *= np.linspace(0, 1, fl); clip[-fl:] *= np.linspace(1, 0, fl)
        clip /= np.abs(clip).max() + 1e-6
        g, pan = lg.get('gain', 0.3), lg.get('pan', 0.0)
        place(clip, at[m] + lg.get('at', 0.03), g, pan)
        if echo_on and ec.get('on', True):
            e = clip
            for i in range(ec.get('taps', 4)):
                e = lp(e, ec.get('lp', 900) / (1 + 0.4 * i), 1)
                place(e, at[m] + lg.get('at', 0.03) + ec.get('delay', 0.34) * (i + 1),
                      g * ec.get('decay', 0.42) ** (i + 1), ec.get('pan', 0.7))

    # made-up egg talk (build/gibberish.py): {"move", "say": chat|ooh|wee|huh|laugh, "voice", "len",
    # "gain", "pan", "at", "echo": true = comes back from below like the laughs}
    for j, tk in enumerate(snd.get('talk', [])):
        m = tk['move']
        if m not in at: continue
        clip = gibberish.say(tk['say'], tk.get('voice', 'egg_a'), tk.get('len', 0.5), seed=200 + j)
        g, pan, w0 = tk.get('gain', 0.22), tk.get('pan', 0.0), at[m] + tk.get('at', 0.03)
        place(clip, w0, g, pan)
        if echo_on and tk.get('echo'):
            e = clip
            for i in range(ec.get('taps', 3)):
                e = lp(e, ec.get('lp', 900) / (1 + 0.4 * i), 1)
                place(e, w0 + ec.get('delay', 0.34) * (i + 1), g * ec.get('decay', 0.42) ** (i + 1), ec.get('pan', 0.7))

    # clay: soft pat on each foot put down, small squelch on each lift
    def pat(pitch):
        Ln = int(0.09 * SR); tt = np.arange(Ln) / SR
        s = np.sin(2 * np.pi * pitch * tt) * np.exp(-tt * 55) + 0.5 * lp(rng.standard_normal(Ln), 900) * np.exp(-tt * 70)
        return s / np.abs(s).max()
    def squelch():
        Ln = int(0.07 * SR); tt = np.arange(Ln) / SR
        s = np.sin(2 * np.pi * (260 - 1400 * tt) * tt) * np.exp(-tt * 45) * 0.6 + 0.3 * lp(rng.standard_normal(Ln), 1500) * np.exp(-tt * 60)
        return s / np.abs(s).max()
    for m in snd.get('steps', []):
        if m in at: place(pat(140 + 10 * rng.standard_normal()), at[m], 0.32, pan=snd.get('steps_pan', 0.45))
    for m in snd.get('lift', []):
        if m in at: place(squelch(), at[m], 0.14, pan=0.45)

    # blink: a tiny wet clay tick on close and open
    for m in snd.get('blink', []):
        if m in at:
            Ln = int(0.03 * SR); tt = np.arange(Ln) / SR
            place(np.sin(2 * np.pi * 900 * tt) * np.exp(-tt * 180), at[m], 0.08, pan=snd.get('blink_pan', -0.6))

    # scene 7, the hatching. crack: dry eggshell ticks (a short burst of clicks) on these moves;
    # rattle: the shell trembles on the grass; hum: a warm low swell with the light (keys by move);
    # chirp: the new bird's small voice
    for j, m in enumerate(snd.get('crack', [])):
        if m not in at: continue
        for i in range(int(rng.integers(3, 6))):
            Ln = int(0.012 * SR); tt = np.arange(Ln) / SR
            c = rng.standard_normal(Ln) * np.exp(-tt * 600)
            c = c - lp(c, 1800, 1)
            place(c / (np.abs(c).max() + 1e-6), at[m] + 0.02 + i * rng.uniform(0.025, 0.07), 0.22 * rng.uniform(0.6, 1), pan=-0.5)
    for m in snd.get('rattle', []):
        if m not in at: continue
        span = end[m] - at[m]; Ln = int(span * SR); tt = np.arange(Ln) / SR
        r = lp(rng.standard_normal(Ln), 2500, 1) * (np.sin(2 * np.pi * 14 * tt) > 0.3) * np.sin(np.pi * tt / span)
        place(r / (np.abs(r).max() + 1e-6), at[m], 0.09, pan=-0.5)
    if snd.get('hum'):
        hk = sorted((at[int(k)], v) for k, v in snd['hum'].items() if int(k) in at)
        hv = lp(np.interp(t, [x for x, _ in hk], [v for _, v in hk]), 3, 1)
        hm = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(130.8, 1, 0), (196, 0.6, 1), (261.6, 0.35, 2), (329.6, 0.2, 3)])
        hm *= 1 + 0.15 * np.sin(2 * np.pi * 0.6 * t)
        hm /= np.abs(hm).max()
        L += hm * hv * 0.9; R += hm * hv * 0.9
    for m in snd.get('chirp', []):
        if m not in at: continue
        for i in range(2 if m == snd['chirp'][-1] else 1):
            Ln = int(0.09 * SR); tt = np.arange(Ln) / SR
            f = 2600 + 1500 * np.sin(np.pi * tt / 0.09)
            ch = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / 0.09) ** 2
            place(ch, at[m] + 0.15 + i * 0.16, 0.12, pan=-0.45)

    # flap: soft clay-feather whooshes, one every `flap_rate` s through each listed move, fading as it rises
    for j, m in enumerate(snd.get('flap', [])):
        if m not in at: continue
        x = at[m]; rate = snd.get('flap_rate', 0.14)
        while x < end[m]:
            Ln = int(0.11 * SR); tt = np.arange(Ln) / SR
            w_ = lp(rng.standard_normal(Ln), 1200, 1) * np.sin(np.pi * tt / 0.11) ** 2
            place(w_ / (np.abs(w_).max() + 1e-6), x, 0.2 * snd.get('flap_fade', 0.8) ** j, pan=max(-0.6, 0.3 - 0.1 * j))
            x += rate

    # scene 9: the bird's sad call, a small falling 'pee-oo', and its echo back off the heap
    for m in snd.get('chirp_sad', []):
        if m not in at: continue
        Ln = int(0.32 * SR); tt = np.arange(Ln) / SR
        f = 2300 - 900 * (tt / 0.32) ** 0.8 + 60 * np.sin(2 * np.pi * 9 * tt)
        ch = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / 0.32) ** 1.5
        ch *= 0.6 + 0.4 * (tt < 0.1)   # two notes: a little dip between
        place(ch, at[m] + 0.05, 0.1, pan=0.1)
        e = ch
        for i in range(3 if echo_on else 0):
            e = lp(e, 2500 / (1 + 0.5 * i), 1)
            place(e, at[m] + 0.05 + 0.42 * (i + 1), 0.1 * 0.4 ** (i + 1), pan=-0.3 + 0.3 * i)

    # scene 8: the word on the bird's flight ("word" {"move", "at", "settle", "gain"}): a soft rising
    # breath up to the moment the letters settle, a warm low clay thump and a bright clean shimmer (no echo)
    wd = snd.get('word')
    if wd and wd['move'] in at:
        t0 = at[wd['move']] + wd.get('at', 0.0); rise = wd.get('settle', 0.55); g = wd.get('gain', 0.25)
        Ln = int(rise * SR); tt = np.arange(Ln) / SR; u = tt / rise
        nz = rng.standard_normal(Ln)
        r = (lp(nz, 900 + 3500 * u[-1], 1) - lp(nz, 300, 1)) * u ** 2.2
        r += 0.5 * np.sin(2 * np.pi * np.cumsum(220 + 440 * u ** 1.5) / SR) * u ** 3
        place(r / (np.abs(r).max() + 1e-6), t0, g * 0.6, pan=0.2)
        Ln = int(0.35 * SR); tt = np.arange(Ln) / SR
        th = np.sin(2 * np.pi * (70 + 50 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 14)
        th += 0.4 * lp(rng.standard_normal(Ln), 700, 1) * np.exp(-tt * 40)
        place(th / np.abs(th).max(), t0 + rise, g, pan=0.0)
        Ln = int(1.6 * SR); tt = np.arange(Ln) / SR
        sh = sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-tt * d) for f, a, d in
                 [(523.3, 1, 2.2), (784, 0.7, 2.8), (1046.5, 0.5, 3.4), (1568, 0.3, 4.5), (2093, 0.2, 6)])
        sh *= np.minimum(1, tt / 0.01)
        place(sh / np.abs(sh).max(), t0 + rise + 0.01, g * 0.35, pan=0.15)

    # the hero's heart: starts when she gets worried, slow and soft
    hb = snd.get('worry_heartbeat_from')
    if hb in at:
        def thump(g):
            Ln = int(0.16 * SR); tt = np.arange(Ln) / SR
            return np.sin(2 * np.pi * (48 + 25 * np.exp(-tt * 25)) * tt) * np.exp(-tt * 22) * g
        # heart_period [first, fastest, quicker by each beat]: scene 5 starts where 4 left off and races
        p0, pmin, dp = snd.get('heart_period', [0.9, 0.72, 0.03])
        # heart_calm {"from": move, "period": slowest, "by": slower by each beat, "gain": softest}: she settles
        hc = snd.get("heart_calm", {}); calm = at.get(hc.get("from"), 1e9); g = snd.get("heart_gain", 1.0)   # heart_gain: how loud it starts (scene 7 picks up her calm heart)
        x = at[hb]; period = p0
        stop = at.get(snd.get('heart_stop'), 1e9)   # scene 7: her heart stops as the shell opens
        while x < min(DUR - 0.3, stop):
            place(thump(1.0), x, 0.42 * g, pan=-0.5); place(thump(0.6), x + min(0.17, period * 0.3), 0.42 * g, pan=-0.5)
            x += period
            if x < calm: period = max(pmin, period - dp)
            else: period = min(hc.get('period', 1.1), period + hc.get('by', 0.05)); g = max(hc.get('gain', 0.5), g - 0.06)

    st = np.stack([L, R], 1)
    fade = np.ones(n); fl = int(0.25 * SR); fade[-fl:] = np.linspace(1, 0, fl); fade[:int(0.05 * SR)] = np.linspace(0, 1, int(0.05 * SR))
    st = np.tanh(st * 1.3) * 0.85 * fade[:, None]
    wav = os.path.join(out_dir, 'sound.wav')
    with wave.open(wav, 'wb') as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((st * 32767).astype(np.int16).tobytes())

    final = os.path.join(ROOT, 'renders', f'{name}.mp4')
    os.makedirs(os.path.dirname(final), exist_ok=True)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', os.path.join(out_dir, 'silent.mp4'), '-i', wav,
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', final], check=True)
    print('->', final)


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'scenes', 'scene1.json'))
