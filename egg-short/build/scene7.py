"""Scene 7, the hatching: the hero sits still with her eyes shut, a crack of warm light runs
over her shell, it spreads, a piece breaks off, an orange beak pokes out, the top lifts,
a small orange clay bird stands up among the broken shell and opens its eyes.

One close-up chain, K, round her where she sits at the rim (K_in.png, cut from 00 =
frames/scene6/16.png). She does not move, so a Gemini picture that keeps the framing is
locked onto the close-up and laid in whole inside a soft oval round her: the light it
throws on the grass comes with it. A picture that changed the framing is cut-and-lay
instead (scene 6's way): the egg / bird and its shell pieces cut out with GrabCut inside a
box drawn round them, laid on the plate (the rim without her: crops/scene6/plate.png).
The warm light itself is also drawn by assemble.py ("light" in scenes/scene7.json), so it
glows and pulses even where Gemini's light is weak.

  python3 build/scene7.py prep     # frames/scene7/00.png, crops/scene7/K_in.png, plate.png, sheet.jpg
  python3 build/scene7.py          # frames/scene7/01.png ... from what has come

Settings: crops/scene7/plan.json "K" (per move: src; mode "auto" | "paste" | "lay"; for
lay: box in source px, cx, by, scale). A move whose picture has not come yet uses the last
picture that did (00 at first), so the scene can be timed and heard before any comes.
"""
import os, shutil, sys
import numpy as np
import cv2

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import crops, leave
from scene6 import largest

SCENE = 'scene7'
C, F = crops.cdir(SCENE), crops.fdir(SCENE)


def src_of(pl, mv):
    """the move's own picture, or the last one before it that has come ('00' = none)."""
    for k in range(mv, 0, -1):
        s = pl['K'].get(str(k), {}).get('src')
        if s and crops.find(C, s): return s
    return '00'


def oval(shape, box, feather):
    """soft oval mask over a [x0, y0, x1, y1] box (close-up px)."""
    m = np.zeros(shape[:2], np.float32); x0, y0, x1, y1 = box
    cv2.ellipse(m, ((int((x0 + x1) / 2), int((y0 + y1) / 2))), (int((x1 - x0) / 2), int((y1 - y0) / 2)), 0, 0, 360, 1, -1)
    return cv2.GaussianBlur(m, (0, 0), feather)


def ring_match(ed, orig, inner):
    """colour the Gemini close-up like ours, measured only outside the oval (`inner` < 0.05):
    the light inside it must stay warm, not be matched away."""
    sel = inner < 0.05
    if sel.sum() < 2000: sel = inner < 0.6   # the oval covers almost all: measure on its soft edge
    a = cv2.cvtColor(ed, cv2.COLOR_BGR2LAB).astype(np.float32); b = cv2.cvtColor(orig, cv2.COLOR_BGR2LAB).astype(np.float32)
    a = (a - a[sel].mean(0)) * (b[sel].std(0) / (a[sel].std(0) + 1e-3)) + b[sel].mean(0)
    return cv2.cvtColor(np.clip(a, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR)


def paste_whole(pl, base, img, l=None):
    """Gemini's close-up locked onto ours and laid in inside the oval. None if it won't lock."""
    b = crops.boxes(SCENE, base)['K']; x0, y0, x1, y1 = b['crop']; w, h = x1 - x0, y1 - y0
    orig = base[y0:y1, x0:x1]
    ed, ok = crops.lock(crops.fit(img, w, h), orig)
    if not ok: return None
    tx0, ty0, tx1, ty1 = b['target']
    l = l or {}
    if 'oval' in l:   # this move's own oval, fractions of the close-up (shell pieces spread wide)
        ox0, oy0, ox1, oy1 = l['oval']; ob = [ox0 * w, oy0 * h, ox1 * w, oy1 * h]
    else:
        pad = l.get('oval_pad', pl.get('oval_pad', 0)); ob = [tx0 - x0 - pad, ty0 - y0 - pad, tx1 - x0 + pad, ty1 - y0 + pad]
    m = oval(orig.shape, ob, l.get('feather', pl.get('feather', 18)))
    ed = ring_match(ed, orig, m)
    out = base.copy()
    out[y0:y1, x0:x1] = (ed * m[..., None] + orig * (1 - m[..., None])).astype(np.uint8)
    return out


def cut(img, box, pad=30):
    """the egg / bird and its shell pieces out of a reframed picture: GrabCut inside `box`
    (source px). Surely theirs: the blue-green shell, the orange bird, the warm light in the
    crack, white eyes. Surely not: green grass. Every piece bigger than 2 % of the main one stays."""
    x0, y0, x1, y1 = box
    x0, y0 = max(0, x0 - pad), max(0, y0 - pad); x1, y1 = min(img.shape[1], x1 + pad), min(img.shape[0], y1 + pad)
    s = img[y0:y1, x0:x1].copy(); h = cv2.cvtColor(s, cv2.COLOR_BGR2HSV).astype(int)
    hh, ss, vv = h[..., 0], h[..., 1], h[..., 2]
    gc = np.full(s.shape[:2], cv2.GC_PR_BGD, np.uint8); gc[pad:-pad, pad:-pad] = cv2.GC_PR_FGD
    gc[(hh >= 35) & (hh <= 75) & (ss > 45)] = cv2.GC_BGD
    sure = (((hh >= 85) & (hh <= 115) & (ss > 25) & (vv > 90))            # shell
            | ((hh >= 4) & (hh <= 24) & (ss > 120) & (vv > 120))           # orange bird
            | ((vv > 225) & (hh <= 35)))                                   # light in the crack
    sure = cv2.morphologyEx(sure.astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
    sure[:pad] = 0; sure[-pad:] = 0; sure[:, :pad] = 0; sure[:, -pad:] = 0
    gc[sure > 0] = cv2.GC_FGD
    gc[:6] = gc[-6:] = 0; gc[:, :6] = gc[:, -6:] = 0
    cv2.grabCut(s, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 8, cv2.GC_INIT_WITH_MASK)
    m = ((gc == 1) | (gc == 3)).astype(np.uint8)
    m = largest(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)), keep=0.02)
    ff = m.copy(); cv2.floodFill(ff, np.zeros((m.shape[0] + 2, m.shape[1] + 2), np.uint8), (0, 0), 1)
    return s, m | (1 - ff)


