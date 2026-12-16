#!/usr/bin/env python3
"""Short 6, 3D version: assemble the vidIQ clips into one vertical video.

Usage (from basira-short6/):  python3 code/build3d.py [narration_dir_or_file]

Every shot plays at natural speed (no speed-ups). Each SHOT is
(scene, clip, start, end, grade): the segment [start, end] of the clip, scaled to
1080x1920 @30 and graded (none/blue/gold). Shots are joined with slow dissolves,
except the cut from the price part (blue) to the good-news part (gold), which is
a torn-paper wipe. No on-screen text.

Sound: natural effects only, no music. SFX below holds the first pass (mouse
squeaks and scurrying, footsteps, the light switch, a fall, birds, a cup, a
page); code/foley.py adds the second (wind and leaves, calendar pages, the
rocking chair, the bill and the creatures' voices, the phone and the mug, the
bed, the seesaw and the stone, the panting scientists, the dinner, the forest).

Outputs:
  short6_3d_full.mp4         the whole video with the effects
  scenes/sceneNN.mp4         one file per spoken sentence, cut from the full
                             video, for recording the narration line by line
  scenes/scenes.txt          start time and length of every scene

Narration: pass a folder holding scene01.wav ... scene14.wav (any audio format
ffmpeg reads, named sceneNN.*): each recording starts at its scene's start in
the full video. A single audio file is laid from 0 s instead.
"""
import glob, hashlib, os, subprocess, sys, wave
import numpy as np

CLIPS = "clips3d"
OUT = "short6_3d_full.mp4"
SCENE_DIR = "scenes"
TMP = "/tmp/short6_build"
W, H, FPS = 1080, 1920, 30
SR = 48000
XF = 0.4           # dissolve between shots (s)
TORN = 0.7         # torn-paper wipe (s)
TAIL = 1.5         # fade to black at the end (s)

# (scene, clip, start, end, grade) -- natural speed
SHOTS = [
    # Part 1: the mouse story (natural colour)
    (1,  "shot01.mp4",    3.0, 7.95, "none"),  # one injection, the glow, the leap
    (1,  "shot02.mp4",    0.6, 4.6,  "none"),  # chase, head-on
    (2,  "shot03.mp4",    1.4, 5.6,  "none"),  # the chase, the fall, the mouse stands
    (2,  "shot04.mp4",    1.3, 6.0,  "none"),  # a year at the window
    (3,  "shot05.mp4",    0.8, 5.3,  "none"),  # a week of injections
    (3,  "shot06.mp4",    2.0, 6.5,  "none"),  # runs more every day
    (4,  "shot07.mp4",    1.0, 6.4,  "none"),  # they stopped (light off)... it stopped
    (5,  "shot08.mp4",    1.8, 6.5,  "none"),  # a whole lifetime
    (5,  "shot09_r2.mp4", 0.8, 4.9,  "none"),  # ...and yet it came back
    (6,  "shot10.mp4",    3.4, 7.9,  "none"),  # the brain keeps the memory
    # Part 2: the price (blue)
    (7,  "shot11.mp4",    0.6, 4.9,  "blue"),  # this is the price
    (8,  "shot12.mp4",    1.8, 6.3,  "blue"),  # when we stop...
    (8,  "shot13.mp4",    1.0, 4.8,  "blue"),  # the scale tilts to pain
    (9,  "shot14.mp4",    0.4, 4.8,  "blue"),  # anxiety, irritability
    (9,  "shot15.mp4",    0.6, 5.0,  "blue"),  # insomnia, distress
    (10, "shot16.mp4",    1.0, 4.5,  "blue"),  # we go back... (tug of war)
    (10, "shot16.mp4",    4.9, 7.95, "blue"),  # ...only to stop the pain
    # Part 3: the good news (gold)
    (11, "shot17.mp4",    2.0, 7.95, "gold"),  # if we wait long enough
    (11, "shot18.mp4",    1.2, 6.3,  "gold"),  # the scale becomes level
    (12, "shot19.mp4",    0.0, 4.2,  "gold"),  # a walk
    (12, "shot20.mp4",    0.4, 4.6,  "gold"),  # a sunrise
    (12, "shot21.mp4",    1.0, 6.8,  "gold"),  # a meal with friends
    (13, "shot22.mp4",    2.5, 7.95, "gold"),  # a new road
    (14, "shot23.mp4",    1.2, 7.0,  "gold"),  # the next chapter
]
TORN_BEFORE = 17   # index in SHOTS of the first gold shot

