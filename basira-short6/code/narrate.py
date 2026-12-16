#!/usr/bin/env python3
"""Short 6, 3D version: lay the recorded narration on the finished video.

Usage (from basira-short6/):
  python3 code/narrate.py cut              cut scenes/sceneNN.mp4 from BASE
  python3 code/narrate.py narration        mix narration/sceneNN.* onto BASE

BASE is short6_3d_full_ai_sfx.mp4: the picture with the AI-generated sound
effects, put together on vidIQ (the effects live only inside that video).
Recordings are cleaned first by code/voice.py. Each starts LEAD s after its scene's
start in scenes/scenes.txt, or later if the previous line is still playing; if the
last line runs past the end, the final (black) frame is held.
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


LEAD = 0.25    # a recording starts this long after its scene starts...
GAP = 0.2      # ...but never sooner than this after the previous recording's (trimmed) end
TAIL = 0.29    # silence kept at the end of each cleaned file (code/voice.py)
END_PAD = 2.0  # end card held after the last word
CARD_AT = 100.1  # the end card (code/endcard.py) fades in over the final black from here
CARD_FADE = 0.4
SQUEAK = "sfx/squeak.wav"  # when the mouse runs out on the end card
FX_DB = -13    # sound effects level (the AI-SFX video is mixed as loud as the voice)
DUCK = True    # effects dip a further ~6 dB while the voice speaks


def layout(folder):
    """[(file, video_start, length)]: one cleaned recording per scene, laid in order."""
    out, prev_end = [], 0.0
    for name, t0, _ in scenes():
        hit = sorted(glob.glob(os.path.join(folder, name + ".*")))
        if not hit:
            continue
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                  "-of", "csv=p=0", hit[0]], capture_output=True, text=True).stdout)
        at = max(t0 + LEAD, prev_end + GAP)
        out.append((hit[0], at, d))
        prev_end = at + d - TAIL
    return out


def narrate(folder):
    lay = layout(folder)
    vdur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                 "-of", "csv=p=0", BASE], capture_output=True, text=True).stdout)
    sys.path.insert(0, "code"); import endcard
    total = max(vdur, lay[-1][1] + lay[-1][2] - TAIL + END_PAD, CARD_AT + endcard.MIN_DUR)
    pad = total - vdur
    inputs, mix, labels = ["-i", BASE], [f"[0:a]volume={FX_DB}dB,apad=whole_dur={total:.3f}[fx]"], []
    for k, (f, at, d) in enumerate(lay, 1):
        inputs += ["-i", f]
        ms = int(at * 1000)
        mix.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={ms}|{ms}[n{k}]")
        labels.append(f"[n{k}]")
        print(f"{os.path.basename(f)}  {at:6.2f} -> {at + d - TAIL:6.2f}")
    mix.append(f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0,apad=whole_dur={total:.3f},asplit=2[vo][key]")
    if DUCK:
        mix.append("[fx][key]sidechaincompress=threshold=0.02:ratio=4:attack=30:release=400:makeup=1[fxd]")
    else:
        mix.append("[key]anullsink;[fx]anull[fxd]")
    mix.append("[vo][fxd]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.95[a]")
    # end card: the mark, the scientists on the letter, the mouse running out (code/endcard.py)
    card = total - CARD_AT
    subprocess.run([sys.executable, "code/endcard.py", f"{card:.3f}"], check=True)
    inputs += ["-i", "endcard/endcard.mp4", "-i", SQUEAK]
    kc, ks = len(lay) + 1, len(lay) + 2
    sq = int((CARD_AT + endcard.MOUSE_IN + 0.15) * 1000)
    mix.append(f"[{ks}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=0.5,adelay={sq}|{sq}[sq]")
    mix[-2] = mix[-2].replace("[vo][fxd]amix=inputs=2", "[vo][fxd][sq]amix=inputs=3")
    mix.append(f"[0:v]settb=AVTB,fps=30[v0];[{kc}:v]settb=AVTB,fps=30[v1];"
               f"[v0][v1]xfade=transition=fade:duration={CARD_FADE}:offset={CARD_AT}[v]")
    vmap, vcodec = ["-map", "[v]"], ["-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p"]
    print(f"end card {card:.2f} s from {CARD_AT} s")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(mix),
                    *vmap, "-map", "[a]", *vcodec, "-c:a", "aac", "-b:a", "192k",
                    "-t", f"{total:.3f}", "-movflags", "+faststart", OUT], check=True)
    print(OUT, len(lay), "recordings", f"{total:.2f} s")


if __name__ == "__main__":
    cut() if sys.argv[1:] == ["cut"] else narrate(sys.argv[1])
