# A vintage glass syringe drawn in the poster style: needle points left, tip at (PAD, CY) of the returned image.
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
OUT = (78, 52, 36, 255)
def syringe(p=0.0, L=1000, Hh=150):
    """p = plunger pushed 0..1. Returns (img, tip_xy)."""
    PAD = 20; W = int(L * 1.25) + 2 * PAD; H = Hh + 2 * PAD; cy = H // 2
    s = 4; im = Image.new("RGBA", (W * s, H * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def R(x0, y0, x1, y1, **k): d.rounded_rectangle((x0 * s, y0 * s, x1 * s, y1 * s), **{a: (b * s if a in ("radius", "width") else b) for a, b in k.items()})
    def Ln(x0, y0, x1, y1, fill, w): d.line((x0 * s, y0 * s, x1 * s, y1 * s), fill=fill, width=w * s)
    needle = 0.30 * L; hub = 0.05 * L; barrel = 0.40 * L
    x = PAD
    # needle
    Ln(x, cy, x + needle, cy, OUT, 7); Ln(x + 2, cy, x + needle, cy, (178, 178, 176, 255), 4); Ln(x + 8, cy - 1, x + needle, cy - 1, (230, 230, 226, 255), 1)
    x += needle
    # hub
    R(x, cy - 14, x + hub, cy + 14, radius=4, fill=(150, 146, 138, 255), outline=OUT, width=3)
    R(x + 4, cy - 10, x + hub - 4, cy - 4, radius=2, fill=(206, 202, 194, 255))
    x += hub
    bx0, bx1, bh = x, x + barrel, 44
    R(bx0, cy - bh, bx1, cy + bh, radius=10, fill=(232, 228, 214, 255), outline=OUT, width=4)
    liquid = (bx1 - bx0 - 16) * (0.85 - 0.75 * p)
    R(bx0 + 6, cy - bh + 8, bx0 + 6 + liquid, cy + bh - 8, radius=6, fill=(214, 166, 78, 255))
    R(bx0 + 6, cy - bh + 8, bx0 + 6 + liquid, cy - bh + 18, radius=4, fill=(236, 200, 128, 255))
    for i in range(1, 10):                                          # graduation marks
        gx = bx0 + i * (bx1 - bx0) / 10
        Ln(gx, cy - bh + 4, gx, cy - bh + (22 if i % 2 == 0 else 14), OUT, 2)
    stopper = bx0 + 6 + liquid
    R(stopper, cy - bh + 6, stopper + 26, cy + bh - 6, radius=5, fill=(64, 52, 46, 255))
    Ln(bx0 + 14, cy + bh - 12, bx1 - 14, cy + bh - 12, (250, 248, 240, 255), 3)   # glass shine
    # flange
    R(bx1 - 4, cy - bh - 26, bx1 + 14, cy + bh + 26, radius=6, fill=(196, 192, 182, 255), outline=OUT, width=4)
    # plunger rod + thumb press
    rx0 = stopper + 26; rx1 = rx0 + barrel * 0.95
    R(rx0, cy - 9, rx1, cy + 9, radius=3, fill=(176, 172, 164, 255), outline=OUT, width=3)
    R(rx1, cy - bh - 10, rx1 + 22, cy + bh + 10, radius=8, fill=(196, 192, 182, 255), outline=OUT, width=4)
    im = im.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))
    a = np.asarray(im).astype(np.float32)
    r = np.random.default_rng(3)
    g = ndimage.gaussian_filter(r.standard_normal(a.shape[:2]), 1.2) * 10
    a[..., :3] += g[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (PAD, cy)

if __name__ == "__main__":
    im, tip = syringe(0.0); c = Image.new("RGBA", (im.width, im.height * 2 + 20), (226, 210, 180, 255))
    c.alpha_composite(im, (0, 0)); im2, _ = syringe(1.0); c.alpha_composite(im2, (0, im.height + 20))
    c.convert("RGB").save("/tmp/ref6/syringe.png")
