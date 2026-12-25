"""قصاصات مؤقتة (تحل محلها صور جيمني لاحقًا): الأماكن، الهيدرا، اليدان، هرقل، يولاوس، النار."""
import math, numpy as np, paper as P
from paper import piece, poly, smooth, oval, rrect, bone, at, cam, mix, lite, rnd, glow, col
SKIN = (214, 142, 96); LION = (214, 156, 66); BRONZE = (222, 160, 78); TERRA = (190, 74, 48); HAIR = (74, 42, 34)
TEAL = (22, 104, 104); BELLY = (236, 132, 54)
PAL = {
 "amber": dict(sky=[(250, 214, 140), (246, 194, 112), (238, 172, 92)], sun=(255, 240, 190), hill=[(196, 178, 118), (150, 154, 104), (112, 130, 88)], tree=(66, 86, 58), water=[(150, 172, 130), (110, 146, 118), (78, 118, 102)], reed=(30, 54, 42)),
 "storm": dict(sky=[(98, 76, 160), (72, 56, 132), (50, 42, 104)], sun=(176, 150, 230), hill=[(62, 50, 112), (46, 40, 94), (34, 32, 76)], tree=(28, 26, 62), water=[(52, 62, 126), (40, 48, 104), (28, 36, 82)], reed=(16, 16, 42)),
 "fire": dict(sky=[(196, 62, 34), (152, 40, 36), (104, 28, 40)], sun=(255, 168, 70), hill=[(122, 34, 40), (90, 26, 40), (64, 22, 38)], tree=(44, 16, 32), water=[(176, 66, 38), (120, 42, 40), (74, 28, 40)], reed=(26, 10, 24)),
}
PAL["gold"] = dict(sky=[(255, 226, 150), (250, 202, 104), (240, 176, 74)], sun=(255, 246, 206), hill=[(232, 176, 88), (208, 146, 66), (176, 114, 52)], tree=(140, 84, 44), water=[(244, 200, 116), (222, 168, 84), (190, 132, 62)], reed=(98, 56, 36))
def ridge(y, amp, seed, bot=2200, n=16):
    r = rnd(seed); xs = np.linspace(-320, 1400, n)
    ys = y + amp * (np.sin(xs / 230 + seed) * .6 + r.normal(0, .35, n))
    pts = [(-500, bot), (-500, ys[0])] + list(zip(xs, ys)) + [(1600, ys[-1]), (1600, bot)]
    return smooth(pts)
