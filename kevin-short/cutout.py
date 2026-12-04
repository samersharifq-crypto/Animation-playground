"""Cut clay figures out of their off-white studio backgrounds -> transparent PNGs in cut/."""
import os, sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

SRC, OUT = "images", "cut"
os.makedirs(OUT, exist_ok=True)


def cutout(name, tol=28, close=4, bmin=170):
    im = Image.open(os.path.join(SRC, name + ".jpg")).convert("RGB")
    a = np.asarray(im).astype(np.int16)
    # estimate the backdrop colour from a smooth (blurred) version, so gradients and vignettes count as background
    small = im.resize((im.width // 8, im.height // 8)).filter(ImageFilter.GaussianBlur(6))
    # backdrop: bright and low saturation
    sat = a.max(2) - a.min(2)
    bright = a.mean(2)
    cand = (bright > bmin) & (sat < tol)
    lab, n = ndimage.label(cand)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(edge))
    fg = ~bg
    fg = ndimage.binary_opening(fg, iterations=2)
    lab2, n2 = ndimage.label(fg)
    if n2:
        sizes = ndimage.sum(fg, lab2, range(1, n2 + 1))
        keep = np.where(sizes > 0.02 * sizes.max())[0] + 1
        fg = np.isin(lab2, keep)
    fg = ndimage.binary_fill_holes(ndimage.binary_closing(fg, iterations=close))
    alpha = Image.fromarray((fg * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6))
    rgba = im.convert("RGBA"); rgba.putalpha(alpha)
    ys, xs = np.where(fg)
    box = (max(xs.min() - 8, 0), max(ys.min() - 8, 0), min(xs.max() + 8, im.width), min(ys.max() + 8, im.height))
    rgba.crop(box).save(os.path.join(OUT, name + ".png"))
    return box


if __name__ == "__main__":
    for n in sys.argv[1:]:
        print(n, cutout(n))
