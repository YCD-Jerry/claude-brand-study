"""Evolution, 2 of 3. Still in leaf.

Sentence:  almost every branch has ended; seven are still in leaf, and one of the seven is us.
Nature:    one tree. Darwin drew it in a notebook in 1837, with the branches that die out ending in a bare stroke. It carries seven
           different leaves, for everything alive hangs on the same wood.
Sheets:    above and below. Below lies all the time there has been, on dry paper; above, a narrow strip: today.
Mark:      the seam. Whatever crosses it is alive. And one leaf cut from red paper, no higher than the others and not in the middle.
Traces:    a small dagger in pencil at a few of the ends, the sign for what has died out; most were never found and have none; the foot of the trunk only guessed at, for nobody saw the beginning.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skill/specimen-plate/scripts"))
from plate import *
from nature import *

SEAM = 338
p = Plate(2000, 1125, paper=BONE, seed="still in leaf")
today, past = p.tile(0, 0, 1, SEAM / 1125, LILAC), p.tile(0, SEAM / 1125, 1, 1, BONE)
R = np.random.default_rng(37)

# the wood that led to something: the points, and how thick it is on the way
LIVE = [
    ([(1010, 1040), (985, 900), (872, 770), (728, 672), (590, 590), (470, 480), (392, 372), (352, 262)], [47, 40, 32, 25, 19, 13, 9, 6]),
    ([(1000, 960), (1040, 820), (1140, 712), (1206, 622), (1330, 540), (1390, 440), (1376, 350), (1390, 266)], [40, 34, 28, 24, 17, 11, 8, 6]),      # ours
    ([(560, 566), (566, 470), (610, 390), (624, 268)], [13, 9, 5.5]),
    ([(1196, 630), (1168, 510), (1090, 430), (1060, 350), (1066, 262)], [19, 14, 9, 6]),
    ([(1110, 452), (990, 400), (905, 352), (868, 262)], [12, 8, 5.5]),
    ([(1325, 543), (1480, 500), (1590, 420), (1628, 350), (1640, 262)], [15, 11, 8, 6]),
    ([(1540, 460), (1690, 440), (1800, 380), (1846, 270)], [9, 7, 5]),
]
LEAVES = [("oak", 352, 262, -100, 212, FOLIAGE[5]), ("ovate", 624, 268, -78, 214, FOLIAGE[0]), ("lance", 868, 262, -104, 228, FOLIAGE[2]),
          ("saw", 1066, 262, -84, 212, FOLIAGE[1]), (None, 1390, 266, -94, 196, None), ("round", 1640, 262, -92, 216, FOLIAGE[4]),
          ("willow", 1846, 270, -76, 232, FOLIAGE[3])]


def twig(path, radii, dead=False):
    """Wood: engraved where it is thick enough, one swelling line where it is not."""
    P, r0, r1 = catmull(path, 3), radii[0], radii[-1]
    if r0 > 4.6:
        p.tube(P[::5], radii, cap=dead and r1 > 4, w=2.4 if r0 > 9 else 1.8, bark=1.5, density=1.05, pith=r1 > 9)
    else:
        p.ribbon(P, np.linspace(r0 * 2, r1 * 2, len(P)) * (1 + .12 * p.wave(len(P), 9)))


# the wood that ended: grown out of the living wood wherever there was still room
spines = [catmull(q, 6) for q, *_ in LIVE]
taken = [np.vstack(spines)]
dead = []


def room(P, near):
    A = np.vstack(taken)
    far = np.hypot(*(P[:, None] - A[None]).transpose(2, 0, 1))
    lone = far[:, np.hypot(*(A - P[0]).T) > near]
    return lone[int(len(P) * .3):].min() if lone.size else 999


def grow(S, r, depth, tries, reach):
    """Try side branches along S; keep those that find room."""
    for _ in range(tries):
        i = R.integers(int(len(S) * .12), len(S) - 3)
        here = np.interp(i / len(S), np.linspace(0, 1, len(r)), r)
        d = S[i + 2] - S[i]
        a = math.atan2(d[1], d[0]) + R.choice([-1, 1]) * R.uniform(.5, 1.05)
        L = R.uniform(.45, 1) * reach
        bend = R.uniform(-.3, .3)
        P = [S[i]]
        for k in range(5):                                          # wood seeks the light: it turns upwards as it grows
            a = a + math.remainder(-math.pi / 2 - a, 2 * math.pi) * .13 + bend * .12 + R.uniform(-.09, .09)
            P.append(P[-1] + np.array([math.cos(a), math.sin(a)]) * L / 5)
        Q = catmull(P, 6)
        if Q[:, 1].min() < SEAM + 26 or Q[:, 0].min() < 40 or Q[:, 0].max() > 1960 or Q[-1, 1] > 985 or room(Q, 46 + here) < 25:
            continue
        r0 = min(here * R.uniform(.36, .62), 15) if depth == 0 else here * R.uniform(.34, .5)
        r0 = max(r0, 1.5)
        taken.append(Q)
        r1 = max(.7, r0 * R.uniform(.3, .5))
        dead.append((P, r0, r1, depth))
        if depth < 2:
            grow(Q, [r0, r1], depth + 1, 22, reach * .56)


for S, (_, radii) in zip(spines, LIVE):
    grow(S, radii, 0, 90, 300)

# the foot, only guessed at
for dx, w in ((-1, 3), (1, 3)):
    p.pencil([[(1010 + dx * 44, 1046), (1012 + dx * 50, 1090), (1016 + dx * 64, 1130)], [(1008 + dx * 52, 1058), (1012 + dx * 60, 1096), (1010 + dx * 78, 1130)]], w, alpha=.8)
p.pencil([[(1012 + d, 1056), (1016 + d * 1.2, 1130)] for d in (-20, 6, 27)], 1.6, alpha=.5)

for P, r0, r1, depth in sorted(dead, key=lambda q: -q[3]):
    twig(P, [r0, (r0 + r1) / 2, r1], True)
for q, radii in LIVE[::-1]:
    twig(q, radii)
p.ribbon(np.linspace((1390, 280), (1391, 236), 12), np.linspace(9, 6, 12))
E1 = ellipse(1010, 1040, 47, 11, .06)
p.stroke(np.vstack([E1[:38]]), 2.4, taper=.2, wob=1.2, dry=.2, smooth_path=False)

for P, r0, r1, depth in dead:                                       # the mark for an end
    if R.random() < .13:
        e, d = np.array(P[-1]), np.array(P[-1]) - np.array(P[-2])
        x, y = e + d / np.hypot(*d) * 24
        if y > SEAM + 30:
            s = R.uniform(9, 12)
            p.pencil([[(x + p.r(1.5), y - s), (x + p.r(1.5), y + s * 1.25)], [(x - s * .7, y - s * .3 + p.r(1.5)), (x + s * .7, y - s * .3 + p.r(1.5))]], 3, (70, 48, 34), .95)

for i, (kind, x, y, a, l, c) in enumerate(LEAVES):
    if kind:
        for da, k in ((48, .5), (-50, .44)):
            leaf_of(p, kind, x, y + 26 + 10 * (da < 0), a + da, l * k, c, 14 * np.sign(da), 60 + i * 2 + (da > 0), width=1.4 if kind == "willow" else 1)
        leaf_of(p, kind, x, y + 4, a, l, c, 14 * (-1) ** i, 40 + i, stalk=.08, width=1.6 if kind == "willow" else 1.1)
    else:                                                           # ours
        for da, k, up in ((62, .5, 34), (-64, .44, 40), (0, 1, -14)):
            t = np.linspace(0, 1, 60)
            C = np.array([x + .12 * da, y + up]) + np.stack([np.cos(np.radians(a + da + 10 * t)), np.sin(np.radians(a + da + 10 * t))], 1) * (t * l * k)[:, None]
            w = .27 * l * k * np.sin(np.pi * t ** .72) ** .95
            N = normals(C)
            p.cut(np.vstack([C + N * w[:, None], (C - N * w[:, None])[::-1]]), SCARLET, 1)
p.save(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).with_suffix(".png"))
