import numpy as np
from PIL import Image
from scipy import ndimage
a = np.asarray(Image.open("cut/inj_0.png").convert("RGBA")).astype(np.float32)
H, W = a.shape[:2]
rgb = a[..., :3]; mx = rgb.max(2); mn = rgb.min(2)
sat = (mx - mn) / (mx + 1)
yy, xx = np.mgrid[0:H, 0:W]
reg = (xx < 175) & (yy > 365) & (yy < 470) & (a[..., 3] > 0)
fur = reg & (sat < 0.3) & (mx < 215)
m = ndimage.binary_fill_holes(ndimage.binary_closing(fur, iterations=5))
lab, n = ndimage.label(m); sz = ndimage.sum(m, lab, range(1, n + 1))
m = ndimage.binary_dilation(lab == (np.argmax(sz) + 1), iterations=6) & reg
tail = (xx < 45) & (yy > 470) & (yy < 640) & (sat < 0.47) & (a[..., 3] > 0)
tail = ndimage.binary_dilation(tail, iterations=2) & (xx < 47) & (yy > 476)
a[tail, 3] = 0
_, (iy, ix) = ndimage.distance_transform_edt(m, return_indices=True)
op = a[..., 3] > 128
a[m, 3] = np.where(op[iy[m], ix[m]], 255, 0)
# colour for filled opaque pixels: smooth average of nearby opaque non-mask pixels
src = (~m) & op
w = ndimage.gaussian_filter(src.astype(np.float32), 6)
for c in range(3):
    w2 = ndimage.gaussian_filter(src.astype(np.float32), 16)
    v2 = ndimage.gaussian_filter(np.where(src, rgb[..., c], 0), 16) / (w2 + 1e-6)
    v = ndimage.gaussian_filter(np.where(src, rgb[..., c], 0), 6) / (w + 1e-6)
    v = np.where(w > 0.05, v, v2)
    a[..., c] = np.where(m, v, a[..., c])
al = a[..., 3]
a[..., 3] = np.where(m, ndimage.gaussian_filter(al, 1.2), al)
Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA").save("cut/inj_empty.png")
