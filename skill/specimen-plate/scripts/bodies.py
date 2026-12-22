"""bodies: a figure to be measured (`study`), a bird; hands, heads and people on request. Built with carve.Form. All in centimetres, so they fit together.

    carve(p, hand("rest", old=.8), 600, 900, size=700, turn=20)               # origin at the wrist
    carve(p, head(young=1), 500, 500, size=600, nod=12)                       # origin between the eyes
    carve(p, person(look=(0, 15, 0)), 500, 1000, size=900, turn=180)          # origin on the ground, here seen from behind

`young` and `old` run from 0 to 1 and change the build, not only the size. Put bodies together with
`S = Form(1, tall=168); S.limb(a, 0); S.limb(b.moved(M, t, s), 0)` so that they cast shadows on each other.
"""
from __future__ import annotations

import math

import numpy as np

from carve import Form, _melt, around, frame, pose, put, unit
from plate import catmull

rad = math.radians

# For index, middle, ring and little finger the bend at (knuckle, middle joint, end joint), then the spread. For the thumb
# (out, forward, bend, bend), or what it touches: the tip of a finger, "over" the folded ones, "round" the thing it holds.
HANDS = {
    "open": (((4, 7, 5), (3, 7, 5), (5, 9, 6), (8, 11, 8)), (11, 2, -7, -17), (50, 22, 6, 8)),
    "rest": (((16, 26, 14), (22, 32, 16), (28, 36, 18), (32, 34, 18)), (5, 1, -4, -10), (36, 36, 12, 16)),
    "reach": (((2, 14, 8), (22, 34, 18), (34, 44, 24), (38, 44, 24)), (3, 1, -2, -6), (30, 38, 14, 18)),
    "cup": (((34, 34, 18), (36, 36, 18), (36, 38, 20), (34, 38, 20)), (4, 1, -3, -8), (34, 52, 10, 14)),
    "point": (((2, 6, 4), (74, 98, 44), (78, 100, 46), (80, 98, 46)), (2, 1, -1, -3), "over"),
    "pinch": (((48, 44, 22), (32, 36, 20), (22, 30, 16), (14, 26, 14)), (3, 1, -4, -11), "index"),
    "hold": (None, (2, 1, -1, -3), "round"),
}
FINGERS = "index", "middle", "ring", "little"


