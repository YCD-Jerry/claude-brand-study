"""Why choose to go to the moon? 1: because a thing that far away gives everything here one direction.

Relation   Many strokes, each going its own way; the nearer they are to the aim, the more they agree. After Kennedy, Rice University, 1962:
           "that goal will serve to organize and measure the best of our energies and skills".
Cut        one field.
Material   the full moon from Apollo 11, 1969 (NASA); bare paper.
Sign       720 places in a lattice, a pen stroke on each. All are the same length, only the direction differs.
Colour     sand, near-black, a grey moon.
"""
import os
import sys

HOME = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HOME, "..", "..", "skill", "specimen-plate", "scripts"))
from plate import *
from collage import *
from collage import _mask

p = Plate(2000, 1125, paper=PAPER, seed="one direction")
sheet(p, full(p), SAND)
X, Y, R = 1545, 345, 205
material(p, (X - R - 2, Y - R - 2, X + R + 2, Y + R + 2), "moon", (62, 56, 52), (232, 225, 210), at=(.5, .49), zoom=1.03, gain=1.1, through=[disc(X, Y, R)])
marks = []
for x, y in spots(full(p), 36, 20, pad=.55):
    far = np.hypot(x - X, y - Y)
    if far < R + 42:
        continue
    lost = smooth(520, 1500, far)                                       # 0: it points to the moon; 1: it points anywhere
    a = np.arctan2(Y - y, X - x) + lost * p.r(np.pi) + p.r(.03)
    d = np.array([np.cos(a), np.sin(a)])
    c = np.array([x, y])
    q = catmull([c - d * 17, c + p.r(1.2), c + d * 17], 2)
    k = np.linspace(-1, 1, len(q))
    h = (6.4 * p.r(.85, 1.15) / 2 * np.sqrt(np.maximum(1 - k ** 8, 0)) * (1 - .3 * k))[:, None]
    N = normals(q)
    marks.append(np.vstack([q + N * h, (q - N * h)[::-1]]))
p.over.append((_mask(p, marks), SOOT, .97, -1))
p.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HOME, "one-direction.png"))