def swamp(c, pal, z=1., x=0., t=0., front=True, cave=True):
    p = PAL[pal]
    c.clear(col(p["sky"][0]))
    with cam(c, .15, z, x):
        glow(c, 540, 700, 800, p["sun"], 170)
        piece(c, oval(560, 690, 175, 175), p["sun"], 6, 2, 1)
        for i, y in enumerate((330, 160, 10)):
            r = rnd(i + 9); xs = np.linspace(-300, 1400, 12)
            piece(c, smooth([(-400, -500)] + [(q, y + 60 * math.sin(q / 160 + i * 2 + t * .12) + r.normal(0, 14)) for q in xs] + [(1500, -500)]), p["sky"][min(2, i)] if i else mix(p["sky"][0], p["sky"][1], .5), 12, 2.5, 20 + i)
    with cam(c, .3, z, x): piece(c, ridge(900, 90, 4), p["hill"][0], 14, 2.5, 4)
    with cam(c, .45, z, x):
        piece(c, ridge(1010, 70, 7), p["hill"][1], 16, 2.5, 7)
        if cave:
            piece(c, smooth([(330, 1230), (350, 1000), (440, 890), (560, 860), (680, 900), (750, 1010), (770, 1230)]), p["hill"][2], 14, 3, 8)
            piece(c, smooth([(430, 1230), (445, 1050), (500, 970), (570, 950), (640, 985), (675, 1070), (680, 1230)]), lite(p["reed"], .8), 0, 3, 9)
    with cam(c, .65, z, x):
        for k, (bx, s) in enumerate(((60, 1), (1030, -1))):
            piece(c, smooth([(bx - 60, 1400), (bx - 34, 1000), (bx - 50 * s, 700), (bx + 10 * s, 420), (bx + 50 * s, 700), (bx + 44, 1000), (bx + 70, 1400)]), p["tree"], 16, 3, 30 + k)
            for j, (yy, L) in enumerate(((640, 250), (780, 190), (520, 170))): piece(c, bone(bx, yy, bx + s * L, yy - 130 + j * 22, 26, 7), p["tree"], 10, 3, 34 + k * 4 + j)
            for j in range(4): piece(c, smooth([(bx + s * (j * 75 - 90) + a, 470 - j % 2 * 90 + b) for a, b in ((-110, 0), (-60, -70), (20, -84), (100, -40), (110, 25), (10, 50))]), lite(p["tree"], 1.35 + .12 * j), 12, 4, 44 + k * 4 + j)
    for i in range(3):
        with cam(c, .7 + .12 * i, z, x):
            y = 1220 + i * 130; xs = np.linspace(-320, 1400, 22)
            piece(c, smooth([(-500, 2300)] + [(q, y + 13 * math.sin(q / 62 + t * (2.2 + i * .5) + i * 2)) for q in xs] + [(1600, 2300)]), p["water"][i], 12, 2, 60 + i)
            for j in range(5): piece(c, poly([(q0 := 90 + j * 230 + i * 70 + 20 * math.sin(t + j), y + 60), (q0 + 95, y + 54), (q0 + 130, y + 62), (q0 + 40, y + 70)]), lite(p["water"][i], 1.25), 0, 1.5, 70 + j, False)
    if front: reeds(c, pal, z, x, t)
def reeds(c, pal, z=1., x=0., t=0., sides=(0, 1)):
    k = PAL[pal]["reed"]; r = rnd(12)
    with cam(c, 1.6, z, x):
        for i in range(17):
            side = i % 2; skip = side not in sides; bx = (r.uniform(-150, 190) if side else r.uniform(900, 1230)); hh = r.uniform(420, 900); sw = 22 * math.sin(t * 1.6 + i) + r.uniform(-50, 50)
            if skip: continue
            piece(c, poly([(bx - 13, 2150), (bx + sw * .4 - 9, 1950 - hh * .5), (bx + sw, 1950 - hh), (bx + sw * .4 + 11, 1950 - hh * .5), (bx + 17, 2150)]), lite(k, 1 + (i % 3) * .3), 12, 2, 80 + i)
            if i % 3 == 0: piece(c, rrect(bx + sw * .9 - 15, 1930 - hh, bx + sw * .9 + 15, 2060 - hh, 15), mix(k, (120, 70, 40), .6), 8, 2, 99 + i)

