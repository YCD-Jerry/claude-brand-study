"""Evaluation: equal marks laid over something that has no equal parts, and the one place that does not fit.

Cut        one field. There is nothing to compare: the sand is the case, the marks are the method.
Material   dunes from orbit (NASA).
Sign       a lattice of equal discs, the ground still visible in them. One has left its place.
Colour     clay sand; paper-coloured discs, and nothing else.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from plate import *
from collage import *

p = Plate(2000, 1125, paper=PAPER, seed="measured")
material(p, full(p), "dunes", (84, 62, 50), (196, 164, 134), gain=1.25)
places = spots(full(p), 8, 4, pad=.72)
gone = 21
lattice(p, places[:gone] + places[gone + 1:], 74, CREAM, glass=True)
x, y = places[gone]
lattice(p, [(x + 128, y + 122)], 74, CREAM)
p.save(sys.argv[1] if len(sys.argv) > 1 else "measured.jpg")
