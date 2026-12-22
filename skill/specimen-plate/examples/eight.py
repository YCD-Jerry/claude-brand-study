"""Eight. A numeral, picked in a garden. (A version, a year, an anniversary; any topic that is a number or a sign.)

Sentence:  somebody went out, came back with both hands full, and laid it out piece by piece.
Sheets:    halves. On paper the plants are engraved and coloured by hand; on blue the same plants are white, as light left them.
Seam:      it runs through the middle of the numeral. Each piece that lies on it is one plant in two inks.
Hand:      the two pencil circles it was laid on still show. The colour sits a little beside the line.
Breaks:    one leaf was left over. It lies apart, cut from flat red paper.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from plate import *
from nature import *

p = Plate(2000, 1125, paper=BONE, seed="eight")
left, right = p.tile(0, 0, .5, 1, BONE), p.tile(.5, 0, 1, 1, CYANOTYPE, ink=CHALK)
S = digit(8, 1000, 556, 850, .66)
at = lambda f: S[0][int(f * (len(S[0]) - 1))]


def lay(white):
    """The whole numeral, once for each side of the seam: the pieces beneath first."""
    n, path = len(S[0]), S[0]
    k = dict(photogram=white)
    piece = lambda a, b: path[int(min(a, b) * n):int(max(a, b) * n)][::1 if a < b else -1]
    fern(p, piece(.53, .665), 74, FOLIAGE[1], 3, white)
    sprig(p, piece(.265, .135), "ovate", 104, 58, FOLIAGE[2], 5, 3, PETALS[0], white)
    leaf_on(p, "lance", S, .25, .36, color=FOLIAGE[0], seed=2, **k)
    leaf_on(p, "saw", S, .455, .345, color=FOLIAGE[1], seed=7, **k)
    leaf_on(p, "ovate", S, .09, .165, color=FOLIAGE[0], seed=4, width=1.1, **k)
    leaf_on(p, "saw", S, .0, .1, color=FOLIAGE[2], seed=9, **k)
    leaf_on(p, "ovate", S, .44, .535, color=FOLIAGE[3], seed=11, **k)
    leaf_on(p, "willow", S, .70, .62, color=FOLIAGE[2], seed=13, width=1.6, **k)
    leaf_on(p, "lance", S, .66, .775, color=FOLIAGE[0], seed=14, width=1.2, **k)
    leaf_on(p, "oak", S, .91, .765, color=FOLIAGE[5], seed=15, **k)
    leaf_on(p, "round", S, .985, .895, color=FOLIAGE[4], seed=17, width=.9, **k)
    leaf_on(p, "willow", S, .95, 1, color=FOLIAGE[1], seed=18, width=1.8, **k)
    flower(p, *at(.105), 72, 5, PETALS[0], seed=1, **k)
    flower(p, *at(.355), 62, 8, PETALS[3], seed=6, slim=.8, **k)
    flower(p, *at(.545), 60, 5, PETALS[4], seed=9, **k)
    flower(p, *at(.665), 88, 6, PETALS[1], PETALS[0], 2, slim=.9, **k)
    flower(p, *at(.90), 70, 5, PETALS[2], seed=4, slim=1.1, **k)


p.pencil([ellipse(1003 + d, 343 - d, 186 + d, 200, 0, 90) for d in (0, 5)] + [ellipse(998 - d, 768, 232, 214 + d, 0, 90) for d in (0, 6)]
         + [[(1000, 90), (1001, 1040)], [(700, 545), (1290, 541)]], 1.7, alpha=.5)
with p.inside(*left):
    lay(False)
with p.inside(*right):
    lay(True)
p.cut(leaf_of(p, "ovate", 1660, 930, -28, 116, seed=21), SCARLET, 1)
p.save(Path(__file__).with_suffix(".jpg") if len(sys.argv) < 2 else sys.argv[1])
