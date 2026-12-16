#!/usr/bin/env python3
"""Short 6, 3D version: lay the recorded narration on the finished video.

Usage (from basira-short6/):
  python3 code/narrate.py cut              cut scenes/sceneNN.mp4 from BASE
  python3 code/narrate.py narration        mix narration/sceneNN.* onto BASE

BASE is short6_3d_full_ai_sfx.mp4: the picture with the AI-generated sound
effects, put together on vidIQ (the effects live only inside that video).
Each recording starts 0.15 s after its scene's start in scenes/scenes.txt.
Output: short6_3d_final.mp4
"""
import glob, os, subprocess, sys

BASE = "short6_3d_full_ai_sfx.mp4"
OUT = "short6_3d_final.mp4"


def scenes():
    rows = open("scenes/scenes.txt", encoding="utf-8").read().splitlines()[1:]
    return [(r.split("\t")[0], float(r.split("\t")[1]), float(r.split("\t")[2])) for r in rows]


def cut():
    for name, t0, d in scenes():
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", f"{t0:.3f}", "-i", BASE,
                        "-t", f"{d:.3f}", "-c:v", "libx264", "-crf", "20", "-preset", "medium",
                        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
                        "-movflags", "+faststart", f"scenes/{name}.mp4"], check=True)
        print(name)


def narrate(folder):
    inputs, parts, mix = ["-i", BASE], [], ["[0:a]volume=0.8[fx]"]
    labels = ["[fx]"]
    for name, t0, _ in scenes():
        hit = sorted(glob.glob(os.path.join(folder, name + ".*")))
        if not hit:
            continue
        inputs += ["-i", hit[0]]
        k = len(labels)
        ms = int((t0 + 0.15) * 1000)
        mix.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={ms}|{ms}[n{k}]")
        labels.append(f"[n{k}]")
    mix.append(f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0,alimiter=limit=0.95[a]")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(mix),
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", "-movflags", "+faststart", OUT], check=True)
    print(OUT, len(labels) - 1, "recordings")


if __name__ == "__main__":
    cut() if sys.argv[1:] == ["cut"] else narrate(sys.argv[1])
