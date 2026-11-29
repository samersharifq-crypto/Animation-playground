"""Turns the generated collage images into the film's assets (run once):
   cut-outs with transparency, their blank paper backs, and the planes of the 3D room.
   usage: python3 the-window/tools/prep.py <folder with the source jpgs>"""
import sys, os, json
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
SRC = sys.argv[1]; OUT = os.path.join(os.path.dirname(__file__), '..', 'img')
rng = np.random.default_rng(5)
meta = {}

def save(im, name, q=90):
    im.save(os.path.join(OUT, name + '.webp'), quality=q, method=5)
    meta[name] = im.size

def cut(name, holes=False, maxw=1400, split=False):
    im = Image.open(os.path.join(SRC, name + '.jpg')).convert('RGB')
    a = np.asarray(im).astype(np.int16)
    white = (a.min(2) > 240) & (a.max(2) - a.min(2) < 10)
    lab, n = ndimage.label(white)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    if holes:
        sz = ndimage.sum(white, lab, range(1, n + 1))
        edge |= set(np.where(sz > 20000)[0] + 1)
    bg = np.isin(lab, list(edge))
    fg = ndimage.binary_erosion(ndimage.binary_opening(~bg, iterations=2), iterations=2)
    l2, n2 = ndimage.label(fg); sz = ndimage.sum(fg, l2, range(1, n2 + 1))
    keep = np.where(sz > 4000)[0] + 1
    parts = [np.isin(l2, keep)] if not split else [l2 == k for k in sorted(keep, key=lambda k: np.where(l2 == k)[1].mean())]
    for i, m in enumerate(parts):
        alpha = ndimage.gaussian_filter(m.astype(float), 1.0)
        rgba = np.dstack([np.asarray(im), (alpha * 255).astype(np.uint8)])
        ys, xs = np.where(m); box = (xs.min() - 4, ys.min() - 4, xs.max() + 5, ys.max() + 5)
        o = Image.fromarray(rgba, 'RGBA').crop(box)
        if o.width > maxw: o = o.resize((maxw, int(o.height * maxw / o.width)), Image.LANCZOS)
        nm = name + (str(i) if split else '')
        save(o, nm)
        # the blank back of the paper: a cream silhouette with a little grain
        al = np.asarray(o)[..., 3]
        g = ndimage.gaussian_filter(rng.standard_normal(al.shape), 2) * 9 + rng.standard_normal(al.shape) * 4
        back = np.dstack([np.clip(c + g, 0, 255) for c in (226, 214, 192)] + [al]).astype(np.uint8)
        save(Image.fromarray(back, 'RGBA'), nm + '_back', 80)

for n in ['baby', 'age6', 'age20', 'age40', 'age60', 'age80', 'toys', 'chair', 'hand_old', 'hand_child']: cut(n)
cut('desk'); cut('frame', holes=True); cut('shutters', split=True)

# the sky: one tall strip from dawn to night
im = Image.open(os.path.join(SRC, 'sky.jpg')).convert('RGB'); a = np.asarray(im).astype(int)
m = ~((a.min(2) > 247) & (a.max(2) - a.min(2) < 6))
cols = np.where(m.mean(0) > .8)[0]; rows = np.where(m[:, cols.min() + 20:cols.max() - 20].mean(1) > .8)[0]
sky = im.crop((cols.min() + 6, rows.min() + 6, cols.max() - 5, rows.max() - 5))
sky = sky.resize((sky.width * 2, sky.height * 2), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 60))
save(sky.convert('RGBA'), 'sky', 88)

# the room: back wall (hole patched over, the film cuts its own arched window), floor, and a bright sepia twin
room = Image.open(os.path.join(SRC, 'room.jpg')).convert('RGB')
wall = np.asarray(room.crop((84, 116, 1354, 1534))).copy()
hx0, hx1, hy0, hy1 = 449 - 84 - 26, 990 - 84 + 26, 348 - 116 - 26, 1144 - 116 + 26
mid = (hx0 + hx1) // 2
for x in range(hx0, hx1):
    sx = 2 * hx0 - x - 1 if x < mid else 2 * hx1 - x
    wall[hy0:hy1, x] = wall[hy0:hy1, int(np.clip(sx, 0, wall.shape[1] - 1))]
# soften the seam down the middle of the patch
band = wall[hy0:hy1, mid - 30:mid + 30].astype(float)
wall[hy0:hy1, mid - 30:mid + 30] = ndimage.gaussian_filter(band, (0, 9, 0)).astype(np.uint8)
wall = Image.fromarray(wall)
floor = room.transform((1400, 1500), Image.QUAD, (84, 1534, 0, 2566, 1438, 2566, 1354, 1534), Image.BICUBIC)

def bright(im):
    g = np.asarray(im.convert('L')).astype(float) / 255
    g = np.clip(g * 2.6, 0, 1) ** 0.55
    lo, hi = np.array([84, 62, 44.]), np.array([238, 224, 198.])
    return Image.fromarray((lo + (hi - lo) * g[..., None]).astype(np.uint8))
# the arched opening: the inside of the window frame, placed where the film hangs the frame
# (world units: wall 1400 x 1563, frame 600 wide, centred at x=+130, y=-1130 from the floor)
fr = np.asarray(Image.open(os.path.join(OUT, 'frame.webp')))[..., 3] < 128
lab, n = ndimage.label(fr)
edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
inner = ndimage.binary_dilation(~np.isin(lab, list(edge)) & fr, iterations=14)
k = 600 / fr.shape[1] * (1270 / 1400)
inner = Image.fromarray((inner * 255).astype(np.uint8)).resize((int(fr.shape[1] * k), int(fr.shape[0] * k)), Image.LANCZOS)
hole = Image.new('L', wall.size, 0)
hole.paste(inner, (int((130 - 300 + 700) * 1270 / 1400), int((-1130 - 600 * fr.shape[0] / fr.shape[1] / 2 + 1563) * 1270 / 1400)))
alpha = Image.eval(hole, lambda v: 255 - v)
for nm, im_ in (('wall', wall), ('floor', floor), ('side', wall)):
    for tone, v in (('_dark', im_), ('_bright', bright(im_))):
        v = v.convert('RGBA')
        if nm == 'wall': v.putalpha(alpha)
        save(v, nm + tone, 86)

open(os.path.join(OUT, 'sizes.js'), 'w').write('window.SIZES_DATA = ' + json.dumps(meta) + ';\n')
# contact sheet to eyeball the cut-outs
names = [k for k in meta if not k.endswith('_dark') and not k.endswith('_bright')]
sheet = Image.new('RGB', (2400, 300 * ((len(names) + 7) // 8)), (24, 34, 54))
for i, k in enumerate(names):
    t = Image.open(os.path.join(OUT, k + '.webp')).convert('RGBA'); t.thumbnail((290, 290))
    sheet.paste(t, ((i % 8) * 300 + 5, (i // 8) * 300 + 5), t)
sheet.save(os.path.join(SRC, '..', 'sheet.png'))
