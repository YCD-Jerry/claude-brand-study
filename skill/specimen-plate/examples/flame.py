"""Teaching, open source, passing something on. One candle lights another.

Sentence:  a flame loses nothing by lighting another.
Sheets:    two halves, day and night; an old hand comes from one side, a young one from the other.
Marks:     two flames cut from the same paper with the same knife. Their size is the whole argument.
Light:     from the flames, so it falls on both hands from the middle. On the dark side the lines are the light.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from plate import *
from carve import *
from bodies import *

p = Plate(2000, 1125, paper=BONE, seed="flame")
p.tile(0, 0, .5, 1, BONE)
p.tile(.5, 0, 1, 1, NIGHT, ink=CHALK)
E = 38                                                                              # pixels to the centimetre


def candle(foot, top, r, who, arm, where, s=1.):
    """A candle and the hand that has closed round it, `where` along its length."""
    foot, top = np.array(foot, float), np.array(top, float)
    u, L = unit(top - foot), np.linalg.norm(top - foot)
    S = Form(.4, tall=19)
    wax = Form(.4, dark=-.08)
    wax.bone(foot, top - u * r, r, r * .94)
    wax.ball(top, (r * .7, .4, r * .7), axis=u, cut=True, k=.35)                     # the hollow round the wick
    wax.bone(top - u, top + u * 1.1, .1, k=.15, s0=L - 1)
    S.limb(wax, 0)
    S.limb(grasp(who, foot + (top - foot) * where, u, arm, palm=1, s=s), 0)
    return S


old = candle((-7.6, -10, 0), (-1.45, 9, 0), 1.05, hand("hold", "left", old=.9, hold=1.05, wrist=(0, 20), arm=30), (-1, -.25, .1), .40)
new = candle((7.8, -9, 0), (1.45, 9, 0), .95, hand("hold", "right", young=.6, hold=.95 / .8, wrist=(0, 20), arm=36), (1, -.25, .1), .40, .8)
Y = 700
carve(p, old, 1000, Y, 19 * E, pitch=5.6, light=(.55, -.55, .62))
carve(p, new, 1000, Y, 19 * E, pitch=5.6, light=(-.55, -.55, .62), white=True)

leaf = np.array([(0, -132), (17, -84), (32, -40), (35, -8), (25, 18), (0, 28), (-25, 18), (-35, -8), (-32, -40), (-14, -84)])
for side in (-1, 1):                                                                 # they lean together and touch exactly at the seam
    a = -side * math.asin(1.62 * E / 132)
    c, s = math.cos(a), math.sin(a)
    p.cut(closed([(1000 + side * 1.62 * E + u * c - v * s, Y - 9.9 * E - 26 + u * s + v * c) for u, v in leaf]), SUN, alpha=1)
p.save(Path(__file__).with_suffix(".jpg") if len(sys.argv) < 2 else sys.argv[1])
