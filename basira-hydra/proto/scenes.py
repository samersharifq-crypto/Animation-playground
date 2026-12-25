"""مشاهد أول ٢٠ ثانية. التوقيت تقديري من PLAN.md؛ يُستبدل بتوقيت الكلمات بعد التسجيل."""
import math, sys, numpy as np, skia, paper as P
from paper import *
from actors import *
DUR = 20.5; HIDE = []                   # HIDE: فترات يُخفى فيها عدّاد الزاوية
CUT0 = .25; CUT2 = 4.67; SPLIT = 5.42; CUT3 = (6.5, 6.83)
LABELS = [
 ("سيف في يدك", {2}, [.17, .5, .75], 1.6), ("وأمامك وحش بتسعة رؤوس", {2, 3}, [1.67, 2.0, 2.25, 2.67], 3.05), ("ماذا تفعل؟", {0, 1}, [3.08, 3.33], 4.05),
 ("تقطع رأسًا", set(), [4.17, 4.5], 5.1), ("فينبت رأسان", {1}, [5.17, 5.42], 6.05),
 ("تقطع الاثنين", set(), [6.17, 6.5], 7.05), ("فتصير أربعة", {1}, [7.08, 7.42], 8.9),
 ("هذه الهيدرا", {1}, [9.5, 9.83], 10.45), ("وهكذا علق أمامها هرقل", {3}, [10.5, 10.75, 11.0, 11.33], 12.3), ("حتى صاح برفيقه", set(), [12.33, 12.5, 12.83], 13.5), ("أشعل النار!", {1}, [13.58, 14.0], 15.0),
 ("فصار كلما قطع رأسًا", set(), [15.08, 15.33, 15.58, 15.92], 16.3), ("كوى رفيقه مكانه بالنار", {0, 3}, [16.33, 16.67, 17.0, 17.42], 18.15), ("فلا ينبت شيء", {1, 2}, [18.17, 18.42, 18.75], 20.1)]
COUNT = [(2.25, 9), (5.42, 10), (7.42, 12), (8.25, 16), (15.67, 12), (16.42, 8), (17.08, 4), (17.67, 1), (18.42, 0)]
FIRECUTS = [15.67, 16.42, 17.08, 17.67]

def swing(t, cut, rest=14, wind=46, end=-62):
    """زاوية السيف حول ضربة عند cut."""
    if t < cut - .34: return rest
    if t < cut - .08: return rest + (wind - rest) * step(t, cut - .34, cut - .08)
    if t < cut + .17: return wind + (end - wind) * lin(t, cut - .08, cut + .09)
    return end + (rest - end) * step(t, cut + .3, cut + .75)
def twohead(c, x, y, s, u, t, dark=0., seed=200):
    """رأسان ينفجران من مكان القطع."""
    if u <= 0: return
    k = u * (1 + .25 * math.sin(min(1, u) * math.pi))
    for i, f in enumerate((-1, 1)): snake(c, (x + f * 30 * s, y + 30), (x + f * 270 * s * k, y - 430 * s * k), s * (.35 + .75 * k), f * .5, f, .95, -10, dark, seed + i * 9, t)
def flyhead(c, x, y, s, u, d=1):
    """الرأس المقطوع يطير ويدور."""
    if 0 <= u < 1: head(c, x + d * 900 * u, y - 520 * u + 900 * u * u, s, d * 420 * u, d, .9, 0, 1, 7)

def s1(c, t):                                  # V6: أول إطار: قطع ثم رأسان
    swamp(c, "storm", 1.1 + .1 * t, 0, t, False)
    glow(c, 540, 1000, 900, (255, 130, 50), 150 if t < .6 else 80)
    stump(c, 540, 1130, 1.25); twohead(c, 540, 1110, 1.12, step(t, .25, .75), t)
    if t < .5: flyhead(c, 560, 930, 1.35, lin(t, -.12, .8))
    slash(c, 540, 1080, -14, 620, lin(t, -.25, .55)); sparks(c, 540, 1090, -.1, t, 30)
    r = -40 + 52 * step(t, .3, 1.0); arms(c, 540 - r * 5, 2040, r, 1.06); reeds(c, "storm", 1.1 + .1 * t, 0, t)
