"""On call. Somebody is awake, so that somebody can sleep. (A plate about running a service that must not stop.)

Sentence:  one stays awake so that the others can sleep.
Sheets:    two thirds night with a back turned to us; one third a house front, or a rack of machines, all dark.
Marks:     thirty-two windows, all alike, and one that is lit. The lines of the figure are the light, not the shade.
Withheld:  the face of the one who is awake. We only see what they are doing.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from plate import *
from carve import *
from bodies import *

p = Plate(2000, 1125, paper=NIGHT, seed="on-call")
p.tile(0, 0, 2 / 3, 1, NIGHT, ink=CHALK)
p.tile(2 / 3, 0, 1, 1, (31, 56, 92))
for row in range(8):
    for col in range(4):
        lit = (row, col) == (2, 1)
        p.square(1413 + col * 132, 78 + row * 126, 78, SUN if lit else (20, 36, 62), alpha=1)

grown = person(look=(-12, 10, -14), coat=.3, folds=9, seed=1.,
               arms=(((-22, 111, 8), (-6, 104, 24), (0, .6, -1), None), ((22, 111, 8), (4, 112, 26), (0, .6, -1), None)))
S = Form(1.5, tall=168)
S.limb(grown, 0)
child = Form(2.5, along=(0, 1, 0), dark=.12)                                        # the small body, mostly hidden
child.bone((-10, 104, 17), (-13, 134, 12), 8.5, 6.5)
child.bone((-17, 139, 8), (-15.5, 144.5, -4.5), 3.2, 2.7)                            # one arm over the shoulder
child.bone((-15.5, 144.5, -4.5), (-10, 134.5, -10), 2.7, 2.4)
child.folded(*cloth(6, .7, 146, 100, seed=2.))
S.limb(child, 0)
S.limb(hand("open", "left", young=.9, arm=6, curl=((12, 14, 10),) * 4, thumb=(26, 14, 4, 6)).moved(frame((.42, -1, .06), (.1, 0, 1)), (-8.5, 131.8, -10.9), .6), 0)
S.limb(head("short", young=1., neck=False).moved(pose(196, -6, 24), (-16, 152.5, 1), 17 / 22), 0)

E = 18.5
carve(p, S, 570, 190 + 168 * E, 168 * E, turn=180, pitch=5.4, white=True, light=(.5, -.5, .7), w=2.2)
p.save(Path(__file__).with_suffix(".jpg") if len(sys.argv) < 2 else sys.argv[1])
