"""Replace the doctor's cut hair with the full hair from the user's source image (frames 936-975)."""
import os, numpy as np, cv2

S = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(S, "doc"); OUT = os.path.join(S, "docfix2"); os.makedirs(OUT, exist_ok=True)
SRC = "/root/.claude/uploads/ac079cb4-b51f-5dca-a020-5886ee7c3b76/9cb8eb27-image.jpg"
H, W, UP = 1920, 1080, 4
src = cv2.imread(SRC)
big = cv2.resize(src, None, fx=UP, fy=UP, interpolation=cv2.INTER_CUBIC)
M0 = np.load(os.path.join(S, "M_new2ref.npy"))                       # source px -> frame-936 px

# ---- head mask in the (upscaled) source: GrabCut around the head
gm = np.full(big.shape[:2], cv2.GC_BGD, np.uint8)
x0, y0, x1, y1 = 165 * UP, 2 * UP, 345 * UP, 112 * UP
gm[y0:y1, x0:x1] = cv2.GC_PR_BGD
d = big.astype(np.float32); bgc = np.median(src[:40, :60].reshape(-1, 3), 0).astype(np.float32)
far = np.linalg.norm(d - bgc, axis=2) > 22
gm[y0:y1, x0:x1][far[y0:y1, x0:x1]] = cv2.GC_PR_FGD
gm[45 * UP:100 * UP, 225 * UP:290 * UP] = cv2.GC_FGD                    # face
bm, fm = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
cv2.grabCut(big, gm, None, bm, fm, 6, cv2.GC_INIT_WITH_MASK)
mask = np.isin(gm, (cv2.GC_FGD, cv2.GC_PR_FGD)).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(mask)
mask = (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
mask[106 * UP:] = 0                                                     # head only, stop at the scarf
yy = np.arange(mask.shape[0])[:, None]
fadeb = np.clip((106 * UP - yy) / (6 * UP), 0, 1)                       # soft join at the neck
cv2.imwrite(os.path.join(S, "headmask_check.png"), cv2.resize(np.dstack([mask * 255] * 3) * 0.5 + big * 0.5, None, fx=0.5, fy=0.5)[: 130 * UP // 2, 150 * UP // 2: 360 * UP // 2])
alpha_src = cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 1.2 * UP) * fadeb
outline_src = np.clip(cv2.dilate(mask, np.ones((5 * UP // 2, 5 * UP // 2), np.uint8)).astype(np.float32) - mask, 0, 1)
outline_src = cv2.GaussianBlur(outline_src, (0, 0), 0.8 * UP) * fadeb

# ---- colour match source -> video grade, using the face (present in both)
ref = cv2.imread(os.path.join(D, "00936.png")).astype(np.float32)
Mb = M0.copy(); Mb[:, :2] /= UP
wsrc = cv2.warpAffine(big, Mb, (W, H), flags=cv2.INTER_LANCZOS4).astype(np.float32)
wmask = cv2.warpAffine(mask, Mb, (W, H), flags=cv2.INTER_NEAREST).astype(bool)
eroded = cv2.erode(wmask.astype(np.uint8), np.ones((25, 25), np.uint8)).astype(bool)
sel = eroded & (np.abs(wsrc - ref).sum(2) < 90)
coef = []
for c in range(3):
    A = np.stack([wsrc[sel][:, c], np.ones(sel.sum())], 1)
    coef.append(np.linalg.lstsq(A, ref[sel][:, c], rcond=None)[0])
print("colour map", np.round(coef, 3), sel.sum())
grade = lambda im: np.clip(np.stack([im[..., c] * coef[c][0] + coef[c][1] for c in range(3)], 2), 0, 255)
OUTLINE = np.array([212, 222, 226], np.float32)                        # light paper edge like the other cut-outs (BGR)

# ---- track the camera push (frame 936 -> n) on face + coat
orb = cv2.ORB_create(4000)
fmask = np.zeros((H, W), np.uint8); fmask[880:1750, 60:1040] = 255
kr, dr = orb.detectAndCompute(cv2.cvtColor(ref.astype(np.uint8), cv2.COLOR_BGR2GRAY), fmask)
bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
def track(img):
    k, d = orb.detectAndCompute(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), fmask)
    m = sorted(bf.match(dr, d), key=lambda x: x.distance)[:600]
    s_ = np.float32([kr[x.queryIdx].pt for x in m]); d_ = np.float32([k[x.trainIdx].pt for x in m])
    return cv2.estimateAffinePartial2D(s_, d_, method=cv2.RANSAC, ransacReprojThreshold=2.0)[0]

def compose(A, B):  # A after B
    A3 = np.vstack([A, [0, 0, 1]]); B3 = np.vstack([B, [0, 0, 1]]); return (A3 @ B3)[:2]

bigg = grade(big.astype(np.float32))
for n in range(936, 976):
    img = cv2.imread(os.path.join(D, f"{n:05d}.png"))
    Mt = compose(track(img), M0); Mt[:, :2] /= UP
    hs = cv2.warpAffine(bigg, Mt, (W, H), flags=cv2.INTER_LANCZOS4)
    a = cv2.warpAffine(alpha_src, Mt, (W, H), flags=cv2.INTER_LINEAR)[..., None]
    o = cv2.warpAffine(outline_src, Mt, (W, H), flags=cv2.INTER_LINEAR)[..., None]
    # erase the old torn hair bits that stick out beyond the new silhouette
    old = img.astype(np.float32)
    region = cv2.dilate((a[..., 0] > 0.02).astype(np.uint8), np.ones((61, 61), np.uint8)).astype(bool)
    hairlike = (old.mean(2) > 120) & (old[..., 0] >= old[..., 1] - 6) & (old.std(2) < 14)
    yy_, _ = np.mgrid[0:H, 0:W]
    top = yy_ < np.where(region.any(1))[0].max() - 200 if region.any() else np.zeros((H, W), bool)
    em = (region & hairlike & top & (a[..., 0] < 0.5)).astype(np.uint8) * 255
    base = cv2.inpaint(img, cv2.dilate(em, np.ones((9, 9), np.uint8)), 7, cv2.INPAINT_TELEA).astype(np.float32)
    # soft contact shadow behind the hair, then outline, then the hair itself
    sh = cv2.GaussianBlur(a[..., 0], (0, 0), 10)[..., None]
    sh = np.roll(np.roll(sh, 10, 0), 6, 1)
    outimg = base * (1 - 0.35 * sh * (1 - a))
    outimg = outimg * (1 - o) + OUTLINE * o
    outimg = outimg * (1 - a) + hs * a
    cv2.imwrite(os.path.join(OUT, f"{n:05d}.png"), np.clip(outimg, 0, 255).astype(np.uint8))
