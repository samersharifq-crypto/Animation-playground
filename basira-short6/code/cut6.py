# Short 6: rembg isnet matte per sheet (the repo's proven method), split into pieces, solidify the inside.
# -> cut2/<sheet>_<j>.png ordered top row then bottom row, left -> right (same order as the first cut)
import sys, numpy as np
from PIL import Image
from scipy import ndimage
from rembg import remove, new_session
SRC = "/mnt/project-files/basira/short6/src/"
SHEETS = {"C8_objects": 6, "G6_gremlins": 4, "L6_lab_objects": 5, "M6_mouse": 4, "M6_oldmouse_fix": 2,
          "MH6_mouse_heads": 3, "P10_dinner": 1, "P8_hard_days": 6, "P9_good_days": 4, "SC6_scientist": 4}
S = new_session("isnet-general-use")
def solid(al, er=4):
    core = ndimage.binary_erosion(ndimage.binary_fill_holes(al > 110), iterations=er)
    return np.maximum(al, core * 255.0)
for name, n in SHEETS.items():
    if len(sys.argv) > 1 and name not in sys.argv[1:]: continue
    im = Image.open(SRC + name + ".jpg").convert("RGB"); W, H = im.size; rgb = np.asarray(im)
    a = np.array(remove(im, session=S, only_mask=True)).astype(np.float32)
    a[int(H * 0.90):, int(W * 0.90):] = 0                       # Gemini corner mark
    m = ndimage.binary_closing(a > 60, iterations=6)
    lab, k = ndimage.label(ndimage.binary_dilation(m, iterations=12)); s = ndimage.sum(m, lab, range(1, k + 1))
    big = np.argsort(s)[::-1][:n] + 1
    info = []
    for b in big:
        ys, xs = np.where(lab == b)
        row = int(ys.mean() > H / 2) if n > 3 else 0
        info.append((row, xs.mean(), b, (ys.min(), ys.max() + 1, xs.min(), xs.max() + 1)))
    for j, (r, x, b, (y0, y1, x0, x1)) in enumerate(sorted(info)):
        al = solid(a * (lab == b))
        out = np.dstack([rgb, np.clip(al, 0, 255).astype(np.uint8)])[y0:y1, x0:x1]
        Image.fromarray(out, "RGBA").save(f"/home/user/c3_{name}_{j}.png"); print(f"{name}_{j}", x1 - x0, y1 - y0)
