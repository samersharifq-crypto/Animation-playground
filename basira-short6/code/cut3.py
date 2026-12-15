import sys, numpy as np
from PIL import Image
from rembg import new_session, remove
from scipy import ndimage
S = new_session("isnet-general-use")
src, name, minpx = sys.argv[1], sys.argv[2], int(sys.argv[3])
im = Image.open(src).convert("RGB")
m = np.asarray(remove(im, session=S, only_mask=True)) > 128
m = ndimage.binary_fill_holes(ndimage.binary_closing(m, iterations=2))
lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=12))
a = np.asarray(im.convert("RGBA")).copy()
out = []
for k in range(1, n + 1):
    mk = (lab == k) & m
    if mk.sum() < minpx: continue
    ys, xs = np.where(mk)
    sub = a.copy(); sub[..., 3] = (mk * 255).astype(np.uint8)
    out.append((ys.mean() // 400, xs.mean(), Image.fromarray(sub).crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))))
out.sort(key=lambda p: (p[0], p[1]))
for j, (_, _, p) in enumerate(out):
    p.save(f"/home/user/v3/cut/{name}_{j}.png"); print(name, j, p.size)
