"""Turns the generated collage images into the film's assets.

Cut-outs on white get their background removed and a rough cream paper border (img/<name>.png).
Sheets with several objects are split into pieces, left to right then top to bottom (img/<name>-<i>.png).
Backgrounds are cropped to 9:16 and saved as JPEG (img/<name>.jpg).

usage: python3 star-of-the-week/tools/prep.py <folder with the uploaded images>
"""
import os, sys, json
import numpy as np
from PIL import Image
from scipy import ndimage

SRC = sys.argv[1]
OUT = os.path.join(os.path.dirname(__file__), "..", "img")
CREAM = (246, 239, 224)

# name -> upload id (the approved version of each image)
CUT = {
    "A1": "726daec9", "A3": "a26dee92", "A4": "3e272e1f", "A5": "3113aadd", "A6": "93958844",
    "A7": "a6e019a8", "A9": "368db1ca", "B5": "9d9c1732", "C1": "0d19bc1f", "C2": "5852527b",
    "C3": "c3e56c6f", "C4": "00ae9252", "D1": "8615489f", "F3": "489b5499", "F4": "1b823f4b",
    "F5": "66632951", "F10": "b4a4572c", "F16": "c4341541", "F19": "04dfbef8", "F21": "8f85002c",
    "F22": "0fec8142", "F23": "5c9c8bc6", "F24": "1064ce6d", "F25": "b16884be", "F27": "57094183",
    "F28": "88225e52", "F30": "d52cbea0", "F31": "6c0529e9", "F32": "35dd0a1a", "F33": "55137951",
    "F34": "cbc61ef0", "F35": "a4f758bd", "F38": "e383074a", "F39": "bcf55d10", "F40": "f2d14e8a",
    "F41": "c916556d", "F43": "99b5a17a", "F44": "7fdfbbd4", "F45": "d8c31c38", "F46": "b33e155d",
    "F47": "318b07fa", "F50": "47a6b103", "F53": "08b1a8f1", "F54": "ab4a9734", "F56": "7df21d32",
}
SHEET = {
    "A8": "7ffa1d81", "B1": "d56e1b89", "B2": "5274c116", "B3": "f9b667ba", "B4": "84c355f7",
    "D2": "c27a3507", "D3": "ea14f14d", "D4": "196c9c7d", "F1": "33465b2a", "F2": "23b2ad49",
    "F6": "2a12783f", "F9": "bc5fb599", "F11": "f67ecbd8", "F12": "f38e5a4d", "F13": "c016d90e",
    "F14": "18190a63", "F17": "cc3fa1ae", "F20": "3c3c692f", "F26": "6758421c", "F29": "8d7a5e86",
    "F42": "795ae5ed", "F48": "b9cd520c", "F49": "9a89ed35", "F51": "99826257", "F52": "b0139f1b",
    "F55": "6f5b6dbe", "F57": "8b7523ff", "F58": "455c7dcb", "F59": "335e9f73",
}
BG = {"E1": "14c2bef9", "E2": "200bcd58", "E3": "eca381dd", "E4": "43f24a56", "E5": "29721322",
      "E6": "cb5431ca", "E7": "ba18160d", "E8": "8c370cf7", "F61": "608121a0"}


def find(uid):
    for f in os.listdir(SRC):
        if f.startswith(uid):
            return os.path.join(SRC, f)
    raise FileNotFoundError(uid)


def mask_of(im):
    """Foreground = everything that is not the near-white paper the object was photographed on."""
    a = np.asarray(im.convert("RGB")).astype(np.int16)
    # sample the backdrop from the corners so off-white and grey backdrops both work
    corners = np.concatenate([a[:20, :20].reshape(-1, 3), a[:20, -20:].reshape(-1, 3),
                              a[-20:, :20].reshape(-1, 3), a[-20:, -20:].reshape(-1, 3)])
    ref = np.median(corners, axis=0)
    diff = np.abs(a - ref).max(axis=2)
    sat = a.max(axis=2) - a.min(axis=2)
    back = (diff < 26) & (sat < 22)
    lab, _ = ndimage.label(back)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    sizes = ndimage.sum(back, lab, range(1, lab.max() + 1))
    holes = set(np.where(sizes > 0.004 * back.size)[0] + 1) - edge
    bg = np.isin(lab, list(edge | holes))
    fg = ndimage.binary_opening(~bg, iterations=2)
    fg = ndimage.binary_fill_holes(ndimage.binary_closing(fg, iterations=4))
    return fg, bg


