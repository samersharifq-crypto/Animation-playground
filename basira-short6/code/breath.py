"""breath.py - find breaths in a narration recording (aperiodic, low-level, mid-band noise runs)."""
import subprocess, numpy as np
SR = 48000
def load(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    return np.frombuffer(r.stdout, np.float32).copy()

def features(x, hop=0.01, win=0.04):
    H, W = int(hop * SR), int(win * SR)
    F = (len(x) - W) // H
    idx = np.arange(W)[None, :] + H * np.arange(F)[:, None]
    fr = x[idx] * np.hanning(W)
    rms = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
    sp = np.abs(np.fft.rfft(fr, axis=1)) ** 2; f = np.fft.rfftfreq(W, 1 / SR)
    cen = (sp * f).sum(1) / (sp.sum(1) + 1e-12)
    # normalized autocorrelation peak in pitch range 70..400 Hz
    ac = np.fft.irfft(np.abs(np.fft.rfft(fr, 2 * W, axis=1)) ** 2, axis=1)[:, :W]
    lo, hi = SR // 400, SR // 70
    per = ac[:, lo:hi].max(1) / (ac[:, 0] + 1e-12)
    return rms, cen, per, H

def breaths(x, min_len=0.16, rel_hi=-11, rel_lo=-48):
    rms, cen, per, H = features(x)
    ref = np.percentile(rms, 95)
    rel = rms - ref
    cand = (per < 0.42) & (rel < rel_hi) & (rel > rel_lo) & (cen > 600) & (cen < 4800)
    # close 30 ms holes
    out, i, F = [], 0, len(cand)
    c = cand.copy()
    for k in range(1, F - 3):
        if not c[k] and c[k - 1] and (c[k + 1] or c[k + 2] or c[k + 3]): c[k] = True
    while i < F:
        if c[i]:
            j = i
            while j < F and c[j]: j += 1
            if (j - i) * H / SR >= min_len:
                out.append((i * H / SR, j * H / SR + 0.03, float(np.median(rel[i:j])), float(np.median(cen[i:j]))))
            i = j
        else: i += 1
    return out, rel, per
