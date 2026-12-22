"""Trust. An infant's hand has closed round an old finger that is showing the way.

Sentence:  one points, the other holds on; neither has got there yet.
Sheets:    two halves. The old hand is dissolving into its own construction lines at the left; the right half is still empty.
Marks:     a single flat disc, exactly on the line that the finger points along. Nothing else is exact.
Seam:      it runs through the grip.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from plate import *
from carve import *
from bodies import *

p = Plate(2000, 1125, paper=BONE, seed="trust")
p.tile(0, 0, .5, 1, BONE)
p.tile(.5, 0, 1, 1, PEACH)

old = hand("reach", "left", old=.9, wrist=(-14, 4), arm=26, curl=((4, 16, 9), (24, 36, 18), (34, 44, 22), (40, 46, 24)), spread=(4, 0, -3, -8),
           thumb=(34, 26, 12, 14)).moved(frame((1, -.12, .1), (0, -.75, -.65)))       # pointing to the right, its back towards us
mid, end = old.limbs[0][0].bones[1], old.limbs[0][0].bones[2]                         # the index finger, joint by joint
at, along = mid[0] * .38 + end[0] * .62, end[2] - mid[0]
young = hand("hold", "left", young=.9, hold=.86 / .5, arm=46, wrist=(0, 30))
S = Form(.5, tall=19)
S.limb(old, 0)
S.limb(grasp(young, at, along, arm=(.5, -.8, .1), palm=1, roll=14, s=.5), 0)

E = 61                                                                                 # pixels to the centimetre
x, y = 1000 - at[0] * E, 470 + at[1] * E
p.dot(1000 + along[0] * E * 2.6, 470 - along[1] * E * 2.6, 36, SCARLET)
sketch(p, S, x, y, 19 * E)
carve(p, S, x, y, 19 * E, pitch=6, light=(-.42, -.70, .58), finish=fade((430, 380), (60, 300)))
p.save(Path(__file__).with_suffix(".jpg") if len(sys.argv) < 2 else sys.argv[1])