def paper_border(im, fg, bg, border, seed):
    rng = np.random.default_rng(seed)
    dist = ndimage.distance_transform_edt(~fg)
    n1 = ndimage.gaussian_filter(rng.standard_normal(fg.shape), 6); n1 /= np.abs(n1).max() + 1e-6
    n2 = ndimage.gaussian_filter(rng.standard_normal(fg.shape), 1.2); n2 /= np.abs(n2).max() + 1e-6
    paper = ndimage.binary_fill_holes(dist <= border + 4 * n1 + 2 * n2)
    paper &= ~ndimage.binary_erosion(bg, iterations=border + 6)
    rgba = np.zeros(fg.shape + (4,), np.uint8)
    rgba[paper, :3] = CREAM; rgba[paper, 3] = 255
    rgba[fg, :3] = np.asarray(im.convert("RGB"))[fg]
    rgba[fg, 3] = 255
    return rgba


def crop_save(rgba, path, maxside=1100):
    ys, xs = np.where(rgba[..., 3] > 0)
    im = Image.fromarray(rgba[max(ys.min() - 4, 0):ys.max() + 5, max(xs.min() - 4, 0):xs.max() + 5], "RGBA")
    s = min(1.0, maxside / max(im.size))
    if s < 1: im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    im.save(path, optimize=True)
    return im.size


def main():
    os.makedirs(OUT, exist_ok=True)
    meta = {}
    for name, uid in CUT.items():
        im = Image.open(find(uid))
        fg, bg = mask_of(im)
        border = max(5, int(min(im.size) * 0.006))
        meta[name] = crop_save(paper_border(im, fg, bg, border, hash(name) % 1000), os.path.join(OUT, name + ".png"))
    for name, uid in SHEET.items():
        im = Image.open(find(uid))
        fg, bg = mask_of(im)
        border = max(4, int(min(im.size) * 0.005))
        rgba = paper_border(im, fg, bg, border, hash(name) % 1000)
        lab, n = ndimage.label(rgba[..., 3] > 0)
        sizes = ndimage.sum(rgba[..., 3] > 0, lab, range(1, n + 1))
        keep = [i + 1 for i in range(n) if sizes[i] > 0.0015 * fg.size]
        cents = []
        for k in keep:
            ys, xs = np.where(lab == k)
            cents.append((ys.mean(), xs.mean(), k))
        # reading order: rows (by centre y, grouped), then left to right
        cents.sort()
        rows, cur = [], []
        for c in cents:
            if cur and c[0] - cur[-1][0] > im.height * 0.12:
                rows.append(cur); cur = []
            cur.append(c)
        rows.append(cur)
        order = [c for r in rows for c in sorted(r, key=lambda c: c[1])]
        meta[name] = []
        for i, (_, _, k) in enumerate(order):
            sub = rgba.copy(); sub[lab != k, 3] = 0
            meta[name].append(crop_save(sub, os.path.join(OUT, f"{name}-{i}.png"), 900))
    for name, uid in BG.items():
        im = Image.open(find(uid)).convert("RGB")
        tw = int(im.height * 9 / 16)
        if im.width > tw:
            x = (im.width - tw) // 2; im = im.crop((x, 0, x + tw, im.height))
        im = im.resize((1080, 1920), Image.LANCZOS)
        im.save(os.path.join(OUT, name + ".jpg"), quality=88)
        meta[name] = [1080, 1920]
    with open(os.path.join(OUT, "meta.json"), "w") as f:
        json.dump(meta, f, indent=0)
    for k, v in meta.items():
        print(k, v if not isinstance(v, list) or not v or not isinstance(v[0], (list, tuple)) else f"{len(v)} pieces")


if __name__ == "__main__":
    main()
