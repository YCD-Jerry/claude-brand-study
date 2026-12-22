"""Attention: many specimens lie on the table, the eye takes in one.

Two sheets. The rays leave one object on the left, cross the gutter and land upside down on the retina.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from plate import *

p = Plate(2000, 1125, paper=BONE, seed="attention-3")
r = p.r
SPLIT = 905


def acorn(x, y, k=1.0):
    nut = [(x - 40 * k, y - 14 * k), (x - 38 * k, y + 30 * k), (x - 17 * k, y + 66 * k), (x, y + 82 * k),
           (x + 17 * k, y + 66 * k), (x + 38 * k, y + 30 * k), (x + 40 * k, y - 14 * k)]
    p.engrave(catmull(nut, 4), pitch=4.4, angle=1.45, depth=.7)
    cup = [(x - 50 * k, y - 8 * k), (x - 44 * k, y - 40 * k), (x, y - 58 * k), (x + 44 * k, y - 40 * k),
           (x + 50 * k, y - 8 * k), (x, y + 6 * k)]
    p.engrave(closed(cup, 4), pitch=4.6, angle=.7, depth=.6, cross=.42)
    p.tube([(x + 2, y - 54 * k), (x + 6, y - 74 * k), (x + 18 * k, y - 92 * k)], [6 * k, 5 * k], cap=True, pith=False)


def crystal(x, y, k=1.0):
    P = lambda *q: [(x + a * k, y + b * k) for a, b in q]
    p.facet(P((-46, -30), (-8, -84), (-2, 60), (-40, 78)), .16, 1.4)
    p.facet(P((-8, -84), (34, -46), (36, 62), (-2, 60)), .5, 1.5)
    p.facet(P((34, -46), (56, -20), (54, 70), (36, 62)), .92, 1.52)
    p.facet(P((-40, 78), (-2, 60), (36, 62), (54, 70), (10, 92)), .7, .2)


def mushroom(x, y, k=1.0):
    p.tube([(x - 6 * k, y + 84 * k), (x - 2 * k, y + 30 * k), (x, y - 10 * k)], [21 * k, 14 * k, 13 * k], pith=False)
    under = ellipse(x, y - 8 * k, 70 * k, 17 * k, .03)
    p.engrave(under, pitch=4, angle=1.5, depth=.1, tone=lambda X, Y: .4)
    cap = [(x - 72 * k, y - 8 * k), (x - 58 * k, y - 50 * k), (x, y - 80 * k), (x + 58 * k, y - 48 * k),
           (x + 72 * k, y - 8 * k), (x + 34 * k, y - 2 * k), (x, y), (x - 34 * k, y - 2 * k)]
    p.engrave(closed(cap, 4), pitch=4.8, angle=.15, depth=.65)
    p.soil(x - 60 * k, x + 56 * k, y + 86 * k, 9)


def candle(x, y, k=1.0):
    p.lathe(x, y, [(0, 17 * k), (120 * k, 18 * k)], pitch=4.4)
    p.lathe(x, y + 116 * k, [(0, 50 * k), (12 * k, 54 * k), (22 * k, 30 * k)], pitch=4)
    p.stroke([(x, y), (x + 2, y - 14 * k)], 3)
    fl = [(x, y - 8 * k), (x - 13 * k, y - 30 * k), (x - 3 * k, y - 62 * k), (x + 3 * k, y - 78 * k),
          (x + 9 * k, y - 50 * k), (x + 13 * k, y - 28 * k), (x, y - 8 * k)]
    p.stroke(fl, 2.4, taper=0)
    p.stroke([(x, y - 18 * k), (x - 4 * k, y - 34 * k), (x + 1, y - 50 * k)], 1.6)


def key(x, y, k=1.0):
    p.tube([(x - 78 * k, y + 52 * k), (x + 34 * k, y - 26 * k)], [7 * k, 7 * k], bark=.3)
    for t, l in ((.06, 30), (.22, 24)):
        bx, by = x - 78 * k + 112 * k * t, y + 52 * k - 78 * k * t
        p.facet([(bx, by), (bx + 17 * k, by + 24 * k), (bx + 29 * k, by + 15 * k), (bx + 13 * k, by - 9 * k)], .75, .9, 4)
    p.engrave(ellipse(x + 58 * k, y - 44 * k, 36 * k, 27 * k, -.6), pitch=4.2, angle=.6, depth=.8,
              holes=[ellipse(x + 60 * k, y - 45 * k, 20 * k, 13 * k, -.6)])


def snail(x, y, k=1.0):
    p.engrave(ellipse(x, y, 66 * k, 58 * k, .2), pitch=4.6, angle=1.0, depth=.65)
    a = np.linspace(.4, 5.1 * math.pi, 130)
    rad = 57 * k * np.exp(-.17 * a)
    q = np.stack([x + 6 * k + rad * np.cos(a), y + 2 * k + rad * .88 * np.sin(a)], 1)
    p.stroke(q, 4.6, taper=.5, smooth_path=False)


# ---- the table: nine things, one row slightly lower than it should be
with p.panel(6, 5, SPLIT - 4, 1140, ROSE):
    p.grid(6, 5, SPLIT - 4, 1130, pitch=37, color=(138, 78, 90), alpha=.5)
    acorn(170 + r(8), 205 + r(10), 1.05)
    p.leaf(368, 296, -1.02, 215, .42, .16, 2.4)
    crystal(735 + r(8), 200 + r(8), 1.12)
    mushroom(176 + r(8), 545 + r(8), 1.12)
    snail(455, 556, 1.2)
    candle(742, 500, 1.18)
    key(182, 905, 1.2)
    pear = [(456, 806), (430, 838), (418, 876), (386, 922), (392, 978), (448, 1006), (512, 988), (528, 930), (500, 876),
            (486, 834)]
    p.engrave(closed(pear, 4), pitch=5, angle=.5, depth=.75)
    p.tube([(458, 812), (466, 786), (486, 768)], [5, 4], cap=True, pith=False)
    p.leaf(464, 794, -2.75, 74, .4, -.12)
    p.lathe(735, 792, [(0, 19), (54, 19), (74, 24), (132, 70), (172, 82), (196, 66)], glass=True, level=128)

# ---- the eye
with p.panel(SPLIT + 4, 8, 2010, 1140, SAGE):
    cx, cy, R0 = 1490, 566, 306
    p.tube([(cx + 268, cy + 128), (cx + 400, cy + 196), (cx + 560, cy + 236)], [48, 41, 43], density=1.2)
    p.engrave(ellipse(cx, cy, R0, R0 * .985), pitch=5.4, angle=.5, depth=.5, lo=.1, cross=.6,
              holes=[ellipse(cx, cy, R0 - 27, R0 * .985 - 27)])
    p.engrave(ellipse(cx, cy, R0 - 27, R0 * .985 - 27), pitch=8, angle=.2, depth=.42, lo=.42, cross=1, bend=.8, outline=2.2)
    # cornea, iris, lens
    cor = catmull([(cx - 256, cy - 166), (cx - 322, cy - 100), (cx - 348, cy), (cx - 322, cy + 100), (cx - 256, cy + 166)], 4)
    p.knock(cor)
    p.stroke(cor, 5, taper=0, smooth_path=False)
    p.stroke(cor * [.93, .93] + [cx * .07 + 4, cy * .07], 2, taper=.1, smooth_path=False)
    for s in (-1, 1):
        p.engrave(catmull([(cx - 262, cy + s * 140), (cx - 226, cy + s * 84), (cx - 214, cy + s * 46), (cx - 200, cy + s * 82),
                           (cx - 214, cy + s * 150), (cx - 262, cy + s * 140)], 4), pitch=4, angle=.2, depth=.3,
                  tone=lambda X, Y: .3)
    p.engrave(ellipse(cx - 158, cy, 47, 98, .02), pitch=5, angle=1.42, depth=.55, lo=.3, bend=1.6)

# ---- the rays: drawn over both sheets, from one candle only
ix, iy = cx + 246, cy
top, foot = (742, 420), (742, 664)
for src, dst in ((top, (ix, iy + 80)), (foot, (ix, iy - 70))):
    for off in (-34, 0, 34):
        lens = (cx - 158, cy + off + (14 if src is top else -14))
        p.ruled(src, lens, 1.9, over=2)
        p.ruled(lens, dst, 1.9, over=5)
# the picture on the retina, upside down and small
p.knock(ellipse(ix, iy + 2, 27, 96))
p.stroke([(ix, iy - 70), (ix + 2, iy + 48)], 7, taper=.1)
p.stroke([(ix, iy + 50), (ix - 8, iy + 60), (ix + 1, iy + 80), (ix + 8, iy + 60), (ix, iy + 50)], 2.4)
p.stroke([(ix - 16, iy - 68), (ix + 18, iy - 70)], 5)

p.dot(742, 443, 58, OCHRE, .9)
p.dot(ix, iy + 64, 26, OCHRE, .9)
for t, x, y in (("a", 1092, 412), ("b", 1338, 404), ("c", 1806, 420), ("d", 1912, 676)):
    p.label(t, x, y)

p.save(sys.argv[1] if len(sys.argv) > 1 else "attention.jpg")
