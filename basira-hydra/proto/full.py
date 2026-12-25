"""الشورت كاملًا (٤٨ ثانية): أول ٢٠ ثانية من scenes.py ثم الجسر والغرفة والمختبر والختام.
python3 full.py <frames_dir> [أزمنة للمعاينة]"""
import sys, scenes as A
from scenes import *
from modern import *
FULL = 48.0; A.DUR = 1e9                    # بلا تلاشٍ: النهاية تتمزّق إلى الإطار الأول
A.LABELS[-1] = A.LABELS[-1][:3] + (20.0,)
SWAP = 21.5; NOTE = [(22.33, 1), (24.33, 2), (24.58, 4), (24.83, 8), (25.08, 16)]
BEARS = [28.67, 29.75, 29.92, 30.08, 30.25, 30.42, 30.58, 30.75]; HYD = [(30.92, 31.09), (31.25, 31.42)]
SLICE = 36.0; NAR = 37.33; BOOK = 37.75; RIPB = 38.67; EYE2 = 42.5
A.LABELS += [
 ("والآن…", set(), [20.42], 20.95), ("انظر إلى يدك", {2}, [21.0, 21.25, 21.5], 22.75),
 ("كم مرة قطعت عادة", {3}, [22.83, 23.0, 23.25, 23.58], 24.05), ("فعادت أقوى؟", {1}, [24.08, 24.42], 25.65),
 ("في تجربة شهيرة", set(), [25.75, 25.92, 26.25], 26.9), ("قيل لأناس", set(), [26.92, 27.17], 27.6), ("لا تفكروا في دب أبيض", {3, 4}, [27.67, 27.83, 28.25, 28.42, 28.67], 29.4), ("فعاد إليهم أكثر", {2}, [29.42, 29.75, 30.17], 31.4),
 ("إلا من أعطي فكرة بديلة", {3, 4}, [31.5, 31.67, 31.83, 32.25, 32.58], 33.35), ("يشغل بها ذهنه", set(), [33.42, 33.75, 34.0], 34.75),
 ("فالعادة لا يقتلها السيف وحده", {3}, [34.83, 35.17, 35.42, 35.92, 36.33], 36.95), ("بل النار", {1}, [37.0, 37.33], 38.05), ("عادة جديدة", {0, 1}, [38.08, 38.42], 39.2), ("تملأ مكانها", set(), [39.25, 39.67], 40.7),
 ("فما العادة التي قطعتها", {1}, [40.83, 41.08, 41.42, 41.67], 42.2), ("فعادت برأسين؟", {1}, [42.25, 42.5], 43.6), ("اكتبها في التعليقات", {2}, [43.75, 44.0, 44.17], 45.5)]
A.HIDE = [(SWAP, 34.75), (SLICE, 99)]; A.COUNT += [(34.75, 16)]
def last(ts, t, d=9.): return min([t - q for q in ts if t >= q] or [d])
def note(c, t, x, y, s=.8):
    q = [(a, n) for a, n in NOTE if a <= t + 1e-6]
    if q:
        with at(c, x, y, 0, s): badge(c, q[-1][1], t - q[-1][0], 0, 0)

