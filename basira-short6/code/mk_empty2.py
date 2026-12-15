# Short 6: her hands after the mouse leaps out. Rebuild of mk_empty.py:
# the mouse's pixels become see-through above the cup and painted palm below it, instead of a smeared blob.
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
D = sys.argv[1] if len(sys.argv) > 1 else "cut4/"
a = np.asarray(Image.open(D + "inj_0.png").convert("RGBA")).astype(np.float32)
H, W = a.shape[:2]
rgb = a[..., :3]; mx = rgb.max(2); mn = rgb.min(2)
sat = (mx - mn) / (mx + 1)
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
yy, xx = np.mgrid[0:H, 0:W]
op = a[..., 3] > 0
box = (xx < 172) & (yy > 368) & (yy < 482) & op
skin = (r - b > 45) & (r > 150) & (sat > 0.22) & ~((r - g < 45) & (b > 110))      # hands: warm and saturated
fur = box & (sat < 0.24) & (mx < 225)
m = ndimage.binary_closing(fur, iterations=4)
m = ndimage.binary_fill_holes(m)                                                 # ears, eye, nose inside the head
lab, n = ndimage.label(m); sz = ndimage.sum(m, lab, range(1, n + 1))
m = lab == (np.argmax(sz) + 1)
m = ndimage.binary_fill_holes(ndimage.binary_closing(m, iterations=8))
m = ndimage.binary_dilation(m, iterations=3) & box                               # take the ink outline too
# ears stick out of the closing: grow into low-skin pinkish pixels that touch the head
ears = box & (yy < 420) & (xx > 85) & (xx < 135) & (sat > 0.1) & ~skin
m |= ndimage.binary_dilation(ears & ndimage.binary_dilation(m, iterations=6), iterations=2)
# keep the visible fingers: skin pixels well away from the fur stay
keep = skin & ~ndimage.binary_dilation(fur, iterations=2)
m &= ~keep
thigh = box & op & ~skin & (r - b < 50) & (mx < 175) & (yy > 440) & (xx < 135)   # grey fur in the palm, not the brown ink
m |= ndimage.binary_dilation(thigh, iterations=1) & ~keep & ((r - b < 52) | (mx < 120) & (r - b < 58))
# tail hanging below the hands
tail = op & (xx < 47) & (yy < 640) & (yy > 455 + 0.95 * xx)                     # everything under the hand's lower-left edge
a[tail, 3] = 0
# the inside of the cup: palm under an arc from the far fingertips to the far hand under the chin
arc_x = np.array([10, 40, 80, 120, 160, 172.]); arc_y = np.array([432, 444, 449, 447, 444, 444.])
top = np.interp(xx, arc_x, arc_y)
palm = m & (yy >= top)
a[m & ~palm, 3] = 0
skin_px = rgb[keep & box]
base = np.median(skin_px, 0); shade = np.percentile(skin_px, 20, 0)
depth = np.clip((yy - top) / 14.0, 0, 1)[..., None]                              # darker deep in the cup, lighter at the rim
col = shade * 0.9 * (1 - depth) + base * depth
rng = np.random.default_rng(3)
col = col + ndimage.gaussian_filter(rng.standard_normal((H, W)), 1.2)[..., None] * 5
a[..., :3] = np.where(palm[..., None], col, rgb)
a[palm, 3] = 255
out = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
d = ImageDraw.Draw(out)                                                          # ink rim of the far hand
px = np.where(palm.any(0))[0]
pts = [(x, float(np.interp(x, arc_x, arc_y))) for x in range(int(px.min()) + 2, int(px.max()) - 1)]
d.line(pts, fill=(112, 68, 44, 225), width=2, joint="curve")
# soften only the new edges, and drop crumbs (ear tip, whiskers) left floating above the cup
al = np.asarray(out).astype(np.float32)
o = al[..., 3] > 20; lab, n = ndimage.label(o); sz = ndimage.sum(o, lab, range(1, n + 1))
crumbs = o & (lab != np.argmax(sz) + 1) & (xx < 190) & (yy > 360) & (yy < 500)
al[crumbs, 3] = 0
ring = ndimage.binary_dilation(m, iterations=2) & ~ndimage.binary_erosion(m, iterations=2)
al[..., 3] = np.where(ring, ndimage.gaussian_filter(al[..., 3], 0.8), al[..., 3])
Image.fromarray(np.clip(al, 0, 255).astype(np.uint8), "RGBA").save(D + "inj_empty.png")