def s2(c, t):                                  # V1 + Y0: الوحش كاملًا بعين المشاهد
    u = t - 1.33; z = 1 + .035 * u; lu = step(t, 3.08, 3.6)
    swamp(c, "amber", z, 30 - 22 * u, t, False)
    with cam(c, .9, z, 30 - 22 * u): hydra(c, 540, 1500, .84 * (.55 + .45 * step(t, 1.33, 2.1)), t, 9, 0, lu)
    reeds(c, "amber", z + .1, 40 - 30 * u, t); arms(c, 590, 2080 + 300 * (1 - step(t, 1.4, 1.9)), 12 + 3 * math.sin(t * 3) - 8 * lu, .9)
def s3(c, t):                                  # V4/Y4: قطع رأس فينبت رأسان
    u = t - 4; z = 1.15 + .06 * u + (.05 if CUT2 <= t < CUT2 + .1 else 0)
    swamp(c, "amber", z, -20 + 20 * u, t, False, False); glow(c, 540, 900, 800, (255, 170, 70), int(120 * step(t, SPLIT - .1, SPLIT + .2)))
    for i, (x, y, f) in enumerate(((60, 820, 1), (1010, 900, -1), (170, 1090, 1), (930, 640, -1))): snake(c, (x - 120 * f, 2050), (x, y), .62, .4 * f, f, .5, 0, .35, 300 + i * 9, t)
    if t < CUT2: snake(c, (540, 1900), (640, 930), 1.35, -.35, -1, .6 + .4 * lin(t, 4.2, 4.6), 0, 0, 7, t)
    else:
        b = 1 + .22 * lin(t, SPLIT - .33, SPLIT) * (1 + .3 * math.sin(t * 40))
        stump(c, 540, 1180, 1.3 * b); twohead(c, 540, 1160, 1.2, step(t, SPLIT, SPLIT + .33), t); flyhead(c, 640, 930, 1.35, lin(t, CUT2, CUT2 + .7), -1)
    slash(c, 540, 1130, -12, 640, lin(t, CUT2 - .09, CUT2 + .3)); sparks(c, 540, 1160, CUT2, t, 26, 5, ((190, 226, 216), (120, 184, 176), (240, 250, 235))); sparks(c, 540, 1100, SPLIT, t, 26, 6)
    r = swing(t, CUT2); arms(c, 590 - r * 4, 2070, r, 1.02); reeds(c, "amber", z, 0, t)
def s4(c, t):                                  # ضربتان ثم أربعة، في العاصفة
    u = t - 6.08; z = 1.12 + .05 * u
    swamp(c, "storm", z, 20 * math.sin(u * 2), t, False, False)
    grow = [step(t, 7.33 + .08 * i, 7.67 + .08 * i) for i in range(4)]
    for i, (x, f) in enumerate(((300, 1), (780, -1))):
        cu = CUT3[i]
        if t < cu: snake(c, (x + 60 * f, 1900), (x - 30 * f, 900 + 60 * i), 1.1, -.3 * f, f, .8, 0, .1, 7 + i * 9, t)
        else:
            stump(c, x, 1190 + 30 * i, 1.0); flyhead(c, x, 900, 1.1, lin(t, cu, cu + .7), -f)
            for j in (0, 1):
                g = grow[i * 2 + j]; d = -1 if j == 0 else 1
                if g > 0: snake(c, (x + d * 20, 1210 + 30 * i), (x + d * 170 * g, 1190 - (540 + 130 * (j == i)) * g), .4 + .5 * g, d * .5, 1 if x < 540 else -1, .95, -6, 0, 220 + i * 18 + j * 9, t)
        slash(c, x, 1140, 16 if i else -16, 520, lin(t, cu - .09, cu + .3)); sparks(c, x, 1180, cu, t, 20, 8 + i, ((180, 170, 240), (120, 120, 220), (240, 236, 255)))
    r = swing(t, CUT3[0]) if t < CUT3[0] + .1 else -62 + 112 * lin(t, CUT3[1] - .1, CUT3[1] + .1) - 36 * step(t, 7.05, 7.5)
    arms(c, 540 - r * 4, 2070, r, 1.0); reeds(c, "storm", z, 0, t)
def s5(c, t):                                  # V5: محاصر من فوق، ثم ينطفئ العالم
    u = t - 7.92; z = 1.05 + .16 * u
    swamp(c, "storm", z, 0, t, False, False)
    A = [(-60, 620, 1, .8), (1140, 600, -1, .8), (110, 1190, 1, .75), (970, 1230, -1, .75), (250, 790, 1, .9), (830, 770, -1, .92), (330, 1370, 1, .7), (760, 1400, -1, .7), (540, 640, 1, 1.05), (150, 560, 1, .7), (930, 540, -1, .7), (560, 1080, -1, 1.25)]
    for i, (x, y, f, s) in enumerate(A):
        k = step(t, 7.92 + i * .05, 8.3 + i * .05)
        if k > 0: snake(c, (540 + (x - 540) * 2.3 - 200 * f, max(2050, y + 900)), (540 + (x - 540) * (2.0 - k), y + 420 * (1 - k)), s * (.8 + .16 * u), .4 * f, f, .7 + .3 * math.sin(i + t * 5), 8, .5 - .04 * i, 400 + i * 9, t, gold=i == 11)
    arms(c, 540, 2130, 5 + 4 * math.sin(t * 22), .72 - .04 * u)