def lay_cut(pl, plate, img, mv, l):
    box = l.get('box') or pl['K'].get('boxes', {}).get(l['src'])
    if not box: sys.exit(f'move {mv:02d}: {l["src"]} changed the framing; draw its "box" in plan.json K.{mv}')
    s, m = cut(img, box)
    # size: Gemini's picture shows what our close-up shows, so a source px is crop_h / src_h frame px
    cb = crops.boxes(SCENE, plate)['K']['crop']
    k = (cb[3] - cb[1]) / img.shape[0] * l.get('scale', 1.0)
    ys = np.nonzero(m.any(1))[0]
    return leave.lay(plate, s, m, l.get('cx', pl['cx']), l.get('by', pl['by']), int((ys[-1] - ys[0] + 1) * k),
                     l.get('angle', 0), l.get('shadow', True))


def frame(pl, base, plate, mv):
    l = {**pl['K'].get(str(mv), {})}; src = src_of(pl, mv)
    if src == '00':
        print(f'move {mv:02d}: nothing has come yet, 00 stands in'); return base
    l['src'] = src
    img = cv2.imread(crops.find(C, src))
    mode = l.get('mode', 'auto'); out = None
    if mode in ('auto', 'paste'):
        out = paste_whole(pl, base, img, l)
        if out is None and mode == 'paste': sys.exit(f'move {mv:02d}: {src} will not lock onto K_in.png; set mode "lay"')
    how = 'pasted whole'
    if out is None:
        out = lay_cut(pl, plate, img, mv, l); how = 'cut and laid'
    note = '' if src == pl['K'].get(str(mv), {}).get('src') else ' (stand-in)'
    print(f'move {mv:02d}: {src} {how}{note}')
    return out


def build():
    pl = crops.plan(SCENE); base = cv2.imread(crops.master(SCENE))
    plate = cv2.imread(os.path.join(C, 'plate.png'))
    for k in sorted((k for k in pl['K'] if k.isdigit()), key=int):
        cv2.imwrite(os.path.join(F, f'{int(k):02d}.png'), frame(pl, base, plate, int(k)))


def prep():
    os.makedirs(F, exist_ok=True)
    shutil.copy(os.path.join(crops.fdir('scene6'), '16.png'), os.path.join(F, '00.png'))
    shutil.copy(os.path.join(crops.cdir('scene6'), 'plate.png'), os.path.join(C, 'plate.png'))
    crops.cut(SCENE, 'K'); crops.sheet(SCENE)


if __name__ == '__main__':
    if sys.argv[1:2] == ['prep']: prep()
    else: build()
