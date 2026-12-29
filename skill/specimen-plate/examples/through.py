"""A standard: six different grounds, and one line that is the same on all of them.

Cut        six fields, for the thought is "wherever it goes". None comes first.
Material   cloud, chart, sand, cloth, water and graph paper: nothing in common but what runs through them.
Sign       one wave, one thickness, one period; it never notices a seam.
Colour     sand and paper, two soft greys; the line is near-black.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from plate import *
from collage import *

p = Plate(2000, 1125, paper=PAPER, seed="through")
a, b, c, d, e, f = cut_up(p, "six")
material(p, a, "winds", (112, 98, 80), LEDGER, at=(.5, .75), zoom=1.8, gain=1.1, lift=.05)
material(p, b, "cloud", (92, 104, 110), (206, 208, 202), at=(.5, .6), zoom=1.3)
sheet(p, c, SAND, grid=42)
sheet(p, d, PAPER, dots=30)
material(p, e, "dunes", (116, 92, 72), (212, 190, 160), at=(.6, .3), zoom=1.7, gain=1.2, lift=.1)
material(p, f, "weave", (108, 112, 112), (208, 204, 192), at=(.4, .3), zoom=2, gain=.9)
x = np.linspace(-30, 2030, 1600)
for y in (281, 844):
    run(p, np.stack([x, y + 118 * np.sin(x / 2000 * 2 * np.pi * 4.5)], 1), 17, SOOT, smooth_path=False)
p.save(sys.argv[1] if len(sys.argv) > 1 else "through.jpg")
