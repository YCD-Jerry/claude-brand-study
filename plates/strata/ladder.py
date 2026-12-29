"""The classes of a future society, 1: bottom and top are still there, what goes is the way between.

Relation   The same ladder four times. Each time more rungs are gone, always from the middle, until only the lowest and the highest are left.
Cut        four strips, read as four times. A warning, not a forecast.
Material   Charles Marville, Sky Study, Paris, 1856-57 (Cleveland Museum of Art, CC0): one sky behind all four.
Sign       a ladder: exact, always the same height. Nothing is broken, it is only no longer of use.
Colour     plum to pale plum; the ladder is near-black.
"""
import os
import sys

HOME = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HOME, "..", "..", "skill", "specimen-plate", "scripts"))
from plate import *
from collage import *

p = Plate(2000, 1125, paper=PAPER, seed="ladder")
inks = [((128, 112, 118), (222, 210, 206)), ((104, 88, 102), (208, 194, 198)), ((84, 70, 86), (192, 176, 186)), ((62, 52, 68), (174, 158, 172))]
N, top, bottom, half, w = 13, 92, 1033, 112, 15
steps = np.linspace(bottom - 26, top + 26, N)
for box, ink, gone in zip(cut_up(p, "strips"), inks, (0, 3, 7, 11)):
    material(p, full(p), "sky", *ink, at=(.5, .5), zoom=1.05, gain=.95, lift=.02, through=[rect(box)])
    x = (box[0] + box[2]) / 2
    marks = [rect((x + s * half - w / 2, top, x + s * half + w / 2, bottom)) for s in (-1, 1)]
    marks += [rect((x - half, y - w / 2, x + half, y + w / 2)) for i, y in enumerate(steps) if abs(i - N // 2) > (gone - 1) / 2]
    for m in marks:
        lattice(p, [(0, 0)], 1, SOOT, shape=lambda *a, m=m: m)
p.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HOME, "ladder.png"))