def hand(shape="open", side="right", young=0., old=0., hold=None, curl=None, spread=None, thumb=None, wrist=(0, 0), arm=12., sleeve=None):
    """A hand, palm to the viewer and fingers up; the origin is the wrist. turn=180 shows its back, turn=90 its edge.

    shape   one of HANDS; `curl`, `spread` and `thumb` replace parts of it
    young   a small child's: short round fingers, dimples for knuckles. Scale it by about .45 beside a grown hand
    old     thick joints, tendons, veins, more creases
    hold    the radius of the thing between the fingers: for "hold" .3 a pencil, 1.2 a broomstick, see `grasp`; for "pinch" 0 a needle
    wrist   (back, out) in degrees: how far the hand is bent back and swayed towards the little finger; below 0 it bends towards
            its palm and its thumb. What moves in the picture is the forearm: the hand itself stays where it is
    arm     length of the forearm that is shown; make it long enough to leave the picture, or fade it
    sleeve  how far from the wrist a linen sleeve begins, with its cuff: 3 worn long, 14 rolled up for work

    points: the finger names and "thumb" (tips), "grip" (the middle of what it holds, or pinches), "palm", "wrist", "knuckle", "heel".
    Set it on something with `put(H, at, up, face, by="grip")`.
    """
    hold = (.9 if shape == "hold" else 0.) if hold is None else hold
    c0, s0, t0 = HANDS[shape]
    curl, spread, thumb = curl or c0, spread or s0, thumb or t0
    H = Form(1.5, tall=19.)
    fat, short = 1 + .24 * young, 1 - .2 * young
    knuckle = [np.array(q) for q in ((2.75, 8.55, 0.), (.72, 8.8, -.15), (-1.3, 8.3, -.1), (-3.02, 7.3, .12))]
    root = [(1.45, 1.4, 0.), (.45, 1.4, -.1), (-.5, 1.4, -.05), (-1.45, 1.4, .05)]
    for a, b, q in zip(root, knuckle, (1.1, 1.12, 1.06, 1.0)):
        H.bone(a, b, 1.25, q * (1 + .1 * young), s0=a[1], l0=a[0], k=1.6, flat=.95)
    H.ball((-.05, 5.2, 0), (3.1, 3.9, 1.1 + .2 * young), s0=5.2, k=1.5)
    H.ball((2.45, 3.6, .95), (1.7, 2.75, 1.4 + .15 * young), axis=(.42, .9, .1), s0=3.6, l0=2.45, k=1.5)       # ball of the thumb
    H.ball((-2.35, 3.7, .6), (1.3, 3.1, 1.3), axis=(-.1, 1, 0), s0=3.7, l0=-2.35, k=1.6)
    H.ball((-.12, 8.6, .35), (3.65, 1.45, .95), s0=8.6, k=1.3)                                               # pads and webs
    H.ball((.1, 5.4, 2.45), (1.45, 2.2, 1.2), axis=(.22, 1, 0), k=1.5, cut=True)                             # the hollow
    bent, thick = around((0, 0, 1), -wrist[1]) @ around((1, 0, 0), wrist[0]), 1.62 * (1 + .1 * young)
    e, below = min(arm, 25.), lambda *q: bent @ np.array(q, float)                                           # the elbow is 25 away
    for x in (1.2, -1.15):                                                                                   # wrist, forearm
        turned = dict(l0=x, k=1.8, side=below(1, 0, 0))
        H.bone((x, 0, -.05), (x, 1.4, -.05), thick, l0=x, k=1.8, flat=.86, frame=False)
        H.bone(below(x * 1.25, -e, 0), (x, 0, -.05), thick + .055 * e, thick, s0=-e, flat=.86, face=below(0, 0, 1), **turned)
        if arm > e:
            H.bone(below(x * 1.25, -arm, 0), below(x * 1.25, -e, 0), thick + .055 * e + .01 * (arm - e), thick + .055 * e, s0=-arm, flat=.86,
                   face=below(0, 0, 1), **turned)
        if arm > 9:                                                                                          # it swells, then thins to the elbow
            H.ball(below(x * 1.15, -min(15.5, arm), .15), (thick * 1.45, 8.5, thick * 1.36), axis=below(0, 1, 0), face=below(0, 0, 1),
                   s0=-min(15.5, arm), **turned)
    for (x, y, z), a in zip(knuckle, root):                                                                  # the back
        if young < .5:                                                                                       # knuckles, tendons
            H.ball((x, y - .1, z - .62), (.78, .95, .62), s0=y - .1, l0=x, k=.7)
            H.bone((x * .97, y - .3, z - .92), (a[0] * .7, a[1] + .4, -1.02), .2 + .12 * old, .16 + .1 * old, s0=y - .3, l0=x,
                   along=(0, 1, 0), k=.75, frame=False)
        else:
            H.ball((x, y - .1, z - 1.6), .42, k=.8, cut=True)
    if old > .2:                                                                                             # veins
        for q in (((-2.4, 6.4), (-1.9, 5.0), (-.9, 3.9), (-.8, 1.6)), ((1.6, 6.6), (1.5, 5.2), (.4, 4.2), (-.9, 3.9)), ((-.3, 6.3), (.3, 5.3), (.4, 4.2))):
            for (x0, y0), (x1, y1) in zip(q[:-1], q[1:]):
                H.bone((x0, y0, -1.12), (x1, y1, -1.12), .17 * old + .06, k=.32, s0=y0, l0=x0, along=(0, 1, 0), frame=False)
    laid, pinched = [], None
    for i, name in enumerate(FINGERS):
        lengths = np.array(((4.35, 2.65, 1.95), (4.75, 3.0, 2.05), (4.4, 2.85, 2.05), (3.45, 2.15, 1.85))[i]) * short
        girth = np.array(((.98, .85, .77, .66), (1., .87, .79, .68), (.95, .83, .75, .65), (.84, .72, .66, .57))[i]) * fat
        a, up = rad(spread[i]), np.array([0, 0, 1.])
        if curl is None:                                                                                     # laid on the thing, segment by segment
            half = [math.degrees(math.atan(q / 2 / (hold + girth[1]))) for q in lengths]
            bends = min(half[0], 88), min(half[0] + half[1], 104), min(half[1] + half[2], 66)
        else:
            bends = curl[i]
        side0, d0 = np.array([math.cos(a), -math.sin(a), 0]), np.array([math.sin(a), math.cos(a), 0])
        bend = np.cumsum([rad(c) for c in bends])
        ds, pads = [math.cos(b) * d0 + math.sin(b) * up for b in bend], [math.cos(b) * up - math.sin(b) * d0 for b in bend]
        F, joints = _digit(knuckle[i], ds, pads, lengths, girth[:3], girth[1:], .97, side0, knuckle[i][1], knuckle[i][0], old)
        H.limb(F, 1.15)
        H.points[name] = joints[-1]
        laid.append((joints, pads, girth))
    grip = np.mean(knuckle, 0) + [0, 0, hold + .9 * fat]
    H.points.update(grip=grip, palm=np.array([0, 5.2, 1.4]), wrist=np.zeros(3), knuckle=knuckle[0], heel=knuckle[3])
    base, ln = np.array([1.95, 1.75, .8]), np.array((4.3, 3.3 * short, 2.6 * short))
    ra, rb = np.array((1.35, 1.04, .94)) * fat, np.array((1.1, .92, .60)) * fat
    look = np.array([-.55, .1, .62])                                                                         # the soft side of the thumb
    if isinstance(thumb, str):
        j, pads, g = laid[FINGERS.index(thumb) if thumb in FINGERS else 1 if shape == "point" else 0]
        bones = [(q[k], q[k + 1], r[k]) for q, _, r in laid for k in range(3) if thumb not in FINGERS or k < 2]
        if thumb in FINGERS:                                                                                 # tip to tip
            goal, look = j[3] - (j[3] - j[2]) * .15 + pads[2] * ((g[3] + rb[2]) * .82 + 2 * hold), -pads[2]
            pinched = j[3] - (j[3] - j[2]) * .15, g[3]
        elif thumb == "round":                                                                               # from the other side
            c, along = grip + unit(knuckle[0] - knuckle[3]) * 2.1, unit(knuckle[0] - knuckle[3])
            end = math.atan2(j[3][2] - c[2], j[3][1] - c[1])
            t = max(end + .75, 1.75) if end > -1 else 1.9
            look, over = -np.array([0, math.cos(t), math.sin(t)]), end > 1.3 or end < -1
            goal = c - look * (hold + rb[2] * .85 + over * g[2] * 1.7)
            bones.append((grip - along * 5, grip + along * 5, hold))
        else:                                                                                                # across the folded fingers
            goal, look = (j[1] + j[2]) / 2 - pads[1] * (g[1] + rb[2]) * .92 + [-.7, 0, 0], pads[1]
        thumb = _solve(goal, base, ln, np.array((ra[0] * .8, ra[1], rb[2])), bones)
    out, fwd = rad(thumb[0]) - np.cumsum([0, rad(thumb[2]), rad(thumb[3])]), rad(thumb[1])
    ds = [np.array([math.sin(o) * math.cos(fwd), math.cos(o) * math.cos(fwd), math.sin(fwd)]) for o in out]
    pads = [unit(look - d * (look @ d)) for d in ds]
    T, joints = _digit(base, ds, pads, ln, ra, rb, 1., None, 1.75, 3.2, old, thumb=True)
    H.limb(T, 1.5)
    H.points["thumb"] = joints[-1]
    if pinched:
        gap = joints[-1] - pinched[0]
        H.points["grip"] = pinched[0] + unit(gap) * (pinched[1] + np.linalg.norm(gap) - rb[2]) / 2
    core = Form(1.5)                                                                                         # the lines of the palm
    core.solids = H.solids
    for pts, w in ((((3.35, 6.75), (1.9, 6.35), (.9, 5.2), (.55, 3.6), (.75, 1.9), (1.15, .9)), 2.2),
                   (((3.3, 6.95), (1.7, 6.6), (0, 5.85), (-1.5, 4.95), (-2.6, 4.0)), 1.8),
                   (((-3.75, 6.35), (-2.3, 6.3), (-.6, 6.75), (.7, 7.45), (1.55, 8.45)), 2.0),
                   (((-2.5, .35), (-1, .12), (.6, .1), (2.3, .4)), 1.6), (((-2.4, -.35), (-1, -.55), (.7, -.55), (2.3, -.3)), 1.3)):
        q = catmull(pts, .3)
        H.mark(core.drape(np.column_stack([q, np.full(len(q), 4.)]), (0, 0, -1)), w)
    if sleeve is not None and arm > sleeve + 3:
        H.limb(_sleeve(bent, sleeve, arm, 1.5 + thick + .055 * min(sleeve, 25.)), 0)
    return H if side == "right" else H.mirrored()


