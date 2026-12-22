"""Growth: nothing seems to happen, then it does.

One sheet across the top: the moon through a month, each phase engraved a little darker.
One below: the same bean, dug up six times.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from plate import *

p = Plate(2000, 1125, paper=BEIGE, seed="growth-1")
r = p.r

# ---- the moon: hand compass, a shadow that retreats, one flat rule that never changes
N, R0 = 8, 92
for i in range(N):
    cx, cy = 128 + i * 250 + r(13), 196 + r(16)
    k = math.cos(math.pi * (i + .35) / (N - .6))            # 1 new .. -1 full

    def night(X, Y, cx=cx, cy=cy, k=k):
        edge = cx + k * np.sqrt(np.maximum(R0 ** 2 - (Y - cy) ** 2, 0))
        return smooth(14, -14, X - edge) * .95 - .3
    p.engrave(ellipse(cx, cy, R0, R0, 0, 90), pitch=4.6, angle=.62 + r(.05), depth=.22, lo=.12, cross=.62,
              tone=night, outline=0)
    p.compass(cx, cy, R0 + 1, w=2.6)
    p.bar(cx - 107 + r(9), 344 + r(7), 214, 6, 0, LEAF if i != N - 1 else OCHRE)


# ---- the bean
def bean(x, y, k=1.0, rot=0.0, split=0.0):
    c, s = math.cos(rot), math.sin(rot)
    P = [(-46, -4), (-34, -28), (0, -32), (34, -26), (48, 2), (34, 24), (10, 18), (-8, 16), (-28, 22)]
    Q = closed([(x + (a * c - b * s) * k, y + (a * s + b * c) * k) for a, b in P], 3)
    p.engrave(Q, pitch=4.3, angle=.4 + rot, depth=.75)


def root(x, y, length, n=0, spread=.9, w=3.4):
    """A main root that wanders down, and side roots that wander off it."""
    pts = [(x, y)]
    for i in range(6):
        pts.append((pts[-1][0] + r(length * .05), pts[-1][1] + length / 6))
    P = catmull(pts, 4)
    p.stroke(P, w, taper=.9, wob=1.1, smooth_path=False)
    p.stroke(P + [w * .9, 0], w * .5, taper=.9, wob=.9, dry=.4, smooth_path=False)
    for j in range(n):
        i = int(len(P) * r(.1, .85))
        s, l = (1 if j % 2 else -1), length * r(.14, .42) * (1 - i / len(P) * .6)
        a = P[i]
        p.stroke([a, a + [s * l * .5, l * r(.1, .35)], a + [s * l * spread, l * r(.35, .8)]], w * .5, taper=.9, wob=1.2)


with p.panel(5, 420, 2008, 1145, SAGE):
    G = 868                                                  # the ground line, drawn in one pass over all six
    xs = [152, 440, 752, 1064, 1398, 1770]
    # a, b: seed, then a root
    bean(xs[0], G + 62, 1.0, .25)
    root(xs[1] + 30, G + 72, 92, 3)
    bean(xs[1], G + 58, 1.05, -.2)
    # c: the hook breaks the ground
    x = xs[2]
    root(x + 8, G + 40, 150, 8)
    p.tube([(x + 8, G + 50), (x + 2, G - 20), (x + 14, G - 66), (x + 44, G - 74), (x + 62, G - 44)], [9, 9, 9, 8, 7], bark=.5)
    bean(x + 64, G - 22, .82, 1.35)
    # d: two seed leaves
    x = xs[3]
    root(x, G + 14, 196, 12)
    p.leaf(x + 4, G - 188, -.62, 118, .46, .22, 2.3)
    p.leaf(x - 2, G - 188, -2.5, 112, .46, -.22, 2.3)
    p.tube([(x, G + 24), (x - 3, G - 70), (x + 3, G - 192)], [10, 9, 7], bark=.5)
    # e: the first true leaves
    x = xs[4]
    root(x, G + 10, 226, 17)
    top = G - 300
    for y, a, l, c in ((top + 118, -.32, 128, .3), (top + 122, -2.8, 134, -.3), (top + 18, -.75, 112, .3), (top + 14, -2.36, 104, -.3)):
        p.leaf(x, y, a, l, .5, c, 2.3)
    p.tube([(x, G + 22), (x + 5, G - 140), (x - 2, top)], [11, 9, 5], bark=.6)
    p.leaf(x - 2, top + 4, -1.45, 58, .4, .1)
    # f: in full leaf, taller than its sheet
    x = xs[5]
    root(x, G + 8, 260, 24)
    stem = [(x, G + 22), (x - 8, G - 130), (x + 8, G - 300), (x - 4, G - 480)]
    P = catmull(stem, 4)
    for i, (f, s) in enumerate(((.24, 1), (.34, -1), (.5, 1), (.6, -1), (.75, 1), (.85, -1))):
        q = P[int(len(P) * f)]
        tip = q + [s * r(56, 74), -r(26, 44)]
        for da in (-.75, .75, 0):
            p.leaf(*tip, (0 if s > 0 else math.pi) - s * .28 + da, r(84, 106) * (1 - f * .22), .5, s * .28, 2.2)
        p.tube([q, (q + tip) / 2 + [0, -6], tip], [4.5, 4, 3.5], bark=.4)
    p.tube(stem, [12, 10, 8, 5], bark=.7)
    for y, s in ((G - 262, 1), (G - 196, -1)):                # pods
        a = np.array([x + s * 6, y])
        pod = catmull([a, a + [s * 22, 40], a + [s * 34, 96], a + [s * 28, 142], a + [s * 14, 100], a + [s * 8, 46], a], 4)
        p.engrave(pod, pitch=4, angle=1.4, depth=.6)
    # the ground
    p.ruled((22, G + 5), (1990, G - 4), 2.2, over=4, dry=.35)
    for x in xs:
        p.soil(x - r(84, 124), x + r(84, 128), G + 5, 12)
    for _ in range(170):                                     # stones and crumbs, fewer with depth
        x, y = r(20, 1985), G + 16 + abs(p.R.normal(0, 105))
        if y < 1120:
            p.stroke([(x, y), (x + r(5, 13), y + r(3))], r(1.2, 2.4), taper=.6)
    # the days are counted by the same flat dot
    for t, x, y in zip("abcdef", (92, 372, 668, 936, 1262, 1552), (806, 806, 790, 742, 640, 500)):
        p.label(t, x, y)

p.save(sys.argv[1] if len(sys.argv) > 1 else "growth.jpg")
