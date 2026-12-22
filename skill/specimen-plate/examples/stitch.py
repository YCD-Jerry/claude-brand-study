"""Stitch. A large hand has shown it once. The small one goes on. (Teaching, apprenticeship, a large model and a small one.)

Sentence:  the first stitch was hers; all the others are mine.
Sheets:    halves, one above the other. Paper: the large hand, just let go, turns back into the lines it was drawn with. Cloth: the work.
Marks:     the same grip twice, round one needle. The small hand is the only body that reaches over the seam; its sleeve is rolled up.
           The thread is loose and drawn by hand; in the cloth it becomes exact, stitch by stitch, all of one length.
Breaks:    one stitch, the very first, has the red of the large hand. It is no longer and no better than the others.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from plate import *
from carve import *
from bodies import *

p = Plate(2000, 1125, paper=BONE, seed="stitch")
paper, cloth = p.tile(0, 0, 1, .5, BONE), p.tile(0, .5, 1, 1, CYANOTYPE, ink=CHALK)

grip = dict(curl=((56, 30, 8), (40, 34, 16), (32, 30, 16), (24, 28, 14)), spread=(3, 1, -4, -11))
big = hand("pinch", old=.85, arm=36, wrist=(46, 0), **grip)
small = hand("pinch", young=.8, arm=70, wrist=(30, 0), sleeve=17, **grip)
X, Y, E, seen = 1190, 628, 49.5, dict(turn=68, lean=80, by="grip")                        # E: pixels to the centimetre
hers, mine = dict(x=X - 14, y=Y - 134, size=19 * E * .97, **seen), dict(x=X, y=Y, size=19 * E * .54, **seen)

# the large hand: red chalk, finished at the fingers, at the arm only construction
with p.inside(*paper):
    sketch(p, big, color=SCARLET, alpha=.6, w=1.8, **hers)
    with p.colored(SCARLET):
        carve(p, big, pitch=7.4, w=3, cross=1, tone=lambda x, y, T: np.clip(T - .2, 0, 1) * .84,
              finish=fade((X + 110, 290), (X - 700, 40)), q=1, **hers)

# the thread: from behind the thumb, once round, and out of the cloth where the next stitch begins
row, long, gap = 808, 48, 32
way = [(-6, -190), (-62, -170), (-152, -140), (-262, -122), (-382, -140), (-502, -196), (-592, -268), (-676, -316), (-750, -302), (-766, -232),
       (-702, -156), (-552, -96), (-352, -62), (-182, -44), (-54, 0)]
p.stroke([(X + a, row + b) for a, b in way], 3.4, taper=0, wob=.8, press=.2)

# the small hand covers what is behind it, and changes ink at the seam
with p.inside(*paper):
    G = carve(p, small, pitch=5.8, w=2.2, light=(-.5, -.56, .74), dark=.86, paper=BONE, q=1, **mine)
with p.inside(*cloth):
    carve(p, small, pitch=5.8, w=2.2, white=True, tone=lambda x, y, T: np.maximum(T, .34), q=1, **mine)

# the work: rows of one length, set like bricks; the one being sewn has not got any further than the needle
for k in range(6):
    x = X - 6 - long + k % 2 * (long + gap) / 2 - (0 if k else long + gap)
    while k and x + long + gap < 1950 - long:
        x += long + gap
    first = k == 5
    while x > -long:
        p.bar(x, row + 50 * k, long, 9, 0, SCARLET if first else CHALK, 1)
        x, first = x - long - gap, False
top = G.every("grip")[0][:2]
p.cut([top + (-1, -28), top + (4, -24), top + (3, 120), (X - 3, row), top + (-3, 120), top + (-4, -24)], CHALK, 1)       # it lies in front
p.keep_clean(X - 300, 260, X + 110, row + 20)
p.save(Path(__file__).with_suffix(".jpg") if len(sys.argv) < 2 else sys.argv[1])
