"""Cut out the part-2 and part-3 images (K-AC). Run once from apple-question/:  python3 part23_prep.py"""
import sys, os
sys.path.insert(0, "tools")
import numpy as np
from PIL import Image
import basira_engine as E

E.setup("proj", None)

# single figures / objects on white
for name, src in [("newton_proud", "K"), ("newton_eureka", "L"), ("principia_statue", "T"), ("scholars", "R"),
                  ("newton_desk", "V"), ("hand_quill", "X"), ("newton_puzzled", "AA")]:
    E.cutout(name, f"src/{src}.jpg", border=10)
    print("cut", name)

def sheet(name, src, min_px):
    """Cut a sheet of separate items; save each piece with its centre (in the source) for naming."""
    E.cutout(name, f"src/{src}.jpg", border=7, min_hole=10 ** 9)
    a = np.asarray(E.load(name)); m = a[..., 3] > 0
    from scipy import ndimage
    lab, n = ndimage.label(m)
    sizes = ndimage.sum(m, lab, range(1, n + 1))
    out = []
    for k in [i + 1 for i in range(n) if sizes[i] > min_px]:
        ys, xs = np.where(lab == k)
        sub = a.copy(); sub[lab != k, 3] = 0
        out.append((xs.mean() / a.shape[1], ys.mean() / a.shape[0], sizes[k - 1],
                    Image.fromarray(sub, "RGBA").crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))))
    return out

def save(im, name): im.save(f"proj/cut/{name}.png"); print("  ", name, im.size)

# Y: ink drops (top-left), splashes (top-right), lit candle, blown candle, inkwell, manuscripts
ps = sheet("sheetY", "Y", 400)
for x, y, s, im in ps: print("Y", round(x, 2), round(y, 2), int(s))
drops = sorted([p for p in ps if p[1] < 0.3 and p[0] < 0.33], key=lambda p: -p[2])
splats = sorted([p for p in ps if p[1] < 0.3 and p[0] >= 0.33], key=lambda p: -p[2])
mid = [p for p in ps if 0.3 <= p[1] < 0.68]
low = [p for p in ps if p[1] >= 0.68]
for i, p in enumerate(drops): save(p[3], f"ink_drop{i + 1}")
for i, p in enumerate(splats): save(p[3], f"ink_splat{i + 1}")
mid.sort(key=lambda p: p[0]); save(mid[0][3], "candle_lit"); save(mid[-1][3], "candle_out")
low.sort(key=lambda p: p[0]); save(low[0][3], "inkwell"); save(low[-1][3], "manuscripts")

# M: tagged apple (left), 3 tags, strings, counter
ps = sheet("sheetM", "M", 800)
for x, y, s, im in ps: print("M", round(x, 2), round(y, 2), int(s))
apple = min(ps, key=lambda p: p[0]); save(apple[3], "tag_apple")
counter = max([p for p in ps if p[1] > 0.7], key=lambda p: p[2]); save(counter[3], "counter")
rest = [p for p in ps if p is not apple and p is not counter]
tags = sorted([p for p in rest if p[1] < 0.5], key=lambda p: p[0])
strings = sorted([p for p in rest if p[1] >= 0.5], key=lambda p: p[0])
for i, p in enumerate(tags): save(p[3], f"tag{i + 1}")
for i, p in enumerate(strings): save(p[3], f"string{i + 1}")

# N: six Principia pages
ps = sheet("sheetN", "N", 5000)
ps.sort(key=lambda p: (round(p[1] * 2), p[0]))
for i, p in enumerate(ps): save(p[3], f"page{i + 1}")

# Q: sun, moon, planets
ps = sheet("sheetQ", "Q", 3000)
for x, y, s, im in ps: print("Q", round(x, 2), round(y, 2), int(s))
for p in ps:
    a = np.asarray(p[3]).astype(float); mm = a[..., 3] > 200; rgb = a[mm, :3].mean(0)
    print("  colour", [int(v) for v in rgb])
ps.sort(key=lambda p: (round(p[1] * 3), p[0]))
for i, p in enumerate(ps): save(p[3], f"body{i + 1}")

# ink blot without its paper rim (ink soaks into the manuscript)
for n in ("ink_splat1", "ink_splat2"):
    a = np.asarray(Image.open(f"proj/cut/{n}.png")).copy()
    rgb = a[..., :3].astype(int)
    light = rgb.min(-1)
    a[..., 3] = np.where(light > 150, 0, np.where(light > 90, (150 - light) * 255 // 60, a[..., 3])).astype(np.uint8)
    Image.fromarray(a, "RGBA").save(f"proj/cut/{n}_bare.png")

# name the planet sheet pieces
for old, new in {"body1": "moon_grey", "body2": "sun", "body3": "venus", "body4": "mars", "body5": "earth",
                 "body6": "moon_small", "body7": "jupiter", "body8": "saturn"}.items():
    if os.path.exists(f"proj/cut/{old}.png"): os.replace(f"proj/cut/{old}.png", f"proj/cut/{new}.png")
