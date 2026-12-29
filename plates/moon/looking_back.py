"""Why choose to go to the moon? 2: they went to see the moon, and what they saw was the earth.

Relation   The goal fills more than half of the plate and is grey. The place they came from is small, and the only thing with a colour.
Cut        two unequal fields. The edge of the moon stands upright, as it does in "Earthrise" (Apollo 8, 1968) the way it was taken.
Material   the lunar near side from Apollo 16, 1972; for the earth, clouds over the Indian Ocean from the Space Station, 2014 (both NASA).
Sign       one disc. Not a portrait of the earth as it stood then, it was only partly lit.
Colour     near-black and warm grey; the one blue is the earth.
"""
import os
import sys

HOME = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HOME, "..", "..", "skill", "specimen-plate", "scripts"))
from plate import *
from collage import *

p = Plate(2000, 1125, paper=PAPER, seed="looking back")
sky, moon = halves(p, .43)
sheet(p, sky, (28, 26, 27))
material(p, moon, "craters", (62, 56, 52), (204, 195, 180), at=(.6, .42), zoom=1.05, gain=1.15)
material(p, sky, "wake", (52, 88, 114), (222, 224, 214), at=(.42, .42), zoom=1.02, gain=1.4, lift=-.12, through=[disc(430, 500, 112)])
p.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HOME, "looking-back.png"))
