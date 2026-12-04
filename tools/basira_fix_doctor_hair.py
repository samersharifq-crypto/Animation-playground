"""Repaint the doctor's hair (frames 936-975): clean clay bob cap tracked onto every frame."""
import os, sys, numpy as np, cv2

S = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(S, "doc"); OUT = os.path.join(S, "docfix"); os.makedirs(OUT, exist_ok=True)
REF = 936
H, W = 1920, 1080
ref = cv2.imread(os.path.join(D, f"{REF:05d}.png"))

# ---------------- cap design in reference-frame coordinates
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def ell(cx, cy, rx, ry): return ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
outer = ell(605, 812, 218, 204)           # whole head of hair
face = ell(598, 868, 152, 156)            # face opening
# side-parted fringe: hairline sweeps lower on the viewer's right
fringe = (yy > 700 + 0.10 * (xx - 450)) & (xx > 470) & (xx < 760)
cap = (outer < 1) & ((face > 1) | ~fringe & (yy < 700))
cap &= (face > 1) | (yy < 712 + 0.09 * (xx - 450))
# fade the cap into the existing side hair below the temples
fade = np.clip((850 - yy) / 60, 0, 1)
alpha = cv2.GaussianBlur(cap.astype(np.float32), (0, 0), 1.6) * fade

# colour: sample the real hair (lavender grey) from the intact sides
ring = (outer < 1) & (face > 1.25) & (yy > 760) & (yy < 900)
px = ref[ring].astype(np.float32)
px = px[(px.mean(1) > 140) & (px[:, 0] >= px[:, 2] - 4)]
base = np.median(px, 0) * np.array([1.14, 1.08, 1.12])   # BGR, lift to the lit lavender of the sides
print("hair colour", base)
# strand texture: noise in polar space (angle around the parting x radius), blurred along the strands
PC = (575, 600)
NA, NR = 1440, 500
pn = rng0 = np.random.default_rng(4).standard_normal((NA, NR)).astype(np.float32)
fine = cv2.GaussianBlur(pn, (0, 0), sigmaX=40, sigmaY=1.3)       # long along radius, thin across angle
clump = cv2.GaussianBlur(np.random.default_rng(9).standard_normal((NA, NR)).astype(np.float32), (0, 0), sigmaX=60, sigmaY=10)
fine /= np.abs(fine).max(); clump /= np.abs(clump).max()
ang = (np.arctan2(yy - PC[1], xx - PC[0]) + np.pi) / (2 * np.pi) * (NA - 1)
rad = np.clip(np.hypot(xx - PC[0], yy - PC[1]), 0, NR - 1)
strands = cv2.remap(fine, rad.astype(np.float32), ang.astype(np.float32), cv2.INTER_LINEAR)
clumps = cv2.remap(clump, rad.astype(np.float32), ang.astype(np.float32), cv2.INTER_LINEAR)
light = np.clip(1.08 - 0.30 * (((xx - 560) / 250) ** 2 + ((yy - 650) / 230) ** 2), 0.78, 1.1)
edge_dark = 1 - 0.16 * np.clip(outer - 0.55, 0, 0.45) / 0.45
shade = light * edge_dark * (1 + 0.14 * strands + 0.10 * clumps)
rng = np.random.default_rng(4)
thumb = cv2.GaussianBlur(rng.standard_normal((H, W)).astype(np.float32), (0, 0), 7)
shade *= 1 + 0.05 * thumb / (np.abs(thumb).max() + 1e-6)
capimg = np.clip(base[None, None, :] * shade[..., None], 0, 255).astype(np.float32)
part = np.exp(-((xx - (PC[0] + (yy - PC[1]) * 0.30)) ** 2) / 10) * np.clip((yy - PC[1]) / 15, 0, 1) * (yy < 700)
capimg *= (1 - 0.15 * part[..., None])

# soft shadow the fringe casts on the forehead
shadow = cv2.GaussianBlur(cap.astype(np.float32), (0, 0), 9) * (1 - cap) * (face < 1.15)
shadow = np.clip(shadow * 0.45, 0, 0.35)

# what to erase (stray spike/strands above the new cap)
erase_zone = (ell(605, 790, 290, 290) < 1) & (outer > 0.97) & (yy < 760)
erase_low = (ell(605, 795, 250, 250) < 1) & (outer > 0.97) & (yy > 572) & (yy < 760)
capzone = (cv2.erode((alpha > 0.9).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0).astype(np.uint8)

# ---------------- tracking
orb = cv2.ORB_create(4000)
fmask = np.zeros((H, W), np.uint8); fmask[880:1750, 60:1040] = 255     # face + coat, below the label
kr, dr = orb.detectAndCompute(cv2.cvtColor(ref, cv2.COLOR_BGR2GRAY), fmask)
bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)

def track(img):
    k, d = orb.detectAndCompute(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), fmask)
    m = sorted(bf.match(dr, d), key=lambda x: x.distance)[:600]
    src = np.float32([kr[x.queryIdx].pt for x in m]); dst = np.float32([k[x.trainIdx].pt for x in m])
    M, inl = cv2.estimateAffinePartial2D(src, dst, method=cv2.RANSAC, ransacReprojThreshold=2.0)
    return M, int(inl.sum())

def warp(a, M, interp=cv2.INTER_LINEAR):
    return cv2.warpAffine(a, M, (W, H), flags=interp, borderMode=cv2.BORDER_CONSTANT)

for n in range(936, 976):
    img = cv2.imread(os.path.join(D, f"{n:05d}.png"))
    M, ninl = track(img)
    a = warp(alpha, M); ci = warp(capimg, M); sh = warp(shadow, M)
    ez = warp(erase_zone.astype(np.uint8), M, cv2.INTER_NEAREST).astype(bool)
    g = img.astype(np.float32)
    hairlike = (g.mean(2) > 125) & (g[..., 0] >= g[..., 1] - 6)          # light lavender pixels
    el = warp(erase_low.astype(np.uint8), M, cv2.INTER_NEAREST).astype(bool)
    cz = warp(capzone, M, cv2.INTER_NEAREST).astype(bool)
    em = ((ez & hairlike) | el | cz).astype(np.uint8) * 255
    em = cv2.dilate(em, np.ones((13, 13), np.uint8))
    out = cv2.inpaint(img, em, 9, cv2.INPAINT_TELEA).astype(np.float32)
    out *= (1 - sh[..., None])
    out = out * (1 - a[..., None]) + ci * a[..., None]
    cv2.imwrite(os.path.join(OUT, f"{n:05d}.png"), np.clip(out, 0, 255).astype(np.uint8))
    print(n, ninl, np.round(M[0, :], 3), np.round(M[1, 2], 1))
