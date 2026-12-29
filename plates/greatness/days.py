"""Greatness, 2: one stroke is nothing much. Ten years of them are a circle.

Relation   The same stroke, near and far. Near, it is short and a little crooked; 3652 of them, one for every day of ten years, make a form
           that no single stroke knows of.
Cut        one third and two thirds: the day, and the years.
Material   bare paper, twice. All there is comes from the hand.
Sign       3652 strokes, counted, no two alike; the circle is exact only as a whole.
Colour     grey moss and paper; near-black strokes, the single one pale.
"""
import os
import sys

HOME = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HOME, "..", "..", "skill", "specimen-plate", "scripts"))
from plate import *
from collage import *
from collage import _mask

p = Plate(2000, 1125, paper=PAPER, seed="days")
day, years = cut_up(p, [(0, 0, 1 / 3, 1), (1 / 3, 0, 1, 1)])
sheet(p, day, (134, 134, 112))
sheet(p, years, PAPER)


def tally(x, y, high, w):
    """The outline of one pen stroke, pressed in the middle, a little crooked."""
    lean = p.r(.05) + .06
    q = catmull([(x + lean * high / 2 + p.r(.03) * high, y - high / 2 * p.r(.86, 1.06)), (x + p.r(.035) * high, y),
                 (x - lean * high / 2 + p.r(.03) * high, y + high / 2 * p.r(.86, 1.06))], 2)
    k = np.linspace(-1, 1, len(q))
    h = w * p.r(.8, 1.2) / 2 * np.sqrt(np.maximum(1 - k ** 8, 0)) * (1 - .22 * k ** 2 - .16 * k + .07 * p.wave(len(q), len(q) / 7))
    h = h[:, None]                                                      # round ends, more ink where the pen comes down
    N = normals(q)
    return np.vstack([q + N * h, (q - N * h)[::-1]])


def ink(shapes, color):
    p.over.append((_mask(p, shapes), color, .97, -1))                    # all in one go: thousands of single strokes would be slow


ink([tally(333, 562, 400, 58)], CREAM)
cx, cy, sx, sy = 1333, 562, 8.8, 21.6
cells = [((i + .5) * sx, (j + .5) * sy) for i in range(-80, 80) for j in range(-30, 30)]
cells = sorted(cells, key=lambda c: np.hypot(*c))[:3652]                 # ten years, two leap days
ink([tally(cx + x + p.r(.7), cy + y + p.r(.9), 16.5, 3.1) for x, y in cells], SOOT)
p.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HOME, "days.png"))
print(len(cells), "strokes, radius", round(np.hypot(*cells[-1])))