def wide(c, t, z=1.):
    p = "amber"; swamp(c, p, z, 0, t, False)
    with cam(c, .9, z, 0): hydra(c, 800, 1440, .86, t, 12, -1, .1 * math.sin(t * 2), .7)
    with cam(c, 1., z, 0):
        piece(c, smooth([(-300, 2200), (-300, 1500), (60, 1478), (330, 1500), (470, 1580), (600, 1750), (640, 2200)]), (92, 74, 52), 18, 3, 77); piece(c, smooth([(-300, 2200), (-300, 1600), (120, 1580), (330, 1640), (460, 1800), (480, 2200)]), (70, 58, 44), 12, 3, 78)
        hero_small(c, 200, 1520, .98, t)
    reeds(c, p, z + .15, -40, t, (0,))
EYE = 8.92; EYEEND = 9.67
def s6(c, t):                                  # K0: الكاميرا تخرج من عين البطل
    k = step(t, EYE, EYEEND); wide(c, t, 1.22 - .2 * k - .03 * (t - EYEEND) * (t > EYEEND))
    if k < 1:
        ex, ey = 540 + (228 - 540) * k, 960 + (1158 - 960) * k; r = 1300 * (1 - k) ** 1.3 + 12
        eye = smooth([(ex - r * 1.2, ey), (ex - r * .5, ey - r * .72), (ex + r * .4, ey - r * .72), (ex + r * 1.2, ey), (ex + r * .4, ey + r * .66), (ex - r * .5, ey + r * .66)])
        big = smooth([(ex + (a - ex) * 1.14, ey + (b - ey) * 1.3) for a, b in ((ex - r * 1.2, ey), (ex - r * .5, ey - r * .72), (ex + r * .4, ey - r * .72), (ex + r * 1.2, ey), (ex + r * .4, ey + r * .66), (ex - r * .5, ey + r * .66))])
        piece(c, big, HAIR, 20, 4, 3); piece(c, eye, P.CREAM, 6, 3, 4)
        c.save(); c.clipPath(eye, True); q = max(.12, r / 1300); c.translate(ex, ey); c.scale(q, q); c.translate(-540, -960); s5(c, min(t, 9.2)); c.restore()
def s7(c, t):                                  # K5/K6: هرقل منهك والرؤوس تحاصره
    u = t - 11.17; sh = step(t, 12.42, 12.67); z = 1.06 + .05 * u + .12 * sh
    swamp(c, "storm", z, 14 * u, t, False, False)
    for i, (x, y, f, s) in enumerate(((880, 640, -1, .8), (1000, 960, -1, .95), (930, 1290, -1, .8), (120, 620, 1, .72), (30, 960, 1, .7), (690, 560, -1, .62))): snake(c, (x - 200 * f, 2100), (x - 30 * f * u, y), s, .4 * f, f, .7, 4, .55, 500 + i * 9, t)
    glow(c, 640, 900, 700, (255, 140, 60), int(130 * sh))
    with cam(c, 1.1, z, 0): hero_bust(c, 440, 1160, 1.28, sh * (.85 + .15 * math.sin(t * 24)), 1 - sh, sh, 15 * (1 - sh) + 2.5 * math.sin(t * 2.2) - 9 * sh)
    if sh < .5:
        for i in range(3):
            q = (t * .9 + i * .37) % 1; piece(c, smooth([(660 + i * 26, 960 + 330 * q), (676 + i * 26, 996 + 330 * q), (660 + i * 26, 1012 + 330 * q), (644 + i * 26, 996 + 330 * q)]), (150, 200, 236), 5, .8, i)
    if sh > 0:
        for i in range(5):
            with at(c, 840, 1090, -44 + i * 22): piece(c, poly([(60 + 30 * (P.F % 2), -10), (230 + 40 * ((P.F + i) % 2), -17), (230, 17), (60, 10)]), GOLD, 8, 3, i)
    reeds(c, "storm", z, -60, t, (0,))
