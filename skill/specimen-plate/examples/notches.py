"""Notches. A door post, and what a knife did to it once a year. (Evaluation, progress, measuring what one cares about.)

Sentence:  every year somebody stood here and was measured.
Sheets:    halves. The post stands on the seam: black line on paper, black line on green.
Marks:     the notches are cut by hand, never quite level, and closer together as the years go on. Scratched beside each: how many.
Exact:     one flat bar to each notch, all of one length. The newest is red.
Trace:     the knife slipped once, and the edge is rounded where hands have held it.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from plate import *
from carve import *

p = Plate(2000, 1125, paper=BONE, seed="notches")
left, right = p.tile(0, 0, .5, 1, BONE), p.tile(.5, 0, 1, 1, CLOVER)

CM, HALF, DEEP = 25, 8.6, 5
heights = [-17.5, -9.2, -2.4, 3.4, 8.4, 12.7, 16.2]
S = Form(.3, tall=10)
S.ball((0, 0, 0), (HALF, 40, DEEP), edge=.7)
S.ball((-HALF - 1.2, 1, DEEP + 1.2), (2.6, 15, 2.6), cut=True, k=1.6)                # worn round by hands
for i, y in enumerate(heights):
    tilt = p.r(.3)
    S.bone((HALF + 1.6, y + tilt, DEEP + .3), (HALF - 5.4 - p.r(0, 1.2), y - tilt, DEEP + .35), .72, .3, cut=True, k=.12)
    S.points[i] = (HALF, y, DEEP)
    for j in range(i + 1):                                                           # one scratch for every year
        x = HALF - 8.2 - .62 * j - p.r(0, .1)
        S.mark(np.array([(x + p.r(.12), y - .75 + p.r(.2), DEEP), (x + .1, y, DEEP), (x + p.r(.15), y + .75 + p.r(.2), DEEP)]), 2.6, .3)
S.mark(np.array([(HALF - 5.2, 3.5, DEEP), (HALF - 6.6, 2.5, DEEP), (HALF - 7.6, .9, DEEP)]), 2.2, .9)      # here it slipped
knots = [(-3.6, -13.5, 1.5), (-4.6, 8.5, 1.1)]


def grain(x, y, z):
    """Along the post, and round its two knots."""
    c = x + .5 * np.sin(y * .11 + .8) + .16 * np.sin(y * .37) - z * .8
    for a, b, r in knots:
        c = c + np.sign(x - a + .01) * r * 1.3 * np.exp(-((x - a) / 2.4) ** 2 - ((y - b) / 4) ** 2)
    return c, y


S.flowing(grain)
way = dict(x=1000, y=562, size=10 * CM, turn=-24, light=(-.6, -.5, .62), pitch=6.6, w=2.5, q=1,
           tone=lambda x, y, T: .2 + T * .72)
for box in (left, right):
    with p.inside(*box):
        G = carve(p, S, **way)
for i in range(len(heights)):
    p.bar(1330, G.points[i][1], 210, 10, 0, SCARLET if i == len(heights) - 1 else CHALK, 1)
p.save(Path(__file__).with_suffix(".jpg") if len(sys.argv) < 2 else sys.argv[1])
