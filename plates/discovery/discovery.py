"""Discovery. Somebody opened one stone after another, and in one of them a fern had been lying all along.

Sentence:  it was always there; somebody had to open the right stone.
Nature:    ironstone nodules, as in the coal measures: split one and the frond lies in both halves, one the mirror of the other.
Sheets:    sage, the stones as they were gathered; dry paper, the one half, black film of coal; cyanotype, the other half, in white.
Breaks:    the row of stones. The one that was opened is missing from it: a hole in the row, cut from red paper.
Traces:    empty halves crossed off in pencil; the bruise where the hammer struck; the chips it knocked off, left lying.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skill/specimen-plate/scripts"))
from plate import *
from nature import _tint
from carve import *

Q = float(sys.argv[2]) if len(sys.argv) > 2 else 1
A, B = 560, 1280                                                    # the two seams
RUST, PALE = (190, 128, 84), (222, 184, 140)


def nodule(seed=0, half=False, wide=6.1, high=9., deep=4.2, dark=.04, flip=1, strike=False):
    """A stone 18 high. With `half` everything in front of the middle has been struck off."""
    R = np.random.default_rng(seed)
    F = Form(1.6, tall=18, along=(.25, 1, .1), dark=dark, bend=.2)
    F.ball((0, 0, 0), (wide, high, deep))
    for a in R.uniform(0, 6.28, 3):                                 # not an egg: a lump here and there
        F.ball((flip * wide * .46 * np.cos(a), high * .46 * np.sin(a), 0), (wide * .6, high * .54, deep * .82))
    for y in (5.6, -5.6):                                           # hidden inside; they only tell the engine how far the relief may reach
        F.bone((-2.8, y, -.8), (2.8, y, -.8), 1.3, frame=False)
    whole = F
    if half:
        F = whole.moved()
        F.solids = list(whole.solids)
        if strike:                                                  # where the hammer came down a piece is gone
            F.ball((flip * 4.3, 6.9, .3), (1.5, 1.1, 1.3), cut=True, k=.25)
        F.ball((0, 0, 20), (30, 30, 20), edge=.1, cut=True, k=.5)
    ph = R.uniform(0, 6, 4)

    def rough(x, y, z):
        x = x * flip
        n = np.sin(x * .9 + ph[0] + .6 * np.sin(y * .7)) * np.sin(y * .8 + ph[1]) + .5 * np.sin(x * 2.1 + y * 1.3 + ph[2]) * np.sin(z * 1.9 + ph[3])
        return .17 + .115 * n * (np.where(z > -.5, .3, 1) if half else 1)
    F.folded(rough, .36)
    if half:                                                        # the line where the break meets the rind
        a, r = np.linspace(0, 2 * np.pi, 361), np.full(361, 13.)
        full = Form()
        full.solids, full.bump = [q for q in F.solids if not (q.cut and q.kind == "box")], F.bump
        for _ in range(60):
            r = r - .7 * full.dist(r * np.cos(a), r * np.sin(a), r * 0)
        F.rim = np.stack([r * np.cos(a), r * np.sin(a)], 1)
    return F


def frond():
    """A frond in the units of the stone, seen from the front: midribs, and small round-ended leaflets joined at the foot."""
    R = np.random.default_rng(5)
    S = catmull([(1.05, -10.5), (.7, -5), (.1, -1.5), (-.35, 2), (.2, 5.2), (1.1, 7)], .05)
    N, n, ribs, lobes = normals(S), len(S), [(S, .30, .05)], []
    i, side = int(n * .24), 1
    while i < n * .87:
        f = i / n
        L = 4.7 * np.sin(np.pi * min(1, .1 + f * .92)) ** .75 * (1 - .22 * f) * R.uniform(.92, 1.05)
        d = S[min(i + 4, n - 1)] - S[i - 4]
        a = np.arctan2(d[1], d[0]) + side * (1.3 - .42 * f + R.uniform(-.05, .05))
        t = np.linspace(0, 1, 40)
        b = a - side * .34 * t ** 1.5
        M = S[i] + np.cumsum(np.stack([np.cos(b), np.sin(b)], 1), 0) * L / 40
        ribs.append((M, .1, .03))
        m = max(3, int(L / .33))
        for j in range(m):
            u = (j + .7) / (m + .4)
            k = int(u * 39)
            l = (.6 * (1 - u) ** .5 + .12) * min(1, .5 + 2.2 * u) * min(1, L / 3.4) ** .6
            for s in (1, -1):
                if R.random() < .02:                                # one is missing now and then
                    continue
                lobes.append((M[k], b[k] + s * (1.18 - .25 * u) + R.uniform(-.06, .06), l * R.uniform(.9, 1.06), .31 * (1 - .4 * u)))
        lobes.append((M[-1], b[-1], .34, .17))
        i, side = i + int(n * (.043 - .013 * f)), -side
    for k in range(i - int(n * .02), n, int(n * .013)):             # towards the tip the side ribs shrink to single leaflets
        g = 1 - .75 * (k - i) / max(1, n - i)
        d = S[min(k + 3, n - 1)] - S[k - 4]
        lobes += [(S[k], np.arctan2(d[1], d[0]) + s * (.95 + .1 * g), .62 * g, .24 * g + .05) for s in (1, -1)]
    lobes.append((S[-1], np.arctan2(*(S[-1] - S[-5])[::-1]), .3, .15))
    return ribs, lobes


def lay(p, G, flip, white, rim):
    """Press the frond into the open face. Both halves get the same one; `flip` turns it over."""
    o, ex, ey = (np.asarray(G.points[k], float)[:2] for k in ("o", "x", "y"))
    at = lambda q: o + (np.asarray(q)[:, :1] * flip) * (ex - o) + np.asarray(q)[:, 1:] * (ey - o)
    px = float(np.hypot(*(ey - o)))
    ribs, lobes = frond()
    for c, a, l, w in lobes:
        t = np.linspace(0, 1, 16)
        h = w * .5 * np.minimum(1, (1 - t ** 5)) ** .5 * (.86 + .14 * np.sin(np.pi * t))
        ax, sd = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
        side = lambda s: c + (t * l)[:, None] * ax + (s * h)[:, None] * sd
        q = at(np.vstack([side(1), side(-1)[::-1]]))
        p._poly(q, 0)
        p._poly(q.mean(0) + (q - q.mean(0)) * .97, 240 if white else 255)
        mid = at(c + (t[2:13] * l)[:, None] * ax)
        p.ribbon(mid, np.linspace(1.7, .7, 11), 40)
        for u in (.3, .5, .7):                                      # veins, that fork away from the middle
            for s in (1, -1):
                v = at(np.array([c + u * l * ax, c + (u + .17) * l * ax + s * w * .36 * sd]))
                p.ribbon(np.linspace(*v, 5), .8, 90)
    for M, w0, w1 in ribs[::-1]:
        w = np.linspace(w0, w1, len(M)) * px
        on = np.hypot(*M.T) < np.interp(np.arctan2(M[:, 1], flip * M[:, 0]) % (2 * np.pi), np.linspace(0, 2 * np.pi, 361), np.hypot(*rim.T)) + .05
        P, w = at(M)[on], w[on]                                     # the stalk breaks off where the stone ends
        p.ribbon(P, w + 2.4, 0)
        p.ribbon(P, w)


def cross(p, x, y, s):
    for d in (1, -1):
        p.pencil([catmull([(x - s * d + p.r(6), y - s * 1.1 + p.r(6)), (x + p.r(4), y + p.r(4)), (x + s * d + p.r(9), y + s * 1.1 + p.r(9))], 3)], 5, (70, 48, 34), .85)


def opened(p, x, flip, white):
    F = nodule(3, True, flip=flip, strike=True)
    F.points.update(o=(0, 0, .2), x=(1, 0, .2), y=(0, 1, .2))
    how = dict(x=x, y=560, size=900, turn=flip * 27, nod=-6, lean=flip * 5)
    G, _ = place(p, F, **how)
    o, ex, ey = (np.asarray(G.points[k], float)[:2] for k in ("o", "x", "y"))
    rim = o + F.rim[:, :1] * (ex - o) + F.rim[:, 1:] * (ey - o)
    if not white:                                                   # two washes, neither quite where it should be
        _tint(p, silhouette(p, F, **how)[0], RUST, .9, (-8, 6))
        _tint(p, rim, PALE, 1, (5, 4))
    Mi = np.linalg.inv(np.stack([ex - o, ey - o], 1))

    def calm(X, Y, T):                                              # the open face is pale round the frond, so that it can be read
        u, v = Mi @ np.stack([X - o[0], Y - o[1]])
        k = 1 - smooth(.62, 1.02, np.hypot(u / 5.9, (v + .6) / 8.9))
        return T + k * .34 * (1 - T) if white else T * (1 - .52 * k)
    G = carve(p, F, light=(-.62 * flip, -.5, .6), white=white, tone=calm, pitch=5.4, w=2.6, q=Q, **how)
    gone = np.hypot((F.rim[:, 0] * flip - 4.3) / 1.95, (F.rim[:, 1] - 6.9) / 1.6) < 1
    j = int(np.flatnonzero(gone)[-1]) + 1
    whole = np.roll(rim, -j, 0)[:361 - int(gone.sum())]             # the line goes round, from one side of the gap to the other
    p.stroke(whole, 2.6, taper=0, wob=.9, dry=.25, smooth_path=False)
    for k, w, dry in ((.945, 1.5, .5), (.9, 1.2, .8)):              # iron moved in from outside, ring by ring
        p.stroke((o + (whole - o) * k)[6:-6], w, taper=.1, wob=1.6, dry=dry, smooth_path=False)
    at = lambda q: o + np.array([q[0], q[1]]) @ np.stack([ex - o, ey - o])
    R = np.random.default_rng(8)                                    # the bruise: cracks that run in from the blow
    for a in (-2.75, -2.35, -2.0, -1.6):
        d = R.uniform(1., 2.3)
        q = [np.array([3.5 + t * d * np.cos(a) + R.uniform(-.09, .09), 6.1 + t * d * np.sin(a) + R.uniform(-.09, .09)]) for t in np.linspace(0, 1, 5)]
        p.stroke([at((flip * u, v)) for u, v in q], 2.4, taper=1, wob=.5)
    lay(p, G, flip, white, F.rim)
    return G


def chips(p, white):
    """What the hammer knocked off: flakes, sharp on every side. One lies on the seam."""
    big = [(-66, 6), (-34, -28), (12, -34), (64, -12), (30, 10), (-14, 20)], (6, 30)
    mid = [(-32, 0), (-6, -17), (30, -8), (12, 7)], (-2, 15)
    low = [(-16, 2), (-3, -10), (17, -3), (3, 5)], (0, 8)
    for (top, drop), x, y, turn in ((big, 1284, 1004, -.12), (mid, 1168, 1052, .3), (low, 1214, 962, -.3), (mid, 1400, 1058, -.35), (low, 1118, 1012, .5)):
        c, q = math.cos(turn), math.sin(turn)
        E = np.array([(x + a * c - b * q, y + a * q + b * c) for a, b in top])
        front = [k for k in range(len(E)) if k == 0 or k >= int(np.argmax(E[:, 0]))]     # the edge towards us, and how thick it is there
        front = E[front[1:] + [0]]
        n = len(front)
        under = front + np.array([drop]) * np.interp(np.arange(n), [0, (n - 1) / 2, n - 1], [.15, 1, .1])[:, None]
        body = np.vstack([E[:int(np.argmax(E[:, 0]))], front[:1], under, front[-1:]])
        p.knock(body)
        if not white:
            _tint(p, body, PALE, .95, (-3, 3))
        for a, b, d, e in zip(front, front[1:], under[1:], under):
            p.facet(np.array([a, b, d, e]), .16 if white else .74, math.atan2(*(b - a)[::-1]), 4, 1.7)
        p.facet(E, .5 if white else .16, turn + .35, 5, 1.9)


p = Plate(2000, 1125, paper=BONE, seed="discovery")
stones = p.tile(0, 0, A / 2000, 1, SAGE)
paper = p.tile(A / 2000, 0, B / 2000, 1, BONE)
blue = p.tile(B / 2000, 0, 1, 1, CYANOTYPE, ink=CHALK)

with p.inside(*stones):
    kinds = "c e c  e c c  c X e  c c e  e c c".split()
    for i, k in enumerate(kinds):
        row, col = divmod(i, 3)
        x, y = 62 + col * 218 + p.r(9), 20 + row * 272 + (col % 2) * 60 + p.r(10)
        lean, size = p.r(-22, 22), p.r(208, 236)
        F = nodule(20 + i, k == "e", wide=p.r(5.6, 6.8), deep=4.6)
        if k == "X":
            p.cut(silhouette(p, nodule(3), x, y, 236, 0, 0, 5, smooth=3)[0], SCARLET, alpha=1)
            continue
        carve(p, F, x, y, size, turn=p.r(-14, 14), nod=p.r(-8, 8), lean=lean, pitch=4.4, w=2, q=Q)
        if k == "e":
            cross(p, x, y, 46)
with p.inside(*paper):
    opened(p, 918, 1, False)
    chips(p, False)
with p.inside(*blue):
    opened(p, 1642, -1, True)
    chips(p, True)
p.save(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).with_suffix(".jpg"))
