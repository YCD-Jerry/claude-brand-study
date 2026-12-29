"""Memory: what was seen, and what was kept of it.

Left       a sea of cloud with an island in it, whole: everything at once, nothing chosen.
Right      the same picture goes on, and only equal, regular openings in a sheet of paper show it.
Seam       from there on it is remembered.
Colour     moss and paper.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from plate import *
from collage import *

p = Plate(2000, 1125, paper=PAPER, seed="kept")
left, right = halves(p, .5)
picture = dict(name="wake", dark=(58, 66, 46), light=(206, 206, 176), at=(.5, .46), zoom=1.05, gain=1.25, lift=-.08)
sheet(p, right, PAPER)
material(p, full(p), **picture, through=[rect(left)])
places = spots(right, 6, 7, pad=.75)
material(p, full(p), **picture, through=[disc(x, y, 47) for x, y in places])
p.save(sys.argv[1] if len(sys.argv) > 1 else "kept.jpg")
