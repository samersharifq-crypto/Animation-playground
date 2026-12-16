"""basira_sound.py - narration cleanup helpers (subset of the basira-narration-sound module)."""
import subprocess, json

PRESETS = {
    "light": "pan=mono|c0=0.5*c0+0.5*c1,highpass=f=75,afftdn=nf=-58:nr=6:tn=1,"
             "equalizer=f=3200:t=q:w=1.5:g=1,acompressor=threshold=-22dB:ratio=1.6:attack=15:release=200:makeup=1",
    "mawzoon": "pan=mono|c0=0.5*c0+0.5*c1,highpass=f=85,afftdn=nf=-52:nr=12:tn=1,"
               "agate=threshold=0.006:ratio=3:attack=8:release=250:range=0.2,equalizer=f=250:t=q:w=1.2:g=-1.5,"
               "equalizer=f=3500:t=q:w=1.5:g=2,acompressor=threshold=-24dB:ratio=2.5:attack=10:release=150:makeup=2,deesser=i=0.3",
}

def speech_segments(wav, noise_db=-38, min_sil=0.25, min_len=0.15):
    an = PRESETS["mawzoon"] + ",dynaudnorm=f=150:g=15"
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", wav, "-af", f"{an},silencedetect=noise={noise_db}dB:d={min_sil}",
                        "-f", "null", "-"], capture_output=True, text=True)
    starts, ends = [], []
    for line in p.stderr.splitlines():
        if "silence_start:" in line: starts.append(float(line.split("silence_start:")[1].split()[0]))
        if "silence_end:" in line: ends.append(float(line.split("silence_end:")[1].split("|")[0]))
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", wav],
                               capture_output=True, text=True).stdout)
    edges = [0.0] + ends; stops = starts + [dur]
    if starts and starts[0] < 0.01: edges, stops = ends, starts[1:] + [dur]
    return [(a, b) for a, b in zip(edges, stops) if b - a >= min_len]