# ------------------------------------------------------------------ الهيدرا
def head(c, x, y, s, rot=0, flip=1, jaw=.6, dark=0., eye=1., seed=1, gold=False):
    a = mix(TEAL, (18, 22, 58), dark); b = lite(a, 1.35)
    with at(c, x, y, rot, s * flip, s, boil=seed):
        with at(c, -10, 30, 34 * jaw):
            piece(c, smooth([(-60, -14), (40, -6), (170, 4), (222, 18), (190, 44), (70, 58), (-60, 40)]), a, 8, 2, seed)
            piece(c, smooth([(-10, 2), (90, 4), (180, 14), (150, 26), (30, 26)]), (150, 36, 44), 0, 1.5, seed)
            if jaw > .35: piece(c, smooth([(20, 2), (120, -10), (200, -30 - 8 * math.sin(P.F)), (262, -20), (200, -12), (120, 10)]), (232, 62, 58), 5, 1, seed + 1)
            for q in (120, 156, 188): piece(c, poly([(q, 12), (q + 10, -22), (q + 19, 14)]), P.CREAM, 3, .8, seed)
        for i, (q, w) in enumerate(((-120, -100), (-84, -128), (-40, -142))): piece(c, poly([(q - 6, -20), (q - 38 + i * 6, w), (q + 46, -44)]), BELLY if i % 2 == 0 else (250, 176, 70), 8, 2, seed + i)
        for q in (150, 186, 214): piece(c, poly([(q - 10, 12), (q, 52), (q + 11, 12)]), P.CREAM, 3, .8, seed + 2)
        piece(c, smooth([(-140, 10), (-120, -56), (-40, -92), (50, -78), (120, -46), (214, -34), (246, -4), (220, 24), (110, 24), (0, 40), (-90, 58)]), a, 10, 2.2, seed)
        piece(c, smooth([(-96, -30), (-30, -76), (50, -62), (112, -34), (70, -18), (-20, -30)]), b, 5, 1.6, seed + 1)
        for i in range(4): piece(c, poly([(-92 + i * 28, 4), (-78 + i * 28, -12), (-64 + i * 28, 4), (-78 + i * 28, 20)]), b, 3, 1, seed + i)
        piece(c, oval(214, -14, 8, 6), lite(a, .4), 0, .5, 1, False)
        ec = (255, 214, 60) if not gold else (255, 232, 110)
        if eye > .05:
            piece(c, oval(62, -40, 27, 24 * eye), lite(a, .35), 0, 1, seed); piece(c, oval(63, -40, 21, 18 * eye), ec, 3, 1, seed); piece(c, oval(68, -40, 5, 16 * eye), (20, 14, 30), 0, .4, 1, False)
        piece(c, poly([(18, -78), (100, -54), (92, -44), (24, -58)]), lite(a, .7), 4, 1.4, seed)
def curve(b, h, bend, n=15):
    (x0, y0), (x1, y1) = b, h; u = np.linspace(0, 1, n); L = math.hypot(x1 - x0, y1 - y0)
    c1 = (x0 + bend * L * .35, y0 - L * .42); c2 = (x1 - bend * L * .5, y1 + L * .30)
    return [((1-q)**3*x0 + 3*(1-q)**2*q*c1[0] + 3*(1-q)*q*q*c2[0] + q**3*x1, (1-q)**3*y0 + 3*(1-q)**2*q*c1[1] + 3*(1-q)*q*q*c2[1] + q**3*y1) for q in u]
def neck(c, b, h, bend, w0, w1, dark=0., seed=1, flip=1, upto=1.):
    a = mix(TEAL, (18, 22, 58), dark); pts = curve(b, h, bend); pts = pts[:max(3, int(len(pts) * upto))]; n = len(pts); L, R, B = [], [], []
    for i, (x, y) in enumerate(pts):
        x2, y2 = pts[min(i + 1, n - 1)]; x1, y1 = pts[max(i - 1, 0)]; d = math.hypot(x2 - x1, y2 - y1) + 1e-6
        nx, ny = -(y2 - y1) / d, (x2 - x1) / d; w = w0 + (w1 - w0) * i / 14
        L.append((x - nx * w, y - ny * w)); R.append((x + nx * w, y + ny * w)); B.append((x + nx * w * .42 * flip, y + ny * w * .42 * flip))
    piece(c, poly(L + R[::-1]), a, 14, 2.4, seed)
    piece(c, poly((R if flip > 0 else L) + B[::-1]), mix(BELLY, (40, 26, 60), dark), 4, 2, seed + 1)
    for i in range(1, n - 1, 1):
        x, y = pts[i]; w = (w0 + (w1 - w0) * i / 14) * .32; x -= (R[i][0] - x) * .35 * flip; y -= (R[i][1] - y) * .35 * flip
        piece(c, poly([(x - w, y), (x, y - w), (x + w, y), (x, y + w)]), lite(a, 1.3), 3, 1, seed + i)
    return pts
def snake(c, b, h, s, bend=.5, flip=1, jaw=.6, rot=0, dark=0., seed=1, t=0., **k):
    """عنق ورأس يتمايلان."""
    q = seed * 1.7; h = (h[0] + 26 * s * math.sin(t * 2.3 + q), h[1] + 20 * s * math.cos(t * 1.9 + q)); hx = (h[0] - 88 * s * flip, h[1] + 14 * s)
    neck(c, b, hx, bend, 78 * s, 44 * s, dark, seed, flip)
    head(c, h[0], h[1], s, rot + 5 * math.sin(t * 2 + q), flip, jaw, dark, 1, seed, k.get("gold", False))
