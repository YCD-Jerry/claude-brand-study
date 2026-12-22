"""nature: leaves, flowers, ferns and sprigs, engraved and coloured by hand, to be laid out one by one like specimens.

    from plate import *; from nature import *
    leaf_of(p, "saw", 700, 800, angle=-70, length=300, color=FOLIAGE[0], seed=3)
    for x, y, a in along(digit(8, 1000, 560, 860), 14): ...          # places on the line of a numeral, with its direction

Every piece covers what lies under it, as a cut-out on a page. The colour is a wash laid on after printing, a little beside the
line. `photogram=True` leaves the plant white, as on a cyanotype: draw it on a dark field with ink=CHALK. The same `seed` is the same
plant, so one drawing can be made twice, once for each side of a seam.
"""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from plate import catmull, ellipse, normals

FOLIAGE = (84, 116, 74), (122, 142, 84), (62, 98, 92), (150, 152, 92), (104, 118, 104), (166, 122, 66)       # greens, one autumn
PETALS = (214, 92, 60), (238, 190, 74), (246, 240, 226), (176, 160, 204), (204, 116, 128)

KINDS = {"lance": (.125, .85, 1.15), "ovate": (.25, .66, .95), "round": (.36, .72, .66), "saw": (.26, .68, .9), "oak": (.3, .84, .62),
         "willow": (.07, .9, .9)}                                                     # half width, where it is widest, fullness


def _tint(p, poly, color, alpha, off=(0, 0)):
    """Lay a colour (or, with None, the bare sheet) on the outline."""
    P = np.asarray(poly, float) + off
    x0, y0 = (int(v) for v in np.maximum(np.floor(P.min(0)) - 4, 0))
    x1, y1 = (int(v) for v in np.minimum(np.ceil(P.max(0)) + 4, (p.w, p.h)))
    if x1 <= x0 or y1 <= y0:
        return
    m = Image.new("L", ((x1 - x0) * 2, (y1 - y0) * 2), 0)
    ImageDraw.Draw(m).polygon([((x - x0) * 2, (y - y0) * 2) for x, y in P], fill=int(255 * alpha))
    m = m.resize((x1 - x0, y1 - y0), Image.BOX).filter(ImageFilter.GaussianBlur(.7))
    p.ground.paste(color if color else p.bare.crop((x0, y0, x1, y1)), (x0, y0, x1, y1), m)


def _clear(p, poly):
    """Nothing under this piece shows through it. The first piece remembers the empty sheet, so lay all fields before it."""
    if not hasattr(p, "bare"):
        p.bare = p.ground.copy()
    p.knock(poly)
    _tint(p, poly, None, 1)


def _spine(x, y, angle, length, bend, n=90):
    """From the stalk to the tip. Degrees: 0 points right, -90 up; `bend` turns the tip further by that much."""
    a = np.radians(angle + bend * np.linspace(-.35, .65, n))
    step = length / (n - 1)
    return np.stack([x + np.r_[0, np.cumsum(np.cos(a[:-1]))] * step, y + np.r_[0, np.cumsum(np.sin(a[:-1]))] * step], 1)


