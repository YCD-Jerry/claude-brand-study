"""I was here. A hand held against a cave wall, against a copper plate, against a school notebook.

Sentence:  everyone who ever lived has had one of these, and has wanted to leave it somewhere.
Sheets:    thirds. Rock with blown ochre, green paper with an engraving, lined paper with a crayon.
Marks:     the hand itself is the exact mark: same size, same height, same gesture, three times, some 67,000 years apart.
Breaks:    only the last line is still wet; the maker's thumb is on the edge of it.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from plate import *
from carve import *
from bodies import *
from traces import *

p = Plate(2000, 1125, paper=BONE, seed="here")
rock = p.tile(0, 0, 1 / 3, 1, BEIGE)
p.tile(1 / 3, 0, 2 / 3, 1, SAGE)
page = p.tile(2 / 3, 0, 1, 1, IVORY)
wall(p, *rock)
p.lined(*page, lead=62)

H, size, y = hand("open", thumb=(42, 20, 6, 8), arm=30), 34.5 * 19, 800
x = [(k + .5) * p.w / 3 - 18 for k in range(3)]
with p.inside(*rock):
    spray(p, H, x[0], y, size)
carve(p, H, x[1], y, size, pitch=5.6)
traced(p, H, x[2], y, size, stop=1010)
thumbprint(p, 1896, 1010, 132, angle=-24)
p.save(Path(__file__).with_suffix(".jpg") if len(sys.argv) < 2 else sys.argv[1])