def _sleeve(bent, start, arm, wide):
    """Linen round the forearm: a turned-up cuff, small pleats behind it, then a few long folds."""
    d, u, v = (bent @ np.array(q, float) for q in ((0, -1, 0), (1, 0, 0), (0, 0, 1)))
    S, wide = Form(.45, along=d + .4 * u, side=v, dark=.07, bend=-.35), wide + .35
    S.bone(d * start, d * arm, wide, wide + .045 * (arm - start), flat=.94, face=v, k=.4)
    S.bone(d * (start + .8), d * (start + 2.6), wide + .5, wide + .48, flat=.94, face=v, k=.3, frame=False)
    S.ball(d * (start - 6), (12, 6, 12), axis=d, edge=.35, k=.35, cut=True)                                  # cut straight, and open
    S.ball(d * (start - 1), (wide - .35, 2.6, wide - .5), axis=d, face=v, k=.3, cut=True)

    def folds(x, y, z):
        t = x * d[0] + y * d[1] + z * d[2] - start - 3
        a = np.arctan2(x * v[0] + y * v[1] + z * v[2], x * u[0] + y * u[1] + z * u[2])
        long = np.abs(np.sin(a * 1.5 + t * .2 + .9 * np.sin(t * .17 + a))) ** .7 * np.clip(t / 5, 0, 1)
        pleat = np.abs(np.sin(a * 5 + .5 * np.sin(t * .8))) ** .8 * np.exp(-np.maximum(t, 0) / 4)
        return np.where(t > 0, .6 * long + .3 * pleat, .05 * (1 + np.sin(a * 7 + t)))
    return S.folded(folds, .95)


def _digit(p, ds, pads, lengths, ra, rb, thin, side0, s0, l0, old, thumb=False):
    """One finger: three segments with soft pads, joints, creases and a nail."""
    F, joints, folds = Form(.6 if thumb else .35), [p], []
    t = np.linspace(rad(28), rad(152), 14)
    for j, (d, pad, ln) in enumerate(zip(ds, pads, lengths)):
        side, a, b, q = np.cross(d, pad) if side0 is None else side0, ra[j], rb[j], p + d * lengths[j]
        F.bone(p, q, a * (thin + .05 * old * (j > 0)), b * thin, flat=.92, face=pad, s0=s0, side=side, l0=l0)
        guide = dict(axis=d, face=pad, side=side, l0=l0)
        if j == 2:                                                                                           # the broad end
            F.ball(p + d * ln * .58 + pad * a * .14, (a * (.98 if thumb else .90), ln * .59, a * .78), s0=s0 + ln * .58, **guide)
            nail = [(a * .67 * math.cos(u), ln * (.69 + (.41 if math.sin(u) > 0 else .33) * math.sin(u))) for u in np.linspace(rad(-215), rad(35), 40)]
            folds.append(([p + side * u + d * v - pad * (1 + a) for u, v in nail], pad, 1.5))
        elif not thumb or j:
            F.ball(p + d * ln * .53 + pad * a * .25, (a * .85, ln * .42, a * .8), s0=s0 + ln * .53, **guide)
        if j:
            if old > .2:
                F.ball(p, a * (1 + .1 * old), k=.3, s0=s0, **guide)
            for off in ((-.1, .13) if j == 1 and not thumb else (0,)):                                       # creases inside
                folds.append(([p + d * off + side * a * math.cos(u) + pad * (1 + a) for u in t], -pad, 1.5))
            if j == 2 or not thumb:                                                                          # wrinkles outside
                for off in (-.42, -.16, .1, .36) if j == 1 else (-.2, .05, .28) if thumb else (-.12, .12):
                    wide = (.55 + .1 * old - abs(off) * .4) * a
                    folds.append(([p + d * (off + .1 * abs(math.cos(u))) + side * wide * math.cos(u) - pad * (1 + a) for u in t], pad, 1.2 + .4 * old))
        p, s0 = q, s0 + ln
        joints.append(p)
    for pts, down, w in folds:
        F.mark(F.drape(pts, down), w)
    return F, joints


def _solve(goal, base, lengths, radii, bones):
    """Angles that bring the end of the thumb to `goal` without running through the other fingers."""
    calm, low, high = np.array([30., 45, 20, 24]), np.array([-35., 5, -12, -15]), np.array([75., 92, 75, 85])
    A, B, R = (np.array(q) for q in zip(*bones))
    AB, t = B - A, np.linspace(.15, 1, 5)[:, None]

    def cost(q):
        out, f = np.radians(q[0]) - np.cumsum([0, *np.radians(q[2:])]), math.radians(q[1])
        J = np.vstack([base, base + np.cumsum([n * np.array([math.sin(o) * math.cos(f), math.cos(o) * math.cos(f), math.sin(f)]) for o, n in zip(out, lengths)], 0)])
        P = np.vstack([J[i] * (1 - t) + J[i + 1] * t for i in range(3)])[:, None]
        k = np.clip(((P - A) * AB).sum(2) / (AB * AB).sum(1), 0, 1)[..., None]
        deep = np.maximum(np.repeat(radii, 5)[:, None] + R - .2 - np.linalg.norm(P - A - k * AB, axis=2), 0)
        return ((J[3] - goal) ** 2).sum() + (deep ** 2).sum() * 2 + ((q - calm) ** 2).sum() * 4e-5
    found = []
    for v in (calm, np.array([62., 30, 50, 55]), np.array([10., 70, 10, 30])):
        best, step = cost(v), 16.
        while step > .2:
            better = False
            for d in np.vstack([np.eye(4), -np.eye(4), [[1, 0, 1, 0], [-1, 0, -1, 0], [0, 0, 1, -1], [0, 0, -1, 1]]]):
                q = np.clip(v + step * d, low, high)
                c = cost(q)
                if c < best:
                    v, best, better = q, c, True
            if not better:
                step /= 2
        found.append((best, tuple(v)))
    return min(found)[1]