def s11(c, t):                                 # V8: الجسر، السيف يصير جوالًا
    b = 3 * math.sin(t * 2.2); z = 1.08 + .03 * (t - 20)
    swamp(c, "fire", z, 0, t, False, False)
    for i, x in enumerate((130, 330, 760, 960)): stump(c, x, 1300 + 30 * (i % 2), .6, 1, 40 + i)
    arms(c, 540, 2070, b, 1.0); reeds(c, "fire", z, -40, t, (0,))
    if t < SWAP: return
    u = step(t, 22.25, 22.67); r = rnd(700 + P.F // 2); xb = 540 - 760 * u; k = lin(t, SWAP, SWAP + .25)          # الشق ينزل ثم يتسع
    e = [(xb + 34 * (-1) ** i + r.normal(0, 9), y) for i, y in enumerate(range(-60, 2020, 46))]; bot = -60 + 2100 * k
    tip = poly([(-900, -80), (W + 90, -80), (W + 90, bot - 1000), (780, bot - 420), (540, bot), (-900, bot + 60)]) if k < 1 else poly([(-900, -80), (W + 90, -80), (W + 90, 2100), (-900, 2100)])
    cut = lambda p: skia.Op(p, tip, skia.PathOp.kIntersect_PathOp)
    piece(c, cut(poly([(W + 90, -60)] + [(x - 26, y) for x, y in e] + [(W + 90, H + 60)])), CREAM, 26, 3, 5)
    if k < 1: tip.offset(0, -30)
    c.save(); c.clipPath(cut(poly([(W + 90, -60)] + e + [(W + 90, H + 60)])), True); room(c, 0, z, 0, t); phone_hands(c, 540, 2070, b * (1 - u), 1.0, 1, 1); c.restore()
    f = step(t, 21.83, 22.33); x, y = 915 + (724 - 915) * f, 215 + (1010 - 215) * f - 160 * math.sin(math.pi * f)      # الشارة تطير إلى الجوال
    if t < 22.33: badge(c, 0, 1, x, y)
    else: note(c, t, 724, 1010)
def s12(c, t):                                 # الجوال يُقلب ثم يعود يضيء
    z = 1.17 + .03 * (t - 23); turn = step(t, 23.42, 23.75) - step(t, 24.08, 24.33); lit = 1. if turn < .5 else 0.
    room(c, 0, z, 10 * math.sin(t), t); jolt = max(0, 1 - last([q for q, _ in NOTE[1:]], t) * 7) * 5 * (-1) ** P.F
    n = ([1] + [q for a, q in NOTE if a <= t])[-1]; phone_hands(c, 540, 2070 - 20 * step(t, 24.1, 25), jolt, 1 + .06 * step(t, 24.1, 25.2), lit, n)
    if turn < .3:
        for i in range(8):                                           # إشعارات تتطاير كالرؤوس
            q = 24.42 + i * .1; u = lin(t, q, q + .9)
            if 0 < u < 1:
                a = math.radians(-160 + i * 20)
                with at(c, 540 + 620 * u * math.cos(a), 1120 + 640 * u * math.sin(a) + 200 * u * u, 30 * math.sin(i + t * 5), .42 + .2 * (i % 2)): badge(c, 1, 1, 0, 0)
        note(c, t, 724, 985, .8 + .3 * step(t, 24.33, 25.1))
BP = [(560, 830, .92), (170, 1010, .74), (930, 990, .78), (120, 1360, .72), (960, 1330, .72), (270, 700, .62), (850, 660, .6), (400, 1660, .66)]
def labface(t, on):
    return dict(open_=.1 if t < 28.6 else 1., brow=1, mouth=-1, look=math.sin(t * 9) if t > 29.6 else 0) if on else dict(open_=.8, brow=0, mouth=.9, look=.7, hair=(96, 54, 34))
def namecard(c, t):
    if 26.25 <= t < 28.0:
        with at(c, 540, 548, 1.2, .5 * {0: .7, 1: 1.1}.get(int((t - 26.25) * FPS), 1), boil=53): im = strip("دانيال ويغنر ١٩٨٧", (2,), 3); c.drawImage(im, -im.width() / 2, -im.height() / 2, skia.SamplingOptions(skia.FilterMode.kLinear))
def s13(c, t):                                 # المختبر: لا تفكر في دب أبيض
    z = 1.04 + .025 * (t - 25.6) + .06 * step(t, 29.5, 31); lab(c, z, 12 * math.sin(t * .7), t); u = last(BEARS, t); hy = any(a <= t < b for a, b in HYD)
    with cam(c, .9, z): student(c, 500, 1235, .87, **labface(t, True))
    table(c, z)
    with cam(c, 1.05, z):
        bell(c, 790, 1530, u); press = 34 if u < .17 else 0
        sleeve(c, 1240, 1960, 850, 1400 + press + 30, 11, (178, 84, 48))
        with at(c, 836, 1400 + press, -38, .8): fist(c, 0, 1, 21)
    if hy: glow(c, 540, 960, 1100, (60, 200, 190), 90)
    bs = step(t, 28.0, 28.4)
    if bs > 0: bubble(c, 560, 830, bs * 1.02, (520, 1090))
    for i, (x, y, s) in enumerate(BP):
        if t < BEARS[i]: continue
        k = int((t - BEARS[i]) * FPS + .01); s *= {0: .5, 1: 1.18, 2: .95}.get(k, 1.)
        if hy: snake(c, (x + (60 if x < 540 else -60), y + 330 * s), (x, y - 40), s * .85, .3, 1 if x < 540 else -1, 1., 0, 0, 700 + i * 9, t)
        else: bear(c, x, y, s, 120 + i * 9, .5 + .5 * math.sin(t * 8 + i))
    namecard(c, t)
def s14(c, t):                                 # فكرة بديلة: السيارة الحمراء
    z = 1.05 + .02 * (t - 31.4); lab(c, z, -20, t)
    with cam(c, .9, z): student(c, 500, 1235, .87, (62, 116, 122), **labface(t, False))
    table(c, z)
    bubble(c, 560, 830, 1.02, (520, 1090), mix((120, 172, 206), (250, 206, 120), step(t, 32.3, 32.7)))
    for i, (x, y, s) in enumerate(BP):                                # تختفي واحدًا بعد واحد
        q = 32.33 if i == 0 else 32.42 + i * .17
        if t < q: bear(c, x, y, s, 120 + i * 9)
        else: sparks(c, x, y, q, t, 9, 40 + i, ((246, 248, 250), (200, 214, 230)), 420)
    if t >= 32.5: car(c, 560, 850, .5 + .75 * step(t, 32.5, 32.9), t)
    with cam(c, 1.05, z): car(c, 860 + 90 * math.sin(t * 2), 1500, .7, t)
def s15(c, t):                                 # السيف وحده لا يكفي؛ ثم النار: كتاب يتوهج
    if NAR <= t < BOOK: A.s8(c, 14.5 + (t - NAR) * .5); return                  # قطع مطابق: شعلة يولاوس
    if t < NAR:
        z = 1.12 + .02 * (t - 34.6); room(c, 0, z, 0, t); down = step(t, 36.75, 37.2)
        if SLICE - .33 <= t < SLICE + .42:
            r = swing(t, SLICE, 10, 40, -46); arms(c, 640 - r * 4, 2000, r, 1.12)
            slash(c, 800, 330, -30, 420, lin(t, SLICE - .09, SLICE + .3))
        else: phone_hands(c, 540, 2070 + 1000 * down, 0, 1.04, 1, 5)
        if t >= SLICE:                                                 # الشارة المقطوعة تصير شارتين
            f = step(t, SLICE + .08, SLICE + .42)
            for d in (-1, 1): badge(c, 16, 1, 800 + d * 115 * f + 115 * (1 - f), 215)
            sparks(c, 890, 240, SLICE, t, 16, 9, (RED, CREAM), 420)
        return
    k = step(t, BOOK, BOOK + .5); m = step(t, BOOK + .25, BOOK + 1.0); z = 1.12 + .02 * (t - BOOK); room(c, .55 + .45 * k, z, 0, t)
    x, y = 794 + (540 - 794) * m, 960 + (1330 - 960) * m
    book_hands(c, x, y, 1.0, t, k)
    if m < 1: flame(c, x, y - 190, 1.3 * (1 - m) + .05, 7, True, GOLD_C)
    for i, bx in enumerate((685, 915)):
        q = RIPB + i * .17
        if t < q: badge(c, 16, 1, bx, 215)
        else: half_badge(c, bx, 215, 1, (t - q) * 1.1, 5 + i) if t < q + 1.4 else None
def s16(c, t):                                 # V9: الشاشة المطفأة تعكس الوجه
    z = 1.1 + .03 * (t - 40.7); room(c, 1, z, 0, t); s = 1 + .035 * (t - 40.7)
    with at(c, 540, 1130, 0, s, boil=79):
        for d in (-1, 1): sleeve(c, d * 760, 900, d * 440, 330, 20 + d)
        piece(c, rrect(-380, -570, 380, 680, 90), (206, 214, 232), 22, 2, 1); piece(c, rrect(-364, -554, 364, 664, 80), (22, 26, 44), 5, 1.6, 2)
        sc = rrect(-330, -515, 330, 625, 52); piece(c, sc, (12, 15, 32), 0, 1.4, 3); c.save(); c.clipPath(sc, True)
        c.saveLayer(None, skia.Paint(Alphaf=.62)); h = step(t, EYE2, EYE2 + .35)
        glow(c, 0, 0, 600, (70, 100, 170), 120)
        if h > 0:
            for d in (-1, 1): snake(c, (d * 120, 760), (d * (150 + 70 * h), 420 - 640 * h), .72, d * .5, -d, .8, 0, .2, 800 + d * 9, t)
        with at(c, 0, 90 + 60 * h, 0, 1.12):
            piece(c, smooth([(-330, 760), (-300, 380), (-170, 270), (0, 250), (170, 270), (300, 380), (330, 760)]), (196, 202, 220), 14, 3, 60); piece(c, rrect(-74, 236, 74, 292, 18), (222, 226, 238), 5, 1.6, 61)
            face(c, open_=1. if P.F % 40 > 2 else .1, look=0, mouth=-.2 - .4 * h, brow=.3 + .5 * h, beard=1, hair=(44, 32, 36))
        c.restore()
        gl = skia.Paint(AntiAlias=True, Color=skia.Color(200, 220, 255, 26)); c.drawPath(poly([(-330, -160), (80, -560), (230, -560), (-330, 20)]), gl); c.restore()
        for d in (-1, 1):
            for i in range(4): piece(c, bone(d * 430, 190 + i * 74, d * 338, 180 + i * 74, 36, 30), lite(SKIN, 1 + .03 * (i % 2)), 9, 1.5, 30 + i)
def s17(c, t):                                 # بطاقة السؤال
    z = 1.05 + .03 * (t - 43.6); swamp(c, "gold", z, 0, t, False, False); k = step(t, 43.75, 44.25)
    stump(c, 540, 1420, 1.15); twohead(c, 540, 1400, 1.12, k, t, 0, 260)
    if k > .4: bubble(c, 540, 700, step(t, 43.95, 44.25) * .8, (540, 1060), (30, 27, 62))
    if t >= 44.0:
        g = skia.Font(P.TF or skia.Typeface.MakeFromFile(P.FONT), 330); q = "؟"; b = skia.Rect(); g.measureText(q, bounds=b)
        with at(c, 540, 700, 5 * math.sin(t * 4), {0: .6, 1: 1.15}.get(int((t - 44) * FPS + .01), 1)): c.drawString(q, -b.centerX(), -b.centerY(), g, skia.Paint(AntiAlias=True, Color=col(GOLD)))
    reeds(c, "gold", z, 0, t)
def s18(c, t):                                 # الشعار
    u = t - 45.5; z = 1.08 + .02 * u; swamp(c, "gold", z, 0, t, False, False); s = {0: .8, 1: .8, 2: .9, 3: 1.05, 4: .985}.get(int(u * FPS + .01), 1.)
    with at(c, 540, 930, -1, s, boil=81):
        piece(c, rrect(-420, -520, 420, 520, 14), (214, 150, 60), 24, 5, 1); piece(c, rrect(-396, -496, 396, 496, 10), (241, 235, 223), 8, 4, 2)
        k = step(t, 45.8, 46.1); 
        if k > 0:
            with at(c, 0, -230, 0, k): put(c, "logo_mark.png", 0, 0, 400)
        v = step(t, 46.1, 46.4)
        if v > 0: c.save(); c.clipRect(skia.Rect.MakeLTRB(330 - 660 * v, -100, 340, 480)); put(c, "logo_word.png", 0, 200, 600); c.restore()
    reeds(c, "gold", z, 0, t)
A.SC += [(20.0, s11, 1), (22.75, s12, 0), (25.67, s13, 1), (31.42, s14, 1), (34.75, s15, 1), (40.75, s16, 1), (43.67, s17, 1), (45.5, s18, 1), (47.5, lambda c, t: s1(c, 0), 1)]
if __name__ == "__main__":
    import multiprocessing as mp, os
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    fs = [int(round(float(x) * FPS)) for x in sys.argv[2:]] or range(int(FULL * FPS))
    with mp.Pool(4) as p: p.starmap(A.render, [(f, out) for f in fs], chunksize=1)
