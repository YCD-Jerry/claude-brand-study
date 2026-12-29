"""Deciding the fate of humanity, 1: behind us one course, ahead of us many, and they part here.

Relation   One line led here. From here fifteen go on, and at first they can hardly be told apart.
Cut        one field, for it is one sea.
Material   the Indian Ocean from orbit (NASA), printed in slate.
Sign       the past is a pen line that wandered. The futures are arcs, each turning a little more than the next, all equally heavy:
           none has been chosen. The disc is the present.
Colour     slate, paper; ochre only for the present.
"""
import os
import sys

HOME = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HOME, "..", "..", "skill", "specimen-plate", "scripts"))
from plate import *
from collage import *

p = Plate(2000, 1125, paper=PAPER, seed="courses")
material(p, full(p), "ocean", (30, 42, 54), (150, 168, 180), at=(.55, .5), zoom=1.35, gain=1.5, lift=.12)
X, Y = 800, 600
past = [(-40, 330), (120, 250), (300, 330), (330, 540), (190, 640), (110, 520), (250, 400), (450, 470), (520, 700), (400, 860), (300, 760), (430, 640), (620, 610), (X, Y)]
with p.colored(CREAM):
    P = catmull(past, 4)
    P = P + normals(P) * (p.wave(len(P), 40) * 1.2)[:, None]
    p.ribbon(P, 7 * (1 + .22 * p.wave(len(P), 60)))                     # it crosses itself
s = np.linspace(0, 1700, 700)
for i in range(-7, 8):
    k = i * 1.32e-4                                                     # curvature: equal steps
    q = np.stack([s, 0 * s], 1) if not i else np.stack([np.sin(k * s) / k, (1 - np.cos(k * s)) / k], 1)
    run(p, q + (X, Y), 4.5, CREAM, smooth_path=False)
lattice(p, [(X, Y)], 40, OCHER)
p.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HOME, "courses.png"))