def grasp(H, at, axis, arm, palm=-1, roll=0., s=1.):
    """A closed hand, `hand("hold", hold=radius / s)`, laid round something thin: a finger, a branch, a rope, a stick. (A pen: `put`.)

    `at` is a point on the middle line of the thing and `axis` its direction. The forearm comes from the direction `arm`, square to
    the thing; let it slant with the hand's `wrist`. palm=-1 shows the back of the hand, 1 the palm. `roll` turns it round the thing.
    `s` scales it: .44 is an infant's beside a grown hand.
    """
    X, arm = unit(axis), np.asarray(arm, float)
    Y = -unit(arm - X * (arm @ X))
    if np.cross(X, Y)[2] * palm < 0:
        X = -X
    M = np.stack([X, Y, np.cross(X, Y)], 1)
    x, z = unit(H.points["knuckle"] - H.points["heel"]), np.array([0, 0, 1.])                                 # the line of the knuckles
    x = unit(x - z * x[2]) * (1 if x[0] > 0 else -1)
    M = around(axis, roll) @ M @ np.stack([x, np.cross(z, x), z])
    return H.moved(M, np.asarray(at, float) - M @ H.points["grip"] * s, s)


def cupped(young=0., old=0., arm=16., close=34.):
    """Two hands held together as a bowl, as their owner sees them: fingers away, thumbs outside. nod=-20 to -50 looks into it.

    points: "bowl" is where water, seed, light or a small animal would lie.
    """
    S, turn = Form(.6, tall=19.), around((0, 1, 0), -close) @ around((0, 0, 1), 7)
    H = hand("cup", young=young, old=old, arm=arm, wrist=(4, 6), curl=((26, 24, 14), (28, 25, 14), (30, 26, 15), (32, 26, 16)),
             spread=(-3, -1, 1, 4), thumb=(34, 30, 4, 6))
    H = H.moved(turn, (-(turn @ np.array([-3.75, 6.5, 0]))[0], 0, 0))                                         # the little fingers touch
    S.limb(H, .5)
    S.limb(H.mirrored(), .5)
    S.points["bowl"] = np.array([0, 7.5, 1.6])
    return S


# ------------------------------------------------------------------ a bird

