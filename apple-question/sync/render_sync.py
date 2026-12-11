"""The whole Short re-timed to Samer's narration (sync/voice.py -> proj/voice/voice_full.wav).
Run from apple-question/:  python3 sync/render_sync.py 0 300      (render global frames to proj/frames_sync/)
                           python3 sync/render_sync.py encode out.mp4 [mix.wav]
Every part keeps its own drawing code; ANCHORS map each part's local time (old seconds) to the narration's
global time, piecewise-linear, so each shot starts and each title lands on the word that names it."""
import sys, os, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import numpy as np
from PIL import Image
import basira_engine as E
from p23 import FPS, H, W, vignette

OUT = os.path.join("proj", "frames_sync"); os.makedirs(OUT, exist_ok=True)
TEAR = 0.25
# (old local s, global s). Comments name the word in the narration each anchor sits on.
ANCHORS = {
    1: [(0, 0), (1.0, 0.7), (1.1, 0.8),          # «صيفُ ١٦٦٦» with «صيف»
        (2.0, 4.2), (3.8, 6.35),                  # شابٌّ هارب… / يجلس تحت شجرة تفاح
        (4.9, 9.1), (5.25, 9.78),                 # «تفاحة»
        (5.9, 10.75), (6.8, 11.2), (7.5, 11.6),   # فيسأل… / لماذا
        (7.58, 11.69), (7.95, 13.26), (8.6, 14.15)],  # «دائمًا؟»
    2: [(0, 14.15), (0.15, 15.23),                # «نيوتن»
        (1.2, 15.8), (2.0, 16.3), (2.15, 16.42),  # الجواب: «الجاذبية»
        (3.2, 17.35), (4.2, 18.9), (5.2, 19.6),   # قوة تشد / والقمر / والكواكب
        (6.2, 20.8), (7.0, 22.7), (7.1, 22.84), (8.6, 23.88)],  # وصدّقه العالم / «مئتي عام»
    3: [(0, 23.88), (1.2, 25.45), (2.2, 26.2),    # لكن نيوتن نفسه / كتب / لم يستطع
        (3.2, 27.65), (3.45, 27.94),              # «سبب»
        (4.5, 29.35), (5.5, 30.1), (6.5, 30.75),  # عرف ماذا تفعل / ولم يعرف
        (7.2, 31.35), (7.3, 31.48), (8.4, 32.3)], # «ما هي؟»
    4: [(0, 32.3), (1.0, 32.95), (1.3, 33.15),    # وفي «١٩٠٧»
        (2.5, 34.35), (4.0, 37.7), (4.15, 37.85), # موظف صغير / «أينشتاين»
        (5.5, 38.6), (6.0, 38.95), (7.0, 39.3),   # حوّل الجواب
        (7.6, 39.55), (7.9, 39.75),               # إلى «سؤال»
        (8.5, 40.1), (10.5, 41.9), (11.5, 43.25), # وما الجاذبية أصلًا؟ / فخطرت له
        (11.7, 43.45), (13.0, 45.4), (14.5, 46.5), (16.4, 48.05)],  # «أسعد فكرة» / من يسقط / لا يشعر بوزنه
    5: [(0, 48.05), (1.0, 49.4), (2.0, 51.0),     # ومن هذا السؤال / وُلد جواب جديد / الجاذبية
        (2.8, 51.79), (3.5, 53.65), (4.1, 54.19), # «ليست قوة» / بل «انحناء»
        (5.0, 54.85), (6.2, 55.7), (7.2, 56.3), (8.4, 57.35)],  # في نسيج / المكان / والزمان
    6: [(0, 57.35), (0.35, 59.9), (0.9, 60.3),    # واليوم صار جواب أينشتاين نفسه
        (1.15, 60.55), (2.1, 61.6), (2.9, 62.8),  # «سؤالًا جديدًا» / فعندما نسأل / هل نكتفي
        (3.75, 64.45), (4.5, 65.45), (4.75, 65.7),# أم نحوّل الإجابة / إلى «سؤال؟»
        (5.4, 66.85), (6.4, 68.5),                # the quote after the voice, then the comment prompt
        (7.9, 70.4), (9.5, 72.0)],                # logo, then the dot turns into the apple and falls
}
DUR = ANCHORS[6][-1][1]
FLASH = {1: (1, 4), 2: None, 3: (3, 7), 4: (4, 5), 5: (3,), 6: (1, 5)}

MODS = {}
def mod(p):
    if p not in MODS:
        path = os.path.join(HERE, "..", f"part{p}", f"part_{p}.py")
        spec = importlib.util.spec_from_file_location(f"part_{p}", path)
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); MODS[p] = m
        if FLASH[p] is None: FLASH[p] = tuple(m.FLASH)
    return MODS[p]

def old(p, tg): a = np.array(ANCHORS[p]); return float(np.interp(tg, a[:, 1], a[:, 0]))
def new(p, to): a = np.array(ANCHORS[p]); return float(np.interp(to, a[:, 0], a[:, 1]))
def part_at(tg): return max(p for p in ANCHORS if ANCHORS[p][0][1] <= tg + 1e-9)

def shot_draw(p, tg, g):
    m = mod(p); to = min(old(p, tg), m.DUR - 1e-3)
    i = max(k for k, s in enumerate(m.SHOTS) if s[0] <= to + 1e-9)
    t0, draw, rip = m.SHOTS[i]
    c = draw(to, g); gs = new(p, t0)
    if rip and i > 0 and tg - gs < TEAR:
        c = E.tear(m.SHOTS[i - 1][1](to, g), c, (tg - gs) / TEAR, g)
    return c, i, gs

def frame(g):
    tg = g / FPS; p = part_at(tg)
    c, i, gs = shot_draw(p, tg, g)
    ps = ANCHORS[p][0][1]
    if p > 1 and i == 0 and tg - ps < TEAR:                   # parts join with a tear too
        prev, _, _ = shot_draw(p - 1, ps - 1e-3, g)
        c = E.tear(prev, c, (tg - ps) / TEAR, g)
    arr = np.asarray(c.convert("RGB")).astype(float) * (0.6 + 0.4 * vignette())
    if g == round(gs * FPS) and i in FLASH[p]: arr = arr * 0.6 + 255 * 0.4
    arr += np.random.default_rng(1000 + g).normal(0, 6, (H, W, 1))
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB").save(os.path.join(OUT, f"{g:05d}.png"))

if __name__ == "__main__":
    if sys.argv[1] == "encode":
        import subprocess
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(OUT, "%05d.png")]
        if len(sys.argv) > 3: cmd += ["-i", sys.argv[3]]
        cmd += ["-r", "24", "-c:v", "libx264", "-profile:v", "main", "-level", "4.0", "-preset", "veryfast", "-crf", "26",
                "-pix_fmt", "yuv420p", "-t", f"{DUR}"]
        if len(sys.argv) > 3: cmd += ["-c:a", "aac", "-b:a", "160k", "-ar", "48000"]
        subprocess.run(cmd + ["-movflags", "+faststart", sys.argv[2]], check=True); sys.exit()
    if sys.argv[1] == "sheet":
        from p23 import sheet
        sheet(OUT, [float(x) for x in sys.argv[3:]], sys.argv[2]); sys.exit()
    a, b = int(sys.argv[1]), int(sys.argv[2])
    for g in range(a, min(b, int(round(DUR * FPS)))): frame(g)
