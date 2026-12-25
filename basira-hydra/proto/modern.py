"""قصاصات الجزء الحديث: الغرفة، الجوال، المختبر، الوجوه، الدببة، السيارة، الكتاب."""
import math, os, numpy as np, skia, paper as P
from paper import *
from actors import SKIN, HAIR, TEAL, flame, GOLD_C, bone, fist
THOBE = (232, 234, 240)
def warm(c, k): return mix(c, tuple(min(255, a * .55 + b) for a, b in zip(c, (132, 74, 26))), k)

def room(c, k=0., z=1., x=0., t=0.):
    """غرفة الشاب: زرقاء باردة (k=0) إلى دافئة (k=1)."""
    q = lambda *a: warm(a, k)
    c.clear(col(q(30, 44, 92)))
    with cam(c, .3, z, x):
        piece(c, poly([(-300, -300), (1400, -300), (1400, 1330), (-300, 1330)]), q(38, 56, 112), 0, 2, 1)
        for i in range(9): piece(c, poly([(-250 + i * 190, -300), (-236 + i * 190, -300), (-236 + i * 190, 1330), (-250 + i * 190, 1330)]), q(44, 64, 124), 2, 1.5, 2 + i, False)
        piece(c, rrect(270, 520, 810, 1130, 14), q(22, 30, 66), 14, 2.5, 12); piece(c, rrect(300, 550, 780, 1100, 6), (18, 24, 62), 0, 2, 13)
        piece(c, oval(650, 680, 56, 56), (236, 232, 206), 6, 1.6, 14); piece(c, oval(674, 666, 48, 48), (18, 24, 62), 0, 1.6, 15, False)
        for i, (a, w, h) in enumerate(((300, 90, 190), (390, 70, 270), (460, 110, 150), (570, 60, 330), (630, 150, 210))):
            piece(c, poly([(a, 1100), (a, 1100 - h), (a + w, 1100 - h), (a + w, 1100)]), (34 + i % 2 * 10, 46 + i % 2 * 10, 96), 6, 1.6, 16 + i)
            for j in range(3): piece(c, poly([(a + 18, 1070 - j * 48), (a + 34, 1070 - j * 48), (a + 34, 1050 - j * 48), (a + 18, 1050 - j * 48)]), (250, 206, 110), 0, .8, 20 + j, False)
        piece(c, rrect(530, 540, 552, 1110, 4), q(22, 30, 66), 6, 1.5, 24)
    with cam(c, .5, z, x):
        for s in (-1, 1):
            b = 540 + s * 330
            piece(c, smooth([(b - 120, 440), (b + 120, 440), (b + 110 + 20 * s, 800), (b + 130, 1230), (b, 1260), (b - 130, 1230), (b - 110 + 20 * s, 800)]), q(72, 84, 160), 14, 3, 30 + s)
            for j in (-60, 0, 60): piece(c, bone(b + j, 480, b + j * 1.2, 1210, 9, 13), q(60, 70, 140), 5, 2, 33 + s + j)
        piece(c, rrect(120, 420, 960, 456, 14), q(120, 96, 110), 10, 1.8, 40)
    with cam(c, .75, z, x):
        piece(c, poly([(-300, 1330), (1400, 1330), (1400, 2300), (-300, 2300)]), q(28, 36, 80), 14, 2.5, 41)
        piece(c, rrect(-200, 1150, 420, 1520, 46), q(84, 70, 130), 16, 3, 42); piece(c, rrect(-200, 1300, 470, 1640, 40), q(58, 84, 150), 14, 3, 43); piece(c, rrect(-60, 1210, 210, 1330, 44), q(186, 196, 222), 10, 2.4, 44)
        piece(c, rrect(720, 1350, 1300, 1400, 8), q(108, 78, 88), 14, 2, 45); piece(c, rrect(780, 1400, 820, 1900, 5), q(84, 60, 76), 8, 2, 46)
        if k > .02: glow(c, 930, 1120, 760, (255, 180, 80), int(190 * k)); piece(c, poly([(870, 1150), (640, 1350), (1220, 1350), (990, 1150)]), (255, 226, 150), 0, 3, 47, False) if k > .5 else None
        piece(c, rrect(918, 1150, 942, 1345, 8), q(150, 120, 90), 7, 1.4, 48); piece(c, rrect(870, 1330, 990, 1354, 10), q(150, 120, 90), 7, 1.4, 49)
        piece(c, poly([(860, 1160), (1000, 1160), (965, 1040), (895, 1040)]), mix((70, 80, 130), (255, 206, 96), k), 10, 2, 50)
