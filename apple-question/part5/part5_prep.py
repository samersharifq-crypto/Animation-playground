"""Cut out the part-5 images (AO-AT). Run once from apple-question/:  python3 part5/part5_prep.py"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import numpy as np
from PIL import Image
from scipy import ndimage
import basira_engine as E

E.setup("proj", None)

E.cutout("einstein_present", "src/AR.jpg", border=10)
print("cut einstein_present", E.load("einstein_present").size)

# AP (flat graph sheet) and AQ (the same sheet curved into a funnel) share one outline: cut both, then crop them
# to the same box so one can turn into the other in place.
E.cutout("grid_flat", "src/AP.jpg", border=8)
E.cutout("grid_curve", "src/AQ.jpg", border=8, min_hole=10 ** 9)      # the funnel's small white hole stays paper
a, b = np.asarray(E.load("grid_flat")), np.asarray(E.load("grid_curve"))
print("AP", a.shape, "AQ", b.shape)

def raw_box(src):
    x = np.asarray(Image.open(src).convert("RGB")).astype(int)
    m = (x.min(-1) < 228) | (x.max(-1) - x.min(-1) > 30)
    m = ndimage.binary_opening(m, iterations=2)
    ys, xs = np.where(m); return xs.min(), ys.min(), xs.max(), ys.max()
print("raw boxes", raw_box("src/AP.jpg"), raw_box("src/AQ.jpg"))

# the white hole at the bottom of the funnel -> a dark warm throat (the sun sits on it anyway)
q = np.asarray(Image.open("proj/cut/grid_curve.png")).copy()
white = (q[..., :3].min(-1) > 225) & (q[..., 3] > 0)
lab, n = ndimage.label(white)
h, w = white.shape
for k in range(1, n + 1):
    ys, xs = np.where(lab == k)
    if 200 < len(ys) < 60000 and 0.3 * w < xs.mean() < 0.7 * w and 0.35 * h < ys.mean() < 0.75 * h:
        reg = ndimage.binary_dilation(lab == k, iterations=4)
        d = ndimage.distance_transform_edt(reg)
        k2 = np.clip(d / 18, 0, 1)[..., None]
        q[reg, :3] = (np.array([120, 84, 46]) * (1 - k2[reg]) + np.array([46, 28, 14]) * k2[reg]).astype(np.uint8)
        print("funnel hole filled at", int(xs.mean()), int(ys.mean()), len(ys), "px")
Image.fromarray(q, "RGBA").save("proj/cut/grid_curve.png")

# AS: scissors, two snapped string ends (top), three red strips, blank tag with its loop
E.cutout("sheetAS", "src/AS.jpg", border=7, min_hole=10 ** 9)
a = np.asarray(E.load("sheetAS")); m = a[..., 3] > 0
lab, n = ndimage.label(m)
sizes = ndimage.sum(m, lab, range(1, n + 1))
ps = []
for k in [i + 1 for i in range(n) if sizes[i] > 3000]:
    ys, xs = np.where(lab == k)
    sub = a.copy(); sub[lab != k, 3] = 0
    ps.append((xs.mean() / a.shape[1], ys.mean() / a.shape[0], sizes[k - 1],
               Image.fromarray(sub, "RGBA").crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))))
for x, y, s, im in ps: print("AS", round(x, 2), round(y, 2), int(s), im.size)
def save(im, name): im.save(f"proj/cut/{name}.png"); print("  ", name, im.size)
scis = min(ps, key=lambda p: p[0] + p[1]); save(scis[3], "scissors")
ends = sorted([p for p in ps if p[1] < 0.3 and p[0] > 0.4], key=lambda p: p[0])
save(ends[0][3], "snap_top"); save(ends[-1][3], "snap_bottom")
tag = max([p for p in ps if p[0] > 0.6 and p[1] > 0.5], key=lambda p: p[2]); save(tag[3], "tag_loop")
strips = sorted([p for p in ps if p not in (scis, tag) and p not in ends], key=lambda p: p[1])
for i, p in enumerate(strips): save(p[3], f"strip{i + 1}")

# the white paper inside the scissor handles and the tag's string loop goes see-through
for name in ("scissors", "tag_loop"):
    w = np.asarray(Image.open(f"proj/cut/{name}.png")).copy()
    white = (w[..., :3].min(-1) > 222) & (w[..., 3] > 0)
    lab, n = ndimage.label(white)
    for k in range(1, n + 1):
        ys, xs = np.where(lab == k)
        if len(ys) > 1500 and (name == "scissors" or xs.mean() < 0.3 * w.shape[1]):
            w[ndimage.binary_dilation(lab == k, iterations=2) & (w[..., :3].min(-1) > 200), 3] = 0
            print(name, "cleared", len(ys))
    Image.fromarray(w, "RGBA").save(f"proj/cut/{name}.png")
