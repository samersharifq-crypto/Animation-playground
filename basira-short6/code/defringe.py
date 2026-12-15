import sys, numpy as np
from PIL import Image
from scipy import ndimage
def defringe(path, erode=2, sigma=0.9):
    a = np.asarray(Image.open(path).convert("RGBA")).astype(np.float32)
    al = a[..., 3] > 200
    core = ndimage.binary_erosion(al, iterations=erode)
    _, (iy, ix) = ndimage.distance_transform_edt(~core, return_indices=True)
    rgb = a[..., :3][iy, ix]                      # edge pixels take the colour just inside
    m = ndimage.binary_erosion(al, iterations=1).astype(np.float32)
    alpha = np.clip(ndimage.gaussian_filter(m, sigma) * 1.15, 0, 1) * 255
    out = np.dstack([rgb, alpha]).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(path)
for p in sys.argv[1:]:
    defringe(p)
