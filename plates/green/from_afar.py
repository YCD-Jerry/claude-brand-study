"""Green, 2: from afar there is green, close by there is none.

Relation   After Han Yu (768-824): the colour of the grass is seen from far, near it is gone. There is no green ink on this plate, only yellow
           discs on blue. Where they are small enough, the eye makes the green.
Cut        four fields, each narrower and further away than the one before.
Material   Frank Meadow Sutcliffe, Fern Study, late 1870s (Cleveland Museum of Art, CC0), printed in blue.
Sign       one lattice of discs, the same four times; a disc always covers half of its square.
Colour     blue and yellow. The third colour is not there.
"""
import os
import sys

HOME = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HOME, "..", "..", "skill", "specimen-plate", "scripts"))
from plate import *
from collage import *

p = Plate(2000, 1125, paper=PAPER, seed="from afar")
YELLOW = (200, 184, 100)
material(p, full(p), "fern", (34, 70, 92), (92, 134, 152), at=(.5, .5), gain=.9)
for box, step in zip(cut_up(p, [(0, 0, .45, 1), (.45, 0, .72, 1), (.72, 0, .88, 1), (.88, 0, 1, 1)]), (225, 45, 15, 5)):
    x0, y0, x1, y1 = box
    n, m = int((x1 - x0) / step) + 1, int((y1 - y0) / step) + 1
    s = 4
    im = Image.new("L", ((x1 - x0) * s, (y1 - y0) * s), 0)
    d, r = ImageDraw.Draw(im), step * (.5 / np.pi) ** .5
    for i in range(n):
        for j in range(m):
            x, y = (i + .5) * step, (j + .5) * step
            d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=255)
    p.ground.paste(YELLOW, (x0, y0), im.resize((x1 - x0, y1 - y0), Image.BOX))
p.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HOME, "from-afar.png"))