def hydra(c, cx, by, s, t, n=9, face=0, lunge=0., jaw=.55, dark=0.):
    """جسد ملتف وn رؤوس مروحية؛ face: ‎-1 كل الرؤوس يسارًا، 0 نحو المشاهد."""
    a = mix(TEAL, (18, 22, 58), dark); order = sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2))
    for i in order:
        u = (i - (n - 1) / 2) / max(1, (n - 1) / 2); mid = abs(u) < .01; ang = math.radians(u * 74)
        R = (760 + 90 * (i % 2) + (110 if mid else 0)) * s * (1 + .16 * lunge)
        hx, hy = cx + R * math.sin(ang) * .74, by - R * math.cos(ang) * .92 - 120 * s
        fl = face or (-1 if u > 0 else 1); sc = s * (.98 if mid else .66) * (1 + .3 * lunge)
        snake(c, (cx + u * 210 * s, by), (hx, hy), sc, u * .6, fl, min(1, jaw + .5 * lunge + .12 * math.sin(t * 3 + i)), 12 * abs(u), max(dark, .28 if not mid and i % 2 else dark), 100 + i * 9, t, gold=mid)
    for k, (dx, dy, rx, ry) in enumerate(((-190, 10, 250, 120), (200, 20, 260, 125), (0, 60, 330, 130))):
        piece(c, oval(cx + dx * s, by + dy * s, rx * s, ry * s), lite(a, .85 + .12 * k), 16, 3, 140 + k)
        for j in range(6): 
            q = cx + (dx - rx * .62 + j * rx * .25) * s; y = by + (dy - 20 + 14 * (j % 2)) * s; w = 24 * s
            piece(c, poly([(q - w, y), (q, y - w), (q + w, y), (q, y + w)]), lite(a, 1.3), 4, 1.2, 150 + j)
def stump(c, x, y, s, burnt=0., seed=5):
    """عنق مقطوع بلا دم: دوائر ورق كحلقات الشجر، أو متفحم."""
    a = mix(TEAL, (40, 30, 36), burnt * .5)
    piece(c, smooth([(x - 150 * s, y + 900 * s), (x - 120 * s, y + 420 * s), (x - 96 * s, y + 60 * s), (x - 92 * s, y), (x + 92 * s, y), (x + 98 * s, y + 60 * s), (x + 124 * s, y + 420 * s), (x + 160 * s, y + 900 * s)]), a, 18, 3, seed)
    piece(c, smooth([(x + 40 * s, y + 900 * s), (x + 36 * s, y + 400 * s), (x + 34 * s, y + 40 * s), (x + 80 * s, y + 30 * s), (x + 108 * s, y + 420 * s), (x + 140 * s, y + 900 * s)]), mix(BELLY, (70, 30, 30), burnt * .6), 4, 2.4, seed + 1)
    for i in range(5):
        q, w = y + (110 + i * 120) * s, 34 * s; piece(c, poly([(x - 40 * s - w, q), (x - 40 * s, q - w), (x - 40 * s + w, q), (x - 40 * s, q + w)]), lite(a, 1.3), 4, 1.4, seed + i)
    for k, (r, cc) in enumerate(((1, lite(a, 1.25)), (.8, mix((250, 176, 90), (54, 34, 38), burnt)), (.52, mix((255, 214, 130), (30, 20, 28), burnt)), (.24, mix((236, 132, 54), (255, 120, 40), burnt)))):
        piece(c, oval(x, y, 100 * s * r, 36 * s * r), cc, 5 - k, 2, seed + k)

