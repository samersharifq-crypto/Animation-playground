"""Scene 4 fix-ups, run after `crops.py paste scene4 all`.
03: Gemini drew cartoon shake lines (pale arcs) round the laughing eggs. They are found on
the grass (green in 01, pale in 03) and inpainted away; the laugh itself stays."""
import os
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
    if os.path.exists(os.path.join(F, '03.png')): unshake('03', '01')