def leaf_of(p, kind, x, y, angle=-90, length=260, color=FOLIAGE[0], bend=18, seed=0, stalk=.16, photogram=False, width=1., on=None):
    """One leaf; x, y is where its stalk was cut. kind: lance, ovate, round, saw, oak, willow. Returns its outline.

    `on` is a line to grow along instead, from stalk to tip: `leaf_on` takes a piece of a numeral.
    """
    R = np.random.default_rng(seed + 7919)
    half, peak, full = KINDS[kind]
    C = _spine(x, y, angle, length * (1 + stalk), bend * R.uniform(.7, 1.2))
    if on is not None:
        C = catmull(np.asarray(on, float)[:: max(1, len(on) // 6)], 3)
        length = len(C) * 3 / (1 + stalk)
    k0 = int(len(C) * stalk / (1 + stalk))
    S, B = C[:k0 + 1], C[k0:]
    n = len(B)
    t, N = np.linspace(0, 1, n), normals(B)

    def edge(side):
        w = half * width * length * np.sin(np.pi * t ** peak) ** full * R.uniform(.92, 1.06)
        if kind == "saw":
            teeth = 13
            w = w * (1 + .16 * ((t * teeth) % 1 - .5) * np.minimum(1, t * 8))
        if kind == "oak":
            w = w * (.56 + .44 * np.abs(np.cos(np.pi * (3.6 * t + .1 + R.uniform(-.05, .05)))) ** .8)
        w = w * (1 + .035 * np.sin(t * R.uniform(9, 14) + R.uniform(0, 6)))
        w[0] = w[-1] = 0
        return w
    W = {s: edge(s) for s in (1, -1)}
    E = {s: B + N * (s * W[s])[:, None] for s in (1, -1)}
    outline = np.vstack([E[1], E[-1][::-1]])
    _clear(p, outline)
    if photogram:
        p.ribbon(S, np.linspace(.03, .02, len(S)) * length ** .8 * 1.6 + 1.4)
        p._poly(outline, 255)
        p.ribbon(B, np.linspace(3.4, .9, n), 60)
    else:
        off = R.uniform(-4, 4, 2) * min(1, length / 200)
        _tint(p, outline, color, .9, off)
        dim = 1 if (N[n // 2] @ (-.6, -.7)) < 0 else -1
        _tint(p, np.vstack([B, E[dim][::-1]]), tuple(int(c * .68) for c in color), .5, off)
        p.ribbon(S, np.linspace(5.5, 3.6, len(S)) * (length / 260) ** .5)
    veins = 9 if kind in ("lance", "willow") else 7
    small = length < 78                                                 # then only its veins are cut
    fine = 1 if small else max(3, int(length / veins / 6.2))
    for s in (1, -1):
        shade = np.clip(.5 - .5 * (N * s) @ np.array([-.6, -.7]) * 1.1, 0, 1)
        for i in range(veins * fine):
            a = (i + .5) / (veins * fine) * .93 + .01
            b = min(a + (.16 if kind != "willow" else .1) * (1 - .4 * a), .995)
            i0, i1 = int(a * (n - 1)), int(b * (n - 1))
            if W[s][i1] < 5 or i1 <= i0:
                continue
            u = np.linspace(0, 1, 22)[:, None]
            m = (B[i0] + B[i1]) / 2 + N[i0] * s * W[s][i1] * .42
            P = (1 - u) ** 2 * B[i0] + 2 * u * (1 - u) * m + u ** 2 * E[s][i1]
            main, u = i % fine == fine // 2, u[:, 0]
            if photogram:
                if main:
                    p.ribbon(P[:-1], np.linspace(1.7, .6, 21), 70)
            elif main:
                p.ribbon(P[:-1], np.linspace(2.5, 1, 21) * (.5 if small else 1))
            else:                                                       # the graver presses where the leaf turns away
                d = shade[i0]
                far = R.uniform(.35, .7) + .45 * d
                w = (.7 + 1.5 * d) * np.clip((far - u) * 4, 0, 1) * (1 - .35 * u) + 1.5 * d * _ease(u, .8, 1)
                p.ribbon(P[:-1], np.where(w < .5, 0, w)[:-1])
    if not photogram:
        p.ribbon(B, np.linspace(4.2, 1.2, n) * (length / 260) ** .4)
        for s in (1, -1):
            d = np.clip(.5 - .5 * (N * s) @ np.array([-.6, -.7]) * 1.2, 0, 1)
            p.ribbon(E[s], (1.5 + 2.1 * d) * (.62 if small else 1))
    return outline


def leaf_on(p, kind, strokes, a, b, **kw):
    """A leaf that lies along strokes[0] between the fractions a and b, tip at b. This is how leaves write a numeral."""
    S = strokes[0] if isinstance(strokes, list) else strokes
    n = len(S) - 1
    Q = S[int(min(a, b) * n):int(max(a, b) * n) + 1]
    return leaf_of(p, kind, 0, 0, on=Q if a < b else Q[::-1], **kw)


def _ease(u, a, b):
    v = np.clip((u - a) / (b - a), 0, 1)
    return v * v * (3 - 2 * v)


def flower(p, x, y, r=110, petals=5, color=PETALS[0], heart=PETALS[1], seed=0, turn=0, photogram=False, slim=1., tilt=.86):
    """A flower seen from above. `slim` below 1 for narrow rays, above 1 for petals that lap over each other."""
    R = np.random.default_rng(seed + 104729)
    lean = R.uniform(0, 3)
    c, s = math.cos(lean), math.sin(lean)
    M = np.array([[c, s], [-s, c]]) @ np.diag([1, tilt]) @ np.array([[c, -s], [s, c]])        # not quite facing us
    put = lambda q: np.asarray(q, float) @ M + (x, y)
    for i in R.permutation(petals):
        a = math.radians(turn) + 2 * math.pi * i / petals + R.uniform(-.09, .09)
        L, h = r * R.uniform(.9, 1.06), min(math.pi / petals * 1.12, .62) * r * .74 * slim
        t = np.linspace(0, 1, 40)
        w = h * np.sin(np.pi * t ** 1.5) ** .62 * (1 + .05 * np.sin(t * 17 + i))
        w[0] = w[-1] = 0
        notch = L * (t - .055 * np.exp(-((t - 1) / .03) ** 2))
        ax, sd = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)])
        side = lambda q: put(notch[:, None] * ax + (q * w)[:, None] * sd)
        out = np.vstack([side(1), side(-1)[::-1]])
        _clear(p, out)
        if photogram:
            p._poly(out, 215)
        else:
            _tint(p, out, color, .92, R.uniform(-3, 3, 2))
        for q in np.linspace(-.86, .86, max(5, int(h / 5))):
            reach = R.uniform(.35, .62) + .22 * (q * sd + .2 * ax) @ np.array([.6, .7])
            P, v = side(q), np.clip((reach - t) * 5, 0, 1) * (1.9 - t)
            p.ribbon(P[3:], np.where(v < .4, 0, v)[3:], 60 if photogram else 255)
        for q in (1, -1):
            d = max(0, float(q * sd @ np.array([.6, .7])))
            p.ribbon(side(q), 0 if photogram else 1.5 + 1.6 * d)
        if photogram:
            p.ribbon(np.vstack([side(1), side(-1)[::-1]]), 2.2, 0)
            p.ribbon(np.vstack([side(.93), side(-.93)[::-1]]), 1, 255)
    e = put(ellipse(0, 0, r * .17, r * .17))
    p.knock(e)
    if photogram:
        p._poly(e, 120)
    else:
        _tint(p, e, heart, 1)
    for j in range(26):                                                               # stamens, each with its head
        a, q = R.uniform(0, 2 * math.pi), r * R.uniform(.13, .33)
        end = put([(q * math.cos(a), q * math.sin(a))])[0]
        p.ribbon(np.linspace(put([(q * .4 * math.cos(a), q * .4 * math.sin(a))])[0], end, 8), 1.1)
        p._poly(ellipse(*end, r * .026, r * .022, 0, 12), 255)


def sprig(p, path, kind="ovate", size=110, every=62, color=FOLIAGE[1], seed=0, berries=0, berry=PETALS[0], photogram=False, w=6, pairs=False, tip=True):
    """A twig along a path, from the cut end to the tip, with leaves on both sides and, if asked for, berries."""
    R = np.random.default_rng(seed + 1299709)
    P = catmull(path, 3)
    n, N = len(P), normals(P)
    p.ribbon(P, np.linspace(w, w * .35, n))
    s, i, k = 1, every // 4, 0
    while i < n - 6:
        f = 1 - .45 * i / n
        d = math.degrees(math.atan2(*(P[min(i + 4, n - 1)] - P[i - 1])[::-1]))
        for q in ((s, -s) if pairs else (s,)):
            leaf_of(p, kind, *P[i], d + q * R.uniform(38, 58), size * f * R.uniform(.86, 1.12), color, -q * 26, seed * 31 + 2 * k + (q > 0), .14, photogram)
        if k < berries:
            c = P[i] - N[i] * s * R.uniform(24, 34)
            p.ribbon(np.linspace(P[i], c, 9), 2)
            e = ellipse(*c, 11, 12, 0, 40)
            _clear(p, e)
            if photogram:
                p._poly(e, 255)
            else:
                _tint(p, e, berry, 1)
                p.engrave(e, pitch=3.4, angle=.6, depth=.7, outline=1.8)
        s, i, k = -s, i + int(every / 3 * R.uniform(.85, 1.15)), k + 1
    if tip:
        d = math.degrees(math.atan2(*(P[-1] - P[-6])[::-1]))
        leaf_of(p, kind, *P[-1], d, size * .62, color, 8, seed * 31 + 999, .06, photogram)


def fern(p, path, size=120, color=FOLIAGE[1], seed=0, photogram=False):
    """A frond along a path: its leaflets grow shorter to a point, and the topmost are not yet open."""
    R = np.random.default_rng(seed + 15485863)
    P = catmull(path, 3)
    n, i, k = len(P), 10, 0
    p.ribbon(P, np.linspace(5, 1.2, n))
    while i < n - 3:
        t = i / n
        d = math.degrees(math.atan2(*(P[min(i + 4, n - 1)] - P[i - 1])[::-1]))
        L = size * (1 - t) ** .8 * min(1, .5 + t * 4) + 8
        for q in (1, -1):
            leaf_of(p, "lance", *P[i], d + q * (68 - 26 * t), L * R.uniform(.92, 1.06), color, -q * 24, seed * 17 + 2 * k + (q > 0), .03, photogram, 1.15)
        i, k = i + max(3, int(8.5 * (1 - .55 * t))), k + 1


# ------------------------------------------------------------ laying them out

DIGITS = {0: [[(.5, 0), (.12, .2), (.06, .5), (.12, .8), (.5, 1), (.88, .8), (.94, .5), (.88, .2), (.5, 0)]],
          1: [[(.22, .2), (.42, .12), (.56, 0)], [(.56, 0), (.56, .5), (.55, 1)]],
          2: [[(.1, .24), (.24, .05), (.54, 0), (.84, .12), (.84, .34), (.6, .58), (.3, .8), (.08, .98)], [(.08, .98), (.5, .97), (.94, .98)]],
          3: [[(.1, .13), (.34, .01), (.66, .02), (.86, .18), (.74, .38), (.44, .47)], [(.44, .47), (.78, .54), (.94, .74), (.8, .93), (.48, 1), (.18, .96), (.04, .84)]],
          4: [[(.68, 0), (.4, .33), (.04, .68)], [(.04, .68), (.5, .68), (.98, .68)], [(.7, .36), (.7, .7), (.69, 1)]],
          5: [[(.84, .02), (.55, .02), (.24, .03)], [(.24, .03), (.2, .2), (.13, .43)], [(.13, .43), (.42, .36), (.74, .42), (.93, .66), (.78, .9), (.46, 1), (.08, .92)]],
          6: [[(.8, .04), (.42, .16), (.13, .48), (.1, .76), (.34, .98), (.68, .97), (.9, .76), (.76, .54), (.46, .48), (.14, .64)]],
          7: [[(.06, .02), (.5, .03), (.94, .02)], [(.94, .02), (.62, .4), (.44, .7), (.36, 1)]],
          8: [[(.5, .46), (.2, .34), (.17, .14), (.5, 0), (.83, .14), (.8, .34), (.5, .46), (.12, .64), (.08, .85), (.5, 1), (.92, .85), (.88, .64), (.5, .46)]],
          9: [[(.88, .4), (.6, .53), (.26, .48), (.09, .28), (.24, .06), (.56, 0), (.84, .12), (.92, .38), (.8, .72), (.44, 1)]]}


def digit(n, x, y, high, wide=.62):
    """The strokes of a numeral, centred on x, y: lists of points to lay things along. One digit; call it twice for a year."""
    return [catmull([(x + (a - .5) * high * wide, y + (b - .5) * high) for a, b in s], 3) for s in DIGITS[n]]


def along(strokes, count):
    """`count` places at equal distances on the strokes: x, y and the direction in degrees."""
    out, L = [], [len(s) for s in strokes]
    for g in (np.arange(count) + .5) / count * sum(L):
        i = 0
        while g >= L[i] and i < len(L) - 1:
            g, i = g - L[i], i + 1
        S, j = strokes[i], int(min(g, L[i] - 2))
        d = S[min(j + 3, L[i] - 1)] - S[max(j - 3, 0)]
        out.append((*S[j], math.degrees(math.atan2(d[1], d[0]))))
    return out