# The sentence each scene carries (for scenes.txt)
LINES = {
    1: "فأرٌ يركضُ بجنون… بعدَ حقنةٍ واحدة.",
    2: "والغريب؟ أنّه لم يأخذْ شيئًا منذُ سنة.",
    3: "قبلَ سنة، أعطَوه الكوكايين كلَّ يومٍ لمدّةِ أسبوع… فكان يركضُ كلَّ يومٍ أكثر.",
    4: "ثمّ توقّفوا… فتوقّف.",
    5: "والسنةُ عمرٌ كامل في حياةِ الفأر… ومع ذلك عادَ كأنّه في آخرِ يومٍ من التجربة.",
    6: "لأنّ الدماغَ يحفظُ ذكرى المكافأة… وقد تبقى معه العمرَ كلَّه.",
    7: "وهذا هو الثمن.",
    8: "حين نتوقّف… يبقى الميزانُ مائلًا إلى الألم:",
    9: "قلقٌ… وتهيُّجٌ… وأرقٌ… وضيقٌ لا يزول.",
    10: "فنعودُ إلى ما أدمنّاه… لا لنستمتع… بل لنوقفَ الألم.",
    11: "لكنّ الخبرَ الجيّد… إذا صبرْنا وقتًا كافيًا… يتكيّفُ الدماغ… ويعودُ الميزانُ مستويًا.",
    12: "فنفرحُ من جديدٍ بأبسطِ الأشياء: مشيٍ… وشروقِ شمس… ووجبةٍ مع الأصدقاء.",
    13: "وما لا يُمحى… نبني حولَه طريقًا جديدًا.",
    14: "فكيف يُعيدُ الناسُ ميزانَهم؟ هذا ما نراه في الفصلِ القادم. بصيرة.. نرى ما وراء الحكاية.",
}

# blur the calendar print in shot 5 (pixels of the 768x1344 source)
BLUR = {"shot05.mp4": [(226, 0, 530, 250), (226, 250, 214, 210)]}

GRADE = {
    "none": "eq=saturation=1.02",
    "blue": "colorbalance=rs=-0.10:gs=-0.02:bs=0.14:rm=-0.08:bm=0.10:rh=-0.04:bh=0.06,eq=saturation=0.82:brightness=-0.02",
    "gold": "colorbalance=rs=0.08:gs=0.03:bs=-0.10:rm=0.10:gm=0.04:bm=-0.08:rh=0.05:bh=-0.05,eq=saturation=1.08",
}

# Sound effects: (shot index, time in the SOURCE clip, kind, from, to, gain dB)
# kinds: squeak (one mouse squeak), scurry (tiny paws, from..to),
# run / walk (footsteps, from..to), switch, fall, birds, cup, page
SFX = [
    (0,  6.55, "squeak", 0, 0, -6),      # the mouse leaps out of the hand
    (1,  0.6,  "scurry", 0.6, 4.6, -10),
    (1,  0.6,  "run",    0.6, 4.6, -9),  # scientists running behind it
    (1,  2.3,  "squeak", 0, 0, -9),
    (2,  1.4,  "run",    1.4, 2.55, -9),
    (2,  2.65, "fall",   0, 0, -4),      # they tumble at the gate
    (2,  4.9,  "squeak", 0, 0, -8),      # the mouse stands and looks
    (5,  2.0,  "scurry", 2.0, 3.4, -12), # running in the wheel
    (5,  3.5,  "run",    3.5, 6.5, -11), # scientist with the net
    (6,  1.0,  "walk",   1.0, 1.95, -10),
    (6,  2.12, "switch", 0, 0, -2),      # the lab light goes off
    (8,  3.2,  "squeak", 0, 0, -7),      # the old mouse springs back
    (8,  3.4,  "scurry", 3.4, 4.9, -12),
    (19, 0.0,  "birds",  0, 0, -16),     # a walk
    (19, 0.0,  "walk",   0.0, 4.2, -15),
    (20, 0.4,  "birds",  0, 0, -14),     # sunrise
    (21, 2.0,  "cup",    0, 0, -10),     # a meal with friends
    (23, 2.5,  "page",   0, 0, -6),      # the book opens
    (23, 4.8,  "squeak", 0, 0, -12),
]


def run(cmd):
    subprocess.run(cmd, check=True)


def seg_len(s):
    return s[3] - s[2]


def timeline():
    """Start time of every shot in the final video, and the total length."""
    starts, t = [0.0], seg_len(SHOTS[0])
    for i in range(1, len(SHOTS)):
        d = TORN if i == TORN_BEFORE else XF
        starts.append(t - d)
        t += seg_len(SHOTS[i]) - d
    return starts, t


