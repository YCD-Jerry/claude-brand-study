"""The end of history, 1: the quarrel gets smaller until the line lies still.

Relation   Swing and counter-swing, each a little smaller, and then no more. The line goes on, it only no longer moves:
           events do not stop, the contest does. Whether that is peace or death the line does not say.
Cut        three fields, each wider and emptier than the one before.
Material   J. C. C. Dahl, Norwegian Seacoast During a Storm, 1819; Gustave Le Gray, the sky of An Effect of the Sun, about 1856
           (both Cleveland Museum of Art, CC0); bare graph paper.
Sign       one damped wave, exact: every swing is the same part of the last.
Colour     warm brown that fades to paper; the line near-black.
"""
import os
import sys

HOME = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HOME, "..", "..", "skill", "specimen-plate", "scripts"))
from plate import *
from collage import *

p = Plate(2000, 1125, paper=PAPER, seed="still")
a, b, c = cut_up(p, [(0, 0, .26, 1), (.26, 0, .56, 1), (.56, 0, 1, 1)])
material(p, a, "storm", (70, 52, 36), (206, 176, 130), at=(.5, .5), gain=1.1)
material(p, b, "cloud", (150, 126, 94), (220, 202, 168), at=(.62, .5), zoom=1.1, gain=.8)
sheet(p, c, PAPER, grid=50)
x = np.linspace(-30, 2030, 2400)
swing = 420 * np.exp(-np.maximum(x, 0) / 330) * np.cos(2 * np.pi * (x - 60) / 232)
swing *= 1 - smooth(1250, 1500, x)
run(p, np.stack([x, 562 + swing], 1), 13, SOOT, smooth_path=False)
p.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HOME, "still.png"))
