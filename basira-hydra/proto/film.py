"""الشورت النهائي بصور جيمني. python3 film.py frames_dir [أزمنة للمعاينة]
كل مشهد كامل (plate) يتحرّك بعمقه الحقيقي، وفوقه قطع مقصوصة تتحرّك كستوب موشن. التوقيت كله في TIMES/LABELS ليُضبط على الصوت لاحقًا."""
import sys, os, math, functools, glob, numpy as np, skia, cv2
import paper as P
from paper import *
D = os.path.dirname(os.path.abspath(__file__)); K = W / 1125
cv2.setNumThreads(1)
FULL = 48.0
# نافذة كل مشهد داخل إطار الورق (بمقياس 1125×2000): المركز، الأعلى، العرض
CROP = {19: (563, 190, 895), 20: (563, 190, 895), 21: (563, 190, 895), 22: (565, 235, 800), 23: (563, 150, 920), 24: (563, 150, 920), 25: (563, 110, 1000),
        26: (563, 150, 930), 27: (563, 190, 950), 28: (563, 170, 905), 29: (563, 170, 905), 30: (563, 110, 955), 31: (563, 150, 895), 32: (563, 50, 1040), 33: (563, 60, 1060),
        34: (563, 60, 1020), 35: (563, 210, 905), 36: (563, 180, 905), 37: (563, 200, 850), 38: (563, 105, 955), 39: (565, 370, 820), 40: (563, 135, 925), 50: (563, 150, 895)}
@functools.lru_cache(9)
def src(n):
    q = f"{D}/fixed/{n}.jpg"; im = cv2.imread(q if os.path.exists(q) else glob.glob(f"{D}/../images/{n}-*.jpg")[0])[..., ::-1]
    return im, cv2.imread(f"{D}/depth/{n}.png", 0).astype(np.float32) / 255
