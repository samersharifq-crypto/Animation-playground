"""Scene 4 fix-ups, run after `crops.py paste scene4 all`.
03: Gemini drew cartoon shake lines (pale arcs) round the laughing eggs. They are found on
the grass (green in 01, pale in 03) and inpainted away; the laugh itself stays."""
import json, os
import numpy as np
import cv2

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(ROOT, 'frames', 'scene4')


def unshake(move, ref):
    p = os.path.join(F, f'{move}.png'); b = cv2.imread(p); a = cv2.imread(os.path.join(F, f'{ref}.png'))
    ha = cv2.cvtColor(a, cv2.COLOR_BGR2HSV).astype(int); hb = cv2.cvtColor(b, cv2.COLOR_BGR2HSV).astype(int)
    green = (ha[..., 0] > 25) & (ha[..., 0] < 90)
    m = green & (hb[..., 1] < ha[..., 1] - 25) & (hb[..., 2] > ha[..., 2] + 15)
    m = cv2.dilate(m.astype(np.uint8) * 255, np.ones((7, 7), np.uint8))
    cv2.imwrite(p, cv2.inpaint(b, m, 5, cv2.INPAINT_TELEA))
    print(f'{move}: {int(m.sum() // 255)} px of shake lines removed')


if __name__ == '__main__':
    if os.path.exists(os.path.join(F, '03.png')): unshake('03', '02')


def demouth(move, box):
    """Gemini gave the lilac egg a smile; these eggs have no mouth. The dark line inside the box is inpainted."""
    p = os.path.join(F, f'{move}.png'); im = cv2.imread(p)
    x0, y0, x1, y1 = box
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    bg = cv2.GaussianBlur(g, (0, 0), 9)
    m = np.zeros(g.shape, np.uint8)
    hs = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)[y0:y1, x0:x1]
    lid = (hs[..., 1] < 60) & (hs[..., 2] > 170)   # the eye lids (pale cream) stay
    d = (bg - g)[y0:y1, x0:x1]
    line = ((d > 7) & ~lid).astype(np.uint8)   # the dark crease
    n, lab, st, _ = cv2.connectedComponentsWithStats(line)
    keep = [i for i in range(1, n) if st[i, cv2.CC_STAT_WIDTH] > 30]   # the long curve, not the speckles
    m[y0:y1, x0:x1] = np.isin(lab, keep).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((21, 7), np.uint8), anchor=(3, 4))   # reaches down over the light lip under it
    cv2.imwrite(p, cv2.inpaint(im, m, 6, cv2.INPAINT_TELEA))
    print(f'{move}: mouth removed ({int(m.sum() // 255)} px)')


if __name__ == '__main__':
    import json
    ex = json.load(open(os.path.join(ROOT, 'crops', 'scene4', 'plan.json'))).get('extra', {})
    for mv, box in ex.get('demouth', {}).items():
        if os.path.exists(os.path.join(F, f'{mv}.png')): demouth(mv, box)


# ---- moves 09-12: Gemini reframed them (wider shot), so the beige egg is cut out of its
# pictures and laid into our frame on an empty plate. The tools now live in build/leave.py
# (made general for scene 5); this is the scene 4 call of them.
C = os.path.join(ROOT, 'crops', 'scene4')
BEIGE = {'hue': [8, 24], 'sat': 50, 'vmin': 110, 'bgd': [[120, 170, 15, 100]]}   # the lilac egg is not the beige one


def moves_09_12():
    import leave
    ex = json.load(open(os.path.join(C, 'plan.json')))['extra']
    f08 = cv2.imread(os.path.join(F, '08.png'))
    hole = leave.hull_at('scene4', 'I2', 8, ex['beige08_seed'], BEIGE)
    pl = leave.empty_plate('scene4', 'I2', f08, hole, 'I2_08_in.png', 'I2_empty.jpg')
    rm = hole & (cv2.cvtColor(f08, cv2.COLOR_BGR2HSV)[..., 1] > 60)
    for mv in ('09', '10', '11'):
        e = ex['m' + mv]
        s, m = leave.cut_egg(os.path.join(C, e['src']), e['box'], BEIGE)
        s = leave.match(s, m, f08, rm)
        cv2.imwrite(os.path.join(F, mv + '.png'), leave.lay(pl, s, m, e['cx'], e['by'], e['h'], e.get('angle', 0), e.get('shadow', True)))
    cv2.imwrite(os.path.join(F, '12.png'), pl)
    print('09-11 laid on the empty plate, 12 = the plate')


if __name__ == '__main__':
    import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    if os.path.exists(os.path.join(C, 'I2_empty.jpg')) and os.path.exists(os.path.join(F, '08.png')): moves_09_12()