# ------------------------------------------------------------------ يدا المشاهد
def fist(c, y, side, seed, skin=SKIN):
    piece(c, rrect(-74, y - 54, 74, y + 54, 40), skin, 12, 1.8, seed)
    for i in range(4): piece(c, rrect(min(-64 * side, 50 * side), y - 52 + i * 26, max(-64 * side, 50 * side), y - 28 + i * 26, 12), lite(skin, 1.05 + .03 * (i % 2)), 5, 1.2, seed + i)
    piece(c, bone(70 * side, y + 24, 6 * side, y - 40, 24, 17), lite(skin, .95), 8, 1.4, seed + 7)
def forearm(c, x0, y0, x1, y1, seed, w=(118, 62)):
    piece(c, bone(x0, y0, x1, y1, *w), SKIN, 16, 2.2, seed)
    f = lambda u: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u); d = math.degrees(math.atan2(y1 - y0, x1 - x0)) + 90
    with at(c, *f(.30), d):                                          # جلد الأسد
        piece(c, poly([(-128, 60), (-130, -30), (-100, -74), (-76, -34), (-46, -84), (-14, -36), (18, -86), (48, -34), (82, -78), (104, -30), (128, 60)]), LION, 12, 3, seed + 1)
        piece(c, rrect(-130, 20, 130, 90, 12), lite(LION, .8), 6, 3, seed + 2)
    with at(c, *f(.70), d):
        piece(c, rrect(-84, -44, 84, 44, 10), (122, 64, 40), 9, 2, seed + 3)
        for q in (-24, 0, 24): piece(c, rrect(-80, q - 5, 80, q + 5, 4), BRONZE, 3, 1, seed + 4)
def sword(c, y=-430, L=690):
    piece(c, poly([(-44, y - 90), (-60, y - 330), (-34, y - L + 120), (0, y - L), (34, y - L + 120), (60, y - 330), (44, y - 90)]), BRONZE, 14, 1.6, 3)
    piece(c, poly([(0, y - 90), (0, y - L + 16), (30, y - L + 126), (54, y - 330), (40, y - 90)]), lite(BRONZE, 1.18), 0, 1.4, 4, False)
    piece(c, poly([(-8, y - 90), (-7, y - L + 110), (0, y - L + 60), (7, y - L + 110), (8, y - 90)]), lite(BRONZE, .68), 0, 1, 5, False)
    piece(c, rrect(-26, y - 90, 26, y + 190, 12), (96, 50, 36), 8, 1.4, 6)
    piece(c, smooth([(-150, y - 70), (-140, y - 108), (0, y - 100), (140, y - 108), (150, y - 70), (0, y - 56)]), lite(BRONZE, .85), 10, 1.6, 7)
def arms(c, x, y, rot, s=1., sw=True):
    """يدان تخرجان من أسفل الكادر وتمسكان السيف."""
    with at(c, x, y, rot, s, boil=71):
        if sw: sword(c)
        for d, y0 in ((1, 130), (-1, 110)): piece(c, bone(d * 392, y0 - 8, d * 760, 620, 116, 150), SKIN, 12, 2.2, 15)
        forearm(c, 400, 130, 62, -262, 11); fist(c, -290, 1, 21)
        forearm(c, -390, 110, -62, -372, 31); fist(c, -404, -1, 41)
def torch_arm(c, x, y, rot, s=1.):
    with at(c, x, y, rot, s, boil=72):
        piece(c, bone(0, -230, 0, -760, 30, 44), (128, 76, 44), 12, 2, 5)
        for q in (-740, -700, -660): piece(c, rrect(-54, q - 16, 54, q + 16, 9), (196, 150, 96), 6, 2, 6)
        flame(c, 0, -745, 1.15, 3)
        forearm(c, 300, 180, 52, -262, 12); fist(c, -300, 1, 22)

