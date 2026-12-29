"""The classes of a future society, 2: the layers are printed on, what lies beneath is one.

Relation   Five bands from dark to light, and the same picture runs through all of them. Where the ink is left away there are no layers.
Cut        five bands, one large round opening across them all.
Material   cloud waves behind an island, from orbit (NASA). Every wave crosses the borders without noticing them.
Sign       one opening. No line is drawn between the bands: only the ink differs.
Colour     five steps of moss; in the opening plain near-black on paper.
"""
import os
import sys

HOME = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HOME, "..", "..", "skill", "specimen-plate", "scripts"))
from plate import *
from collage import *

p = Plate(2000, 1125, paper=PAPER, seed="same ground")
view = dict(at=(.2, .2), zoom=2.05, gain=1.25, lift=-.12)
bands = cut_up(p, [(0, i / 5, 1, (i + 1) / 5) for i in range(5)])
for i, b in enumerate(bands):                                          # light above, dark below
    k = i / 4
    light = tuple(np.array((228, 224, 200)) * (1 - k) + np.array((82, 92, 64)) * k)
    dark = tuple(np.array((158, 164, 128)) * (1 - k) + np.array((22, 28, 20)) * k)
    material(p, full(p), "wake", dark, light, through=[rect(b)], **view)
material(p, full(p), "wake", (58, 52, 46), PAPER, through=[disc(1000, 562, 400)], **view)
p.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HOME, "same-ground.png"))
