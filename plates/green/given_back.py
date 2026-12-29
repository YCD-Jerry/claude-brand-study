"""Green, 1: the leaf keeps the red and the blue. Green is what it gives back.

Relation   Three colours come in, one goes out. The colour we call the leaf's own is the one it does not keep.
Cut        above the light, below the leaves; the seam is the surface where it is decided.
Material   Frank Meadow Sutcliffe, Fern Study, late 1870s (Cleveland Museum of Art, CC0).
Sign       three equal rays; the green one leaves at the angle at which it came. In principle: a real leaf keeps some green, too.
Colour     paper and fern green; the rays are muted.
"""
import os
import sys

HOME = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HOME, "..", "..", "skill", "specimen-plate", "scripts"))
from plate import *
from collage import *

p = Plate(2000, 1125, paper=PAPER, seed="given back")
light, leaves = cut_up(p, [(0, 0, 1, .56), (0, .56, 1, 1)])
sheet(p, light, PAPER)
material(p, leaves, "fern", (32, 46, 34), (156, 172, 134), at=(.45, .5), zoom=1.0, gain=1.15)
Y, w, gap, GREEN = light[3], 46, 138, (100, 122, 86)


def ray(x, way, color):
    """From the upper edge to x on the seam (way 1) or back up from there (way -1), cut off exactly at the seam."""
    a, h = np.array([x, Y]), w / 2 * 2 ** .5
    far = np.array([-way * (Y + 60), -(Y + 60)])
    q = np.array([a + (-h, 0), a + (h, 0), a + (h, 0) + far, a + (-h, 0) + far])
    lattice(p, [(0, 0)], 1, color, shape=lambda *_: q)


for i, color in enumerate((CLAY, GREEN, (94, 116, 136))):
    x = 1000 + (i - 1) * gap
    if color == GREEN:
        ray(x, -1, color)
    ray(x, 1, color)
p.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HOME, "given-back.png"))
