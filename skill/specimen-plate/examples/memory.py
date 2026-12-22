"""Memory: what is kept is kept in layers.

Left: an ammonite, which carries every size it has ever been. Top right: tree rings, one year picked out.
Bottom right: a ledger nobody can read any more, with the few lines that are still recalled.
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from plate import *

p = Plate(2000, 1125, paper=BONE, seed="memory-2")
r = p.r


def ammonite(cx, cy, a0, turns, growth, ribs):
    """Chambers are drawn from the oldest to the newest, each one covering the edge of the last."""
    rad = lambda t: a0 * math.exp(growth * t)
    step = 2 * math.pi / ribs
    t, end = 0.6, turns * 2 * math.pi
    while t < end:
        t1 = min(end, t + step * (1 + r(.12)))
        arc = np.linspace(t, t1 + .015, 7)
        bow = lambda s: .13 * math.sin(math.pi * s)
        inner = lambda q: max(rad(q - 2 * math.pi) * .985, rad(q) * .2)
        out = [(cx + rad(q) * (1 + .012 * math.sin((q - t) / (t1 - t) * math.pi)) * math.cos(q),
                cy + rad(q) * math.sin(q)) for q in arc]
        far = [(cx + (rad(t1) * (1 - s) + inner(t1) * s) * math.cos(t1 + bow(s)),
                cy + (rad(t1) * (1 - s) + inner(t1) * s) * math.sin(t1 + bow(s))) for s in np.linspace(0, 1, 9)]
        back = [(cx + inner(q) * math.cos(q), cy + inner(q) * math.sin(q)) for q in arc[::-1]]
        near = [(cx + (rad(t) * (1 - s) + inner(t) * s) * math.cos(t + bow(s)),
                 cy + (rad(t) * (1 - s) + inner(t) * s) * math.sin(t + bow(s))) for s in np.linspace(1, 0, 9)]
        size = rad(t)
        mid = (t + t1) / 2
        ring_shade = lambda X, Y: .55 * smooth(.62, .34, np.hypot(X - cx, Y - cy) / size) + \
            .3 * smooth(.88, 1.0, np.hypot(X - cx, Y - cy) / size) + .26 * (math.cos(mid - .85)) - .12
        p.engrave(out + far + back + near, pitch=max(3.2, min(5.4, size * .014 + 2.2)), angle=mid + .06, depth=.55, lo=.16,
                  cross=.74, bend=.4, outline=max(1.5, min(2.8, size * .009)), tone=ring_shade)
        t = t1
    return rad(end)


# ---- the shell, cropped by its own sheet
with p.panel(0, 0, 1000, 1125, SKY, skew=0, soft=0):
    cx, cy = 512, 590
    ammonite(cx, cy, 15, 3.62, .158, 25)

# ---- tree rings
with p.panel(1000, 0, 2000, 630, STRAW, skew=0, soft=0):
    cx, cy = 1500, 316
    base = ellipse(cx + 6, cy + 4, 282, 268, .3, 160)
    wob = 1 + .018 * p.wave(160, 14)
    bark = np.array([cx, cy]) + (base - [cx, cy]) * wob[:, None]
    wood = np.array([cx, cy]) + (bark - [cx, cy]) * .925
    p.engrave(bark, pitch=4.4, angle=.8, depth=.2, lo=.05, cross=.3, tone=lambda X, Y: .3, holes=[wood], outline=3)
    k = 0
    R1 = 14
    while R1 < 246:
        off = R1 / 246
        p.compass(cx - 20 * (1 - off), cy + 12 * (1 - off), R1, w=1.5 + .9 * (k % 4 == 0) + r(.3), dry=r(0, .55))
        R1 += r(7, 17)
        k += 1
    for a, l0, l1 in ((.5, .1, .94), (2.7, .35, .93), (4.4, .02, .6), (5.5, .55, .94)):
        q = [(cx + 255 * l * math.cos(a + r(.03)), cy + 246 * l * math.sin(a + r(.03))) for l in np.linspace(l0, l1, 5)]
        p.stroke(q, 3.6, taper=.9, wob=1.4)
    p.ring(cx - 7, cy + 5, 158, 9, BRICK, .9)

# ---- the ledger
with p.panel(1000, 630, 2000, 1125, BEIGE, skew=0, soft=0):
    for k in range(8):
        p.tint_line((1002, 706 + k * 56), (2000, 705 + k * 56), (120, 140, 150), 1.2, .5)
    for x in (1108, 1116):
        p.tint_line((x, 632), (x - 2, 1130), w=1.7, alpha=.7)
    p.writing(1140, 646, 1990, 1120, lead=56, size=15, alpha=.88)
    for x, y in ((1262, 750), (1600, 862), (1196, 1030)):
        p.bar(x, y, 214, 34, 0, OCHRE, .6)

for t, x, y in (("a", 892, 150), ("b", 1880, 112), ("c", 1054, 1066)):
    p.label(t, x, y, color=BONE if t == "b" else BUTTER)

p.save(sys.argv[1] if len(sys.argv) > 1 else "memory.jpg")
