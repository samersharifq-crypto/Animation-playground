"""Narration for the whole Short, from Samer's six recordings (voice/rec1..6.m4a, one per part t1..t6).
Run from apple-question/:  python3 sync/voice.py      -> proj/voice/voice_full.wav + proj/voice/timing.json
Each recording has repeated takes; TAKES below keeps one take of every phrase (the last full take where he
repeated, see notes), drops the rest and the breaths between them, and closes the gaps to hard silence."""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import numpy as np
from scipy.io import wavfile
import basira_sound as S

V0 = 0.8                                  # the voice starts after the silent hook
# (recording, start, end, silence after) in recording seconds; phrases follow the script t1..t6
TAKES = {
    1: [(2.09, 5.37, .25),                # صيفُ ألفٍ وستمائةٍ وستةٍ وستين
        (5.77, 7.76, .15),                # شابٌّ هاربٌ من الطاعون
        (11.34, 13.80, .25),              # يجلسُ تحتَ شجرةِ تفاح  (2nd take; the 1st at 7.8 s dropped)
        (13.97, 15.48, .15),              # تسقطُ تفاحةٌ…
        (15.56, 16.29, .12),              # فيسأل:
        (16.48, 18.65, .45)],             # لماذا تسقطُ إلى الأسفل… دائمًا؟
    2: [(28.72, 35.01, .25),              # وجدَ إسحاقُ نيوتن الجوابَ: الجاذبية. قوةٌ تشدّ التفاحة… والقمر… والكواكب  (3rd take)
        (35.17, 37.90, .45)],             # وصدّقه العالمُ أكثرَ من مئتي عام  (3rd take)
    3: [(3.14, 8.26, .25),                # لكنّ نيوتن نفسَه… كتبَ أنه لم يستطع بعدُ أن يعرفَ سببَ الجاذبية
        (8.81, 10.04, .15),               # عرفَ ماذا تفعل…
        (10.30, 11.68, .45)],             # ولم يعرف ما هي
    4: [(1.98, 11.03, .25),               # وفي ١٩٠٧، موظفٌ صغير… اسمه أينشتاين، حوّل الجوابَ إلى سؤال: وما الجاذبيةُ أصلًا؟
        (11.51, 14.95, .2),               # فخطرت له ما سمّاه… أسعدَ فكرةٍ في حياته:
        (15.18, 17.37, .45)],             # من يسقط… لا يشعر بوزنه
    5: [(2.06, 3.23, .12),                # ومن هذا السؤال…
        (3.34, 4.67, .12),                # وُلد جوابٌ جديد:
        (4.73, 7.33, .2),                 # الجاذبيةُ ليست قوةً تشدّ…
        (7.82, 11.11, .45)],              # بل انحناءٌ في نسيجِ المكانِ والزمان
    6: [(31.75, 38.65, .12),              # واليوم… صار جوابُ أينشتاين نفسُه سؤالًا جديدًا. فعندما نسأل… هل نكتفي بالإجابة؟  (4th take)
        (38.79, 40.95, 0.0)],             # أم نحوّلُ الإجابةَ… إلى سؤال؟  (4th take)
}

def breath_mask(x, a):
    """1 where the voice is kept, 0 on breaths: quiet, unvoiced, hissy runs of 0.18 s or more."""
    import librosa
    y = librosa.resample(x, orig_sr=S.SR, target_sr=16000); HOP = 160
    rms = librosa.feature.rms(y=y, frame_length=640, hop_length=HOP)[0]; db = 20 * np.log10(rms + 1e-9)
    _, vf, _ = librosa.pyin(y, fmin=70, fmax=400, sr=16000, frame_length=1024, hop_length=HOP)
    cen = librosa.feature.spectral_centroid(y=y, sr=16000, n_fft=640, hop_length=HOP)[0]
    n = min(len(db), len(vf), len(cen)); peak = np.percentile(db[:n], 99)
    cand = (~vf[:n]) & (db[:n] < peak - 18) & (db[:n] > peak - 50) & (cen[:n] > 1500)
    m = np.ones(len(x)); k = 0; cut = []
    while k < n:
        if cand[k]:
            j = k
            while j < n and cand[j]: j += 1
            if (j - k) * HOP / 16000 >= 0.18:
                s0, s1 = int(k * HOP / 16000 * S.SR), int(j * HOP / 16000 * S.SR); m[s0:s1] = 0
                cut.append((round(a + k * HOP / 16000, 2), round(a + j * HOP / 16000, 2)))
            k = j
        else: k += 1
    f = int(0.03 * S.SR); m = np.convolve(m, np.ones(f) / f, mode="same")
    return m, cut

def build(out="proj/voice/voice_full.wav", tj="proj/voice/timing.json"):
    pieces, cur, timing = [], V0, {}
    for p in range(1, 7):
        sr, v = wavfile.read(f"proj/voice/v{p}.wav"); v = v.astype(np.float32)
        timing[p] = []
        for a, b, gap in TAKES[p]:
            pre, post = 0.05, 0.12
            x = v[int((a - pre) * sr):int((b + post) * sr)].copy()
            m, cut = breath_mask(x, a - pre); x *= m[:len(x)]
            fi, fo = int(0.02 * sr), int(0.06 * sr)
            x[:fi] *= np.linspace(0, 1, fi); x[-fo:] *= np.linspace(1, 0, fo)
            pieces.append((cur - pre, x))
            timing[p].append(dict(rec_a=a, rec_b=b, at=round(cur, 3), end=round(cur + b - a, 3), breaths=cut))
            if cut: print("part", p, "breath cut", cut)
            cur += (b - a) + gap
    total = cur + 0.3
    out_a = np.zeros(int(total * S.SR), np.float32)
    for t, x in pieces:
        i = int(t * S.SR); out_a[i:i + len(x)] += x[:len(out_a) - i]
    wavfile.write(out, S.SR, out_a)
    json.dump(dict(v0=V0, voice_end=round(cur, 3), parts=timing), open(tj, "w"), indent=1, ensure_ascii=False)
    print("voice ends at", round(cur, 2), "s")

if __name__ == "__main__":
    build()
