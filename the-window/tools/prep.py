"""Turns the generated collage images into the film's assets (run once).
   usage: python3 the-window/tools/prep.py <folder with the source jpgs>"""
import sys, os, json
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
SRC = sys.argv[1]; OUT = os.path.join(os.path.dirname(__file__), '..', 'img')
meta = {}

def save(im, name, q=88):
    im.save(os.path.join(OUT, name + '.webp'), quality=q, method=5); meta[name] = im.size

def cut(name, holes=False, maxw=1000, split=False, canvas=False, fade_below=None, out=None):
    """white background -> transparency. canvas=True keeps the whole picture area (portraits stay registered)."""
    im = Image.open(os.path.join(SRC, name + '.jpg')).convert('RGB')
    a = np.asarray(im).astype(np.int16).copy()
    if fade_below:      # a faded ghost picture under the objects: wash it out
        y0 = int(fade_below * a.shape[0]); sub = a[y0:]; sub[sub.min(2) > 150] = 255
    white = (a.min(2) > 240) & (a.max(2) - a.min(2) < 10)
    lab, n = ndimage.label(white)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    if holes:
        sz = ndimage.sum(white, lab, range(1, n + 1)); edge |= set(np.where(sz > 20000)[0] + 1)
    bg = np.isin(lab, list(edge))
    fg = ndimage.binary_erosion(ndimage.binary_opening(~bg, iterations=2), iterations=2)
    l2, n2 = ndimage.label(fg); sz = ndimage.sum(fg, l2, range(1, n2 + 1))
    keep = np.where(sz > 9000)[0] + 1
    parts = [np.isin(l2, keep)] if not split else [l2 == k for k in sorted(keep, key=lambda k: np.where(l2 == k)[1].mean())]
    for i, m in enumerate(parts):
        alpha = ndimage.gaussian_filter(m.astype(float), 1.0)
        o = Image.fromarray(np.dstack([np.asarray(im), (alpha * 255).astype(np.uint8)]), 'RGBA')
        if not canvas:
            ys, xs = np.where(m); o = o.crop((xs.min() - 4, ys.min() - 4, xs.max() + 5, ys.max() + 5))
        if o.width > maxw: o = o.resize((maxw, int(o.height * maxw / o.width)), Image.LANCZOS)
        save(o, (out or name) + (str(i) if split else ''))

for n in ['parents', 'baby', 'child', 'grad', 'ref', 'm40', 'm60', 'm80', 'back']: cut('p_' + n, canvas=True, maxw=1200)
cut('desks', maxw=1400); cut('clock', maxw=500); cut('phone', maxw=400); cut('frame', holes=True)
cut('shutters', split=True, maxw=400); cut('friends', split=True, maxw=700); cut('pages', split=True, maxw=300)
cut('caps', split=True, maxw=420, fade_below=.6); cut('party', split=True, maxw=420, fade_below=.6)

im = Image.open(os.path.join(SRC, 'sky.jpg')).convert('RGB'); a = np.asarray(im).astype(int)
m = ~((a.min(2) > 247) & (a.max(2) - a.min(2) < 6))
cols = np.where(m.mean(0) > .8)[0]; rows = np.where(m[:, cols.min() + 20:cols.max() - 20].mean(1) > .8)[0]
save(im.crop((cols.min() + 6, rows.min() + 6, cols.max() - 5, rows.max() - 5)).convert('RGBA'), 'sky')
for w in ['home', 'class', 'uni', 'party', 'office', 'old']:
    im = Image.open(os.path.join(SRC, 'w_' + w + '.jpg')).convert('RGB')
    save(im.crop((0, 0, im.width, im.height - 8)).resize((1080, 1920), Image.LANCZOS).convert('RGBA'), 'w_' + w, 84)

open(os.path.join(OUT, 'sizes.js'), 'w').write('window.SIZES_DATA = ' + json.dumps(meta) + ';\n')
names = list(meta); sheet = Image.new('RGB', (2400, 300 * ((len(names) + 7) // 8)), (24, 34, 54))
for i, k in enumerate(names):
    t = Image.open(os.path.join(OUT, k + '.webp')).convert('RGBA'); t.thumbnail((290, 290))
    sheet.paste(t, ((i % 8) * 300 + 5, (i // 8) * 300 + 5), t)
sheet.save(os.path.join(SRC, '..', 'sheet.png'))