def sk(a): return skia.Image.fromarray(np.ascontiguousarray(a), colorType=skia.kRGBA_8888_ColorType)
def plate(c, n, z=1., px=0., py=0., ox=0., oy=0., amp=26, sat=1., tint=None, k=1., blur=0):
    """مشهد كامل: z تقريب، px/py حركة الكاميرا بالعمق، ox/oy إزاحة الكادر بالبكسل."""
    im, d = src(n); h, w = im.shape[:2]; cx, y0, cw = CROP[n]; f = w / 1125; s = cw * f / W
    y, x = np.mgrid[0:H:4, 0:W:4].astype(np.float32); X = (x - 540) / z + ox; Y = (y - 960) / z + oy
    U = cx * f + X * s; V = (y0 + cw * 16 / 18) * f + Y * s; dd = cv2.remap(d, U * d.shape[1] / w, V * d.shape[0] / h, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    q = dd - .45; U = U - (px * amp * q + X * .05 * (z - 1) * q * 4) * s; V = V - (py * amp * q + Y * .05 * (z - 1) * q * 4) * s
    U = cv2.resize(U, (W, H), interpolation=cv2.INTER_LINEAR); V = cv2.resize(V, (W, H), interpolation=cv2.INTER_LINEAR)
    o = cv2.remap(im, U, V, cv2.INTER_CUBIC if s * 1. / z < 1.05 else cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)
    if blur: o = cv2.resize(cv2.GaussianBlur(cv2.resize(o, (W // 3, H // 3), interpolation=cv2.INTER_AREA), (0, 0), blur / 3), (W, H), interpolation=cv2.INTER_CUBIC)
    o = o.astype(np.float32)
    if sat != 1: g = o.mean(2, keepdims=True); o = g + (o - g) * sat
    if tint: o = o * (1 + (np.array(tint, np.float32) / 255 * 1.6 - 1) * .5)
    o = (o * k).clip(0, 255).astype(np.uint8); c.drawImage(sk(np.dstack([o, np.full((H, W), 255, np.uint8)])), 0, 0)
@functools.lru_cache(60)
def raw(n): return cv2.cvtColor(cv2.imread(f"{D}/pieces/{n}.webp", cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA)
@functools.lru_cache(60)
def pic(n):
    a = raw(n).copy(); a[..., :3] = (a[..., :3].astype(np.uint16) * a[..., 3:4] // 255).astype(np.uint8)
    return skia.Image.fromarray(np.ascontiguousarray(a), colorType=skia.kRGBA_8888_ColorType).withDefaultMipmaps()
def swayed(n, t, amt, seed=0):
    """تمايل حيّ: القاعدة ثابتة والأعلى يتموّج."""
    a = raw(n); h, w = a.shape[:2]; m = 40; y, x = np.mgrid[0:h, 0:w].astype(np.float32); u = 1 - y / h
    dx = amt * u ** 1.3 * (np.sin(t * 2.1 + seed + u * 2.6 + x / w * 2.2) + .4 * np.sin(t * 3.7 + seed * 2 + x / w * 5)); dy = amt * .45 * u * np.sin(t * 2.8 + seed + x / w * 6)
    o = cv2.remap(np.dstack([a[..., :3].astype(np.uint16) * a[..., 3:4] // 255, a[..., 3]]).astype(np.uint8), x + dx, y + dy, cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0)); return sk(o).withDefaultMipmaps()
SM = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
def tintf(rgb, k=1.): r, g, b = (1 + (v / 255 - 1) * k for v in rgb); return skia.ColorFilters.Matrix([r, 0, 0, 0, 0, 0, g, 0, 0, 0, 0, 0, b, 0, 0, 0, 0, 0, 1, 0])
def spr(c, n, x, y, w, rot=0, flip=1, ax=.5, ay=.5, sh=1., tint=None, a=1., boil=0, img=None, sy=1.):
    """قطعة عرضها w، ونقطة ارتكازها (ax, ay) عند (x, y)."""
    im = img or pic(n); s = w / im.width(); p = skia.Paint(AntiAlias=True, Alphaf=a)
    if tint: p.setColorFilter(tintf(tint))
    if sh: p.setImageFilter(skia.ImageFilters.DropShadow(10 * sh / s, 20 * sh / s, 11 * sh / s, 11 * sh / s, col((6, 5, 18), 150)))
    with at(c, x, y, rot, s * flip, s * sy, boil=boil): c.drawImage(im, -im.width() * ax, -im.height() * ay, SM, p)
def pop(t, t0): return 0 if t < t0 - 1e-6 else {0: .55, 1: 1.16, 2: .95}.get(int((t - t0) * FPS + .01), 1.)
def light(c, color, a): c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=col(color, a), BlendMode=skia.BlendMode.kScreen))
def dark(c, a, color=(8, 6, 24)): c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=col(color, a)))
def slash(c, x, y, ang, L, u):
    if 0 < u < 1:
        w = 60 * math.sin(math.pi * u); h, e = -L + 2 * L * min(1, u * 1.7), -L + 2 * L * max(0, u * 1.7 - .7)
        with at(c, x, y, ang): piece(c, smooth([(e, 0), ((e + h) / 2, -w), (h, 0), ((e + h) / 2, w * .35)]), (255, 246, 222), 12, 2, 5)
def shards(c, x, y, t0, t, n=22, seed=1, cols=((255, 196, 70), (240, 104, 40), (255, 238, 180)), sp=900, life=.9):
    u = t - t0
    if not 0 <= u < life: return
    r = rnd(seed)
    for i in range(n):
        a, v, s = r.uniform(0, 2 * math.pi), r.uniform(.35, 1) * sp, r.uniform(10, 27) * (1 - u / life * .6)
        with at(c, x + math.cos(a) * v * u, y + math.sin(a) * v * u + 700 * u * u, r.uniform(0, 360) + u * 500): piece(c, poly([(-s, -s * .3), (s, -s * .1), (s * .2, s * .6)]), cols[i % len(cols)], 5, 1.2, i)
def embers(c, t, n=26, seed=3, a=1.):
    r = rnd(seed)
    for i in range(n):
        x0, sp, s, ph = r.uniform(0, W), r.uniform(130, 330), r.uniform(4, 10), r.uniform(0, 9); y = H - ((t * sp + ph * 400) % (H + 200)); x = x0 + 40 * math.sin(t * 2 + ph)
        with at(c, x, y, t * 200 + ph * 50): c.drawPath(poly([(-s, 0), (0, -s * .7), (s, 0), (0, s * .5)]), skia.Paint(AntiAlias=True, Color=col((255, 170 + 50 * (i % 2), 70), 230 * a)))
def fire(c, x, y, w, t, seed=0): spr(c, f"42_{FL[(P.F // 2 + seed) % 3]}", x, y, w * (1 + .05 * math.sin(t * 13 + seed)), 3 * math.sin(t * 9 + seed), 1 if (P.F // 4 + seed) % 2 else -1, ay=.97, sh=.6)
def red(c, n, age, x=925, y=385, s=1., rot=5, pc="49_1"):
    """شارة العدّاد: قطعة P10 والرقم بريم كوفي."""
    s *= {0: .4, 1: 1.35, 2: .92, 3: 1.06}.get(int(age * FPS + .01), 1.); P.TF = P.TF or skia.Typeface.MakeFromFile(P.FONT)
    with at(c, x, y, rot, s, boil=9):
        spr(c, pc, 0, 0, 215); f = skia.Font(P.TF, 104 if n else 230); txt = "".join("٠١٢٣٤٥٦٧٨٩"[int(q)] for q in str(n)); b = skia.Rect(); f.measureText(txt, bounds=b)
        c.drawString(txt, -b.centerX(), -b.centerY(), f, skia.Paint(AntiAlias=True, Color=col(CREAM)))
def head(c, i, x, y, w, t, seed=0, rot=0, flip=1, tint=None, sw=14, ay=1.): spr(c, None, x, y, w, rot, flip, ay=ay, tint=tint, img=swayed(f"09_{i}", t, sw, seed))

# ================================================================ التوقيت
CUT2 = 4.67; SPLIT = 5.42; CUT3 = (6.5, 6.83); EYE = 8.92; EYEEND = 9.67; FIRE = 14.0; FIRECUTS = [15.67, 16.42, 17.08, 17.67]
HF = (292, 1552)                              # وجه هرقل في K0 على الشاشة
SWAP = 21.5; NOTE = [(22.33, 1), (24.33, 2), (24.58, 4), (24.83, 8), (25.08, 16)]; TURN = 23.42; BACK = 24.08
BEARS = [28.42, 29.75, 29.92, 30.08, 30.25, 30.42, 30.58, 30.75]; HYD = [(30.92, 31.09), (31.25, 31.42)]
SLICE = 36.0; NAR = 37.33; BOOK = 37.75; RIPB = 38.67; EYE2 = 42.5
COUNT = [(2.25, 9), (5.42, 10), (7.42, 12), (8.25, 16), (15.67, 12), (16.42, 8), (17.08, 4), (17.67, 1), (18.42, 0), (34.75, 16)]
HIDE = [(20.0, 34.75), (SLICE, 99)]
LABELS = [
 ("سيف في يدك", {2}, [.17, .5, .75], 1.3), ("وأمامك وحش بتسعة رؤوس", {2, 3}, [1.67, 2.0, 2.25, 2.67], 3.05), ("ماذا تفعل؟", {0, 1}, [3.08, 3.33], 3.95),
 ("تقطع رأسًا", set(), [4.17, 4.5], 5.1), ("فينبت رأسان", {1}, [5.17, 5.42], 6.05),
 ("تقطع الاثنين", set(), [6.17, 6.5], 7.05), ("فتصير أربعة", {1}, [7.08, 7.42], 8.9),
 ("هذه الهيدرا", {1}, [9.5, 9.83], 10.45), ("وهكذا علق أمامها هرقل", {3}, [10.5, 10.75, 11.0, 11.33], 12.3), ("حتى صاح برفيقه", set(), [12.33, 12.5, 12.83], 13.5), ("أشعل النار!", {1}, [13.58, 14.0], 14.95),
 ("فصار كلما قطع رأسًا", set(), [15.08, 15.33, 15.58, 15.92], 16.3), ("كوى رفيقه مكانه بالنار", {0, 3}, [16.33, 16.67, 17.0, 17.42], 18.1), ("فلا ينبت شيء", {1, 2}, [18.17, 18.42, 18.75], 20.0),
 ("والآن…", set(), [20.42], 20.95), ("انظر إلى يدك", {2}, [21.0, 21.25, 21.5], 22.7),
 ("كم مرة قطعت عادة", {3}, [22.83, 23.0, 23.25, 23.58], 24.05), ("فعادت أقوى؟", {1}, [24.08, 24.42], 25.65),
 ("في تجربة شهيرة", set(), [25.75, 25.92, 26.25], 26.9), ("قيل لأناس", set(), [26.92, 27.17], 27.6), ("لا تفكروا في دب أبيض", {3, 4}, [27.67, 27.83, 28.25, 28.42, 28.67], 29.4), ("فعاد إليهم أكثر", {2}, [29.42, 29.75, 30.17], 31.4),
 ("إلا من أعطي فكرة بديلة", {3, 4}, [31.5, 31.67, 31.83, 32.25, 32.58], 33.35), ("يشغل بها ذهنه", set(), [33.42, 33.75, 34.0], 34.7),
 ("فالعادة لا يقتلها السيف وحده", {3}, [34.83, 35.17, 35.42, 35.92, 36.33], 36.95), ("بل النار", {1}, [37.0, 37.33], 38.05), ("عادة جديدة", {0, 1}, [38.08, 38.42], 39.2), ("تملأ مكانها", set(), [39.25, 39.67], 40.7),
 ("فما العادة التي قطعتها", {1}, [40.83, 41.08, 41.42, 41.67], 42.2), ("فعادت برأسين؟", {1}, [42.25, 42.5], 43.6), ("اكتبها في التعليقات", {2}, [43.75, 44.0, 44.17], 45.45)]
# ================================================================ ربط الصورة بصوت سامر
# المشاهد مكتوبة بزمن المسودة الصامتة (FT)، وANCH يربط كل لحظة فيها بكلمتها في التسجيل: (العبارة، الكلمة أو -1 لنهايتها، إزاحة، زمن المسودة)
import json
VO = json.load(open(f"{D}/voice.json")); PH = VO["phrases"]; FULL = math.ceil(VO["dur"] * FPS) / FPS; OPEN = .5
ANCH = [(1, 3, -.12, 1.4), (1, 6, 0, 2.6), (1, -1, 0, 3.6), (2, 0, 0, 4.17), (2, 1, .1, 4.67), (3, 0, 0, 5.12), (3, 1, 0, 5.42), (4, 0, 0, 6.17), (4, 1, 0, 6.5), (5, 0, 0, 7.05), (5, 1, 0, 7.42), (5, 1, .75, 8.4), (6, 0, -.1, 8.92), (6, 1, .1, 9.67), (7, 0, 0, 10.42),
  (8, 0, 0, 10.8), (8, 2, -.1, 11.17), (9, 0, 0, 12.1), (9, 1, 0, 12.42), (10, 0, 0, 13.45), (10, 1, 0, 14.0), (11, 0, 0, 15.0), (11, 2, .1, 15.67), (12, 0, 0, 16.42), (12, 3, .1, 17.35), (13, 0, 0, 18.1), (13, -1, -.1, 19.1), (14, 0, -.08, 20.0), (15, 0, 0, 20.95), (15, 2, 0, 21.5),
  (16, 0, -.08, 22.75), (16, 3, 0, 23.45), (17, 0, 0, 24.08), (17, 1, 0, 24.42), (18, 0, -.08, 25.67), (19, 0, 0, 26.92), (19, 2, 0, 27.67), (19, 5, 0, 28.42), (20, 0, 0, 29.6), (20, 2, 0, 30.2), (21, 0, -.08, 31.42), (21, 4, .1, 32.58), (22, 0, 0, 33.35), (23, 0, -.08, 34.75), (24, 0, 0, 35.2), (24, 2, .1, 36.0),
  (25, 0, 0, 37.0), (25, 1, 0, 37.33), (26, 0, 0, 37.75), (26, 1, .1, 38.62), (27, 0, .05, 39.2), (27, 1, 0, 39.67), (28, 0, -.08, 40.75), (29, 0, 0, 42.2), (29, 1, 0, 42.5), (30, 0, -.08, 43.67), (30, 2, 0, 44.4), (31, 0, -.12, 45.5), (31, 0, .3, 46.0)]
WX = [0, OPEN] + [PH[i][j][1] + o for i, j, o, _ in ANCH] + [FULL - .5, FULL]; WY = [0, 0] + [a[3] for a in ANCH] + [47.5, 47.98]
def FT(v): return float(np.interp(v, WX, WY))
def VT(f): return float(np.interp(f, WY[1:], WX[1:]))
_G = {t: g for t, g, *_ in LABELS}; _S = [(0,), (1, 0, 3), (1, 3, 7), (2,), (3,), (4,), (5,), (6,), (7, 8), (9,), (10,), (11,), (12,), (13,), (14,), (15,), (16,), (17,), (18,), (19, 0, 2), (19, 2, 7), (20,), (21,), (22,), (23, 24), (25,), (26,), (27,), (28,), (29,), (30,)]
VL = []
for s in _S:                                   # عبارات الشاشة: كل كلمة تظهر لحظة نطقها
    w = [x for i in (s if len(s) != 3 else s[:1]) for x in PH[i][:-1]]; w = w[s[1]:s[2]] if len(s) == 3 else w; txt = " ".join(x[0] for x in w); VL.append([txt, _G[txt], [x[1] - .04 for x in w], 0])
for a, b in zip(VL, VL[1:] + [["", 0, [PH[31][0][1] - .1]]]): a[3] = min(b[2][0] - .06, a[2][-1] + 1.35)
VL[0][3] = VL[1][2][0] - .06
# ارتفاع العبارة لكل فترة حتى لا تغطي وجهًا أو رأسًا
LY = [(0, 210)]; BX, BY = 925, 385            # مكان العدّاد تحت العبارة
FL = [1, 2, 3]; BURST = 5; CAR = "46_6"; CARF = 1; BUB = "48_1"; QB = 7   # أرقام القطع في الأوراق
ST = [(.503, .025), (.278, .1), (.74, .08), (.153, .235), (.85, .215), (.195, .352), (.8, .335), (.297, .395), (.39, .235)]   # مواضع الجذوع المقطوعة في Y1

# ================================================================ المشاهد
def arms(c, t, cuts, x=560, w=900, dy=0):
    """يدا المشاهد: سيف مرفوع، ثم سحب، ثم ضربة، من الورقة V1."""
    b = 5 * math.sin(t * 3)
    for q in cuts:
        if q - .34 <= t < q - .06: u = step(t, q - .34, q - .1); spr(c, "05_2", x + 40 * u, 1950 + b, w, -10 * u, ay=1); return
        if q - .06 <= t < q + .32: u = lin(t, q - .06, q + .1); spr(c, "05_3", x + 30, 1950 + 50 * math.sin(math.pi * u), w, 10 * u - 4, ay=1); return
    spr(c, "05_1", x, 1950 + b + dy, w * .76, 7 + 2 * math.sin(t * 2.2), ay=1)
def fly(c, i, x, y, w, u, d=1):
    if 0 <= u < 1: spr(c, f"09_{i}", x + d * 950 * u, y - 480 * u + 900 * u * u, w, d * 400 * u, ay=.5, boil=7)
def neck(c, x, y, w, t, t0, sp, seed=0, first=2):
    """عنق مقطوع ينشقّ وينبت منه رأسان على مراحل Y4. w عرض الجذع."""
    if t < sp - .17: j = 6 * math.sin(t * 40) * lin(t, sp - .5, sp - .2); spr(c, "11_1", x + j, y, w * (1 + .12 * lin(t, sp - .45, sp - .2)), ay=1, boil=seed + 3)
    elif t < sp: spr(c, "11_2", x, y, w * 1.22, ay=1, boil=seed + 3)
    elif t < sp + .17: spr(c, "11_3", x, y, w * 1.25, ay=1, boil=seed + 3)
    else:
        k = {0: .8, 1: 1.12, 2: .97}.get(int((t - sp - .17) * FPS + .01), 1.); spr(c, None, x, y, w * 1.95 * k, ay=1, img=swayed("11_4", t, 16, seed))
def reeds(c, x, w, t, y=1960, seed=0, tint=None): spr(c, None, x, y, w, ay=1, img=swayed(REED, t, 14, seed), tint=tint, sh=.8)
REED = "44_7"
def s0(c, u):                                  # الافتتاح: فم الوحش ينقضّ على المشاهد
    plate(c, 27, 2.5 + 1.1 * u, .8 * math.sin(u * 30), .5 * math.sin(u * 23), -6, 25 - 90, amp=30, k=.95)
def s1(c, t):                                  # V6: أول إطار: الضربة تفجّر العنق
    z = 1.32 - .2 * step(t, .0, .5) + .05 * t; plate(c, 28, z, .8 * math.sin(t * 3), .4, -20, 60 - 60 * step(t, 0, .8), k=1.12 if t < .1 else 1.)
    k = step(t, .3, .6); X, Y = 470, 960
    if t >= .3:
        for d, i, rot in ((-1, 1, -14), (1, 3, 14)): head(c, i, X + d * 60, Y + 90, 470 * (.4 + .6 * k) * (1 + .15 * math.sin(math.pi * k)), t, d, rot)
        spr(c, "42_%d" % BURST, X, Y + 80, 620 * (1 - .15 * k), 8 * math.sin(t * 9), sh=.5)
    slash(c, 540, 1000, -32, 760, lin(t, -.2, .4)); shards(c, X, Y, -.08, t, 30, 1, sp=1100)
def s2(c, t):                                  # V4: الوحش كاملًا، من السيف إلى الرؤوس
    k = step(t, 1.33, 2.1); a = step(t, 3.08, 3.5); z = 1.55 - .53 * k + .04 * (t - 2) * (t > 2) + .42 * a
    plate(c, 26, z, math.sin(t * 1.8), .5 * math.sin(t * 1.3), 60 * (1 - k) - 70 * a, 420 * (1 - k) - 150 * k - 110 * a, amp=34)
def bg(c, n, t, z=1.15, oy=0, blur=7, **k): plate(c, n, z, .8 * math.sin(t * 1.6), .3, 0, oy, blur=blur, **k)
def s3(c, t):                                  # Y2/Y4: رأس يُقطع فينبت رأسان
    bg(c, 19, t, 1.12 + .05 * (t - 4), 60); head(c, 8, 10, 1990, 640, t, 3, 6, tint=(120, 150, 150)); head(c, 5, 1070, 1990, 660, t, 5, -6, tint=(120, 150, 150))
    if t < CUT2: head(c, 3, 520 + 10 * math.sin(t * 5), 1900, 1080 * (.86 + .14 * step(t, 4, 4.3)), t, 1, 5 * math.sin(t * 4), sw=24)
    else: neck(c, 480, 2010, 510, t, CUT2, SPLIT); fly(c, 3, 520, 960, 800, lin(t, CUT2, CUT2 + .7), -1)
    if SPLIT - .02 <= t < SPLIT + .25: spr(c, "42_%d" % BURST, 500, 980, 900 * (1 + (t - SPLIT)), 20 * t, sh=.4, a=.95)
    shards(c, 500, 1040, SPLIT, t, 30, 6); shards(c, 500, 1100, CUT2, t, 24, 5, ((190, 226, 216), (60, 140, 120), (240, 150, 80)))
    arms(c, t, [CUT2], 640); slash(c, 540, 1080, 24, 720, lin(t, CUT2 - .09, CUT2 + .28)); reeds(c, 60, 420, t)
def s4(c, t):                                  # ضربتان، والرأسان أربعة في العاصفة
    u = t - 6.08; bg(c, 20, t, 1.12 + .05 * u, 60); flash = max(0, 1 - 6 * abs(t - 7.42)); light(c, (150, 160, 255), 60 * flash)
    for i, x in enumerate((270, 800)):
        cu, sp = CUT3[i], 7.3 + .12 * i; y = 1640 + 60 * i
        if t < cu: head(c, (3, 1)[i], x, y + 260, 720, t, i * 3, sw=20)
        else: neck(c, (250, 830)[i], y + 340, 400, t, cu, sp, i * 4); fly(c, (3, 1)[i], x, 1000, 540, lin(t, cu, cu + .65), (-1, 1)[i])
        shards(c, x, 1180, cu, t, 20, 8 + i, ((180, 170, 240), (120, 120, 220), (240, 236, 255))); shards(c, x, 1080, sp, t, 20, 18 + i)
    arms(c, t, CUT3, 560, dy=430 * step(t, 7.05, 7.35))
    for i, x in enumerate((330, 760)): slash(c, x, 1120, (28, -24)[i], 560, lin(t, CUT3[i] - .09, CUT3[i] + .25))
def s5(c, t):                                  # V5: محاصر من كل جهة، والعالم يظلم
    u = t - 7.92; plate(c, 27, 1.02 + .22 * u, 1.6 * math.sin(t * 7), math.sin(t * 5), 0, -40 * u, amp=44, sat=1 - .3 * lin(u, .4, 1), k=1.08 - .35 * lin(u, .3, 1))
    for i, (x, y, w, r, f, n) in enumerate(((-30, 1500, 620, 60, 1, 6), (1110, 1330, 620, -60, -1, 6), (-20, 860, 520, 70, 1, 3), (1100, 760, 520, -70, -1, 3))):
        k = step(t, 8.2 + i * .08, 8.5 + i * .08)
        if k: spr(c, f"09_{n}", x - f * 420 * (1 - k), y, w * (1 + .2 * u), r * .3 + 5 * math.sin(t * 9 + i), f, boil=i + 1, tint=(150, 165, 200))
def s6(c, t):                                  # K0: نخرج من عين البطل فنرى المشهد كله
    k = step(t, EYE, EYEEND)
    if t < 10.42:
        q = max(0, t - EYEEND); z = 2.0 - .96 * k - .0 + .05 * q; plate(c, 32, z, 1.2 * math.sin(t * 1.4), .4, -150 * (1 - k), 420 * (1 - k), amp=36)
        if k < 1:
            r = 1300 * (1 - k) ** 1.3 + 12; hx, hy = HF
            ex = 540 + (((hx - 540) + 150 * (1 - k)) * z) * k; ey = 960 + (((hy - 960) - 420 * (1 - k)) * z) * k
            f = lambda m: smooth([(ex - r * 1.2 * m, ey), (ex - r * .5 * m, ey - r * .72 * m), (ex + r * .4 * m, ey - r * .72 * m), (ex + r * 1.2 * m, ey), (ex + r * .4 * m, ey + r * .66 * m), (ex - r * .5 * m, ey + r * .66 * m)])
            piece(c, f(1.22), (58, 38, 30), 20, 4, 3); piece(c, f(1), CREAM, 6, 3, 4)
            c.save(); c.clipPath(f(1), True); q = max(.02, r / 450); c.translate(ex, ey); c.scale(q, q); c.translate(-540, -960); s5(c, 8.88); c.restore()
    else: u = t - 10.42; plate(c, 34, 1.03 + .14 * u, 1.4 * math.sin(t * 3), .6, 0, 90 * u, amp=40); light(c, (170, 160, 255), 90 * max(0, 1 - 7 * abs(t - 10.55)) + 70 * max(0, 1 - 7 * abs(t - 10.85)))
def s7(c, t):                                  # K6 ثم H3: منهك… ثم يصيح
    u = t - 11.17
    if t < 12.42: plate(c, 35, 1.03 + .08 * u, 1.4 * math.sin(t * 1.7), .5, 0, 30 * u, amp=34); return
    k = step(t, 12.42, 12.6); bg(c, 20, t, 1.25 + .1 * (t - 12.42), 40)
    spr(c, None, 640, 1560, 1350, ay=1, img=swayed("03_1", t, 26, 2), tint=(118, 122, 165))
    glow(c, 720, 1100, 700, (255, 150, 60), int(110 * k)); sh = 7 * math.sin(t * 50) * (t < 13.2)
    spr(c, "13_5" if t < 13.2 else "13_2", 450 + sh, 1990, 1060 * (.9 + .1 * k), -3 * k + 1.2 * math.sin(t * 24), ay=1)
    for i in range(5):
        with at(c, 870, 1440, -40 + i * 23): piece(c, poly([(60 + 30 * (P.F % 2), -9), (210 + 40 * ((P.F + i) % 2), -16), (210, 16), (60, 9)]), GOLD, 8, 3, i)
def s8(c, t):                                  # I1/K7: يولاوس يركض، وعلى «النار» تشتعل
    if t < FIRE - .04:
        u = t - 13.42; bg(c, 21, t, 1.1, 60, 4, k=.6); x = -120 + 1150 * u
        spr(c, "14_1", x + 160, 1480 - 34 * abs(math.sin(t * 13)), 820, 5 * math.sin(t * 13), boil=4); reeds(c, 120, 520, t); reeds(c, 960, 460, t, seed=2); return
    k = step(t, FIRE - .04, FIRE + .3); u = t - FIRE; plate(c, 36, 1.42 - .3 * k + .05 * u, 1.2 * math.sin(t * 2), .5, 130 * (1 - k), 120 * (1 - k), amp=34, k=1.25 - .2 * k)
    glow(c, 780, 700, 520, (255, 160, 60), int(110 + 40 * math.sin(t * 17))); glow(c, 760, 1330, 620, (255, 120, 40), int(100 + 40 * math.sin(t * 13 + 1)))
    if u < .2: light(c, (255, 220, 150), int(85 * (1 - u / .2)))
    shards(c, 780, 640, FIRE, t, 40, 9, sp=1200); embers(c, t, 30)
def s9(c, t):                                  # V2/V7: قطع ثم كيّ بالتناوب، والعدّاد ينزل
    i = sum(t >= q - .33 for q in FIRECUTS[1:]); cu = FIRECUTS[i]; f = 1 if i % 2 == 0 else -1
    if t >= 18.08:                             # Y1: جذوع مكويّة، لا ينبت شيء
        u = t - 18.08; bg(c, 21, t, 1.12 + .05 * u, 60, 4); spr(c, "08_1", 540, 1640, 1250 + 40 * u, ay=1, tint=(235, 200, 190), boil=2)
        for j, (x, y) in enumerate(ST): fire(c, 540 + (x - .5) * (1250 + 40 * u), 1640 + (y - .745) * (1250 + 40 * u) + 24, 105 * (1 - .75 * step(t, 18.15 + j * .03, 18.55)), t, j)
        embers(c, t, 34); return
    if 16.95 > t >= 16.62 or 17.6 > t >= 17.3:
        q = 16.62 if t < 17 else 17.3; u = t - q; plate(c, 29, 1.12 + .2 * u, 1.6 * math.sin(t * 6), .5, 0, 80, amp=40, k=1.05 + .06 * math.sin(t * 20)); glow(c, 560, 1000, 620, (255, 130, 40), 110); embers(c, t, 34); shards(c, 560, 1010, q, t, 26, 60 + i); return
    bg(c, 21, t, 1.12 + .03 * (t - 14.9), 60, 5)
    if i < 2: spr(c, None, 560, 1500, 1330, ay=1, img=swayed("03_1", t, 26, 2), tint=(120, 112, 140))
    else:
        spr(c, "08_1", 560, 1500, 1330, ay=1, tint=(125, 105, 125))
        for j, (qx, qy) in enumerate(ST): fire(c, 560 + (qx - .5) * 1330, 1520 + (qy - .745) * 1330, 120, t, j)
    x = 540 - 30 * f; gold = i == 3
    if t < cu: spr(c, None, x, 2010, 1000 if gold else 940, 4 * math.sin(t * 5), f if not gold else -1, ay=1, img=swayed("10_1" if gold else "09_3", t, 24, i))
    else:
        spr(c, "11_1", x, 2010, 500, ay=1, tint=(190, 150, 140) if t > cu + .25 else None, boil=3)
        u = lin(t, cu, cu + .6)
        if u < 1: spr(c, "10_1" if gold else "09_3", x - f * 950 * u, 1000 - 480 * u + 900 * u * u, 700, -f * 400 * u)
        if t > cu + .2: fire(c, x + 10, 1410, 540, t, i); glow(c, x, 1050, 640, (255, 130, 40), 120)
    shards(c, x, 1180, cu, t, 24, 30 + i); tw = step(t, cu + .08, cu + .25)
    arms(c, t, [cu], 380 if tw else 480, 820); 
    if tw: spr(c, "06_2", 1010 + 420 * (1 - tw), 1960, 760, 6 * math.sin(t * 8), ax=.8, ay=1)
    slash(c, x, 1180, 24 * f, 700, lin(t, cu - .09, cu + .22)); embers(c, t, 26)
def s10(c, t):                                 # K2: العين الذهبية تنطفئ
    u = t - 18.58; op = 1 - step(t, 19.2, 19.85); g = 1 - step(t, 19.0, 19.7); a = dict(amp=20, sat=.4 + .6 * g, k=.55 + .5 * g)
    if op == 1: plate(c, 33, 1.0 + .03 * u, .4, .3, 0, 0, **a); return
    q = skia.Surface(W, H); plate(q.getCanvas(), 33, 1.0 + .03 * u, .4, .3, 0, 0, **a); im = q.toarray(colorType=skia.kRGBA_8888_ColorType)
    x = np.arange(W, dtype=np.float32); yu = np.interp(x, *zip(*LID_U)); yl = np.interp(x, *zip(*LID_L)); m = yu + (yl - yu) * .62      # الجفنان ينطبقان: جلد الصورة نفسها يتمدّد فوق العين
    nu = yu + (m - yu) * (1 - op); nl = yl - (yl - m) * (1 - op); y = np.arange(H, dtype=np.float32)[:, None]; R = 520
    top = np.where(y < yu - R, y, yu - R + (y - (yu - R)) * R / (nu - yu + R)); bot = np.where(y > yl + R, y, yl + R - (yl + R - y) * R / (yl + R - nl))
    Y = np.where(y < nu, np.minimum(top, yu), np.where(y > nl, np.maximum(bot, yl), y)).astype(np.float32); o = cv2.remap(im, np.broadcast_to(x, (H, W)).copy(), Y, cv2.INTER_LINEAR)
    sh = np.where((y >= nu) & (y <= nl), .45 + .55 * np.clip((y - nu) / 90, 0, 1), 1 - .5 * np.exp(-np.minimum(abs(y - nu), abs(y - nl)) / 7))[..., None]; o[..., :3] = (o[..., :3] * sh).astype(np.uint8); c.drawImage(sk(o), 0, 0)
LID_U = [(0, 1290), (50, 1270), (110, 1130), (230, 930), (330, 800), (440, 725), (540, 708), (650, 706), (800, 716), (960, 745), (1080, 770)]
LID_L = [(0, 1292), (50, 1275), (200, 1252), (400, 1274), (560, 1276), (700, 1220), (840, 1115), (930, 985), (1000, 860), (1080, 772)]
# ---------------------------------------------------------------- الجزء الحديث
def s11(c, t):                                 # V8: يدك… فيها جوال
    a = step(t, SWAP - .12, SWAP + .2); b = step(t, 22.1, 22.55); z = 1.86 - .8 * a + .62 * b + .02 * (t - 20) ; ox = -262 * (1 - a) + 255 * b
    plate(c, 30, z, 1.2 * math.sin(t * 1.6), .4, ox, 330 * (1 - a) + 250 * b, amp=22)
    if a < .5: embers(c, t, 22)
    f = step(t, 21.83, 22.33); x = BX + (NX - BX) * f; y = BY + (NY - BY) * f - 160 * math.sin(math.pi * f)
    if t < SWAP + .1: red(c, 0, 1)
    elif t < 22.33: red(c, 0, 1, x, y, 1 - .2 * f)
    else: red(c, 1, t - 22.33, NX, NY, .8)
NX, NY = 700, 1090
def hands(c, n, t, x=540, y=1975, w=1120, **k): spr(c, f"07_{n}", x, y + 6 * math.sin(t * 2.4), w, 1.2 * math.sin(t * 1.9), ay=1, boil=6, **k)
def s12(c, t):                                 # تقلبه وتُخفيه… ثم يعود أقوى
    if t < BACK:
        plate(c, 23, 1.12 + .04 * (t - 22.7), math.sin(t * 1.5), .3, 60, 60, blur=4)
        if t < TURN: glow(c, 560, 1250, 640, (90, 170, 255), 80); hands(c, 1, t); red(c, 1, 1, 735, 985, .85)
        elif t < TURN + .33: hands(c, 3, t, y=1975 + 60 * (t - TURN))
        else: hands(c, 4, t, w=1140)
        return
    u = t - BACK; n = ([1] + [q for a, q in NOTE if a <= t])[-1]; plate(c, 39, 1.3 - .16 * step(t, BACK, BACK + .3) + .06 * u, math.sin(t * 1.8), .4, -30, 60, amp=30); px, py = PHN
    glow(c, px, py, 520 + 200 * step(t, 24.3, 25.1), (90, 170, 255), int(90 + 25 * math.sin(t * 23)))
    for i in range(12):
        q = 24.42 + i * .09; v = lin(t, q, q + 1.0)
        if 0 < v < 1: r = math.radians(-165 + (i * 53) % 150); red(c, 1, 1, px + 760 * v * math.cos(r), py + 720 * v * math.sin(r) + 240 * v * v, .38 + .16 * (i % 3), 30 * math.sin(i + t * 5), f"49_{1 + i % 8}")
    red(c, n, t - max(a for a, _ in [(0, 0)] + NOTE if a <= t), px + 90, py - 120, .8 + .5 * step(t, 24.33, 25.1))
PHN = (190, 850)
BP = [(560, 800, 1.), (190, 1090, .8), (900, 1060, .84), (150, 1430, .8), (950, 1500, .8), (300, 740, .66), (840, 720, .66), (540, 1800, .9)]
def bear(c, i, x, y, w, k=1.): spr(c, f"45_{1 + (i * 4 + 1) % 9}", x, y, w * k, boil=20 + i)
def namecard(c, t):
    if 26.25 <= t < 26.9:
        with at(c, 540, LYAT(t) + 135, 1.2, .5 * {0: .7, 1: 1.1}.get(int((t - 26.25) * FPS), 1), boil=53): im = strip("دانيال ويغنر ١٩٨٧", (2,), 3); c.drawImage(im, -im.width() / 2, -im.height() / 2, SM)
def s13(c, t):                                 # المختبر ١٩٨٧ والدب الأبيض
    if t < 26.92:
        u = t - 25.67; plate(c, 22, 1.04 + .05 * u, 1.2 * math.sin(t), .3, 20, 0, amp=34); spr(c, "17_1" if P.F % 10 < 6 else "17_4", 700 + 240 * (1 - step(t, 25.67, 26.0)), 1950, 560, .8 * math.sin(t * 3), ay=1, boil=3); namecard(c, t)
    elif t < 27.67:                            # أناس: المشاركون يظهرون واحدًا بعد واحد
        bg(c, 22, t, 1.35, 80, 5)
        for i, (n, x, y) in enumerate(((1, 260, 1080), (6, 800, 1080), (4, 250, 1780), (2, 790, 1780))):
            k = pop(t, 26.92 + i * .125)
            if k: spr(c, f"18_{n}", x, y, 520 * k, ay=1, boil=5 + i)
    elif t < BEARS[0]: u = t - 27.67; plate(c, 37, 1.06 + .08 * u, math.sin(t * 2), .3, 0, 60, amp=32)
    else:
        u = t - BEARS[0]; hy = any(a <= t < b for a, b in HYD); jolt = 1.06 if u < .09 else 1.
        plate(c, 38, (1.02 + .025 * u) * jolt, 1.2 * math.sin(t * 1.3), .4, 0, 0, amp=32, tint=(120, 235, 205) if hy else None, k=.8 if hy else 1.)
        for i, (x, y, s) in enumerate(BP):
            if t < BEARS[i] or (i == 0 and not hy): continue
            if hy: spr(c, f"09_{(3, 1, 7, 2, 4, 5, 8, 6)[i]}", x, y, 430 * s, boil=30 + i)
            else: bear(c, i, x, y, 470 * s, pop(t, BEARS[i]))
def s14(c, t):                                 # W2: فكرة بديلة: السيارة الحمراء، والدببة تختفي
    bg(c, 22, t, 1.3 + .02 * (t - 31.4), 60, 5); w = 850
    spr(c, "18_5", 500, 2400, w * 1.12, 1. * math.sin(t * 1.6), ay=1, boil=4)
    k = step(t, 31.42, 31.6); spr(c, BUB, 580, 650, 800 * k, 1.5 * math.sin(t * 1.3), sh=.8)
    for i, (x, y, s) in enumerate(((580, 630, 1.), (350, 570, .52), (810, 580, .52), (390, 760, .48), (770, 770, .48))):
        q = 32.25 if i == 0 else 32.33 + i * .13
        if t < q: bear(c, i, x, y, 380 * s)
        else: shards(c, x, y, q, t, 10, 40 + i, ((246, 248, 250), (200, 214, 230)), 420, .5)
    if t >= 32.58: spr(c, CAR, 600 + 60 * math.sin((t - 32.58) * 2.4), 650 - 14 * abs(math.sin(t * 11)), 500 * pop(t, 32.58), 3 * math.sin(t * 11), sh=.8)
    if t >= 33.42: v = lin(t, 33.42, 34.75); spr(c, CAR, 1500 - 1900 * v, 1760 - 16 * abs(math.sin(t * 12)), 560, 3 * math.sin(t * 12), CARF)
def s15(c, t):                                 # السيف وحده لا يكفي؛ ثم النار: كتاب
    if t < NAR:
        u = t - 34.75; plate(c, 23, 1.14 + .03 * u, math.sin(t * 1.4), .3, 60, 60, blur=4); down = step(t, 36.8, 37.2); glow(c, 560, 1250, 640, (90, 170, 255), 80); hands(c, 1, t, y=1975 + 1100 * down)
        if t < SLICE: return
        f = step(t, SLICE + .08, SLICE + .42)
        for d in (-1, 1): red(c, 16, 1, 810 + d * 115 * f + 115 * (1 - f), BY)
        return
    if t < BOOK: u = t - NAR; plate(c, 36, 1.75 + .3 * u, 1.2 * math.sin(t * 5), .4, 205, -260, amp=30, k=1.15); glow(c, 540, 960, 700, (255, 150, 50), 90); embers(c, t, 34); shards(c, 540, 900, NAR, t, 34, 77); return
    if t < 38.62: u = t - BOOK; plate(c, 24, 1.3 + .05 * u, math.sin(t * 1.6), .3, 0, 60, blur=5); glow(c, 540, 1250, 900, (255, 190, 90), int(150 - 70 * lin(u, 0, .5))); hands(c, 5, t, 540, 1990, 1180); shards(c, 540, 1300, BOOK, t, 20, 78); embers(c, t, 16)
    elif t < 39.67: u = t - 38.62; plate(c, 40, 1.05 + .06 * u, math.sin(t * 1.6), .3, 0, 20, amp=34, k=.72 + .33 * step(t, 38.7, 38.9)); glow(c, 760, 1040, 620, (255, 200, 100), int(80 * step(t, 38.7, 38.9)))
    else: u = t - 39.67; plate(c, 24, 1.1 + .05 * u, math.sin(t * 1.6), .3, 60, 40, blur=4); hands(c, 6, t, 540, 1980 + 500 * (1 - step(t, 39.67, 39.95)), 1180)
def torn(c, t):                                # شارتا الإشعارات تتمزّقان
    if not BOOK <= t < RIPB + 1.2: return
    for i, bx in enumerate((695, 925)):
        q = RIPB + i * .17; u = t - q
        if u < 0: red(c, 16, 1, bx, BY)
        else:
            for d, n in ((-1, 9), (1, 10)): spr(c, f"49_{n}", bx + d * (50 + 120 * u) + 900 * u * u, BY + 1300 * u * u - 160 * u, 130, d * 160 * u)
def s16(c, t):                                 # V9: الشاشة المطفأة تعكس الوجه، ومن خلفها رأسان
    u = t - 40.75; k = step(t, 40.75, 42.4); z = 1.08 + 1.0 * k + .03 * u; plate(c, 31, z, math.sin(t * 1.3), .3, 0 * k, 330 * k, amp=24, tint=None, k=1 - .25 * step(t, EYE2, EYE2 + .2))
    h = step(t, EYE2, EYE2 + .35)
    if h > 0:
        q = lambda x, y: (543 + x * z, 960 + (y - 330 * k) * z); x0, y0 = q(-PW, PT); x1, y1 = q(PW, PB); c.save(); c.clipPath(rrect(x0 - 12, y0, x1, y1, 85), skia.ClipOp.kDifference, True)
        for d, n in ((-1, 1), (1, 3)): head(c, n, (505, 640)[d > 0], y0 + (690, 480)[d > 0] + 700 * (1 - h), 640, t, d * 2, d * 9)
        c.restore()
PW, PT, PB = 159, 227, 900                      # حدود الجوال في V9
def s17(c, t):                                 # E1: السيف أم النار؟ اكتبها
    u = t - 43.67; plate(c, 50, 1.03 + .03 * u, 1.3 * math.sin(t * 1.5), .4, 0, 0, amp=34); glow(c, 790, 900, 480, (255, 150, 50), int(60 + 30 * math.sin(t * 15)))
    if t >= 44.0:
        k = pop(t, 44.0); spr(c, "48_%d" % QB, 540, 1450, 520 * k, 3 * math.sin(t * 3)); P.TF = P.TF or skia.Typeface.MakeFromFile(P.FONT); g = skia.Font(P.TF, 250); q = "؟"; b = skia.Rect(); g.measureText(q, bounds=b)
        with at(c, 540, 1430, 5 * math.sin(t * 4), k): c.drawString(q, -b.centerX(), -b.centerY(), g, skia.Paint(AntiAlias=True, Color=col(RED)))
@functools.lru_cache(4)
def logo(n): a = np.asarray(P.Image.open(f"{D}/assets/{n}").convert("RGBA")).copy(); a[..., :3] = (a[..., :3].astype(np.uint16) * a[..., 3:] // 255).astype(np.uint8); return sk(a).withDefaultMipmaps()
E1T = PH[31][0][1]; E2T = PH[32][0][1] - .08; E3T = PH[32][-1][1]      # صورة القناة على «بصيرة»، الهيدر على «نرى ما وراء الحكاية»، ثم كرت الراعي
def hop(t, t0, up=(.6, 1.1, .96)): k = int((t - t0) * FPS + .01); return 0 if t < t0 else up[k] if k < 3 else 1.
@functools.lru_cache(1)
def spmark(): a = P.np.asarray(P.Image.open(f"{D}/assets/sponsor_chartex.png").convert("RGB")).astype(np.float32); a = (a * np.array((250, 246, 238)) / 255).astype(np.uint8); return sk(np.dstack([a, np.full(a.shape[:2], 255, np.uint8)])).withDefaultMipmaps()
def line(c, txt, x, y, size, color):
    f = P.ImageFont.truetype(P.FONT, size); w = int(f.getlength(txt)) + 40; im = P.Image.new("RGBA", (w, size * 2), color + (0,)); P.ImageDraw.Draw(im).text((w / 2, size), txt, font=f, fill=color + (255,), anchor="mm")
    a = np.asarray(im).copy(); a[..., :3] = (a[..., :3].astype(np.uint16) * a[..., 3:] // 255).astype(np.uint8); c.drawImage(sk(a), x - w / 2, y - size)
def s18(c, t):                                 # الختام: صورة قناة بصيرة وعليها أبطال القصة، ثم الهيدر، ثم كرت الراعي الرسمي
    n = NT; c.clear(col((241, 235, 223))); k = step(n, E2T, E2T + .35); m = logo("channel_mark.png"); w = 704 + (321 - 704) * k; x = 540 + (860 - 540) * k; y = 830 + (663 - 830) * k; r = w / 704   # العلامة تنكمش إلى مكانها في الهيدر
    if 0 < k < 1 or k == 0:
        up = step(n, E1T - .05, E1T + .3) * (1 - step(n, E2T - .1, E2T + .12)); c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 0, W, y - 112))
        for d, q, hx in ((-1, 1, 385), (1, 3, 585)): head(c, q, hx, y - 40 + 520 * (1 - up), 330, n * 1.6, d * 2, d * 6)
        c.restore()
    spr(c, None, x, y, w, img=m, sh=0)
    if k < 1: z = hop(n, E1T + .12) * (1 - step(n, E2T - .1, E2T + .12)); z and spr(c, "02_1", 470, y - 118, 175 * z, 2 * math.sin(n * 9), ay=.985, boil=3, sh=.5)
    if k > 0:
        v = step(n, E2T + .1, E2T + .5); q = skia.Paint(AntiAlias=True, Color=col((190, 181, 164)), StrokeWidth=3)
        for ly in (330, 910): c.drawLine(540 - 480 * k, ly, 540 + 480 * k, ly, q)
        if v > 0: c.save(); c.clipRect(skia.Rect.MakeLTRB(575 - 530 * v, 300, 600, 880)); spr(c, None, 314, 612, 509, img=logo("header_word.png"), sh=0); c.restore()
    if n >= E3T - .12:
        g = step(n, E3T - .12, E3T + .2)
        with at(c, 540, 1275 + 900 * (1 - g), -1.2 + 5 * (1 - g), 1, boil=61):
            e = rnd(77); pts = [(xx, -262 + e.normal(0, 5)) for xx in range(-330, 331, 30)] + [(330 + e.normal(0, 5), yy) for yy in range(-235, 250, 30)] + [(xx, 262 + e.normal(0, 5)) for xx in range(330, -331, -30)] + [(-330 + e.normal(0, 5), yy) for yy in range(235, -250, -30)]
            piece(c, poly(pts), (250, 246, 238), 24, 4, 4)
            with at(c, 0, -262, 0, hop(n, E3T + .16) or .001): piece(c, poly([(-205, -48), (208, -44), (200, 50), (-210, 46)]), (30, 27, 62), 12, 3, 6); line(c, "الراعي الرسمي", 0, 2, 58, CREAM)
            z = hop(n, E3T + .32)
            if z: spr(c, None, 0, 8, 290 * z, img=spmark(), sh=0)
            if hop(n, E3T + .55): line(c, "chartex.sa", 0, 216, 42, (90, 88, 96))
SC = [(0, s1, 0), (1.33, s2, 1), (4.0, s3, 1), (6.08, s4, 1), (7.92, s5, 0), (EYE, s6, 0), (11.17, s7, 1), (13.42, s8, 1), (14.92, s9, 1), (18.58, s10, 1),
      (20.0, s11, 1), (22.75, s12, 1), (25.67, s13, 1), (31.42, s14, 1), (34.75, s15, 1), (40.75, s16, 1), (43.67, s17, 1), (45.5, s18, 1), (47.5, lambda c, t: s0(c, 0), 1)]
RIP = .42
def LYAT(t): return [y for a, y in LY if a <= t + 1e-6][-1]
def hook(c): c.save(); c.translate(0, -190); labels(c, [(VL[0][0], VL[0][1], [-9, -9], 99)], NT, 1.9); c.restore()      # السؤال كبير من أول إطار
def draw(c, t):
    if NT < OPEN: s0(c, NT); hook(c); return
    i = max(k for k, s in enumerate(SC) if s[0] <= t + 1e-6); t0, fn, rip = SC[i]
    if rip and t - t0 < RIP:
        SC[i - 1][1](c, t); u = (t - t0 + .5 / FPS) / RIP; r = rnd(500 + P.F); xb = W + 120 - u * (W + 420)
        e = [(xb + 170 * y / H + r.normal(0, 15), y) for y in range(-40, H + 60, 26)]
        piece(c, poly([(W + 80, -40)] + [(x - 30 + r.normal(0, 6), y) for x, y in e] + [(W + 80, H + 60)]), CREAM, 26, 3, 5)
        c.save(); c.clipPath(poly([(W + 80, -40)] + e + [(W + 80, H + 60)]), True); fn(c, t); c.restore()
    else: fn(c, t)
    torn(c, t)
    if SLICE - .34 <= t < SLICE + .35:         # السيف يقطع الشارة
        q = lin(t, SLICE - .1, SLICE + .1); spr(c, "41_1", 640 + 60 * q, 900 - 200 * step(t, SLICE - .34, SLICE - .12) + 160 * q, 190, 8 - 20 * step(t, SLICE - .34, SLICE - .12) + 88 * q, ay=.95); slash(c, 900, 400, 26, 460, lin(t, SLICE - .09, SLICE + .25)); shards(c, 900, 400, SLICE, t, 18, 9, (RED, CREAM), 520)
    cur = [(a, n) for a, n in COUNT if a <= t + 1e-6]
    if cur and not any(a <= t < b for a, b in HIDE): red(c, cur[-1][1], t - cur[-1][0])
    if NT < VL[0][3]: hook(c); return
    c.save(); c.translate(0, LYAT(t) - 400); labels(c, VL[1:], NT); c.restore()
NT = 0.
def render(f, out):
    global NT
    P.F = f; NT = f / FPS + .004; t = FT(NT); s = skia.Surface(W, H); c = s.getCanvas()
    shake = max([math.exp(-(t - q) * 9) for q in (*([0] if NT >= OPEN else []), CUT2, *CUT3, SPLIT, FIRE, *FIRECUTS, SLICE) if 0 <= t - q < .4] or [0]); r = rnd(f)
    c.save(); c.translate(540, 960); c.scale(1 + .03 * shake, 1 + .03 * shake); c.translate(-540 + r.normal(0, 11) * shake, -960 + r.normal(0, 11) * shake); draw(c, t); c.restore()
    a = s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]; tex, v = texture(); q = rnd(f // 2).integers(0, 40, 2)      # الصور ورقية أصلًا، فاللمسة خفيفة
    a = np.clip(a * ((1 + (tex[q[1]:q[1] + H, q[0]:q[0] + W] - 1) * .4) * (1 + (v - 1) * .5))[..., None] * 1.04, 0, 255).astype(np.uint8); P.Image.fromarray(a).save(f"{out}/{f:05d}.png", compress_level=1)
if __name__ == "__main__":
    import multiprocessing as mp
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); fs = [int(round(float(x) * FPS)) for x in sys.argv[2:]] or range(int(FULL * FPS))
    with mp.Pool(4) as p: p.starmap(render, [(f, out) for f in fs], chunksize=6 if len(fs) > 60 else 1)
