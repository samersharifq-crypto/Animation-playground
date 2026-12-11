"""Cut out the part-6 images (AU-AZ). Run once from apple-question/:  python3 part6/part6_prep.py"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
import numpy as np
from PIL import Image
from scipy import ndimage
import basira_engine as E

E.setup("proj", None)

# AX: modern young man, chin on hand, at his own small desk (kept: it is the desk the apple sits on in that shot)
E.cutout("man_think", "src/AX.jpg", border=10)
# AY: the same man seen over his shoulder
E.cutout("man_back", "src/AY.jpg", border=10)
for n in ("man_think", "man_back"): print(n, E.load(n).size)

# AW: eight blank tags on twine and a phone -> qtag1..8 (left to right, top to bottom) and phone
E.cutout("sheetAW", "src/AW.jpg", border=7, min_hole=10 ** 9)
a = np.asarray(E.load("sheetAW")); m = a[..., 3] > 0
lab, n = ndimage.label(m)
sizes = ndimage.sum(m, lab, range(1, n + 1))
ps = []
for k in [i + 1 for i in range(n) if sizes[i] > 3000]:
    ys, xs = np.where(lab == k)
    sub = a.copy(); sub[lab != k, 3] = 0
    ps.append((xs.mean() / a.shape[1], ys.mean() / a.shape[0], ys.max() - ys.min(), xs.max() - xs.min(),
               Image.fromarray(sub, "RGBA").crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))))
for x, y, h, w, im in ps: print("AW", round(x, 2), round(y, 2), im.size)
# the phone is the piece with the darkest-grey solid body and largest area near the right middle
phone = max(ps, key=lambda p: (p[0] > 0.6) * (0.3 < p[1] < 0.7) * p[2] * p[3])
phone[4].save("proj/cut/phone.png"); print("phone", phone[4].size)
tags = sorted([p for p in ps if p is not phone], key=lambda p: (round(p[1] * 3), p[0]))
for i, p in enumerate(tags): p[4].save(f"proj/cut/qtag{i + 1}.png"); print(f"qtag{i + 1}", p[4].size)