# ------------------------------------------------------------------ يدا الشاب والجوال والكتاب
def sleeve(c, x0, y0, x1, y1, seed, tint=THOBE):
    piece(c, bone(x0, y0, x1, y1, 118, 62), SKIN, 16, 2, seed); f = lambda u: (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u)
    piece(c, bone(x0, y0, *f(.72), 156, 104), tint, 14, 2.6, seed + 1); piece(c, bone(*f(.12), *f(.6), 12, 7), lite(tint, .86), 0, 2, seed + 2, False)
    with at(c, *f(.74), math.degrees(math.atan2(y1 - y0, x1 - x0)) + 90): piece(c, rrect(-104, -24, 104, 30, 10), lite(tint, 1.03), 8, 2, seed + 3); piece(c, oval(62, 2, 9, 9), (190, 196, 210), 3, .6, 1)
def phone(c, lit=1., n=0, back=False):
    """جوال قائم مركزه (0,0) بحجم 340×680."""
    if lit > 0 and not back: glow(c, 0, 0, 640, (80, 160, 255), int(150 * lit))
    piece(c, rrect(-178, -348, 178, 348, 52), (196, 206, 226), 16, 1.6, 1); piece(c, rrect(-168, -338, 168, 338, 46), (24, 28, 48), 4, 1.2, 2)
    if back:
        piece(c, rrect(-150, -320, 150, 320, 34), (62, 72, 108), 3, 1.4, 3); piece(c, rrect(-132, -300, -20, -150, 28), (44, 52, 84), 6, 1.4, 4)
        for y in (-262, -190): piece(c, oval(-76, y, 27, 27), (20, 24, 40), 4, 1, 5); piece(c, oval(-82, y - 6, 9, 9), (150, 190, 236), 0, .5, 6, False)
        return
    piece(c, rrect(-150, -316, 150, 316, 30), mix((14, 18, 34), (74, 158, 246), lit), 0, 1.4, 7)
    if lit > .3:
        for i in range(min(n, 5)): piece(c, rrect(-128, -150 + i * 88, 128, -78 + i * 88, 18), (226, 240, 255), 6, 1.4, 8 + i); piece(c, oval(-94, -114 + i * 88, 21, 21), ((214, 48, 40), (255, 178, 60), (60, 170, 130))[i % 3], 3, 1, 12); piece(c, rrect(-58, -128 + i * 88, 96 - 30 * (i % 2), -114 + i * 88, 6), (130, 160, 200), 0, .8, 13, False); piece(c, rrect(-58, -104 + i * 88, 50, -94 + i * 88, 5), (170, 194, 224), 0, .8, 14, False)
        piece(c, rrect(-70, -262, 70, -212, 12), (206, 230, 255), 4, 1.2, 15)
def phone_hands(c, x, y, rot=0., s=1., lit=1., n=0, turn=0., tint=THOBE):
    """اليدان في قبضة السيف نفسها؛ turn من 0 إلى 1 يقلب الجوال على ظهره."""
    with at(c, x, y, rot, s, boil=73):
        w = math.cos(math.pi * turn)
        with at(c, 0, -720, 0, max(.06, abs(w)), 1): phone(c, lit, n, w < 0)
        sleeve(c, 420, 150, 84, -300, 11, tint); fist(c, -330, 1, 21); sleeve(c, -410, 130, -84, -400, 31, tint); fist(c, -432, -1, 41)
