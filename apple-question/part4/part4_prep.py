"""Cut out the part-4 images (AD-AN). Run once from apple-question/:  python3 part4/part4_prep.py"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import numpy as np
from PIL import Image
from scipy import ndimage
import basira_engine as E

E.setup("proj", None)

for name, src in [("einstein_apple", "AD"), ("einstein_desk", "AE"), ("einstein_shock", "AF"),
                  ("einstein_chair", "AG"), ("painter", "AL")]:
    E.cutout(name, f"src/{src}.jpg", border=10)
    print("cut", name, E.load(name).size)

# AK: 3 patent drawings + paper stack (top), 4 loose sheets (middle), watch, bucket, brush, hammer, cap (bottom)
E.cutout("sheetAK", "src/AK.jpg", border=7, min_hole=10 ** 9)
a = np.asarray(E.load("sheetAK")); m = a[..., 3] > 0
lab, n = ndimage.label(m)
sizes = ndimage.sum(m, lab, range(1, n + 1))
ps = []
for k in [i + 1 for i in range(n) if sizes[i] > 3000]:
    ys, xs = np.where(lab == k)
    sub = a.copy(); sub[lab != k, 3] = 0
    ps.append((xs.mean() / a.shape[1], ys.mean() / a.shape[0], Image.fromarray(sub, "RGBA").crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))))
rows = [sorted([p for p in ps if lo <= p[1] < hi], key=lambda p: p[0]) for lo, hi in ((0, 0.36), (0.36, 0.62), (0.62, 1.01))]
print("AK rows:", [len(r) for r in rows])
names = [["patent1", "patent2", "patent3", "paper_stack"], ["sheet1", "sheet2", "sheet3", "sheet4"],
         ["watch", "bucket", "brush", "hammer", "cap"]]
for r, nm in zip(rows, names):
    for p, name in zip(r, nm):
        p[2].save(f"proj/cut/{name}.png"); print("  ", name, p[2].size)

# the white paper inside the watch chain's loop goes see-through (the clock face stays)
w = np.asarray(Image.open("proj/cut/watch.png")).copy()
white = (w[..., :3].min(-1) > 222) & (w[..., 3] > 0)
lab, n = ndimage.label(white)
for k in range(1, n + 1):
    ys, xs = np.where(lab == k)
    if len(ys) > 1500 and ys.mean() < 0.55 * w.shape[0]:
        w[lab == k, 3] = 0
Image.fromarray(w, "RGBA").save("proj/cut/watch.png"); print("watch: chain loop cleared")
