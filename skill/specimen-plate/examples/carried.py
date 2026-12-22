"""Carried. Two people crossed the wet ground; for a while only one of them left prints.

Sentence:  where the small prints stop, somebody was carried.
Sheets:    thirds, three hours of one day. The track runs over both seams.
Marks:     the small feet are cut paper, all alike; the large ones are engraved, and sink deeper in the middle.
Breaks:    put down again, the small one runs in a ring, as they do.
After:     the track of White Sands, New Mexico: a young person with a small child, more than 1.5 km, some 10,000 years ago or more.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from plate import *
from traces import *

p = Plate(2000, 1125, paper=STRAW, seed="carried")
p.tile(0, 0, 1 / 3, 1, BONE)
p.tile(1 / 3, 0, 2 / 3, 1, STRAW)
p.tile(2 / 3, 0, 1, 1, SKY)

way = lambda x: 400 + 26 * np.sin(x / 300)                                                # where they walked
lean = lambda x: math.degrees(math.atan2(way(x + 5) - way(x - 5), 10)) + 90

x, side = -60, 1
while x < 2100:
    heavy = 640 < x < 1330
    for i, s in enumerate(footprint(x + p.r(6), way(x) + side * (62 + p.r(5)), 236, lean(x) + side * 6 + p.r(3), "right" if side > 0 else "left")):
        p.engrave(s, pitch=4.6, angle=.35, light=(.6, .7), depth=.55 if heavy else .4, lo=.1 if heavy else .2, cross=.4 if heavy else .85,
                  outline=2.8 if heavy or i == 0 else 1.9, tone=lambda X, Y: .3 if heavy else .05)
    x, side = x + (212 if heavy else 246) + p.r(9), -side


def small(path, step=124, wide=27):
    """Small feet along a path, all cut with the same knife; none on top of another."""
    P, side, trod = catmull(path, 4), 1, []
    N = normals(P)
    for i in range(0, len(P) - 2, step // 4):
        a, at = math.degrees(math.atan2(*(P[i + 2] - P[i])[::-1])) + 90, P[i] + N[i] * side * wide
        if all(np.hypot(*(at - q)) > 84 for q in trod):
            for q in footprint(*at, 116, a + side * 5, "right" if side > 0 else "left"):
                p.cut(q, SCARLET, cover=False)
        trod.append(at)
        side = -side


small([(18, 742), (300, 724), (596, 752)])
small([(1392, 742), (1500, 722), (1640, 722), (1757, 770), (1808, 886), (1757, 1000), (1640, 1048), (1523, 1000), (1474, 886),
       (1530, 740), (1650, 640), (1800, 612), (1930, 636), (2080, 660)])
p.save(Path(__file__).with_suffix(".jpg") if len(sys.argv) < 2 else sys.argv[1])