def bird(wings=0., dark=.12):
    """A small songbird in profile, looking to the right, 14 long; the origin is the middle of its body.

    wings   0 folded, sitting on what is under it; 1 raised, in the air
    points: "eye", "feet"
    """
    B = Form(1.4, tall=9., along=(.9, .43, 0), side=(-.43, .9, 0), dark=dark)
    u = unit((.9, .43, 0))
    B.ball((0, 0, 0), (2.35, 3.7, 2.3), axis=u)
    B.ball((1.5, .2, 0), (2.2, 2.5, 2.1), axis=u, k=1.6)                                                      # breast
    B.ball((3.5, 2.75, 0), (1.72, 1.8, 1.6), axis=u, k=1.3)                                                   # head
    B.bone((4.9, 2.95, 0), (6.35, 2.75, 0), .5, .08, k=.45, along=(1, 0, 0), frame=False)                     # bill
    back, lie = unit((-.93, -.37, 0)), unit((-.25, .64, .72))                                                 # tail: three feathers, a little turned
    fan = np.cross(lie, back)
    T = Form(.35, along=fan, side=back, dark=dark + .1)
    for t in (-.13, .13, 0):
        T.bone(np.array([-2.6, -1.0, 0]) + fan * t * 3, np.array([-2.6, -1.0, 0]) + unit(back + fan * t) * (6.6 - abs(t) * 3), .75, .72, flat=.3, face=lie, frame=t == 0)
    B.limb(T, .8)
    for z in (-1, 1):
        W = Form(.5, along=(-.36, .93, 0), side=(.93, .36, 0), dark=dark + .1)
        if wings > .02:                                                                                       # the hand of the wing, then its feathers
            a = rad(10 + 66 * wings)
            d, n = np.array([.12, math.sin(a), z * math.cos(a)]), 11
            root = np.array([1.5, .9, z * 1.3])
            e = [unit(d * (.12 + 1.15 * (i / (n - 1)) ** 1.3) + np.array([-1, -.12, 0])) for i in range(n)]
            lie = unit(np.cross(e[n // 2], d))
            W = Form(.3, along=np.cross(lie, e[n // 2]), side=e[n // 2], dark=dark + .1)
            for i in range(n):
                q = root + d * 4.4 * (i / (n - 1)) ** .85
                W.bone(q, q + e[i] * (3.9 + 3.6 * math.sin((i + 1) / n * 1.75)), .72, .2, flat=.34, face=lie, frame=i == n - 1)
            W.bone(root, root + d * 4.6, .95, .55, flat=.7, k=.9)
        else:
            W.ball((-.6, .25, z * 1.6), (1.75, 3.6, .9), axis=(.93, .36, 0), face=(0, 0, z), k=.5)
            for i in range(3):
                W.bone((-1.2 - i * .3, .3 - i * .5, z * 1.8), (-6.0 - i * .2, -1.6 - i * .32, z * .8), .6, .22, flat=.6, face=(0, 0, z), k=.5, frame=False)
        B.limb(W, 0)
        B.bone((.2 + z * .3, -1.9, z * .8), (.5 + z * .4, -4.1, z * .9), .2, .13, k=.6, along=(0, 1, 0), frame=False)
        for t in (-.5, .1, .7):
            B.bone((.5 + z * .4, -4.05, z * .9), (.5 + z * .4 + 1.1 * math.cos(t), -4.25, z * .9 + 1.1 * math.sin(t)), .12, .07, k=.1, frame=False)
        eye = np.array([4.0, 3.05, z * 1.42])
        for at, r, d in ((eye, .4, 1.), (eye + [-.12, .16, z * .3], .15, -1.2)):
            E = Form(.05, along=(0, 1, 0), dark=d)
            E.ball(at, r)
            B.limb(E, 0)
    B.points.update(eye=(4.0, 3.05, 1.9), feet=(.5, -4.25, 0))
    return B


# ------------------------------------------------------------------ heads

def head(hair="knot", smile=.35, young=0., old=0., neck=True, dark=None):
    """A calm head, 22 high from chin to crown; the origin lies between the eyes, which are closed. On clothed shoulders: `bust`.

    hair    "knot", "short" or None. dark: its colour, .2 brown, .45 black, .05 grey, below 0 white
    smile   0 still, .35 at peace, 1 glad, below 0 heavy
    young   1 is a child of about two: large skull, low eyes, round cheeks, small nose and chin
    neck    False leaves it off, for a head that is set on a `person`
    """
    F = Form(1.5, tall=22., along=(0, 1, 0))
    B, C, y, o = F.ball, F.bone, young, old
    f = 1 - .2 * y                                                                                     # a child's face is short
    B((0, 3.0 + .55 * y, -1.6), (7.3 + .35 * y, 7.9 + .4 * y, 9.0))
    B((0, -2.4 * f, 1.4 - .3 * y), (5.75 + .45 * y, 8.2 * f, 6.4), k=2.6)
    B((0, 4.8, 3.2 + .45 * y), (5.7, 4.2, 4.5 + .3 * y), k=2)
    for x in (-1, 1):
        C((x * (5.2 - .5 * y), -3.4 * f, -1.0), (x * 1.6, -9.3 * f, 4.9 - .9 * y), 1.5, 1.25, k=2.8 + y)       # jaw
        B((x * 4.0, -1.9 * f, 5.0 - .4 * y), (2.1, 1.6, 1.8 + .15 * o), k=2.4 + y)                             # cheekbone
        B((x * (3.55 + .2 * y), (-4.7 + .1 * y) * f, 4.35 + .15 * y), (2.2 + .25 * y, 2.6, 2.3 - .75 * o + .1 * y), k=2.4 + 1.2 * y)
        B((x * 3.15, .15, 9.0 + .1 * y), (2.1, 1.2, 1.45 + .35 * o - .45 * y), k=1.7, cut=True)                # eye socket
        if y < .6:
            C((x * .9, 2.05, 7.7), (x * 3.3, 2.7, 7.15), .60 + .1 * o, .58 + .12 * o, k=1.3)                   # brow
            C((x * 3.3, 2.7, 7.15), (x * 5.8, 1.6, 4.8), .58 + .1 * o, .38, k=1.3)
    B((0, -9.5 * f, 5.7 - 1.2 * y), (1.7 - .3 * y, 1.35 - .1 * y, 1.45 - .2 * y), k=2)                         # chin
    B((0, -6.15 * f, 6.35 - .55 * y), (2.8, 2.1, 2.05), k=1.8)                                                 # round of the mouth
    ny, nz = -3.15 * f + .1 * y, 9.35 - 1.35 * y + .2 * o
    C((0, 1.6 - .8 * y, 7.35 - .55 * y), (0, ny + .5, nz - .15), .58 - .06 * y, .76 - .1 * y, k=1.1 + .7 * y)  # nose
    B((0, ny, nz), (.92, .78, .92), k=.8)
    F.points.update(nose=(0, ny, nz + .8), mouth=(0, -6.4 * f, 8.6 - .6 * y))
    m = -.6 * y                                                                                                # how far the mouth sits back
    for x in (-1, 1):
        B((x * 1.16, ny - .45, nz - .85), (.68, .60, .92), k=.55)
        B((x * .60, ny - .98, nz - .35), (.32, .24, .46), k=.3, cut=True)
        B((x * 3.1, -.08, 6.1 + .1 * y), (1.85 + .1 * y, 1.42 + .12 * y, 1.55), k=.45)                         # the eye under its lid
        B((x * .82, -5.92 * f, 8.1 + m), (1.2, .43 + .06 * y, .66), axis=(x * .12, 1, 0), k=.45)               # lips
    B((0, -6.95 * f, 7.98 + m), (1.5 - .15 * y, .58, .74), k=.5)
    C((0, ny - 1.4, 8.85 + m * 1.2), (0, -5.5 * f, 8.8 + m), .2, .24, k=.5, cut=True)
    B((0, -8.05 * f, 8.5 + m * 1.2), (1.6, .5, .55), k=1.2, cut=True)
    for x in (-1, 1):                                                                                          # ears
        E = Form(.5, along=(0, 1, 0))
        E.ball((x * 7.2, -.5, -1.2), (.62, 2.6, 1.55), axis=(0, 1, -.15))
        E.ball((x * 6.95, -2.6, -.75), (.55, .85, .75))
        E.ball((x * 7.9, -.2, -1.0), (.45, 1.7, .9), axis=(0, 1, -.15), k=.4, cut=True)
        F.limb(E, .7)
    if neck:
        r, d = 1 - .36 * y, 5.5 * y
        C((0, -4, -3.4), (0, -21 + d, -4.6), 4.0 * r, 4.4 * r, k=2.8)
        for x in (-1, 1):
            C((x * 4.8 * r, -5.2, -3.0), (x * 1.2, -19.3 + d, .8 - 2 * y), .85 * r, .8 * r, k=1.9)
            C((x * 2, -21.3 + d, -4.8), (x * 14.0 * (1 - .3 * y), -24.6 + d, -5.2), 4.2 * (1 - .2 * y), 4.1 * (1 - .2 * y), k=5)

    def drop(pts, w, **kw):
        q = catmull(pts, .25)
        F.mark(F.drape(np.column_stack([q, np.full(len(q), 13.)]), (0, 0, -1)), w, **kw)
    for x in (-1, 1):
        drop([(x * 1.35, -.45), (x * 2.1, -.98), (x * 3.15, -1.22), (x * 4.2, -.92), (x * 5.05, -.25)], 5.4, taper=.9)       # closed lid
        drop([(x * 1.45, .42), (x * 2.3, 1.02), (x * 3.3, 1.18), (x * 4.4, .82), (x * 5.15, .15)], 1.5, taper=.9)
        if y < .6:
            drop([(x * 1.0, ny + .2), (x * 1.72, ny - .02), (x * 1.92, ny - .6), (x * 1.55, ny - 1.1)], 1.7, taper=.8)
        if o > .2:                                                                                             # what a life leaves behind
            drop([(x * 2.0, ny - .4), (x * 3.0, ny - 1.6), (x * 3.35, -6.1), (x * 3.1, -7.4)], 1.4 + 1.2 * o, taper=.8)
            for a in (.5, -.05, -.65):
                drop([(x * 5.3, -.25 + a * .5), (x * 5.9, -.1 + a * 1.1), (x * 6.5, .1 + a * 1.9)], 1.2 + .5 * o, taper=.9)
            drop([(x * 1.7, -1.7), (x * 2.7, -2.25), (x * 3.8, -2.1), (x * 4.6, -1.55)], 1.2 + .5 * o, taper=.9)
            drop([(x * .55, 2.6), (x * .72, 3.1 + .2 * x), (x * .62, 3.6 + .3 * x)], 1.0, taper=.9)
    if o > .2:
        for h, w in ((4.6, 4.3), (5.7, 4.6), (6.7, 3.9)):
            drop([(-w, h - .3), (-w * .5, h + .1), (0, h - .12), (w * .5, h + .12), (w, h - .28)], 1.1 + .6 * o, taper=.9, dry=.2)
    lips = [(-2.45, -6.35 + smile * .8), (-1.5, -6.42), (-.5, -6.34), (0, -6.5), (.5, -6.34), (1.5, -6.42), (2.45, -6.35 + smile * .8)]
    drop([(a * (1 - .2 * y), b * f) for a, b in lips], 2.8 - .3 * y, taper=.5)
    if hair:
        F.limb(_hair(hair, young, old, .2 - .15 * old if dark is None else dark), 0)
    return F


def _hair(kind, young, old, dark):
    """Hair that grows out of the skin along a ragged line and runs to the knot, or the crown, at the back."""
    H, c = Form(.7, dark=dark), np.array([0, 3.0 + .55 * young, -1.6])
    H.ball(c, (7.12 + .35 * young, 7.72 + .4 * young, 8.82))
    K = np.array([0, 8.4, -9.6])
    if kind == "knot":
        r = 1 - .2 * old                                                                                   # it gets thinner with the years
        H.ball(K + [0, .6 * r, -.9 * r], (2.7 * r, 2.4 * r, 2.5 * r), k=.8)
    a, thick = unit(K - c), 1.15 - .3 * young
    e = np.array([1., 0, 0]), np.cross(a, [1., 0, 0]), a

    def turned(x, y, z):
        return (sum(q * float(w) for q, w in zip((x, y - float(c[1]), z - float(c[2])), v)) for v in e)

    def strands(x, y, z):
        u, v, t = turned(x, y, z)
        return np.arctan2(u, v) * 8.5 + .5 * np.sin(t * .5), t

    def grown(x, y, z):
        u, v, _ = turned(x, y, z)
        w = np.arctan2(u, v)
        rag = np.sin(w * 31) * .5 + np.sin(w * 53 + 1) * .3 + np.sin(w * 97 + 2) * .2
        x = np.abs(x)
        face = np.sqrt((x / 6.7) ** 2 + ((y + 2.6) / (9.6 + .3 * young)) ** 2 + ((z - 10.2) / 9.4) ** 2) - 1
        ear = np.sqrt(((x - 7.4) / 2.6) ** 2 + ((y + 1.5) / 3.2) ** 2 + ((z - .1) / 3.1) ** 2) - 1
        d = _melt(_melt(face, ear * .34, .3), (y + 9.6 + .35 * z) / 14, .2) * 7
        d = np.clip(d + rag * .5 * np.clip((y - 1) / 4, .15, 1), 0, 1)
        return thick * d * d * (3 - 2 * d)
    H.flowing(strands)
    return H.folded(grown, thick)


def bust(look=(0, 0, 0), hair="knot", smile=.35, young=0., old=0., coat=.24, dark=None):
    """A head on shoulders in a plain wrapped robe, to be drawn large; the origin lies between the eyes as long as `look` is 0.

    look    (turn, nod, lean) of the head on its neck: nod=25 looks at what the hands hold, lean=12 listens
    Shoulders at (-+15, -24), a child's higher; 46 cm down to the edge, so let the picture crop it. Set size for the head: 22 cm.
    points: "mouth", "nose", "ear left", "ear right" (of the picture), "chest". For hands add `put(...)` in one `Form` with it
    """
    S, M, hinge = Form(1., tall=22.), pose(*look), np.array([0, -9., -4.5])
    H = head(hair, smile, young, old, neck=False, dark=dark)
    H.points.update({"ear left": (-7.6, -.6, -1.1), "ear right": (7.6, -.6, -1.1)})
    H = H.moved(M, hinge - M @ hinge)
    S.limb(H, 0)
    r, up = 1 - .3 * young, 5.5 * young                                                                # a child has hardly any neck
    S.points.update(H.points, chest=(0, up - 34, 8))
    skin = Form(3, along=(0, 1, 0), dark=.03)
    skin.bone(hinge + M @ np.array([0, 4.5, 1.0]), (0, up - 21, -4.4), 4.5 * r, 4.8 * r, k=2.8)        # neck, its two cords, chest
    for x in (-1, 1):
        skin.bone(H.points["ear left" if x < 0 else "ear right"] + np.array([-x * 2.6, -4.6, -1.6]), (x * 1.2, up - 21.5, 1.4), .8 * r, .8 * r, k=1.9)
    skin.bone((0, up - 26, -2.5), (0, up - 50, -2), 10.7, 11.2, flat=.74)
    skin.bone((0, up - 25.5, -4.6), (0, up - 19, -4.4), 8.0, 5.4, k=4)
    S.limb(skin, 0)
    robe, C = Form(1.), Form(3, along=(0, 1, 0), dark=coat, bend=-.8)                                  # the robe
    C.bone((0, -26, -2.5), (0, -50, -2), 11.6, 12.3, flat=.74)
    C.bone((0, -25.5, -4.6), (0, -17.5, -4.8), 8.9, 6.4, k=4)
    for x in (-1, 1):
        C.bone((x * 4, -19, -3.1), (x * 14.5, -23, -2.5), 4.6, 4.8, k=6)
        C.bone((x * 15, -23.5, -2.5), (x * 19.5, -50, -3), 4.9, 4.9, k=3)
    C.folded(*cloth(6, .8, -24, -60, seed=.8))
    hems = []
    for side, way in ((-1, ((168, -12), (120, -13), (88, -15), (60, -18.5), (34, -23.5), (10, -28.5), (0, -30.5))),
                      (1, ((168, -12), (120, -13), (88, -15), (60, -18.5), (34, -23.5), (8, -29.5), (-14, -35), (-34, -41)))):
        t = np.linspace(0, len(way) - 1, 40)
        a, y = (np.interp(t, range(len(way)), [q[i] for q in way]) for i in (0, 1))
        a, y = (np.convolve(np.pad(v, 3, "edge"), np.ones(7) / 7, "valid") for v in (np.radians(a) * side, y))
        d = np.stack([np.sin(a), 0 * a, np.cos(a)], 1)                                                 # from outside, straight in to the cloth
        hems.append(C.drape(np.stack([0 * y, y, 0 * y - 3.5], 1) + d * 26, -d) + d * .25)
    C.bone((0, -31, 7.5), (0, -13, 2.5), .3, 7.4, k=.2, cut=True)                                      # open at the throat
    robe.limb(C, 0)
    for i, q in enumerate(hems):                                                                       # its left side lies over the right
        band, n = Form(.4, along=(0, 1, 0), dark=coat - .1, bend=-.8), 0.
        for a, b in zip(q[:-1], q[1:]):
            n = band.bone(a, b, 1.05, flat=.5 + .1 * i, face=(a + b) / 2 * [1, 0, 1] + [0, 0, 3.5], k=.3, s0=n, frame=False)
        robe.limb(band, 0)
    S.limb(robe.moved(t=(0, up, 0)), 0)
    return S


# ------------------------------------------------------------------ people

def cloth(n=7, deep=2.4, top=112., low=30., drift=.5, seed=0.):
    """Folds for `Form.folded`: they hang from the height `top` and are deepest at `low`, with round ridges and narrow valleys."""
    def fn(x, y, z):
        a = np.arctan2(x, z)
        f = np.clip((top - y) / (top - low), 0, 1) ** .9
        u = np.abs(np.sin(a * n / 2 + drift * np.sin(y / 37 + seed) + seed + .5 * np.sin(a * 2 + seed))) ** .7
        v = np.abs(np.sin(a * n * .85 + seed * 2.1 - y / 90)) ** .8
        return deep * f * (.75 * u + .25 * v)
    return fn, deep


def person(tall=168., young=0., old=0., hair="knot", smile=.35, look=(0, 0, 0), arms=None, hem=30., coat=.12, folds=7, step=0., wide=1.,
           sit=False, seed=0.):
    """Someone standing in a long plain coat, facing the viewer; the origin is on the ground between the feet.

    look    (turn, nod, lean) of the head on its neck
    arms    for the left and the right of the picture (elbow, wrist, palm normal, shape of the hand), or None to let it hang.
            Points are given for a grown person: shoulders at (-+15.5, 135), hips at 90, knees at 48, z towards the viewer
    hem     height of the coat's hem. step: length of the stride. coat: 0 undyed, .12 linen, .4 dark wool
    sit     on a stone 42 high: everything above the hips comes down by 40, so shoulders are at 95; the lap is at (0, 58, 25)
    young   with tall=92 a child of three. seed: other folds
    """
    hh = 22.5 - 4.5 * young                                                                          # height of the head
    b = (tall - hh * 1.02) / 145.5                                                                    # scale of all below it
    w, waist = b * wide * (1 + .1 * young), .9 + .15 * young
    low = 40 if sit else 0
    P = lambda x, y, z=0.: np.array([x * w, y * b, z * w])
    F = Form(4 * b, tall=tall, along=(0, 1, 0), dark=coat)
    F.bone(P(0, 131 - low, -1), P(0, 106 - low, -.5), 11.4 * w, 12.4 * waist * w, flat=.74)
    F.bone(P(0, 106 - low, -.5), P(0, 88 - low), 12.4 * waist * w, 15.8 * w, flat=.8)
    if not sit:
        F.bone(P(0, 88), P(0, hem - 4), 15.8 * w, 20.5 * w, flat=.84)
    F.bone(P(0, 130 - low, -3.4), P(0, 144 - low, -2.6), 8.8 * w, 5.3 * w, k=4 * b)                   # nape and collar
    for x in (-1, 1):
        F.bone(P(x * 4, 140 - low, -1.6), P(x * 14.5, 135.5 - low, -1), 4.6 * w, 4.6 * w, k=6 * b)
        if sit:                                                                                       # lap, knees, and the cloth that hangs from them
            g = dict(along=(0, 1, -1), side=(1, 0, 0), l0=x * 9 * w)
            F.bone(P(x * 7.5, 49, 14), P(x * 9.5, 49, 38), 10 * w, 8.4 * w, k=9 * b, s0=49 * b - 9.9 * w, **g)
            F.bone(P(x * 9.5, 48, 38), P(x * 10.5, hem - 14, 41), 8.4 * w, 10.5 * w, k=9 * b, s0=48.3 * b - 26.9 * w, **g)
            F.ball(P(x * 6, 45.5, -5), (14 * w, 7.5 * b, 16 * w), k=8 * b)                               # the coat, spread on the stone
        elif step:
            F.bone(P(x * 6, 84), P(x * 8, hem - 6, x * step * .8), 9 * w, 10.5 * w, k=7 * b)
    fn, deep = cloth(folds * (1.6 if sit else 1), top=52 if sit else 112., low=8 if sit else 30., seed=seed)
    mid = 26 if sit else 0                                                                            # what the folds hang round
    F.folded(lambda x, y, z: fn(x / w, y / b, z / w - mid) * w, deep * w)
    F.ball(P(0, hem - 40), P(90, 40, 90), edge=.5, k=.6 * b, cut=True)                                # the hem, cut straight
    body = Form(1.5 * b, tall=tall, along=(0, 1, 0))
    body.limb(F, 0)
    if sit:
        stone = Form(2, along=(0, 1, 0), dark=-.05)
        stone.ball(P(0, 19, -4), P(24, 20, 19), edge=2.5)
        body.limb(stone, 0)
    for i, x in enumerate((-1, 1)):
        S = P(x * 15.5, 135.5 - low, -1)
        hang = ((x * 19, 71, 10), (x * 8, 60, 31), (0, -1, .1), "rest") if sit else ((x * 20.5, 109, -3), (x * 21, 85, 4), (-x * .9, 0, -.45), "rest")
        E, W, face, shape = (arms and arms[i]) or hang
        E, W = P(*E), P(*W)
        s, d, l1 = Form(2.2 * b, dark=coat), unit(E - W), np.linalg.norm(E - S)
        s.bone(S, E, 4.9 * w, 4.4 * w, along=S - E, s0=S[1], l0=S[0])                                  # sleeve, its lines go on from the coat
        s.bone(E, W + d * 1.5 * b, 4.4 * w, 4.7 * w, along=d, s0=S[1] - l1, l0=S[0])
        s.ball(W - d * 2.6 * b, (3.7 * w, 4 * b, 3.7 * w), axis=-d, k=.5, cut=True)
        F.limb(s, 3.5 * b)
        if shape:
            H = hand(shape, "right" if x < 0 else "left", young=young, old=old, arm=6)
            H = H.moved(frame(W - E, face), W, b * .98)
            body.limb(H, 0)
            for n, q in H.points.items():
                body.points[("left " if x < 0 else "right ") + n] = q
        foot, G = P(x * 8.5, 0, x * step + (40 if sit else 0)), Form(1.2 * b, along=(0, 1, 0), dark=.45)
        G.bone(P(x * 7.5, hem + 16, x * step * .55 + (40 if sit else 0)), foot + P(0, 9, -2), 5.2 * w, 3.2 * w)
        G.bone(foot + P(0, 4, -4), foot + P(x * 2.4, 3, 11), 3.5 * w, 2.7 * w, face=(0, 1, 0), flat=.85)
        body.limb(G, 0)
    k, M = hh / 22, pose(*look)
    H = head(hair, smile, young, old, neck=False)
    n, r = Form(1, along=(0, 1, 0)), 1 - .2 * young
    n.bone((0, -3, -3.2), (0, -19, -3.4), 3.8 * r, 4.0 * r)
    H.limb(n, 2)
    hinge = np.array([0, -9., -4.5])                                                                 # the head turns on its neck
    body.points["face"] = np.array([0, tall - low * b - 12.2 * k, 1.5 * w])
    body.limb(H.moved(M, body.points["face"] + hinge * k - M @ hinge * k, k), 0)
    return body


# ------------------------------------------------------------------ the measured figure

def study(raised=False, hair="short", old=.2):
    """A standing figure to be measured: arms out level and feet together, or, `raised`, arms and legs opened.

    168 high and 168 across, the origin on the ground. Level, it fits a square 168 wide; raised, a circle of radius 102 round "navel".
    A study of proportion, calm and in linen breeches, not a scene. Print the raised one first and lighter, the level one over it.
    """
    F = Form(4, tall=168., along=(0, 1, 0), dark=.02, bend=0)
    F.bone((0, 131, -.5), (0, 118, .4), 12.6, 13.4, flat=.72)                                          # chest, waist, hips
    F.bone((0, 118, .4), (0, 103, .6), 12.6, 11.2, flat=.74)
    F.bone((0, 102, .4), (0, 92, 0), 11.6, 13.6, flat=.78)
    F.bone((-15.5, 137.5, -1), (15.5, 137.5, -1), 5.2, 5.2)
    F.bone((0, 139, -2.4), (0, 150, -1.6), 6.4, 5.1, k=5)                                              # neck
    for x in (-1, 1):
        F.bone((x * 2.6, 139.3, 4.6), (x * 14, 140.2, 1.6), 1.0, .9, k=1.6)                            # collar bone
    F.ball((0, 102, 9.6), (.8, 1.1, 1.0), k=.8, cut=True)
    F.points["navel"] = (0, 102, 9)
    F.mark(np.array([(0, 127, 11.5), (.2, 119, 11.2), (0, 107, 10.2)]), 1.2, .8)
    H = head(hair, .1, 0., old, neck=False)
    for part in [H] + [f for f, _ in H.limbs]:                                                         # small as it is, straight lines suit it
        for q in part.solids:
            q.bend = 0
    F.limb(H.moved(s=.98, t=(0, 157.2, 1.2)), 0)
    up, out = (rad(26), rad(33)) if raised else (0., rad(1.5))
    L = Form(1.6, tall=168., dark=.02)
    for x in (-1, 1):
        d, o = np.array([x * math.cos(up), math.sin(up), 0.]), np.array([x * 16.2, 138., -1.])
        bend = np.array([0, -.8, 0.])
        e, w = o + d * 27.5 + bend, o + d * 51.
        s = L.bone(o, o + d * 12, 5.1, 4.9, s0=138)                                                            # shoulder, arm, forearm
        s = L.bone(o + d * 12, e, 4.8, 3.8, s0=s)
        s = L.bone(e, e + (w - e) * .35, 3.8, 3.9, s0=s)
        L.bone(e + (w - e) * .35, w, 3.8, 2.5, s0=s, flat=.84)
        h = hand("open", "right" if x > 0 else "left", old=old, arm=1.5, curl=((3, 4, 3),) * 4, spread=(5, 1, -3, -8))
        L.limb(put(h, w, d, (0, 0, 1), by="wrist", s=.93), 1.2)
        g, hip = np.array([x * math.sin(out), -math.cos(out), 0.]), np.array([x * 8.4, 90., 0.])
        knee, foot = hip + g * 41, hip + g * 82
        s = L.bone(hip, hip + g * 18, 8.6, 7.8, s0=90)
        s = L.bone(hip + g * 18, knee, 7.7, 5.4, s0=s)
        L.ball(knee + (0, 0, 2.2), (4, 4.4, 3.8), axis=g, s0=s)
        s = L.bone(knee, knee + g * 13, 5.1, 5.9, s0=s, flat=1.05)
        s = L.bone(knee + g * 13, foot, 5.8, 3.3, s0=s)
        side = np.array([x * (.95 if raised else .42), 0, .55 if raised else 1.])
        toe = foot + (0, -4.4, 1) + unit(side) * 15
        L.bone(foot + (0, -4.2, -2.5), toe, 3.3, 2.1, s0=s, k=3, flat=.8, face=(0, 1, 0))
    F.limb(L, 2.6)
    C = Form(2.5, along=(0, 1, 0), dark=.16, bend=-.6)                                                 # breeches
    C.bone((0, 99, .4), (0, 91, 0), 12.4, 13.6, flat=.8)
    for x in (-1, 1):
        g, hip = np.array([x * math.sin(out), -math.cos(out), 0.]), np.array([x * 8.4, 90., 0.])
        C.bone(hip, hip + g * 34, 9.2, 8.4)
        if raised:                                                                                     # the hem
            C.ball(hip + g * 44, (13, 14, 14), axis=g, edge=.5, cut=True, k=.4)
    if not raised:
        C.ball((0, 45, 0), (40, 15, 30), edge=.5, cut=True, k=.4)
    C.folded(lambda x, y, z: .35 * np.sin(x * .9 + y * .22) * np.clip((101 - y) / 14, 0, 1) + .35, .7)
    F.limb(C, 0)
    return F
