"""The birth of a life, 2: everybody before comes down to one, and from the one everything begins.

Relation   Above, the ancestors: 64, 32, 16, 8, 4, two parents. Below, the first divisions of the cell, in principle: 2, 4, 8, 16, 32, 64. Between them, one.
Cut        above and below; the one lies on the seam and belongs to both.
Material   above, ruled paper, for those before us are entries in a book; below, dunes from orbit (NASA), which look like tissue.
Sign       discs. Every row has the same area in all: at first a cell only divides, it does not grow.
Colour     warm paper and pine; ochre only for the one.
"""
import os
import sys

HOME = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HOME, "..", "..", "skill", "specimen-plate", "scripts"))
from plate import *
from collage import *

p = Plate(2000, 1125, paper=PAPER, seed="one")
up, down = cut_up(p, "upper lower")
sheet(p, up, LEDGER, grid=50)
material(p, down, "dunes", (30, 50, 42), (132, 152, 132), at=(.5, .55), zoom=1.1, gain=1.1)
R, gap, mid = 92, 9, up[3]
y = R
for n in (2, 4, 8, 16, 32, 64):
    r = R / n ** .5
    y += gap + r
    X = [(k + .5) * p.w / n for k in range(n)]
    lattice(p, [(x, mid - y) for x in X], r, PINE)
    lattice(p, [(x, mid + y) for x in X], r, CREAM)
    y += r
lattice(p, [(p.w / 2, mid)], R, OCHER)
p.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HOME, "one.png"))
