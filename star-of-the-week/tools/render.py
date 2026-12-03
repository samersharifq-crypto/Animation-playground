"""Grade the original frames back to natural colour, add the cinema subtitle bar and the new foley."""
import subprocess, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from grade import grade
import numpy as np
src, audio, ass, fonts, out = sys.argv[1:6]
W, H = 1080, 1920
dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
vf = f"drawbox=x=0:y=ih-250:w=iw:h=250:color=black:t=fill,ass={ass}:fontsdir={fonts},format=yuv420p"
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24",
                        "-i", "-", "-i", audio, "-vf", vf, "-c:v", "libx264", "-preset", "slow", "-crf", "18",
                        "-profile:v", "high", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest",
                        "-movflags", "+faststart", out], stdin=subprocess.PIPE)
n = 0
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3:
        break
    enc.stdin.write(grade(np.frombuffer(b, np.uint8).reshape(H, W, 3)).tobytes())
    n += 1
enc.stdin.close(); enc.wait(); print("frames", n)