def make_segment(i, shot):
    _, clip, a, b, grade = shot
    src = os.path.join(CLIPS, clip)
    key = hashlib.md5(repr((shot, BLUR.get(clip), GRADE[grade], W, H, FPS)).encode()).hexdigest()[:10]
    out = f"{TMP}/seg{i:02d}_{key}.mp4"
    if os.path.exists(out):
        return out
    pre = ""
    if clip in BLUR:
        boxes = BLUR[clip]
        n = len(boxes)
        pre = f"split={n + 1}[m0]" + "".join(f"[c{k}]" for k in range(n)) + ";"
        for k, (x, y, w, h) in enumerate(boxes):
            pre += f"[c{k}]crop={w}:{h}:{x}:{y},boxblur=14:2[b{k}];"
        for k, (x, y, w, h) in enumerate(boxes):
            pre += f"[m{k}][b{k}]overlay={x}:{y}[m{k + 1}];"
        pre += f"[m{n}]"
    vf = (f"[0:v]{pre}trim=start={a}:end={b},setpts=PTS-STARTPTS,"
          f"scale={W}:{H}:flags=lanczos,fps={FPS},{GRADE[grade]},format=yuv420p[v]")
    run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-filter_complex", vf,
         "-map", "[v]", "-an", "-c:v", "libx264", "-crf", "16", "-preset", "medium", out])
    return out


# ---------------------------------------------------------------- sound
rng = np.random.default_rng(6)


def load_wav(name):
    with wave.open(os.path.join("sfx", name)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        if w.getnchannels() == 2:
            x = x.reshape(-1, 2).mean(1)
        assert w.getframerate() == SR
    return x / (np.abs(x).max() + 1e-9)


def resample(x, ratio):
    """Play x `ratio` times faster (pitch up when > 1)."""
    n = int(len(x) / ratio)
    return np.interp(np.arange(n) * ratio, np.arange(len(x)), x)


def onepole_lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x)
    s = 0.0
    for i, v in enumerate(x):
        s = (1 - a) * v + a * s
        y[i] = s
    return y


def mouse_squeak():
    """A short, high, wavering chirp (2-3 pulses) like a real mouse."""
    out = []
    for _ in range(rng.integers(2, 4)):
        d = rng.uniform(0.05, 0.09)
        t = np.arange(int(d * SR)) / SR
        f0 = rng.uniform(3600, 4600)
        f = f0 * (1 + 0.18 * np.sin(np.pi * t / d)) * (1 + 0.02 * np.sin(2 * np.pi * 38 * t))
        ph = 2 * np.pi * np.cumsum(f) / SR
        env = np.sin(np.pi * t / d) ** 1.5
        out.append(env * (np.sin(ph) + 0.25 * np.sin(2 * ph)))
        out.append(np.zeros(int(rng.uniform(0.03, 0.06) * SR)))
    x = np.concatenate(out)
    return 0.8 * x / np.abs(x).max()


def paw_tick():
    n = int(0.012 * SR)
    nz = rng.standard_normal(n)
    nz = nz - onepole_lp(nz, 1800)              # keep the bright part
    return nz * np.exp(-np.arange(n) / (0.0025 * SR))


def footstep(thud, heavy=1.0):
    st = resample(thud, rng.uniform(0.75, 1.0)) * rng.uniform(0.7, 1.0)
    n = int(0.05 * SR)
    grit = rng.standard_normal(n) * np.exp(-np.arange(n) / (0.012 * SR))
    grit = onepole_lp(grit, 3000) * 0.35
    st[:n] += grit
    return st * heavy


def place(buf, x, t, gain_db):
    i = int(t * SR)
    if i >= len(buf):
        return
    x = x[: len(buf) - i] * 10 ** (gain_db / 20)
    buf[i:i + len(x)] += x


def render_sfx(total, starts):
    buf = np.zeros(int((total + 0.5) * SR), dtype=np.float32)
    lib = {k: load_wav(f"{k}.wav") for k in ("switch", "thud", "birds", "cup", "page")}
    for shot, src_t, kind, t0, t1, g in SFX:
        a = SHOTS[shot][2]
        at = lambda s: starts[shot] + (s - a)      # source time -> video time
        if kind == "squeak":
            place(buf, mouse_squeak(), at(src_t), g)
        elif kind == "scurry":
            s = t0
            while s < t1:
                place(buf, paw_tick() * rng.uniform(0.4, 1.0), at(s), g)
                s += rng.uniform(0.035, 0.075)
        elif kind in ("run", "walk"):
            step = 0.30 if kind == "run" else 0.52
            for k, lag in enumerate((0.0, 0.13) if kind == "run" else (0.0,)):
                s = t0 + lag
                while s < t1:
                    place(buf, footstep(lib["thud"], 1.0 - 0.3 * k), at(s), g)
                    s += step * rng.uniform(0.92, 1.08)
        elif kind == "switch":
            place(buf, lib["switch"], at(src_t), g)
        elif kind == "fall":
            for k, dt in enumerate((0.0, 0.07, 0.16)):
                place(buf, footstep(lib["thud"], 1.4 - 0.35 * k), at(src_t + dt), g)
        else:
            place(buf, lib[kind], at(src_t), g)
    # the second pass: wind, creaks, voices, paper, table sounds (code/foley.py)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import foley
    foley.render(buf, starts)
    # gentle fades at both ends, then a safety limiter
    buf = np.tanh(buf * 1.2) / 1.2
    return buf


