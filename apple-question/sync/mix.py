"""Sound for the synced Short: Samer's voice (proj/voice/voice_full.wav) + synthesized paper foley, no music.
Run from apple-question/ after sync/voice.py:  python3 sync/mix.py  -> proj/voice/mix_full.wav (about -16 LUFS)"""
import sys, os, subprocess, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import numpy as np
from scipy.io import wavfile
import basira_sound as S
import render_sync as R

def thud(db=-24):
    n = S.t2i(0.25); return S.norm(S.lownoise(n, 180, 3) * S.env(n, .003, .25, 7) + S.bandnoise(n, 800, 3000) * S.env(n, .001, .04, 9) * .3, db)
def ting(db=-30):
    n = S.t2i(0.7); tt = np.arange(n) / S.SR
    return S.norm(np.sin(2 * np.pi * 1568 * tt) * np.exp(-tt * 7) + .4 * np.sin(2 * np.pi * 2349 * tt) * np.exp(-tt * 9), db)

N = R.DUR
_, voice = wavfile.read("proj/voice/voice_full.wav"); voice = voice.astype(np.float32)
v = np.zeros(S.t2i(N), np.float32); v[:min(len(v), len(voice))] = voice[:len(v)]
sfx = np.zeros_like(v)
venv = np.convolve(np.abs(v), np.ones(S.t2i(.15)) / S.t2i(.15), mode="same")
def add(t, x, duck=False):
    i = S.t2i(max(0, t)); j = min(len(sfx), i + len(x)); x = x[:j - i]
    if duck: x = x * (1 - 0.7 * np.clip(venv[i:j] / 0.05, 0, 1))
    sfx[i:j] += x

add(0, S.room(N))
# torn-paper changes: every torn shot and every join between parts
for p in R.ANCHORS:
    m = R.mod(p)
    for i, (t0, _, rip) in enumerate(m.SHOTS):
        if (rip and i > 0) or (i == 0 and p > 1): add(R.new(p, t0) - 0.03, S.tear(), duck=True)
# titles: a pop as each one lands (global times of the words that name them)
for t in [0.8, 9.78, 11.69, 13.26, 15.23, 16.42, 22.84, 27.94, 31.48, 33.15, 37.85, 39.75, 43.45, 51.79, 54.19,
          60.55, 65.7, R.new(6, 6.4), R.new(6, 6.4) + 0.2]:
    add(t - 0.08, S.pop())
for i in range(4): add(R.new(6, 5.4 + 0.12 + 0.16 * i), S.tick())          # the quote, line by line
add(R.new(4, 7.6), S.whoosh(0.35, -31))                                        # the tag flips to «؟»
add(R.new(6, 0.35), S.whoosh(0.35, -31))
# the apple
add(R.new(1, 4.9 + 0.35), S.tear(0.3) * 0.6, duck=True)                       # torn off the branch
for k in range(3): add(R.new(1, 4.9 + 0.35 + 0.2 * k + 0.15), thud(-27 - 2 * k), duck=True)
add(R.new(4, 0.0), S.whoosh(0.8, -30), duck=True)                              # falls through the parchment
add(R.new(4, 5.5 + 2 / 12), thud(-25), duck=True); add(R.new(4, 5.5 + 0.2), S.shuffle(-29), duck=True)
add(R.new(6, 0.9 + 0.85), S.whoosh(0.7, -28), duck=True)                       # out of the tunnel
add(R.new(6, 2.1 + 0.25), thud(-25), duck=True)                                # onto the desk
# ending: the logo, the dot trembles, turns into the apple and falls
add(R.new(6, 7.9), S.drone(N - R.new(6, 7.9), -33))
for k in range(3): add(R.new(6, 8.4 + 0.3 + k * 0.04), S.tick(-36))
add(R.new(6, 8.4 + 0.42), ting(-29))
add(R.new(6, 8.4 + 0.67), S.whoosh(0.5, -28))

m = v + sfx
n = S.t2i(0.6); m[-n:] *= np.linspace(1, 0, n)
m = 0.95 * np.tanh(m / 0.95)
wavfile.write("proj/voice/mix_raw.wav", S.SR, m.astype(np.float32))
p = subprocess.run(["ffmpeg", "-hide_banner", "-i", "proj/voice/mix_raw.wav", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json",
                    "-f", "null", "-"], capture_output=True, text=True)
q = json.loads(p.stderr[p.stderr.rfind("{"):p.stderr.rfind("}") + 1])
ln = (f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={q['input_i']}:measured_TP={q['input_tp']}:measured_LRA={q['input_lra']}:"
      f"measured_thresh={q['input_thresh']}:offset={q['target_offset']}:linear=true")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "proj/voice/mix_raw.wav", "-af", ln + ",aresample=48000",
                "-c:a", "pcm_s16le", "proj/voice/mix_full.wav"], check=True)
print("mix", round(len(m) / S.SR, 2), "s, input", q["input_i"], "LUFS")