FIRE = 14.0
def s8(c, t):                                  # I1/K7: يولاوس يركض، وعلى «النار» تشتعل
    k = step(t, FIRE - .04, FIRE + .3); arr = step(t, 13.5, 13.95); x = 80 + 420 * arr; run = t < 13.95
    swamp(c, "fire" if k > .3 else "storm", 1.05 + .1 * k + .03 * (t - 13.5), 60 - 60 * arr, t, False)
    if k > 0: glow(c, 640, 800, 1000 * k, (255, 150, 50), 170)
    if k > 0:
        for i, (q, s) in enumerate(((60, 1.2), (980, 1.35), (240, .8), (850, .8))): flame(c, q, 1710, s * k, 30 + i)
    piece(c, smooth([(-300, 2200), (-300, 1680), (300, 1650), (800, 1670), (1400, 1700), (1400, 2200)]), mix((44, 36, 70), (74, 30, 34), k), 18, 3, 77)
    iolaus(c, x, 1690, 1.5 + .22 * k, t, .28 + .95 * k, run)
    sparks(c, x + 260, 880, FIRE, t, 46, 9, sp=1100); reeds(c, "fire" if k > .3 else "storm", 1.1, 0, t)
def s9(c, t):                                  # V2/V7: قطع ثم كيّ بالتناوب
    i = sum(t >= q - .33 for q in FIRECUTS[1:]); cu = FIRECUTS[i]; f = 1 if i % 2 == 0 else -1
    end = step(t, 18.1, 18.4); z = 1.1 + .04 * (t - 14.9)
    swamp(c, "fire", z, 26 * f, t, False, False); glow(c, 540, 1000, 900, (255, 120, 40), 120)
    left = [9, 6, 3, 1][i] - (2 if t >= cu else 0)
    for j, (x, y, d, s) in enumerate(((60, 700, 1, .7), (1010, 660, -1, .7), (920, 960, -1, .8), (150, 980, 1, .78), (300, 620, 1, .6), (760, 600, -1, .6), (980, 1260, -1, .66), (90, 1270, 1, .62), (540, 560, 1, .6))):
        if j < left and t < 17.6: snake(c, (x - 160 * d, 2050), (x, y), s, .4 * d, d, .6, 0, .4, 600 + j * 9, t)
    for j in range(i):
        qx = (150, 930, 330)[j]; stump(c, qx, 1330, .62, 1, 40 + j)
    x = 540 - 40 * f; bu = step(t, cu + .22, cu + .4)
    if t < cu: snake(c, (x, 1900), (x + 60 * f, 930), 1.25, -.3 * f, -f, .95, 0, .05, 7 + i * 9, t, gold=i == 3)
    else:
        stump(c, x, 1180, 1.25, bu); flyhead(c, x, 930, 1.25, lin(t, cu, cu + .6), -f)
        if bu > 0 and t < 18.1: flame(c, x, 1170, .8 + .3 * math.sin(t * 9) * .3, 50 + i)
    slash(c, x, 1130, -14 * f, 620, lin(t, cu - .09, cu + .25)); sparks(c, x, 1150, cu + .25, t, 34, 60 + i)
    # اليد اليمنى بالسيف، واليسرى بالشعلة
    tw = step(t, cu + .1, cu + .27) * (1 - end)
    torch_arm(c, 1110 - 170 * tw, 2220 - 40 * tw, -8 - 26 * tw, 1.0)
    with at(c, 0, 0): r = swing(t, cu, 4, 40, -40); arms(c, 340 - r * 3, 2130 + 160 * tw, r + 6, .84)
    reeds(c, "fire", z, -40, t, (0,))
