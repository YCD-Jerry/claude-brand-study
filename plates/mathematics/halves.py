"""Mathematics, 1: endlessly many pieces, and together exactly one page.

Relation   Half of the page, half of the rest, half of that, and so on. It never ends, and it never needs more room:
           1/2 + 1/4 + 1/8 + ... = 1.
Cut        the cut is the sentence. Every field has half the area of the one before; they turn inwards to one point.
Material   chart, sky, graph paper, waves, dunes, stars, whatever there is: the halving does not mind (sources in materials/SOURCES.md).
Sign       none. The seams do it.
Colour     clay, sand and near-black, dark beside light.
"""
import os
import sys

HOME = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HOME, "..", "..", "skill", "specimen-plate", "scripts"))
from plate import *
from collage import *

p = Plate(2000, 1125, paper=PAPER, seed="halves")
brown, deep, pale = ((84, 52, 40), (206, 160, 128)), ((34, 28, 26), (150, 118, 98)), ((150, 122, 100), (226, 208, 182))
fill = [("pilot", brown, dict(at=(.6, .5), zoom=1.9, gain=1.1)), ("sky", pale, dict(at=(.35, .55), zoom=1.3)), None, ("breakers", deep, dict(at=(.5, .4), zoom=1.2)),
        ("dunes", brown, dict(at=(.4, .3), zoom=2.2, gain=1.2)), None, ("stars", deep, dict(at=(.3, .4), zoom=2.5, gain=1.3)), ("weave", pale, dict(at=(.45, .4), zoom=3))]
flat = [SOOT, CLAY, PAPER, (124, 88, 70), SAND]                         # five, so that no field touches its own colour
x0, y0, x1, y1 = 0., 0., 2000., 1125.                                   # what is left of the page
k = 0
while min(x1 - x0, y1 - y0) > 1.5:
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    side = k % 4                                                        # left, upper, right, lower half, and round again
    box = [(x0, y0, mx, y1), (x0, y0, x1, my), (mx, y0, x1, y1), (x0, my, x1, y1)][side]
    x0, y0, x1, y1 = [(mx, y0, x1, y1), (x0, my, x1, y1), (x0, y0, mx, y1), (x0, y0, x1, my)][side]
    q = tuple(round(v) for v in box)
    if q[2] > q[0] and q[3] > q[1]:
        if k < len(fill) and fill[k]:
            name, ink, how = fill[k]
            material(p, q, name, *ink, **how)
        elif k < len(fill):
            sheet(p, q, (PAPER, SAND)[k > 3], grid=(46, 23)[k > 3])
        else:
            p.ground.paste(flat[(k - len(fill)) % 5], q)
    k += 1
p.keep_clean(1240, 640, 1420, 790)
p.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HOME, "halves.png"))
print(k, "fields, turning to", round((x0 + x1) / 2), round((y0 + y1) / 2))
