"""Measure. The same compass, the same square, laid on a person and on a leaf. (Alignment, evaluation, what is human in the numbers.)

Sentence:  somebody wanted to know whether we were made to the same measure.
Sheets:    halves. The person as an old study of proportion, standing twice in one place; the leaf of a creeper, coloured by hand.
Hand:      circle and square were drawn twice and do not quite agree. The figure does not quite fill them, nor does the leaf.
Exact:     one flat red disc on each sheet, at the centre of the circle: the navel, and the place from which the leaf opens.
After:     Leonardo's sheet of about 1490 after Vitruvius: the idea and the stance are his, the drawing is not copied from it.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from plate import *
from carve import *
from bodies import *
from nature import *

p = Plate(2000, 1125, paper=BONE, seed="measure")
p.tile(0, 0, .5, 1, BONE)
p.tile(.5, 0, 1, 1, SAGE)
CM, FOOT = 4.62, 985                                                                 # pixels to the centimetre, the ground
R, SIDE, NAVEL = 102 * CM, 168 * CM, FOOT - 102 * CM


def frame_for(x):
    for dx, dy, dr, w, dry in ((0, 0, 0, 2.8, 0), (3, -3, 2, 1.6, .4)):
        p.compass(x + dx, NAVEL + dy, R + dr, w, dry)
        a, b, top, low = x - SIDE / 2 + dx, x + SIDE / 2 + dx, FOOT - SIDE + dy, FOOT + dy * .5
        for q in (((a, top), (b, top)), ((b, top), (b, low)), ((b, low), (a, low)), ((a, low), (a, top))):
            p.ruled(*q, w, over=16, dry=dry)


for x in (500, 1500):
    p.pencil([[(x + p.r(2), NAVEL - R - 34), (x + p.r(2), NAVEL + R + 30)], [(x - R - 30, NAVEL + p.r(3)), (x + R + 30, NAVEL + p.r(3))],
              [(x - R * .72, NAVEL - R * .72), (x + R * .74, NAVEL + R * .72)], [(x + R * .73, NAVEL - R * .72), (x - R * .72, NAVEL + R * .73)]], 1.6, alpha=.5)
    frame_for(x)

way = dict(x=500, y=FOOT, size=SIDE, light=(-.5, -.55, .75), pitch=3.7, w=1.5, q=1, paper=BONE, marks=.4)
carve(p, study(raised=True), tone=lambda x, y, T: T * .62, **way)
G = carve(p, study(), **way)

C = np.array([1500, NAVEL])
stalk = catmull([C, C + (10, 120), C + (-14, 250), C + (22, R - 10)], 3)
p.ribbon(stalk, np.linspace(6, 9, len(stalk)))
for k, (a, L) in enumerate(((57, 352), (123, 366), (-26, 410), (-154, 398), (-91, 442))):
    leaf_of(p, "saw", *C, a, L, FOLIAGE[(0, 0, 2, 1, 0)[k]], (10, -12, -8, 9, 5)[k], 40 + k, .02, width=1.02)

for x in (500, 1500):                                                                # the scale below, divided by hand
    p.ruled((x - SIDE / 2, FOOT + 56), (x + SIDE / 2, FOOT + 56), 1.8)
    for i in range(9):
        q = x - SIDE / 2 + SIDE * i / 8 + p.r(3)
        p.stroke([(q, FOOT + 44 - 8 * (i % 4 == 0)), (q + p.r(2), FOOT + 66)], 1.8, taper=.1, smooth_path=False)
    p.cut(ellipse(x, NAVEL, 15, 15), SCARLET, 1)
p.save(Path(__file__).with_suffix(".jpg") if len(sys.argv) < 2 else sys.argv[1])