def book_hands(c, x, y, s, t, k):
    """كتاب مفتوح يتوهج ذهبًا (ضوء لا حريق)."""
    with at(c, x, y, 0, s, boil=74):
        glow(c, 0, -120, 760, (255, 200, 90), int(190 * k))
        for i in range(9):
            a = -90 + (i - 4) * 17
            with at(c, 0, -60, a + 90): piece(c, poly([(-9, -190), (-26, -420 - 60 * ((i + P.F // 2) % 3) * k), (26, -420 - 60 * ((i + P.F // 2) % 3) * k), (9, -190)]), (255, 214, 110) if i % 2 else (255, 236, 170), 7, 3, i) if k > .2 else None
        for d in (-1, 1): piece(c, smooth([(0, 120), (d * 180, 60), (d * 400, 110), (d * 420, 150), (d * 390, -220), (d * 200, -270), (0, -200), (0, -200)]), (150, 60, 44), 16, 2, 60 + d)
        for j in range(3):
            for d in (-1, 1): piece(c, poly([(0, 96 - j * 9), (d * 90, 58 - j * 9), (d * 230, 52 - j * 9), (d * (384 - j * 8), 92 - j * 9), (d * (366 - j * 8), -226 - j * 5), (d * 210, -262 - j * 5), (d * 90, -250 - j * 5), (0, -204 - j * 5)]), lite(P.CREAM, .9 + .05 * j), 4, 1.6, 63 + j)
        for d in (-1, 1):
            for i in range(5): piece(c, poly([(d * 60, -170 + i * 44), (d * (320 - 50 * (i % 2)), -182 + i * 46), (d * (320 - 50 * (i % 2)), -172 + i * 46), (d * 60, -160 + i * 44)]), (186, 158, 128), 0, 1, 70 + i, False)
        for d in (-1, 1):
            piece(c, bone(d * 555, 610, d * 900, 1700, 154, 170), THOBE, 14, 2.6, 88)
            sleeve(c, d * 560, 640, d * 372, 130, 80 + d)
            with at(c, d * 372, 60, -d * 12): piece(c, rrect(-70, -50, 70, 80, 40), SKIN, 10, 1.6, 84); piece(c, bone(-d * 10, 10, -d * 84, -58, 27, 19), lite(SKIN, 1.05), 7, 1.4, 85)
        for i in range(12):
            u = (t * .55 + i / 12) % 1; r = rnd(i + 5); px = r.uniform(-300, 300) + 40 * math.sin(t * 3 + i); w = 15 * (1 - u) + 4
            with at(c, px, -200 - 620 * u, 60 * i + 120 * t): piece(c, poly([(-w, 0), (0, -w * .7), (w, 0), (0, w * .7)]), P.GOLD, 4, 1, i) if k > .3 else None
def half_badge(c, x, y, s, u, seed=1):
    """الشارة تتمزق نصفين وتسقط."""
    for d in (-1, 1):
        with at(c, x + d * (18 + 120 * u), y + 900 * u * u - 90 * u, d * 70 * u, s):
            e = [(d * 6 + 9 * (-1) ** i, -92 + i * 23) for i in range(9)]
            arc = lambda R: [(d * R * math.cos(a), R * math.sin(a)) for a in np.linspace(math.pi / 2, -math.pi / 2, 16)]
            piece(c, poly(e + arc(98)), P.CREAM, 12, 2, seed); piece(c, poly([(a + d * 8, b * .88) for a, b in e] + arc(85)), P.RED, 3, 2, seed + 1)

# ------------------------------------------------------------------ وجه من الأمام
def face(c, s_=1., open_=1., look=0., mouth=0., brow=0., beard=0., hair=HAIR, skin=SKIN):
    """mouth: ‎-1 متضايق إلى 1 مبتسم. brow: 1 معقود."""
    piece(c, rrect(-58, 120, 58, 290, 26), lite(skin, .84), 5, 2, 1)
    for d in (-1, 1): piece(c, oval(d * 164, 14, 32, 47), lite(skin, .93), 7, 1.6, 2); piece(c, oval(d * 166, 16, 14, 26), lite(skin, .75), 0, 1.2, 3, False)
    piece(c, smooth([(-162, -110), (-90, -196), (90, -196), (162, -110), (156, 60), (98, 176), (0, 214), (-98, 176), (-156, 60)]), skin, 12, 2, 4)
    if beard:
        piece(c, smooth([(-160, 10), (-150, 90), (-96, 186), (0, 228), (96, 186), (150, 90), (160, 10), (132, 60), (92, 100), (0, 86), (-92, 100), (-132, 60)]), lite(hair, 1.05), 5, 3, 5)
        piece(c, smooth([(-66, 118), (0, 100), (66, 118), (54, 150), (0, 160), (-54, 150)]), skin, 0, 1.4, 6, False)
    piece(c, smooth([(-176, -20), (-184, -150), (-110, -246), (30, -262), (150, -216), (186, -130), (174, -20), (150, -92), (60, -138), (-50, -122), (-140, -104)]), hair, 12, 3.4, 7)
    piece(c, smooth([(-120, -160), (-20, -226), (110, -200), (40, -176), (-60, -160)]), lite(hair, 1.3), 5, 3, 8)
    for d in (-1, 1):
        with at(c, d * 72, -52 + 10 * brow, d * (16 * brow - 4)): piece(c, smooth([(-46, 6), (0, -14), (46, 6), (0, 10)]), hair, 4, 1.8, 9)
        if open_ > .15:
            piece(c, oval(d * 72, 2, 36, 23 * open_), P.CREAM, 0, 1.2, 10); piece(c, oval(d * 72 + look * 14, 3, 14, min(16, 22 * open_)), (48, 32, 36), 0, .8, 11, False)
        else: piece(c, smooth([(d * 72 - 38, 0), (d * 72, 16), (d * 72 + 38, 0), (d * 72, 7)]), (70, 40, 36), 0, 1, 12, False)
    piece(c, smooth([(-12, 0), (12, 0), (26, 62), (0, 78), (-26, 62)]), lite(skin, 1.08), 5, 1.4, 13)
    m = 14 * mouth; piece(c, smooth([(-44, 122 - m), (0, 124 + m), (44, 122 - m), (0, 140 + m)]), (142, 58, 52), 0, 1.2, 14, False)

# ------------------------------------------------------------------ المختبر ١٩٨٧
def lab(c, z=1., x=0., t=0.):
    c.clear(col((232, 208, 160)))
    with cam(c, .3, z, x):
        piece(c, poly([(-300, -300), (1400, -300), (1400, 1500), (-300, 1500)]), (236, 214, 168), 0, 2, 1); piece(c, poly([(-300, 1080), (1400, 1080), (1400, 1600), (-300, 1600)]), (190, 142, 72), 10, 2.4, 2); piece(c, poly([(-300, 1062), (1400, 1062), (1400, 1092), (-300, 1092)]), (128, 84, 50), 8, 2, 3)
        piece(c, rrect(-60, 560, 250, 1000, 10), (120, 78, 48), 12, 2, 4); piece(c, rrect(-40, 580, 230, 980, 6), (252, 234, 184), 0, 2, 5)
        for i in range(9): piece(c, rrect(-44, 588 + i * 44, 234, 612 + i * 44, 5), (214, 182, 128), 6, 1.6, 6 + i)
    with cam(c, .5, z, x):
        piece(c, oval(930, 640, 92, 92), (120, 78, 48), 12, 2, 20); piece(c, oval(930, 640, 76, 76), P.CREAM, 0, 1.6, 21)
        for a, L in ((t * 40, 58), (120, 40)):
            with at(c, 930, 640, a): piece(c, poly([(-5, 8), (0, -L), (5, 8)]), (70, 44, 34), 3, .8, 22)
        piece(c, rrect(800, 900, 1240, 1330, 14), (104, 70, 50), 14, 2.4, 23); piece(c, rrect(826, 930, 1210, 1130, 8), (206, 178, 128), 5, 2, 24)
        for q in (915, 1085):
            with at(c, q, 1030, t * 90): piece(c, oval(0, 0, 74, 74), (84, 58, 46), 7, 1.8, 25); [piece(c, oval(40 * math.cos(b), 40 * math.sin(b), 17, 17), (206, 178, 128), 0, 1, 26, False) for b in (0, 2.09, 4.19)]
        for i in range(4): piece(c, oval(870 + i * 80, 1220, 20, 20), (P.RED, (226, 170, 60), P.CREAM, (226, 170, 60))[i], 5, 1.2, 28 + i)
def table(c, z=1., x=0.):
    with cam(c, 1.05, z, x):
        piece(c, poly([(-300, 1500), (1400, 1500), (1400, 2300), (-300, 2300)]), (134, 86, 52), 20, 2.6, 50); piece(c, poly([(-300, 1500), (1400, 1500), (1400, 1548), (-300, 1548)]), (166, 110, 66), 6, 2.2, 51)
        for i in range(3): piece(c, poly([(-200 + i * 420, 1640 + i * 40), (260 + i * 420, 1630 + i * 40), (250 + i * 420, 1642 + i * 40)]), (112, 70, 44), 0, 2, 52 + i, False)
def student(c, x, y, s, sweater=(178, 84, 48), ring=-1., **k):
    """مشارك جالس خلف الطاولة."""
    with at(c, x, y, 0, s, boil=75):
        piece(c, smooth([(-330, 760), (-310, 400), (-190, 270), (0, 240), (190, 270), (310, 400), (330, 760)]), sweater, 14, 3, 60)
        for i in range(3): piece(c, smooth([(-306, 430 + i * 90), (0, 452 + i * 90), (306, 430 + i * 90), (306, 462 + i * 90), (0, 486 + i * 90), (-306, 462 + i * 90)]), (232, 184, 92), 3, 2.4, 61 + i)
        for d in (-1, 1): piece(c, poly([(0, 330), (d * 40, 236), (d * 120, 262), (d * 74, 350)]), P.CREAM, 7, 2, 64)
        face(c, **k)
def bell(c, x, y, u=-1.):
    """جرس مكتب صغير؛ u منذ آخر رنّة."""
    r = 1 if 0 <= u < .25 else 0
    with at(c, x, y, r * (6 if P.F % 2 else -6)):
        piece(c, rrect(-88, -14, 88, 16, 10), (84, 54, 42), 9, 1.4, 1); piece(c, smooth([(-76, -10), (-72, -74), (0, -112), (72, -74), (76, -10)]), (232, 178, 70), 9, 1.6, 2); piece(c, smooth([(-52, -26), (-46, -66), (-6, -90), (-28, -56), (-34, -26)]), (255, 224, 140), 0, 1.4, 3, False); piece(c, oval(0, -112 + 10 * r, 17, 13), (255, 224, 140), 5, 1, 4)
        if r:
            for a in (-60, -30, 0, 30, 60):
                with at(c, 0, -60, a): piece(c, rrect(-6, -150, 6, -104, 4), P.GOLD, 5, 1.4, 5)
def bear(c, x, y, s, seed=1, wave=0.):
    W1, W2 = (246, 248, 250), (222, 230, 238)
    with at(c, x, y, 0, s, boil=seed):
        for d in (-1, 1): piece(c, oval(d * 74, 176, 52, 40), W2, 9, 2, seed); piece(c, oval(d * 78, 182, 26, 20), (120, 134, 158), 0, 1.4, seed, False)
        piece(c, smooth([(-112, 170), (-116, 60), (-70, -14), (70, -14), (116, 60), (112, 170), (0, 206)]), W1, 10, 2.6, seed + 1); piece(c, oval(0, 100, 62, 72), W2, 0, 2, seed + 2, False)
        with at(c, -96, 40, 24): piece(c, oval(0, 46, 32, 66), W1, 8, 2, seed + 3)
        with at(c, 96, 40, -24 - 110 * wave): piece(c, oval(0, 46, 32, 66), W1, 8, 2, seed + 4)
        for d in (-1, 1): piece(c, oval(d * 76, -146, 30, 30), W1, 7, 1.8, seed + 5); piece(c, oval(d * 76, -144, 15, 15), (150, 166, 190), 0, 1, seed + 5, False)
        piece(c, smooth([(-106, -70), (-80, -160), (80, -160), (106, -70), (60, 4), (-60, 4)]), W1, 10, 2.2, seed + 6); piece(c, oval(0, -42, 48, 36), W2, 6, 1.8, seed + 7)
        piece(c, oval(0, -60, 20, 13), (34, 34, 52), 0, 1, 1, False); piece(c, smooth([(-22, -30), (0, -20), (22, -30), (0, -14)]), (34, 34, 52), 0, .8, 1, False)
        for d in (-1, 1): piece(c, oval(d * 42, -92, 10, 12), (34, 34, 52), 0, .8, 1, False)
def car(c, x, y, s, t):
    R = (214, 48, 40)
    with at(c, x, y - 5 * (P.F % 2), 0, s, boil=77):
        piece(c, smooth([(-190, 40), (-196, -20), (-120, -44), (-76, -122), (60, -126), (118, -48), (190, -26), (196, 40)]), R, 12, 2.2, 1); piece(c, smooth([(-150, -14), (0, -34), (150, -14), (0, -10)]), lite(R, 1.25), 0, 1.6, 2, False)
        for a in ([(-92, -50), (-58, -106), (-8, -108), (-8, -50)], [(12, -50), (12, -108), (50, -108), (88, -50)]): piece(c, poly(a), (190, 226, 240), 3, 1.4, 3)
        for q in (-110, 110):
            with at(c, q, 44, t * 300): piece(c, oval(0, 0, 45, 45), (42, 38, 54), 8, 1.6, 4); piece(c, oval(0, 0, 22, 22), P.CREAM, 4, 1.4, 5); piece(c, rrect(-4, -20, 4, 20, 2), (150, 140, 140), 0, .6, 6, False)
        piece(c, oval(178, -6, 14, 14), (255, 224, 130), 4, 1, 7)
def bubble(c, x, y, s, tail, color=(120, 172, 206)):
    """فقاعة فكرة من ورق، بذيل من دوائر نحو tail."""
    if s <= .02: return
    for i, u in enumerate((.94, .84, .73)): piece(c, oval(tail[0] + (x - tail[0]) * (1 - u) * 1.5, tail[1] + (y - tail[1]) * (1 - u) * 1.6, 17 + 9 * i, 15 + 8 * i), P.CREAM, 8, 2, 90 + i)
    with at(c, x, y, 0, s, boil=78):
        for rr, cc, h in ((1.07, P.CREAM, 16), (1., color, 4)):
            pts = [((300 + 26 * math.cos(a * 8)) * rr * math.cos(a), (262 + 24 * math.cos(a * 8)) * rr * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 65)[:-1]]; piece(c, poly(pts), cc, h, 2.4, 94)
IM = {}
def img(name):
    if name not in IM:
        from PIL import Image
        a = np.asarray(Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", name)).convert("RGB")).astype(float)
        al = np.clip(np.abs(a - np.array([241, 235, 223])).max(2) / 40, 0, 1) * 255
        IM[name] = skia.Image.fromarray(np.ascontiguousarray(np.dstack([a, al]).astype(np.uint8)), colorType=skia.kRGBA_8888_ColorType)
    return IM[name]
def put(c, name, x, y, w):
    im = img(name); k = w / im.width()
    with at(c, x, y, 0, k): c.drawImage(im, -im.width() / 2, -im.height() / 2, skia.SamplingOptions(skia.CubicResampler.Mitchell()))