def s10(c, t):                                 # K2: العين الذهبية تنطفئ
    u = t - 18.58; op = 1 - step(t, 19.17, 19.83); g = 1 - step(t, 19.0, 19.67); z = 1.0 + .07 * u
    c.clear(col((16, 18, 48)))
    with cam(c, 1, z):
        glow(c, 540, 960, 900, (255, 190, 60), int(150 * g))
        for r in range(9, 0, -1):                                    # حراشف حول العين
            n = 8 + r * 4
            for i in range(n):
                a = 2 * math.pi * (i + .5 * (r % 2)) / n; R = 250 + r * 112; x, y = 540 + R * math.cos(a) * .98, 960 + R * math.sin(a) * .92
                with at(c, x, y, math.degrees(a) + 90): piece(c, smooth([(-62, 40), (-56, -34), (0, -84), (56, -34), (62, 40), (0, 62)]), mix(lite(TEAL, .8 + .16 * ((i * 3 + r) % 4)), (20, 26, 66), .15 + r * .055 + .25 * (1 - g)), 12, 2.4, i + r)
        eye = lambda k, m=1.: smooth([(540 - 370 * m, 980), (400, 960 - 235 * k * m), (680, 960 - 245 * k * m), (540 + 370 * m, 940), (690, 960 + 225 * k * m), (390, 960 + 215 * k * m)])
        piece(c, eye(1.12, 1.13), lite(TEAL, .4), 12, 4, 3); piece(c, eye(1), (66, 30, 40), 0, 3, 4)
        c.save(); c.clipPath(eye(1), True)
        ir = mix((92, 84, 96), (255, 200, 56), g); piece(c, oval(540, 960, 232, 232), ir, 10, 3, 5)
        for i in range(20):
            a = 2 * math.pi * i / 20
            with at(c, 540, 960, math.degrees(a)): piece(c, poly([(90, -10), (212, -20), (212, 20), (90, 10)]), lite(ir, 1.16 if i % 2 else .84), 4, 2, i)
        piece(c, smooth([(540, 740), (540 + 62, 960), (540, 1180), (540 - 62, 960)]), (18, 12, 28), 5, 2, 6)
        c.save(); c.translate(516, 1040); c.scale(.27, .27); hero_small(c, 60, 180, 1.0, t); c.restore()
        for d in (-1, 1):                                              # الجفنان
            y = 960 + d * 320 * op; piece(c, smooth([(60, y + d * 700), (60, y + d * 50), (300, y - 14), (540, y - 6 + 30 * (1 - op)), (780, y - 14), (1020, y + d * 50), (1020, y + d * 700)]), mix(TEAL, (22, 30, 70), .35), 16, 3, 8)
            for i in range(7): piece(c, poly([(190 + i * 100, y + d * 70), (240 + i * 100, y + d * 30), (290 + i * 100, y + d * 70), (240 + i * 100, y + d * 120)]), lite(mix(TEAL, (22, 30, 70), .3), 1.25), 6, 2, i)
        c.restore()
SC = [(0, s1, 0), (1.33, s2, 1), (4.0, s3, 1), (6.08, s4, 1), (7.92, s5, 0), (EYE, s6, 0), (11.17, s7, 1), (13.42, s8, 1), (14.92, s9, 1), (18.58, s10, 1)]
RIP = .42
def draw(c, t):
    i = max(k for k, s in enumerate(SC) if s[0] <= t + 1e-6); t0, fn, rip = SC[i]
    if rip and t - t0 < RIP:
        SC[i - 1][1](c, t); u = (t - t0 + .5 / FPS) / RIP; r = rnd(500 + P.F); xb = W + 120 - u * (W + 420)
        e = [(xb + 170 * y / H + r.normal(0, 15), y) for y in range(-40, H + 60, 26)]
        piece(c, poly([(W + 80, -40)] + [(x - 30 + r.normal(0, 6), y) for x, y in e] + [(W + 80, H + 60)]), CREAM, 26, 3, 5)
        c.save(); c.clipPath(poly([(W + 80, -40)] + e + [(W + 80, H + 60)]), True); fn(c, t); c.restore()
    else: fn(c, t)
    labels(c, LABELS, t)
    cur = [(a, n) for a, n in COUNT if a <= t + 1e-6]
    if cur and not any(a <= t < b for a, b in HIDE): badge(c, cur[-1][1], t - cur[-1][0])
def render(f, out):
    P.F = f; t = f / FPS; s = skia.Surface(W, H); c = s.getCanvas()
    shake = max([math.exp(-(t - q) * 9) for q in (0, CUT2, *CUT3, SPLIT, FIRE, *FIRECUTS) if 0 <= t - q < .4] or [0]); r = rnd(f)
    c.save(); c.translate(540, 960); c.scale(1 + .03 * shake, 1 + .03 * shake); c.translate(-540 + r.normal(0, 11) * shake, -960 + r.normal(0, 11) * shake); draw(c, t); c.restore()
    a = s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]
    if t > DUR - .4: a = a * max(0, (DUR - t) / .4)
    from PIL import Image; Image.fromarray(finish(a, f)).save(f"{out}/{f:05d}.png", compress_level=1)
if __name__ == "__main__":
    import multiprocessing as mp, os
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    fs = [int(round(float(x) * FPS)) for x in sys.argv[2:]] or range(int(DUR * FPS))
    with mp.Pool(4) as p: p.starmap(render, [(f, out) for f in fs], chunksize=1)
