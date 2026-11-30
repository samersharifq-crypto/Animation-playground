"""Turns the generated collage images into the film's assets (run once).
   usage: python3 the-window/tools/prep.py <folder with the source jpgs>"""
import sys, os, json
import numpy as np
from PIL import Image
from scipy import ndimage
SRC = sys.argv[1]; OUT = os.path.join(os.path.dirname(__file__), '..', 'img')
meta = {}

def save(im, name, q=86, cx=None):
    im.save(os.path.join(OUT, name + '.webp'), quality=q, method=5)
    meta[name] = [im.width, im.height, round(cx if cx is not None else im.width / 2)]

def cut(name, W=1400, split=False, crop=None, fade_below=None, holes=False, canvas=False, minpx=6000, tol=None):
    """white background -> transparency; split=True saves each separate piece as name_0, name_1 ... from left to right"""
    im = Image.open(os.path.join(SRC, name + '.jpg')).convert('RGB')
    if crop: im = im.crop((0, 0, im.width, int(im.height * crop)))
    im = im.resize((W, int(im.height * W / im.width)), Image.LANCZOS)
    a = np.asarray(im).astype(np.int16).copy()
    if fade_below: sub = a[int(fade_below * a.shape[0]):]; sub[sub.min(2) > 150] = 255
    white = (a.min(2) > 240) & (a.max(2) - a.min(2) < 10)
    if tol:     # an off-white backdrop: anything close to the corner colour is background
        ref = np.median(np.concatenate([a[:8, :8].reshape(-1, 3), a[-8:, -8:].reshape(-1, 3), a[:8, -8:].reshape(-1, 3), a[-8:, :8].reshape(-1, 3)]), 0)
        white = np.abs(a - ref).max(2) < tol
    lab, n = ndimage.label(white)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    if holes:
        sz = ndimage.sum(white, lab, range(1, n + 1)); edge |= set(np.where(sz > 20000)[0] + 1)
    bg = np.isin(lab, list(edge))
    fg = ndimage.binary_erosion(ndimage.binary_opening(~bg, iterations=2), iterations=1)
    l2, n2 = ndimage.label(fg); sz = ndimage.sum(fg, l2, range(1, n2 + 1)); keep = np.where(sz > minpx)[0] + 1
    parts = [np.isin(l2, keep)] if not split else [l2 == k for k in sorted(keep, key=lambda k: np.where(l2 == k)[1].mean())]
    for i, m in enumerate(parts):
        alpha = ndimage.gaussian_filter(m.astype(float), .8)
        o = Image.fromarray(np.dstack([np.asarray(im), (alpha * 255).astype(np.uint8)]), 'RGBA')
        ys, xs = np.where(m); cx = xs.mean()
        if not canvas:
            x0 = max(xs.min() - 3, 0); o = o.crop((x0, max(ys.min() - 3, 0), xs.max() + 4, ys.max() + 4)); cx -= x0
        save(o, name + ('_%d' % i if split else ''), cx=cx)

# him, at every age: sheets with two poses, and single poses
for n in ['baby', 'child', 'teen', 'grad', 'partyw', 'run40', 'run50', 'run60', 'jog70', 'cane']: cut(n, split=True)
for n in ['child_p', 'teen_p', 'grad_p', 'jog70_p', 'cane_p', 'shock', 'parents']: cut(n, W=1050)
cut('kneel'); cut('car')
# things
cut('poles', W=1000, split=True); cut('toys', split=True, crop=.72); cut('birds', split=True, crop=.68, W=1000)
cut('leaves', split=True, crop=.62, W=1000, minpx=3000); cut('gadgets', split=True, crop=.7); cut('clouds', split=True, crop=.8, minpx=20000)
cut('sun', W=600, tol=16); cut('moon', W=600, tol=10); cut('chair', W=700); cut('house', W=2272, crop=.855)
for n in ['oldparents', 'youth_a', 'youth_b']: cut(n, W=1050)
cut('skyline', W=2000); cut('hills', W=2000); cut('refl', W=900); cut('frame', W=1000, holes=True); cut('shutters', W=1000, split=True); cut('pages', W=1000, split=True)
cut('friends', split=True); cut('caps', split=True, fade_below=.6, W=1200); cut('party', split=True, fade_below=.6, W=1200)
# the places: the white sky becomes see-through, so the window can hang behind the roofs
for n in ['street', 'school', 'uni', 'city', 'night', 'autumn', 'office', 'shop', 'barren']: cut('b_' + n, W=2272, canvas=True, minpx=30000)
im = Image.open(os.path.join(SRC, 'b_home.jpg')).convert('RGB'); save(im.resize((2272, int(im.height * 2272 / im.width)), Image.LANCZOS).convert('RGBA'), 'b_home')
# the ground: a band of the pavement picture, mirrored so it tiles
g = Image.open(os.path.join(SRC, 'ground.jpg')).convert('RGB'); g = g.crop((0, int(g.height * .475), g.width, int(g.height * .76))).resize((1600, 300), Image.LANCZOS)
t = Image.new('RGB', (3200, 300)); t.paste(g, (0, 0)); t.paste(g.transpose(Image.FLIP_LEFT_RIGHT), (1600, 0)); save(t.convert('RGBA'), 'ground', 82)
s = Image.open(os.path.join(SRC, 'sky.jpg')).convert('RGB'); a = np.asarray(s).astype(int)
m = ~((a.min(2) > 247) & (a.max(2) - a.min(2) < 6)); cols = np.where(m.mean(0) > .8)[0]; rows = np.where(m[:, cols.min() + 20:cols.max() - 20].mean(1) > .8)[0]
save(s.crop((cols.min() + 6, rows.min() + 6, cols.max() - 5, rows.max() - 5)).convert('RGBA'), 'sky')

open(os.path.join(OUT, 'sizes.js'), 'w').write('window.SIZES_DATA = ' + json.dumps(meta) + ';\n')
names = [k for k in meta if not k.startswith('b_')]; sheet = Image.new('RGB', (2400, 200 * ((len(names) + 11) // 12)), (24, 34, 54))
for i, k in enumerate(names):
    t = Image.open(os.path.join(OUT, k + '.webp')).convert('RGBA'); t.thumbnail((190, 170))
    sheet.paste(t, ((i % 12) * 200 + 5, (i // 12) * 200 + 5), t)
sheet.save(os.path.join(SRC, '..', 'sheet.png'))
print(' '.join(names))
