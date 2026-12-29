"""Deciding the fate of humanity, 2: read from the left the sun rises, read from the right it sets.

Relation   The same three moments are a beginning or an end. Which one depends on the direction, and the direction is ours.
Cut        three fields, the same sea in each; the disc moves by equal steps. The middle one, on darker paper, belongs to both readings.
Material   Gustave Le Gray, An Effect of the Sun, Normandy, about 1856, the water (Cleveland Museum of Art, CC0).
Sign       one disc. The sea hides what is below the horizon.
Colour     slate water, bare paper for the sky; the disc is clay.
"""
import os
import sys

HOME = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HOME, "..", "..", "skill", "specimen-plate", "scripts"))
from plate import *
from collage import *

p = Plate(2000, 1125, paper=PAPER, seed="horizon")
H, R = 690, 172                                                         # the horizon, the radius of the disc
for i, (x0, y0, x1, y1) in enumerate(cut_up(p, "three")):
    sheet(p, (x0, y0, x1, H), (PAPER, SAND, PAPER)[i])
    material(p, (x0, H, x1, y1), "sea", (30, 42, 54), (178, 192, 200), at=(.5, .47), zoom=1.2, gain=1., lift=.1)
    q = disc((x0 + x1) / 2, H + R * (.55 - 1.1 * i), R)
    q[:, 1] = np.minimum(q[:, 1], H)
    lattice(p, [(0, 0)], 1, CLAY, shape=lambda x, y, r, q=q: q)
p.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HOME, "horizon.png"))
