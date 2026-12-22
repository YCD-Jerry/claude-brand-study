"""Curiosity: one egg leaves the row.

Left half: a loud sheet with a tray of engraved eggs, laid out by hand; one is a hole of flat colour. Its line crosses
the seam, wanders over a dot-grid page and runs out of the picture. Below the page, a quiet field of halftone.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from plate import *

p = Plate(2000, 1125, paper=BONE, seed="curiosity-2")
r = p.r
p.tile(0, 0, .5, 1, CORAL)
x0, y0, x1, y1 = p.tile(.5, 0, 1, .64, IVORY)
p.dotted(x0, y0, x1, y1, 40)
X0, Y0, X1, Y1 = p.tile(.5, .64, 1, 1, MINT)
p.halftone(X0, Y0, X1, Y1, 12, (52, 84, 82), size=.7)


def egg(x, y, k, rot):
    a = np.linspace(0, 2 * math.pi, 90, endpoint=False)
    ex, ey = 74 * k * np.cos(a) * (1 + .13 * np.sin(a)), 98 * k * np.sin(a)
    c, s = math.cos(rot), math.sin(rot)
    return np.stack([x + ex * c - ey * s, y + ex * s + ey * c], 1)


gone = (2, 3)
for row in range(4):
    for col in range(4):
        x, y = 14 + col * 291 + r(13), 34 + row * 330 + r(15)
        E = egg(x, y, r(.93, 1.05), r(.2))
        if (row, col) == gone:
            hole, start = E, (x, y)
            continue
        p.engrave(E, pitch=5, angle=.42 + r(.12), depth=.72)
        for _ in range(int(r(5, 26))):                          # speckles, never the same
            a, q = r(0, 2 * math.pi), math.sqrt(r(0, .74))
            p._poly(ellipse(x + 62 * q * math.cos(a), y + 82 * q * math.sin(a), r(1.2, 4.2), r(1, 2.8), r(3), 10))
p.cut(hole, SUN, cover=False)

line = [start, (1010, 640), (1130, 520), (1210, 250), (1330, 130), (1420, 300), (1350, 520), (1470, 610), (1610, 420),
        (1560, 200), (1700, 110), (1800, 330), (1730, 560), (1850, 640), (1930, 500), (2030, 420)]
p.scribble(line, 6.5, grain=.12)
p.dot(*start, 13, INK, 1)

p.save(sys.argv[1] if len(sys.argv) > 1 else "curiosity.jpg")
