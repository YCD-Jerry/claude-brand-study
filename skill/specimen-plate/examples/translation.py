"""Translation: the same leaf, said in another ink.

Three equal fields with hard seams. One fern frond is drawn once; at the first seam black engraving on paper becomes a
white shadow on cyanotype blue. The third field is marbled paper: what gets lost. The red dot sits at the same place in
all three fields, because the point being made is the same.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from plate import *

p = Plate(2000, 1125, paper=BONE, seed="translation-4")
r = p.r
T1, T2 = 667, 1333
p.tile(0, 0, 1 / 3, 1, BONE)
p.tile(1 / 3, 0, 2 / 3, 1, CYANOTYPE, ink=CHALK)
p.tile(2 / 3, 0, 1, 1, STRAW)

spine = catmull([(150, 1190), (262, 900), (470, 610), (740, 400), (1010, 268), (1226, 226)], 3)
N = normals(spine)


def lobe(base, a, length, width):
    """One leaflet with a toothed edge, wider near the stalk."""
    t = np.linspace(0, 1, 40)
    mid = np.stack([np.cos(a + .32 * t * (1 if math.cos(a) > 0 else -1)), np.sin(a + .12 * t)], 1)
    mid = np.asarray(base) + np.cumsum(mid, 0) * length / 40
    n = normals(mid)
    h = width * np.sin(np.pi * np.minimum(1, t * .93 + .07) ** .62) ** .8
    tooth = 1 + .2 * np.abs(((t * length / 11) % 1) * 2 - 1)
    return np.vstack([mid + n * (h * tooth)[:, None], (mid - n * (h * tooth)[:, None])[::-1]]), mid


leaflets = []
i = 46
while i < len(spine) - 12:
    f = i / len(spine)
    size = 300 * math.sin(math.pi * min(1, .13 + f * .9)) ** .8 * (1 - .28 * f) + 16
    for side in (-1, 1):
        d = spine[min(i + 3, len(spine) - 1)] - spine[i - 3]
        a = math.atan2(d[1], d[0]) + side * (1.28 - .42 * f) + r(.05)
        leaflets.append((spine[i] + [r(1.5), r(1.5)], a, size * r(.93, 1.05), 8 + size * .066))
    i += int(9 + size * .072)

for base, a, length, width in leaflets:
    poly, mid = lobe(base, a, length, width)
    left, right = poly[:, 0].min() < T1, poly[:, 0].max() > T1
    if left:
        p.engrave(poly, pitch=4.2, angle=a + 1.15, depth=.55, lo=.2, outline=2)
        p.stroke(mid[:-3], 1.7, taper=.5, wob=.3, smooth_path=False)
    if right:                                              # a photogram has no lines: only where the light was stopped
        x = np.maximum(poly[:, 0], T1 + .5)
        p._poly(np.stack([x, poly[:, 1]], 1), 205)
        m = mid[mid[:, 0] > T1 + 2]
        if len(m) > 5:
            p.stroke(m[:-3], 2.4, taper=.6, wob=.3, smooth_path=False)

k = int(np.argmax(spine[:, 0] > T1))
p.tube(spine[:k + 1], [11, 8], bark=.5)
p.stroke(spine[k:], 9, taper=0, wob=.8, smooth_path=False)
p.stroke(np.vstack([spine[-40:], spine[-1:] + [22, -2]]), 5, taper=.6, smooth_path=False)

p.marble(T2, 0, 2000, 1125, colors=((240, 214, 170), (24, 88, 150), (236, 190, 74), (168, 188, 186)))
for x in (333, 1000, 1667):
    p.dot(x, 806, 40, SCARLET, 1)

p.save(sys.argv[1] if len(sys.argv) > 1 else "translation.jpg")
