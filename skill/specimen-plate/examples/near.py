"""Attention: one of many, and then nothing but this one.

Left       a pilot chart of 1853, wind roses by the dozen, all alike and all small.
Right      one of them, so near that its numbers can be read and its edge is out of sight.
Seam       the moment of looking. The same flat disc lies on the same rose, before and after.
Colour     grey-blue and paper, one ochre disc, twice.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from plate import *
from collage import *

p = Plate(2000, 1125, paper=PAPER, seed="near")
left, right = halves(p, .5)
material(p, left, "pilot", (52, 72, 92), (142, 164, 180), at=(.42, .4), zoom=1., gain=1.2)
material(p, right, "pilot", (52, 46, 40), PAPER, at=(.442, .368), zoom=3.6, gain=1.5, lift=.12)
lattice(p, [(544, 412)], 40, OCHER, glass=True)
lattice(p, [(1510, 561)], 142, OCHER, glass=True)
p.save(sys.argv[1] if len(sys.argv) > 1 else "near.jpg")