def write_wav(path, mono):
    st = np.repeat((np.clip(mono, -1, 1) * 32767).astype(np.int16)[:, None], 2, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(st.tobytes())


# ---------------------------------------------------------------- main
def main():
    os.makedirs(TMP, exist_ok=True)
    starts, total = timeline()
    segs = [make_segment(i, s) for i, s in enumerate(SHOTS)]

    sfx_wav = f"{TMP}/sfx.wav"
    write_wav(sfx_wav, render_sfx(total, starts))

    # scene start = the middle of the dissolve into its first shot
    scene_start = {}
    for i, s in enumerate(SHOTS):
        if s[0] not in scene_start:
            d = 0 if i == 0 else (TORN if i == TORN_BEFORE else XF)
            scene_start[s[0]] = starts[i] + d / 2
    ids = sorted(scene_start)
    bounds = [(k, scene_start[k], scene_start[ids[j + 1]] if j + 1 < len(ids) else total)
              for j, k in enumerate(ids)]

    inputs, chain = [], []
    for p in segs:
        inputs += ["-i", p]
    prev = "[0:v]"
    for i in range(1, len(segs)):
        d = TORN if i == TORN_BEFORE else XF
        tr = f"transition=custom:expr='{TORN_EXPR}'" if i == TORN_BEFORE else "transition=fade"
        lab = f"[x{i}]"
        chain.append(f"{prev}[{i}:v]xfade={tr}:duration={d}:offset={starts[i]:.3f}{lab}")
        prev = lab
    chain.append(f"{prev}fade=t=out:st={total - TAIL:.3f}:d={TAIL}[vout]")

    n = len(segs)
    inputs += ["-i", sfx_wav]
    audio = [f"[{n}:a]atrim=0:{total:.3f}[fx]"]
    mix = ["[fx]"]
    narr = sys.argv[1] if len(sys.argv) > 1 else None
    files = []
    if narr and os.path.isdir(narr):
        for k, t0, _ in bounds:
            hit = sorted(glob.glob(os.path.join(narr, f"scene{k:02d}.*")))
            if hit:
                files.append((hit[0], t0 + 0.15))
    elif narr:
        files.append((narr, 0.0))
    for j, (f, t0) in enumerate(files):
        inputs += ["-i", f]
        ms = int(t0 * 1000)
        audio.append(f"[{n + 1 + j}:a]aformat=sample_rates={SR}:channel_layouts=stereo,"
                     f"adelay={ms}|{ms}[n{j}]")
        mix.append(f"[n{j}]")
    if files:
        audio.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0,"
                     f"atrim=0:{total:.3f}[aout]")
    else:
        audio.append("[fx]anull[aout]")

    run(["ffmpeg", "-loglevel", "error", "-y", *inputs,
         "-filter_complex", ";".join(chain + audio), "-map", "[vout]", "-map", "[aout]",
         "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT])
    print(f"{OUT}: {total:.2f} s, {len(segs)} shots")

    # one file per scene, cut from the full video
    os.makedirs(SCENE_DIR, exist_ok=True)
    rows = []
    for k, t0, t1 in bounds:
        out = os.path.join(SCENE_DIR, f"scene{k:02d}.mp4")
        run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{t0:.3f}", "-i", OUT,
             "-t", f"{t1 - t0:.3f}", "-c:v", "libx264", "-crf", "20", "-preset", "medium",
             "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out])
        rows.append(f"scene{k:02d}\t{t0:6.2f}\t{t1 - t0:5.2f}\t{LINES[k]}")
        print(rows[-1])
    with open(os.path.join(SCENE_DIR, "scenes.txt"), "w") as fh:
        fh.write("scene\tstart(s)\tlength(s)\tline\n" + "\n".join(rows) + "\n")


# Torn-paper wipe: B rises from the bottom behind a ragged cream paper edge.
# xfade's P runs from 1 (only A) to 0 (only B). The paper edge climbs from
# below the frame to above it, so B is uncovered from the bottom up.
EDGE = "(P*(H+200)-100+34*sin(X/37)+16*sin(X/13+1.7)+6*sin(X/5+0.4))"
TORN_EXPR = (f"if(gt(Y,{EDGE}),B,"
             f"if(gt(Y,{EDGE}-30),if(eq(PLANE,0),226,if(eq(PLANE,1),122,134)),A))")


if __name__ == "__main__":
    main()
