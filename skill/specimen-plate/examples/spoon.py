"""Spoon. Every day, although it is hardly ever needed. (Backups, insurance, care, maintenance.)

Sentence:  all that has ever landed in that hand is the shadow of the spoon.
Sheets:    halves. Pale: what happens, a full spoon and an empty hand. Yellow: who does it, both arms of one person, cut by the edge.
Marks:     what is in the spoon is the one flat, exact thing. It is cut from the yellow of the other sheet: a piece of it, carried over.
Repeats:   the spoon, once in wood and once in shade. The copy lies in the hand.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from plate import *
from carve import *
from bodies import *

p = Plate(2000, 1125, paper=BONE, seed="spoon")
p.tile(0, 0, .5, 1, BONE)
p.tile(.5, 0, 1, 1, SUN)
E = 45                                                                         # pixels to the centimetre

# an old wooden spoon, held level: its bowl at the origin, its handle rising to the right
wood = Form(.5, along=(0, 1, 0), dark=.12)
lying = dict(axis=(-1, 0, 0), face=(0, 1, 0))
wood.ball((0, 0, 0), (2.1, 3.1, 1.25), **lying)
wood.ball((0, 3.35, 0), (6, 6, 3), edge=.1, cut=True, k=.2, **lying)            # cut off level, then hollowed out
wood.ball((.1, .55, 0), (1.7, 2.62, 1.3), cut=True, k=.15, **lying)
wood.ball((-4.1, -.65, 3.35), (4, 4, 3), face=(-.77, -.12, .63), edge=.1, cut=True, k=.15)       # forty years against the pot
neck, way = np.array([4., .55, 0]), unit((1, .27, 0))
handle = Form(.5, dark=.12)
handle.bone((2.3, 0, 0), neck, .6, .36, k=.8)
handle.bone(neck, neck + way * 17, .36, .56, k=.4, s0=1.8)
wood.limb(handle, .7)

wood.points["soup"] = (.1, .2, 0)

# the hands of the one who feeds. Each is printed together with the spoon: the first gets its shadow, and only that; the second holds it
low = hand("cup", "left", old=.75, arm=44, curl=((15, 21, 12), (17, 22, 12), (17, 22, 12), (12, 17, 9)), spread=(-1, 0, 2, 5), thumb=(30, 19, 9, 12))
high = hand("pinch", old=.75, hold=.4, arm=40, wrist=(53, 8), curl=((48, 44, 22), (50, 52, 26), (56, 58, 28), (60, 60, 30)))
for h in (put(low, (3, -9.8, -2.1), up=(-1, .075, -.055), face=(0, 1, .28), by="palm"),
          put(high, neck + way * 7.2, up=(-.26, .96, .12), face=(-.93, -.28, .24))):              # the handle lies over the web of its thumb
    S = Form(.5, tall=19)
    S.limb(wood, 0)
    S.limb(h, 0)
    G = carve(p, S, 664, 412, size=19 * E, nod=30, light=(-.25, -.74, .6), pitch=5.8, cross=.62, marks=.8, sharp=40, q=1)

x, y = G.every("soup")[0][:2]
p.cut(ellipse(x, y, 2.53 * E, .7 * E), SUN, alpha=1)
p.keep_clean(400, 300, 1010, 880)                                              # between spoon and palm there is nothing
p.save(Path(__file__).with_suffix(".jpg") if len(sys.argv) < 2 else sys.argv[1])
