"""Evolution, 3 of 3. One kernel a year.

Sentence:  every autumn somebody kept the best kernel, and after nine thousand autumns a grass had become maize.
Nature:    teosinte, a wild grass with a handful of hard seeds in two ranks, and the ears that came of it, all at one scale and on one
           line: first shorter than the grass itself, with four rows, then eight, then more, up to an ear of our day.
Sheets:    dry paper for the past, clover for the present, and a narrow bare one for what has not grown yet.
Mark:      the kernel that was kept, cut from red paper, each the same size. It is missing from one ear and lies under the next.
           The last one lies there already, and nothing stands above it.
Traces:    nobody is to be seen, only the gap in every ear; the line, ruled by hand, that runs past its end.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skill/specimen-plate/scripts"))
from plate import *
from nature import *
from nature import _clear, _tint

A, B, GROUND, CM = 1130, 1700, 905, 42                              # two seams; the line they stand on; pixels to the centimetre
p = Plate(2000, 1125, paper=BONE, seed="one kernel")
past, now, next_ = p.tile(0, 0, A / 2000, 1, BONE), p.tile(A / 2000, 0, B / 2000, 1, CLOVER), p.tile(B / 2000, 0, 1, 1, IVORY)
R = np.random.default_rng(9)


def grain(x, y, w, h, color, side=0., pitch=3.6):
    """One kernel, seen from outside: a rounded cushion, darker on the side turned from the light."""
    a = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    c, s = np.cos(a), np.sin(a)
    q = np.stack([x + w / 2 * np.sign(c) * np.abs(c) ** .62, y + h / 2 * np.sign(s) * np.abs(s) ** .7 * (1 - .1 * c * side)], 1) + R.normal(0, .5, (40, 2))
    _clear(p, q)
    _tint(p, q, color, .95, (1.5, 1))
    shade = .02 + .42 * max(0, side) ** 1.5
    if min(w, h) < 9:
        p.stroke(np.vstack([q, q[:2]]), 1.5, taper=0, wob=.3, smooth_path=False)
        return
    p.engrave(q, pitch=pitch, angle=.12 + .5 * side, depth=.62, outline=1.9, lo=.26, cross=.8, tone=lambda X, Y: X * 0 + shade)


def ear(x, tall, wide, rows, colors, seed, gap, bare=0., pitch=3.6):
    """An ear of `tall` by `wide` centimetres. `gap` is (row, how far up): the kernel that somebody took."""
    global R
    R = np.random.default_rng(seed)
    H, W = tall * CM, wide * CM / 2
    seen = rows // 2
    turn = math.pi / rows
    prof = lambda t: W * np.clip(1.02 - .16 * t - .92 * np.clip((t - .62) / .38, 0, 1) ** 2.4, .12, 1) * min(1, .84 + t * 1.6)
    foot = np.array([(x - W * .4, GROUND + 4), (x - W * .46, GROUND - H * .05 - 9), (x + W * .46, GROUND - H * .05 - 9), (x + W * .4, GROUND + 4)])
    _clear(p, foot)
    _tint(p, foot, FOLIAGE[3], .9, (2, 0))
    p.engrave(foot, pitch=4, angle=1.55, depth=.5, outline=2.2)
    axis = lambda t: x + H * .02 * math.sin(t * 2.6 + seed)
    core = np.array([(axis(t) + s * prof(t) * .93, GROUND - 12 - H * (.02 + .93 * t)) for s, T in ((-1, np.linspace(0, 1, 40)), (1, np.linspace(1, 0, 40))) for t in T])
    _clear(p, core)
    _tint(p, core, (150, 104, 62), .95)
    p.engrave(core, pitch=3.4, angle=0, depth=.3, outline=2, tone=lambda X, Y: X * 0 + .4)
    n = max(3, round(tall / .52 if rows > 6 else tall / .62))
    order = sorted(range(seen), key=lambda j: -abs(j - (seen - 1) / 2))
    hole = None
    for i in range(n):
        for j in order:
            th = (j - (seen - 1) / 2) * 2 * turn
            t = (i + .5 + (.5 if j % 2 else 0) * .9) / (n + .4)
            if t > 1 - bare:
                continue
            r = prof(t)
            X, Y = axis(t) + r * math.sin(th) + R.normal(0, .8), GROUND - 12 - H * (.02 + .95 * t) + R.normal(0, .9)
            w = 2 * r * math.sin(turn) * math.cos(th) * 1.02
            h = H * .95 / (n + .4) * R.uniform(.95, 1.06)
            if (j, i) == gap:
                hole = X, Y, w, h
                continue
            c = colors[R.integers(len(colors))]
            grain(X, Y, max(w, 6), h, tuple(int(v * R.uniform(.93, 1.05)) for v in c), math.sin(th), pitch)
    X, Y, w, h = hole                                               # an empty place, down to the paper
    a = np.linspace(0, 2 * np.pi, 60)
    c, s = np.cos(a), np.sin(a)
    q = np.stack([X + w * .5 * np.sign(c) * np.abs(c) ** .5, Y + h * .53 * np.sign(s) * np.abs(s) ** .5], 1)
    _clear(p, q)
    _tint(p, q, IVORY, 1)
    p.stroke(q, 2.2, taper=0, wob=.3, smooth_path=False)


def teosinte(x, tall, gap):
    """Two ranks of hard cases, set alternately, that shatter when ripe."""
    n, H = 9, tall * CM
    step = H / (n + 1.2)
    p.tube([(x + 6, GROUND + 3), (x + 2, GROUND - step * .9)], [4.4, 3.8], w=1.8)
    for i in range(n)[::-1]:
        s, y, k = (-1) ** i, GROUND - step * (i + .9), 1 - .045 * i
        q = np.array([(-.17, .1), (.27, .05), (.36, -.55), (.2, -1.1), (-.03, -1.42), (-.2, -.7)]) * step * 1.06 * k
        q = closed([(x + 2 + s * a * 1.15 + 3 * math.sin(i * .6), y + b) for a, b in q], 2)
        if i == gap:
            p.stroke([(x + 2, y), (x + 5, y - step * .5), (x + 2, y - step)], 3, taper=.2)
            continue
        _clear(p, q)
        _tint(p, q, ((150, 132, 98), (128, 112, 88), (168, 146, 104))[i % 3], .95, (2, 1.5))
        p.engrave(q, pitch=3.3, angle=1.2 * s, depth=.7, outline=2.1, lo=.2)
    husk([(x + 8, GROUND + 3), (x + 26, GROUND - H * .26), (x + 60, GROUND - H * .56)], 13, FOLIAGE[1], 5, 1)        # its sheath
    husk([(x + 2, GROUND + 3), (x - 16, GROUND - H * .2), (x - 50, GROUND - H * .4)], 11, FOLIAGE[3], 6, -1)


def husk(points, width, color, seed, dark_side):
    """A sheath, drawn back: long parallel veins, as in every grass."""
    C = catmull(points, 4)
    n = len(C)
    t, N = np.linspace(0, 1, n), normals(C)
    r = np.random.default_rng(seed)
    w = width * (np.minimum(1, .5 + 1.7 * t) * (1 - t ** 2.6)) * (1 + .03 * np.sin(t * 13))
    q = np.vstack([C + N * w[:, None], (C - N * w[:, None])[::-1]])
    _clear(p, q)
    _tint(p, q, color, .95, (4, 3))
    for u in np.linspace(-.9, .9, max(7, int(width / 4.2))):
        dark = .5 + .5 * u * dark_side
        P = C + N * (w * u)[:, None]
        a, b = int(r.uniform(0, .06) * n), int(n * r.uniform(.6, .97))
        p.stroke(P[a:b], 1.1 + 1.9 * dark, taper=.6, wob=.7, dry=.5 - .4 * dark, smooth_path=False)
    p.outline(np.vstack([q, q[:1]]), 2.8)


def seed_(x):
    q = closed([(x - 15, 992), (x - 17, 974), (x, 962), (x + 17, 974), (x + 15, 992), (x, 1008)], 2)
    p.cut(q, SCARLET, 1)


XS = 116, 290, 492, 740, 1010
XBIG, XNEXT = 1415, 1850

with p.inside(0, 0, 2000, GROUND + 3):                                # everything stands on the line
    teosinte(XS[0], 7.2, 5)
    ear(XS[1], 4.2, 1.5, 4, [(150, 96, 60), (176, 122, 70)], 3, (1, 4), 0, 3.4)
    ear(XS[2], 6.6, 2.2, 8, [(122, 58, 66), (150, 80, 70), (106, 50, 62)], 5, (2, 8), .03)
    ear(XS[3], 10.5, 3.1, 10, [(206, 128, 62), (186, 100, 58), (222, 160, 84)], 7, (1, 11), .03)
    ear(XS[4], 14.5, 4., 12, [(226, 176, 84), (236, 200, 120), (206, 128, 70)], 11, (3, 17), .02)
    husk([(XBIG + 20, GROUND - 4), (XBIG + 150, GROUND - 200), (XBIG + 210, GROUND - 420), (XBIG + 330, GROUND - 560)], 58, FOLIAGE[1], 2, 1)
    husk([(XBIG - 20, GROUND - 4), (XBIG - 150, GROUND - 170), (XBIG - 200, GROUND - 400), (XBIG - 262, GROUND - 520)], 56, FOLIAGE[3], 3, -1)
    ear(XBIG, 20, 5.4, 16, [(250, 206, 70), (244, 190, 58), (252, 216, 98)], 13, (4, 24), .015, 4)
    husk([(XBIG + 8, GROUND + 2), (XBIG + 84, GROUND - 90), (XBIG + 128, GROUND - 200), (XBIG + 232, GROUND - 262)], 50, FOLIAGE[0], 4, 1)
    husk([(XBIG - 8, GROUND + 2), (XBIG - 74, GROUND - 80), (XBIG - 130, GROUND - 170), (XBIG - 226, GROUND - 190)], 46, FOLIAGE[1], 6, -1)
p.ruled((36, GROUND + 4), (1962, GROUND + 1), 2.8, over=14)
for x in XS[1:] + (XBIG, XNEXT):
    seed_(x)
p.save(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).with_suffix(".png"))
