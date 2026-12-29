"""Dark matter: nothing can be seen there, and every line goes round it.

Left       what we expect: a line drawn on paper runs straight.
Right      what we find: the same line, in the sky, bends round a place where nothing can be seen.
Seam       the event. No line is broken there; from there on it knows about something that we do not see.
Material   a star field (NASA), printed in two inks; graph paper.
Sign       one net. It leaves a round place empty, and the place is not drawn: dark matter is transparent, a black disc would be
           a black hole. The bending follows the lens equation of a point mass; from such bending dark matter is weighed.
Colour     paper, grey-blue, near-black. One clay line.
"""
import os
import sys

HOME = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HOME, "..", "..", "skill", "specimen-plate", "scripts"))
from plate import *
from collage import *

p = Plate(2000, 1125, paper=PAPER, seed="dark-matter")
SEAM, STEP, Y = 800, 75, 562.5
left, right = halves(p, SEAM / p.w)
MASS = (1400, Y, 226)
bend = lens(*MASS, start=SEAM, soft=480)

sheet(p, left, PAPER)
material(p, right, "stars", (44, 63, 82), (190, 203, 208), at=(.42, .5), gain=1.35, lift=-.1)
p.keep_clean(*right)                                                   # no flecks: nothing may lie in the empty place
start = (12.5, Y + STEP / 2)                                             # no line aims at the middle
net(p, left, STEP, color=INK, w=3, origin=start)
net(p, right, STEP, bend, color=(214, 212, 200), w=2.7, origin=start)
way = np.stack([np.linspace(-20, 2020, 1400), np.full(1400, Y - STEP / 2)], 1)
run(p, bend(way), 13, CLAY, smooth_path=False)
p.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HOME, "dark-matter.png"))