# ------------------------------------------------------------------ نار وماء
FIRE_C = ((206, 44, 30), (242, 112, 32), (255, 186, 52), (255, 240, 176)); GOLD_C = ((240, 150, 40), (255, 190, 60), (255, 222, 120), (255, 248, 214))
def flame(c, x, y, s, seed=1, g=True, cols=FIRE_C):
    if g: glow(c, x, y - 110 * s, 380 * s, (255, 130, 40), 70)
    r = rnd(seed * 97 + P.F // 2)
    for k, (w, h, cc) in enumerate(((120, 340, cols[0]), (90, 260, cols[1]), (60, 180, cols[2]), (30, 100, cols[3]))):
        j = lambda q: r.normal(0, q * s); w *= s; h *= s
        piece(c, smooth([(x, y + 34 * s), (x - w * .8, y), (x - w, y - h * .3 + j(8)), (x - w * .45 + j(6), y - h * .58), (x - w * .52 + j(14), y - h * .84), (x + j(24), y - h * 1.12), (x + w * .34, y - h * .66), (x + w * .72 + j(10), y - h * .74), (x + w, y - h * .26), (x + w * .8, y)]), cc, 7, 2, seed + k)
def sparks(c, x, y, t0, t, n=22, seed=5, cols=((255, 190, 60), (255, 120, 40), (255, 240, 180)), sp=700, g=520):
    u = t - t0
    if not 0 <= u < 1.3: return
    r = rnd(seed)
    for i in range(n):
        a = r.uniform(-math.pi, 0); v = r.uniform(.3, 1) * sp; q = r.uniform(9, 24) * (1 - u / 1.5)
        with at(c, x + v * math.cos(a) * u, y + v * math.sin(a) * u + g * u * u, r.uniform(0, 360) + 200 * u): piece(c, poly([(-q, 0), (0, -q * .7), (q * 1.1, 0), (0, q * .7)]), cols[i % len(cols)], 4, 1, i, False)
def slash(c, x, y, rot, L, u, color=(255, 238, 190)):
    """قوس الضربة: شريط ورق ممزق."""
    if not 0 <= u < 1: return
    with at(c, x, y, rot):
        w = 58 * (1 - u); a, b = -L + 2 * L * max(0, u * 1.4 - .4), L
        piece(c, smooth([(a, 60), ((a + b) / 2, -40 - w), (b, 40), ((a + b) / 2, -40 + w * .5)]), (240, 122, 40), 14, 5, 5)
        piece(c, smooth([(a + 60, 40), ((a + b) / 2, -40 - w * .5), (b - 50, 34), ((a + b) / 2, -40 + w * .2)]), color, 4, 3, 6)

# ------------------------------------------------------------------ هرقل ويولاوس
def hero_small(c, x, y, s, t, cower=0.):
    with at(c, x, y, 0, s, boil=80):
        piece(c, smooth([(-30, -330), (-110, -240), (-130, -60), (-70, -30), (-10, -120), (20, -300)]), lite(LION, .8), 10, 3, 1)
        for x0, x1, x2 in ((-24, -70, -84), (26, 66, 58)):
            piece(c, bone(x0, -160, x1, -76, 34, 25), SKIN, 8, 1.6, 2); piece(c, bone(x1, -76, x2, 0, 25, 17), SKIN, 6, 1.6, 3); piece(c, rrect(x2 - 22, -12, x2 + 44, 12, 9), (110, 60, 36), 5, 1.4, 4)
        piece(c, poly([(-56, -318), (54, -318), (70, -128), (30, -140), (0, -122), (-32, -140), (-72, -124)]), TERRA, 10, 2, 5); piece(c, rrect(-62, -218, 62, -196, 6), BRONZE, 4, 1.4, 6)
        k = -34 - 12 * math.sin(t * 2.4)
        with at(c, 34, -290, k + 90):
            piece(c, bone(0, 0, 0, -96, 26, 20), SKIN, 9, 1.6, 7)
            with at(c, 0, -104, -38): piece(c, poly([(-12, 10), (-17, -120), (0, -178), (17, -120), (12, 10)]), BRONZE, 8, 1.2, 8); piece(c, rrect(-36, -4, 36, 12, 5), lite(BRONZE, .8), 4, 1, 9)
            piece(c, oval(0, -100, 23, 21), SKIN, 5, 1, 9)
        with at(c, 4, -352, 0, .36): hero_head(c, 0)
def hero_head(c, mouth=0., tired=0., brow=0.):
    """رأس هرقل جانبيًا إلى اليمين بغطاء رأس الأسد؛ مركزه عند الأذن تقريبًا."""
    dk = lite(LION, .62)
    for i in range(11):                                                  # اللبدة
        a = math.radians(118 + i * 17); x, y = 220 * math.cos(a) - 34, -226 * math.sin(a) - 30
        with at(c, x, y, -math.degrees(a) + 90): piece(c, smooth([(-62, 50), (-40, -46), (0, -112), (40, -46), (62, 50)]), dk if i % 2 else lite(LION, .78), 10, 3, 10 + i)
    piece(c, smooth([(-120, 80), (-90, 260), (90, 270), (120, 120), (60, 20)]), lite(SKIN, .82), 6, 2, 30)
    drop = 46 * mouth
    piece(c, smooth([(-110, -150), (40, -190), (138, -150), (158, -70), (150, -40), (206, 24), (196, 44), (160, 50), (168, 70), (150, 92), (140, 190 + drop), (30, 230 + drop), (-90, 130)]), SKIN, 12, 2, 31)
    if mouth > .05: piece(c, smooth([(176, 74), (120, 66), (74, 94), (92, 110 + 86 * mouth), (150, 112 + 90 * mouth), (178, 96 + 40 * mouth)]), (96, 22, 30), 0, 1.6, 32); piece(c, rrect(116, 74, 168, 90, 6), P.CREAM, 0, 1, 33)
    else: piece(c, poly([(170, 86), (112, 92 + 8 * tired), (110, 100 + 8 * tired), (168, 96)]), (120, 48, 40), 0, 1, 32)
    for i, (x, y) in enumerate(((-64, 20), (-70, 74), (-40, 130), (12, 170), (64, 200), (112, 206), (146, 180), (22, 118), (70, 146), (112, 150), (-30, 70))):
        piece(c, oval(x, y + drop * min(1, max(0, (x + 60) / 160)) + 12 * mouth, 40, 37), lite(HAIR, 1 + .22 * (i % 3)), 6, 2.6, 34 + i)
    piece(c, smooth([(180, 60), (128, 52), (84, 76), (120, 78), (182, 78)]), HAIR, 4, 2, 46)
    ey = -46
    piece(c, smooth([(76, ey), (104, ey - 24 + 14 * tired), (142, ey - 10), (146, ey + 6), (104, ey + 14)]), P.CREAM, 0, 1, 47)
    piece(c, oval(124, ey - 4 + 5 * tired, 12, 14 - 6 * tired), (52, 34, 40), 0, .6, 48, False)
    with at(c, 110, -92, 12 * brow - 8 * tired): piece(c, smooth([(-52, 6), (-10, -20), (48, -2), (46, 12), (-10, 2)]), HAIR, 6, 2, 49)
    piece(c, smooth([(-196, -60), (-170, -210), (-40, -296), (110, -282), (214, -214), (232, -168), (170, -160), (90, -190), (0, -150), (-46, -40), (-60, 110), (-150, 220), (-200, 90)]), LION, 16, 3, 50)
    piece(c, smooth([(40, -262), (130, -262), (222, -204), (226, -176), (160, -176), (80, -206)]), lite(LION, 1.2), 7, 2.4, 51)
    piece(c, smooth([(196, -222), (240, -206), (240, -176), (206, -180)]), (92, 48, 40), 6, 1.6, 52)
    for x, y in ((112, -178), (150, -166), (190, -164)): piece(c, poly([(x - 13, y - 10), (x + 2, y + 36), (x + 15, y - 6)]), P.CREAM, 5, 1, 53)
    piece(c, smooth([(-60, -250), (-86, -340), (-20, -350), (18, -276)]), LION, 10, 2.4, 54); piece(c, smooth([(-46, -266), (-62, -318), (-24, -324), (-2, -276)]), dk, 0, 2, 55)
    piece(c, smooth([(62, -238), (84, -250), (108, -236), (84, -228)]), (60, 34, 30), 0, 1.2, 56, False)
def hero_bust(c, x, y, s, mouth=0., tired=0., brow=0., rot=0.):
    with at(c, x, y, rot * .35, s, boil=90):
        piece(c, smooth([(-420, 760), (-380, 380), (-200, 220), (40, 210), (250, 300), (350, 480), (390, 760)]), TERRA, 14, 3, 60)
        piece(c, smooth([(-470, 760), (-430, 300), (-250, 110), (-90, 150), (-60, 340), (-150, 760)]), LION, 16, 4, 61)
        piece(c, smooth([(-60, 760), (20, 420), (150, 270), (290, 320), (220, 470), (120, 760)]), lite(LION, .85), 14, 4, 62)
        piece(c, oval(60, 400, 52, 50), BRONZE, 10, 2, 63); piece(c, oval(60, 400, 28, 27), lite(BRONZE, .7), 0, 2, 64)
        with at(c, 0, 0, rot): hero_head(c, mouth, tired, brow)
def iolaus(c, x, y, s, t, fire=1., run=True):
    """يركض يمينًا رافعًا الشعلة."""
    SK, BL, HR = (226, 164, 118), (88, 172, 220), (122, 72, 40); ph = int(t * 8) % 4 if run else 0; b = (0, -16, 0, -16)[ph] if run else 0
    legs = (((70, -96, 130, -20), (-76, -104, -170, -120)), ((26, -84, 10, 0), (-20, -92, -110, -60)), ((-76, -104, -170, -120), (70, -96, 130, -20)), ((-20, -92, -110, -60), (26, -84, 10, 0)))[ph]
    with at(c, x, y + b * s, 7 if run else 0, s, boil=85):
        with at(c, -6, -330, 50 + 14 * (ph % 2)): piece(c, bone(0, 0, 0, 110, 22, 15), lite(SK, .85), 6, 1.6, 1)
        for i, (kx, ky, fx, fy) in enumerate(legs):
            cc = lite(SK, .86 if i else 1); piece(c, bone(0, -180, kx, ky, 34, 23), cc, 8, 1.6, 2 + i); piece(c, bone(kx, ky, fx, fy, 22, 14), cc, 6, 1.6, 4 + i); piece(c, rrect(fx - 18, fy - 12, fx + 42, fy + 10, 9), (120, 70, 40), 4, 1.2, 6)
        piece(c, poly([(-46, -352), (46, -352), (62, -210), (78, -140), (20, -156), (-30, -134), (-84, -150), (-56, -230)]), BL, 11, 2.4, 8); piece(c, rrect(-54, -244, 58, -224, 6), P.CREAM, 4, 1.4, 9)
        piece(c, bone(4, -350, 10, -392, 20, 18), lite(SK, .88), 4, 1.2, 10)
        with at(c, 14, -440):
            piece(c, smooth([(-44, -40), (10, -62), (46, -40), (50, -8), (70, 10), (52, 22), (50, 44), (10, 60), (-36, 30)]), SK, 9, 1.4, 11)
            piece(c, oval(34, -8, 6, 8), (50, 34, 40), 0, .5, 1, False); piece(c, poly([(52, 30), (28, 28), (32, 42), (50, 38)]), (130, 40, 40), 0, .8, 1, False); piece(c, poly([(18, -26), (46, -30), (46, -23), (20, -18)]), HR, 0, 1, 1, False)
            for i, (q, w) in enumerate(((-46, 14), (-56, -18), (-44, -48), (-14, -66), (20, -66), (44, -50))): piece(c, oval(q, w, 27, 25), lite(HR, 1 + .2 * (i % 2)), 5, 2, 12 + i)
        with at(c, 40, -330, 52):
            piece(c, bone(0, 0, 0, -120, 24, 17), SK, 9, 1.6, 20); pass
            with at(c, 0, -124, -44):
                piece(c, bone(0, 34, 0, -150, 10, 17), (128, 76, 44), 7, 1.4, 21); piece(c, oval(0, 0, 22, 20), SK, 5, 1, 22)
                if fire > 0: flame(c, 0, -146, .62 * fire, 7)
