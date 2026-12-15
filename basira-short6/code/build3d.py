#!/usr/bin/env python3
"""Short 6, 3D version: assemble the vidIQ clips into one vertical video.

Usage (from basira-short6/):  python3 code/build3d.py [narration.wav]

Each SHOT is (clip, start, end, speed, grade). The segment [start, end] of the
clip is played at `speed`, scaled to 1080x1920 @30, graded (none/blue/gold),
then all segments are joined with short dissolves, except the cut from the
price part (blue) to the good-news part (gold), which is a torn-paper wipe.
No on-screen text. If a narration file is given it becomes the soundtrack,
otherwise the video gets a silent track.
"""
import os, subprocess, sys

CLIPS = "clips3d"
OUT = "short6_3d_full.mp4"
TMP = "/tmp/short6_build"
W, H, FPS = 1080, 1920, 30
XF = 0.25          # dissolve between shots (s)
TORN = 0.6         # torn-paper wipe (s)

# (clip, start, end, speed, grade)   -- timings fitted to the script's lines
SHOTS = [
    # Part 1: the mouse story (natural colour)
    ("shot01.mp4",    4.3, 7.7, 1.0, "none"),   # one injection, the leap
    ("shot02.mp4",    0.8, 3.4, 1.0, "none"),   # chase, head-on
    ("shot03.mp4",    4.1, 6.5, 1.0, "none"),   # "and the strange thing?"
    ("shot04.mp4",    0.0, 6.5, 2.5, "none"),   # a year passes
    ("shot05.mp4",    0.0, 8.0, 2.5, "none"),   # a week of injections
    ("shot06.mp4",    1.0, 6.5, 1.95, "none"),  # runs more every day
    ("shot07.mp4",    1.4, 6.5, 1.5, "none"),   # they stopped... it stopped
    ("shot08.mp4",    0.0, 6.5, 2.3, "none"),   # a whole lifetime
    ("shot09_r2.mp4", 1.5, 4.9, 1.0, "none"),   # ...and yet it came back
    ("shot10.mp4",    3.6, 7.6, 1.1, "none"),   # the brain keeps the memory
    # Part 2: the price (blue)
    ("shot11.mp4",    0.3, 5.0, 1.6, "blue"),   # this is the price
    ("shot12.mp4",    0.3, 6.0, 1.9, "blue"),   # when we stop...
    ("shot13.mp4",    1.4, 4.6, 1.25, "blue"),  # the scale tilts to pain
    ("shot14.mp4",    0.4, 5.0, 1.5, "blue"),   # anxiety, irritability
    ("shot15.mp4",    0.6, 5.0, 1.5, "blue"),   # insomnia, distress
    ("shot16.mp4",    1.6, 4.4, 1.0, "blue"),   # we go back... (tug of war)
    ("shot16.mp4",    5.2, 8.0, 1.0, "blue"),   # ...only to stop the pain
    # Part 3: the good news (gold)
    ("shot17.mp4",    0.0, 8.0, 2.2, "gold"),   # if we wait long enough
    ("shot18.mp4",    1.0, 6.5, 1.8, "gold"),   # the scale becomes level
    ("shot19.mp4",    0.0, 2.8, 1.0, "gold"),   # a walk
    ("shot20.mp4",    0.5, 3.1, 1.0, "gold"),   # a sunrise
    ("shot21.mp4",    0.5, 7.0, 1.9, "gold"),   # a meal with friends
    ("shot22.mp4",    2.4, 8.0, 1.75, "gold"),  # a new road
    ("shot23.mp4",    0.8, 7.0, 1.4, "gold"),   # the next chapter
]
TORN_BEFORE = 17   # index in SHOTS of the first gold shot
TAIL = 1.2         # fade to black at the end (s)

# blur the calendar print in shot 5 (pixels of the 768x1344 source)
BLUR = {"shot05.mp4": [(226, 0, 530, 250), (226, 250, 214, 210)]}

GRADE = {
    "none": "eq=saturation=1.02",
    "blue": "colorbalance=rs=-0.10:gs=-0.02:bs=0.14:rm=-0.08:bm=0.10:rh=-0.04:bh=0.06,eq=saturation=0.82:brightness=-0.02",
    "gold": "colorbalance=rs=0.08:gs=0.03:bs=-0.10:rm=0.10:gm=0.04:bm=-0.08:rh=0.05:bh=-0.05,eq=saturation=1.08",
}


def run(cmd):
    subprocess.run(cmd, check=True)


def seg_len(s):
    return (s[2] - s[1]) / s[3]


def make_segment(i, shot):
    clip, a, b, sp, grade = shot
    src = os.path.join(CLIPS, clip)
    out = f"{TMP}/seg{i:02d}.mp4"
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
    vf = (f"[0:v]{pre}trim=start={a}:end={b},setpts=(PTS-STARTPTS)/{sp},"
          f"scale={W}:{H}:flags=lanczos,fps={FPS},{GRADE[grade]},format=yuv420p[v]")
    run(["ffmpeg", "-loglevel", "error", "-y", "-i", src, "-filter_complex", vf,
         "-map", "[v]", "-an", "-c:v", "libx264", "-crf", "16", "-preset", "medium", out])
    return out


# Torn-paper wipe: B rises from the bottom behind a ragged cream paper edge.
# xfade's P runs from 1 (only A) to 0 (only B). The paper edge climbs from
# below the frame to above it, so B is uncovered from the bottom up.
EDGE = "(P*(H+200)-100+34*sin(X/37)+16*sin(X/13+1.7)+6*sin(X/5+0.4))"
TORN_EXPR = (f"if(gt(Y,{EDGE}),B,"
             f"if(gt(Y,{EDGE}-30),if(eq(PLANE,0),226,if(eq(PLANE,1),122,134)),A))")


def main():
    os.makedirs(TMP, exist_ok=True)
    segs = [make_segment(i, s) for i, s in enumerate(SHOTS)]
    lens = [seg_len(s) for s in SHOTS]

    inputs, chain = [], []
    for p in segs:
        inputs += ["-i", p]
    prev, t = "[0:v]", lens[0]
    for i in range(1, len(segs)):
        d = TORN if i == TORN_BEFORE else XF
        tr = f"transition=custom:expr='{TORN_EXPR}'" if i == TORN_BEFORE else "transition=fade"
        off = t - d
        lab = f"[x{i}]"
        chain.append(f"{prev}[{i}:v]xfade={tr}:duration={d}:offset={off:.3f}{lab}")
        prev, t = lab, t + lens[i] - d
    total = t
    chain.append(f"{prev}fade=t=out:st={total - TAIL:.3f}:d={TAIL}[vout]")

    narration = sys.argv[1] if len(sys.argv) > 1 else None
    if narration:
        inputs += ["-i", narration]
        amap = ["-map", f"{len(segs)}:a", "-c:a", "aac", "-b:a", "192k", "-shortest"]
    else:
        inputs += ["-f", "lavfi", "-t", f"{total:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
        amap = ["-map", f"{len(segs)}:a", "-c:a", "aac", "-b:a", "128k"]

    run(["ffmpeg", "-loglevel", "error", "-y", *inputs,
         "-filter_complex", ";".join(chain), "-map", "[vout]", *amap,
         "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
         "-movflags", "+faststart", OUT])
    print(f"{OUT}: {total:.2f} s, {len(segs)} segments")


if __name__ == "__main__":
    main()
