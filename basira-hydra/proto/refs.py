"""صور مرجعية نظيفة لأوامر جيمني (بلا كلمات ولا عدّاد)."""
import multiprocessing as mp, skia, paper as P
from full import *
def save(name, fn, w=1600, h=1600, white=True):
    P.F = 6; s = skia.Surface(w, h); c = s.getCanvas(); c.clear(skia.ColorWHITE); fn(c)
    a = s.toarray(colorType=skia.kRGBA_8888_ColorType)[..., :3]
    from PIL import Image; Image.fromarray(a if white else finish(a, 6)).save(f"../refs/{name}.jpg", quality=90)
def hydra_(c):
    for i, (x, j) in enumerate(((560, .2), (1160, 1.))): snake(c, (x - 160, 760), (x - 60, 260), .95, .4, 1, j, 0, 0, 7 + i * 9, 0)
    stump(c, 330, 940, .8); stump(c, 800, 940, .8, 1); stump(c, 1270, 1240, .8); twohead(c, 1270, 1230, .62, 1, 0)
    c.drawRect(skia.Rect.MakeLTRB(0, 1520, 1600, 1600), skia.Paint(Color=skia.ColorWHITE))
def heroes(c): hero_bust(c, 420, 480, .95, 0, 1, 0, 12); hero_bust(c, 1180, 480, .95, 1, 0, 1, -4); c.drawRect(skia.Rect.MakeLTRB(0, 1130, 1600, 1600), skia.Paint(Color=skia.ColorWHITE)); hero_small(c, 800, 1580, .98, 0)
def iol(c): iolaus(c, 620, 1520, 1.9, .14)
def hands1(c): arms(c, 470, 1560, 0, .95); torch_arm(c, 1200, 1560, -8, .95)
def hands2(c): phone_hands(c, 480, 1500, 0, .85, 1, 4); book_hands(c, 1620, 760, .72, 0, .15)
def faces(c):
    for x, y, s, f in ((420, 380, 1.05, lambda: student(c, 0, 0, 1, open_=1, brow=1, mouth=-1, look=.5)), (1180, 380, 1.05, lambda: student(c, 0, 0, 1, (62, 116, 122), open_=.85, mouth=.9, look=.7, hair=(96, 54, 34)))):
        with at(c, x, y, 0, s): f()
    c.drawRect(skia.Rect.MakeLTRB(0, 860, 1600, 1600), skia.Paint(Color=skia.ColorWHITE))
    with at(c, 800, 1130, 0, .95): piece(c, smooth([(-330, 760), (-300, 380), (-170, 270), (0, 250), (170, 270), (300, 380), (330, 760)]), (226, 230, 240), 14, 3, 60); face(c, open_=1, mouth=-.1, beard=1, hair=(44, 32, 36))
def props(c): bear(c, 400, 450, 1.5, 120, .5); bear(c, 1150, 450, 1.5, 130, 0); car(c, 450, 1180, 1.5, 0); bell(c, 1160, 1250, 1.8)
J = [("R1-hydra", hydra_), ("R2-heracles", heroes), ("R3-iolaus", iol), ("R4-hero-hands", hands1), ("R5-young-hands", hands2), ("R6-faces", faces), ("R7-props", props),
     ("B1-swamp-dawn", lambda c: swamp(c, "amber")), ("B2-swamp-storm", lambda c: swamp(c, "storm")), ("B3-swamp-fire", lambda c: swamp(c, "fire")), ("B4-swamp-gold", lambda c: swamp(c, "gold")), ("B5-room", lambda c: room(c, 0)), ("B6-room-warm", lambda c: room(c, 1)), ("B7-lab", lambda c: (lab(c), table(c))), ("B8-eye", lambda c: s10(c, 18.6))]
def go(i): n, f = J[i]; save(n, f, *((W, H, False) if n[0] == "B" else (2240, 1500) if n[:2] == "R5" else ()))
if __name__ == "__main__":
    with mp.Pool(4) as p: p.map(go, range(len(J)), chunksize=1)
    from PIL import Image
    import sys; c = Image.new("RGB", (5 * 400, 1520), "white")
    for i, (n, _) in enumerate(J): im = Image.open(f"../refs/{n}.jpg"); im.thumbnail((390, 500)); c.paste(im, (i % 5 * 400, i // 5 * 506))
    c.save(sys.argv[1])
