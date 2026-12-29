"""Greatness, 1: not how large it is, but how far the sky moves because of it.

Relation   One small thing stands still, and everything behind it is in waves.
Cut        one field.
Material   clouds over the southern Indian Ocean, 28 January 2014, from orbit (NASA). The wind comes from the right and meets
           Possession Island, 18 kilometres long, then East Island close behind it. The waves are theirs; nothing is staged.
Sign       one small disc, on the first island and hardly larger than it.
Colour     warm grey and paper; clay only for the disc.
"""
import os
import sys

HOME = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HOME, "..", "..", "skill", "specimen-plate", "scripts"))
from plate import *
from collage import *

p = Plate(2000, 1125, paper=PAPER, seed="island")
material(p, full(p), "wake", (52, 46, 42), (226, 217, 200), at=(.5, .45), zoom=1.0, gain=1.2, lift=-.08)
lattice(p, [(1334, 590)], 41, CLAY)                                      # Possession Island, covered to scale
p.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HOME, "island.png"))
