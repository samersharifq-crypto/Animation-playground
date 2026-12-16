"""voice.py - clean Short 6 narration: denoise, warm/deep EQ, remove breaths and everything between phrases.
narration/raw/sceneNN.m4a -> narration/sceneNN.wav (trimmed, mono 48k float, -16 LUFS).
usage: python3 code/voice.py [NN ...]"""
import sys, os, json, subprocess, numpy as np
from scipy.io import wavfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import basira_sound as S, breath as B
SR = 48000
ROOT = os.path.dirname(HERE)
MODEL = os.path.join(HERE, "models", "sh.rnnn")
WARM = ("pan=mono|c0=0.5*c0+0.5*c1,highpass=f=70:p=2,"
        f"arnndn=m={MODEL}:mix=0.8,afftdn=nf=-55:nr=6:tn=1,"
        "lowshelf=f=200:g=3.5:t=q:w=0.8,"          # warmth / chest
        "equalizer=f=450:t=q:w=1.2:g=-1.5,"         # less boxy
        "equalizer=f=3300:t=q:w=1.4:g=-2.5,"        # softer, less harsh
        "highshelf=f=9000:g=-2,deesser=i=0.4:m=0.5:f=0.5,"
        "acompressor=threshold=-21dB:ratio=2.5:attack=12:release=180:makeup=2")
PRE, POST, FADE = 0.05, 0.14, 0.03

def run(cmd): return subprocess.run(cmd, capture_output=True, text=True)

def process(n):
    raw = f"{ROOT}/narration/raw/scene{n}.m4a"
    p = run(["ffmpeg", "-hide_banner", "-i", raw, "-af", WARM + ",loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"])
    m = json.loads(p.stderr[p.stderr.rfind("{"):p.stderr.rfind("}") + 1])
    ln = (f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", raw, "-af", f"{WARM},{ln},aresample={SR}", "-ac", "1", "-f", "f32le", "-"], capture_output=True)
    v = np.frombuffer(r.stdout, np.float32).copy()
    segs = [s for s in S.speech_segments(raw) if s[0] > 0.05]
    # gate: keep phrases only
    g = np.zeros(len(v), np.float32)
    for a, b in segs: g[max(0, int((a - PRE) * SR)):int((b + POST) * SR)] = 1
    # breaths inside phrases (quiet, aperiodic runs): pull down 15 dB
    br, _, _ = B.breaths(B.load(raw))
    inner = [(a, b) for a, b, rel, _ in br if rel < -27]
    for a, b in inner: g[int(a * SR):int(b * SR)] *= 10 ** (-15 / 20)
    k = int(FADE * SR); g = np.convolve(g, np.ones(k) / k, mode="same")
    v = v * g
    a0, b1 = int((segs[0][0] - PRE - 0.02) * SR), int((segs[-1][1] + POST + 0.15) * SR)
    v = v[max(0, a0):b1]
    os.makedirs(f"{ROOT}/narration", exist_ok=True)
    wavfile.write(f"{ROOT}/narration/scene{n}.wav", SR, v.astype(np.float32))
    return len(v) / SR, segs, inner

if __name__ == "__main__":
    ns = sys.argv[1:] or [f"{i:02d}" for i in range(1, 15)]
    for n in ns:
        d, segs, inner = process(n)
        print(n, f"{d:.2f}s", "phrases", len(segs), "breaths-in-phrase", [(round(a, 2), round(b, 2)) for a, b in inner])
