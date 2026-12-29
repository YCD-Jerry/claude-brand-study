"""The end of history, 2: somebody has set the full stop, and through it one sees that the sea goes on.

Relation   The sentence is closed, what it tells of is not. The mark that ends it is the one place where the page is open.
Cut        one page, one line. After the stop nothing is written.
Material   Auguste Lepere, The Breaking Waves, Tide of September 1901 (Cleveland Museum of Art, CC0); a hand that writes no letters.
Sign       one full stop, far too large, exact.
Colour     paper and near-black; the only colour, a grey-blue, is in the stop.
"""
import os
import sys

HOME = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HOME, "..", "..", "skill", "specimen-plate", "scripts"))
from plate import *
from collage import *

p = Plate(2000, 1125, paper=PAPER, seed="full stop")
base, R = 800, 196
sheet(p, full(p), PAPER)
for y in (base, base - 215):                                            # the two rules a school hand is written between
    p.tint_line((-10, y), (2010, y), color=(150, 120, 100), w=2, alpha=.5)
high = [.9, 1, 2.3, .95, 1.05, .85, 2.5, 1, .9, 2.2, 1, .8]             # loops of one unbroken hand: low ones and tall ones, no letters
t = np.linspace(0, len(high) + .27, 2400)                               # the last loop runs out in an upstroke
k = np.minimum(t.astype(int), len(high) - 1)
turn = 2 * np.pi * (t - k)
rise = np.array(high)[k] * 205 * (1 - np.cos(turn)) / 2
x = -90 + t * 104 - 46 * np.sin(turn) + rise * .3 + 9 * p.wave(len(t), 300)
y = base - rise + 7 * p.wave(len(t), 260)
P = np.stack([x, y], 1)
p.ribbon(P, 11 * (1 + .3 * p.wave(len(P), 130)))
X, Y = x[-1] + 100 + R, base - R                                    # a stop stands on the line of the last word
material(p, (X - R - 4, Y - R - 4, X + R + 4, Y + R + 4), "breakers", (30, 44, 56), (206, 214, 212), at=(.5, .45), zoom=1.05, gain=1.1, through=[disc(X, Y, R)])
p.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HOME, "full-stop.png"))
