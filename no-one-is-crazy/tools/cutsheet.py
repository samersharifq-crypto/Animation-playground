"""Cut separate items off a sheet with a plain light background into transparent PNGs.
usage: python3 tools/cutsheet.py images/E2.png cutouts/E2 [min_area] [name]"""
import sys, glob, os
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
src, out = sys.argv[1], sys.argv[2]
min_area = int(sys.argv[3]) if len(sys.argv) > 3 else 5000
name = sys.argv[4] if len(sys.argv) > 4 else 'piece'
os.makedirs(out, exist_ok=True)
im = Image.open(src).convert('RGB'); W, H = im.size
hsv = np.asarray(im.convert('HSV')).astype(int)
S, V = int(os.environ.get('SAT', 38)), int(os.environ.get('VAL', 170))
m = (hsv[..., 1] > S) | (hsv[..., 2] < V)
m = ndimage.binary_closing(m, iterations=4); m = ndimage.binary_fill_holes(m); m = ndimage.binary_opening(m, iterations=2)
lab, _ = ndimage.label(m); k = 0
for i, sl in enumerate(ndimage.find_objects(lab)):
    if (lab[sl] == i + 1).sum() < min_area: continue
    y0, y1 = max(sl[0].start - 6, 0), min(sl[0].stop + 6, H); x0, x1 = max(sl[1].start - 6, 0), min(sl[1].stop + 6, W)
    mk = (lab[y0:y1, x0:x1] == i + 1)
    if os.environ.get('HULL'):  # fill bites along pale edges with the convex hull
        from scipy.spatial import ConvexHull
        from PIL import ImageDraw
        pts = np.argwhere(mk)[:, ::-1]; hv = pts[ConvexHull(pts).vertices]
        hm = Image.new('L', (mk.shape[1], mk.shape[0]), 0); ImageDraw.Draw(hm).polygon([tuple(map(int, q)) for q in hv], fill=255)
        mk = np.asarray(hm) > 0
    a = Image.fromarray((mk * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(1.2))
    p = im.crop((x0, y0, x1, y1)).convert('RGBA'); p.putalpha(a)
    k += 1; p.save(f'{out}/{name}-{k:02d}.png'); print(name, k, p.size)
fs = sorted(glob.glob(f'{out}/*.png'))
sheet = Image.new('RGB', (sum(Image.open(f).width // 3 + 10 for f in fs), max(Image.open(f).height // 3 for f in fs) + 10), (40, 40, 40)); x = 0
for f in fs:
    p = Image.open(f); p = p.resize((p.width // 3, p.height // 3)); sheet.paste(p, (x, 5), p); x += p.width + 10
sheet.save(os.environ.get('CHECK', '/tmp/cutcheck.jpg'))
