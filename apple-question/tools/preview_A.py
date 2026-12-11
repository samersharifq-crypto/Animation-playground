import sys, os; sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage
import basira_engine as E
from title3d import title
E.setup("proj", None)
E.cutout("newton_sit", "src/A.jpg", border=12)
W, H = 1080, 1920
r = np.random.default_rng(5)
def paper(color, w, h, seed):
    rr = np.random.default_rng(seed)
    n = ndimage.gaussian_filter(rr.standard_normal((h, w)), 30); n /= np.abs(n).max()
    f = ndimage.gaussian_filter(rr.standard_normal((h, w)), 1); f /= np.abs(f).max()
    a = np.array(color, float)[None, None] * (1 + .08 * n[..., None] + .04 * f[..., None])
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")
def torn_layer(color, top_y, seed, amp=18):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    rr = np.random.default_rng(seed)
    pts = [(x, top_y + 40 * np.sin(x / 230 + seed) + rr.normal(0, amp * .3)) for x in range(-20, W + 40, 14)]
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon(pts + [(W + 40, H), (-20, H)], fill=255)
    edge = m.filter(ImageFilter.MaxFilter(9))
    lay.paste((244, 238, 225, 255), (0, 0), edge)         # white torn fibre edge
    lay.paste(paper(color, W, H, seed), (0, 0), m)
    sh = Image.new("RGBA", (W, H), (20, 14, 6, 0)); sh.putalpha(edge.filter(ImageFilter.GaussianBlur(14)).point(lambda v: v * .45))
    out = Image.new("RGBA", (W, H)); out.alpha_composite(sh, (0, -10)); out.alpha_composite(lay); return out
c = paper((176, 204, 222), W, H, 1)                     # sky
c.alpha_composite(torn_layer((150, 168, 120), 1050, 2))  # far hills
c.alpha_composite(torn_layer((112, 140, 78), 1250, 3))   # meadow
c.alpha_composite(torn_layer((92, 118, 60), 1500, 4))    # front grass
n = E.load("newton_sit"); s = 820 / n.width; n = n.resize((820, int(n.height * s)))
E.paste(c, n, 560, 1700 - n.height / 2)
c.alpha_composite(torn_layer((70, 96, 46), 1780, 9))     # foreground strip
t = title(["١٦٦٦"], size=230, seed=4)
c.alpha_composite(t, ((W - t.width) // 2, 190))
c.convert("RGB").save(sys.argv[1])
