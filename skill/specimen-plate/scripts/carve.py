"""carve: build a body out of simple solids, light it, then cut it in line the way an engraver would.

plate.py draws silhouettes. This module draws bodies: bowls, stones, tools, birds, whatever turns in the light. Ready-made
ones are in bodies.py. A `Form` is modelled in its own units (x right, y up, z towards the viewer), and `carve` prints it:

    from plate import *
    from carve import *
    p = Plate(2000, 1125, paper=BONE, seed="pear")
    F = Form(k=2, tall=12, along=(0, 1, 0))           # k: how softly the solids melt into each other
    F.ball((0, 3.6, 0), 3.8)
    F.ball((0, 8, 0), (2, 3, 2))
    F.bone((0, 10.5, 0), (.6, 13, .2), .22, .3, k=.4)
    carve(p, F, 900, 1000, size=700, turn=30, pitch=6)     # the origin of the form lands on 900, 1000

How it works: rays find the surface, every point gets light, reflected light, occlusion and cast shadow, and the shade is
written in lines that are slices through the body. So they wrap it, swell in the dark, break off in the light, and a
second set crosses them where the first is not enough. Printing takes 2 to 5 seconds for a hand or a head.
"""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from plate import SEPIA, SS, normals

FAR = 1e5
LIGHT = (-.5, -.56, .66)                  # from the upper left, a little in front (picture space: y down, z to the viewer)


# ------------------------------------------------------------------ turning things

def unit(v):
    v = np.asarray(v, float)
    return v / max(np.linalg.norm(v), 1e-9)


def around(axis, deg):
    """Rotation about any axis."""
    x, y, z = unit(axis)
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + s * K + (1 - c) * K @ K


def pose(turn=0, nod=0, lean=0):
    """Degrees. turn: about the upright axis; nod: the top comes towards the viewer; lean: clockwise in the picture."""
    return around((0, 0, 1), -lean) @ around((1, 0, 0), nod) @ around((0, 1, 0), turn)


def frame(up, face=(0, 0, 1)):
    """Rotation that sets a form's y along `up` and turns its front to `face`: how to put a hand on a wrist."""
    u = unit(up)
    f = _off(face, u)
    return np.stack([np.cross(u, f), u, f], 1)


def put(F, at, up=(0, 1, 0), face=(0, 0, 1), by="grip", s=1.):
    """A copy of F with its point called `by` at `at`, its fingers or its head along `up` and its front towards `face`.

    A pinching hand is put on a needle by its "grip", an open one under a bowl by its "palm", a bird on a branch by its "feet".
    """
    M = frame(up, face)
    return F.moved(M, np.asarray(at, float) - M @ np.asarray(F.points[by], float) * s, s)


def _off(v, u):
    """`v` made square to `u`."""
    v = np.asarray(v, float) - u * (np.asarray(v, float) @ u)
    return unit(v) if np.linalg.norm(v) > 1e-2 else unit(np.cross(u, [.3, .8, .52]))


def _back(x, y, z, M, t, k):
    """Picture space back to model units."""
    x, y, z = x - float(t[0]), y - float(t[1]), z - float(t[2])
    return [(x * float(M[0, i]) + y * float(M[1, i]) + z * float(M[2, i])) / k for i in range(3)]


def _melt(a, b, k):
    """The smaller of two distances, rounded off where they are nearly equal."""
    if k <= 0:
        return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k
    return np.minimum(a, b) - h * h * k * .25


# ------------------------------------------------------------------ modelling

class Solid:
    """One cone, egg or block, with the direction in which the engraver's lines are counted along it."""
    __slots__ = "kind c A dims k cut o u v s0 l0 bend num".split()

    def __init__(self, kind, c, A, dims, k, cut, o, u, v, s0, l0, bend):
        self.kind, self.c, self.A, self.dims, self.k, self.cut, self.bend = kind, np.asarray(c, float), np.asarray(A, float), dims, k, cut, bend
        self.o, self.u, self.v, self.s0, self.l0 = np.asarray(o, float), np.asarray(u, float), np.asarray(v, float), s0, l0
        self.num = [float(q) for q in (*self.c, *self.A.ravel(), *dims)]            # plain floats keep the arrays in single precision

    def moved(self, M, t, s):
        d = tuple(q * s for q in self.dims[:3]) + tuple(q * (s if self.kind == "box" else 1) for q in self.dims[3:])
        return Solid(self.kind, M @ self.c * s + t, self.A @ M.T, d, self.k * s, self.cut, M @ self.o * s + t, M @ self.u,
                     M @ self.v, self.s0 * s, self.l0 * s, self.bend)

    def bound(self):
        """Middle and radius of a ball that holds the solid."""
        if self.kind == "cone":
            L, a, b, _ = self.dims
            return self.c + self.A[0] * L / 2, L / 2 + max(a, b)
        return self.c, max(self.dims) if self.kind == "egg" else math.sqrt(sum(h * h for h in self.dims[:3])) + self.dims[3]

    def dist(self, x, y, z):
        cx, cy, cz, a0, a1, a2, b0, b1, b2, c0, c1, c2, a, b, c, *e = self.num
        x, y, z = x - cx, y - cy, z - cz
        p, q, r = a0 * x + a1 * y + a2 * z, b0 * x + b1 * y + b2 * z, c0 * x + c1 * y + c2 * z
        if self.kind == "cone":                                        # length a, end radii b and c, flatness e
            t = np.clip(p / a, 0, 1)
            p = p - t * a
            if e[0] != 1:
                r = r / e[0]
            return (np.sqrt(p * p + q * q + r * r) - b - (c - b) * t) * min(1., e[0])
        if self.kind == "egg":
            p, q, r = p / a, q / b, r / c
            k = np.sqrt(p * p + q * q + r * r)
            p, q, r = p / a, q / b, r / c
            return np.maximum(k * (k - 1) / np.maximum(np.sqrt(p * p + q * q + r * r), 1e-6), -min(a, b, c))      # never deeper than it is thick
        p, q, r = np.abs(p) - a, np.abs(q) - b, np.abs(r) - c
        return (np.sqrt(np.maximum(p, 0) ** 2 + np.maximum(q, 0) ** 2 + np.maximum(r, 0) ** 2)
                + np.minimum(np.maximum(p, np.maximum(q, r)), 0) - e[0])


class Form:
    """A body. Its solids melt into each other; its limbs melt into the body but not into one another."""

    def __init__(self, k=.6, tall=10., along=None, side=(1, 0, 0), dark=0., bend=None):
        """k: how softly the solids melt together. tall: the height that `size` refers to.

        `along` gives all solids one common line direction (the lines are slices square to it), as on a head, a stone or
        a coat; without it the lines are counted along each solid, as on fingers and branches. `dark` is the colour of the
        stuff itself: 0 marble, .2 hair, .45 a black shoe; below 0 it is lighter than its surroundings. `bend` says how far the
        lines bend: below 0 they arch towards the end of a limb and leave no rings on a fingertip (-.5, without `along`), above
        0 they hang like a chain, as on a head or a coat (.34, with it).
        """
        self.k, self.tall, self.along, self.side, self.dark = k, tall, along, side, dark
        self.bend = bend if bend is not None else -.5 if along is None else .34
        self.solids, self.limbs, self.marks, self.bones, self.points = [], [], [], [], {}
        self.flow = self.bump = None

    def bone(self, a, b, ra, rb=None, flat=1., face=(0, 0, 1), k=None, s0=0., side=(1, 0, 0), l0=0., along=None, cut=False, frame=True):
        """A tapering limb from a to b with end radii ra and rb, `flat` times as thick along `face`.

        Returns the line count at its far end; pass it on as `s0` and the lines run on over a joint without a jump.
        `frame=False` keeps it out of the pencil sketch.
        """
        a, b, rb = np.asarray(a, float), np.asarray(b, float), ra if rb is None else rb
        L = max(np.linalg.norm(b - a), 1e-3)
        u = (b - a) / L
        n = _off(face, u)
        self.solids.append(Solid("cone", a, [u, np.cross(n, u), n], (L, ra, rb, flat), self.k if k is None else k, cut, *self._guide(a, u, along, side, s0, l0)))
        if frame and not cut:
            self.bones.append((a, ra, b, rb))
        return s0 + L

    def ball(self, c, r, axis=(0, 1, 0), face=(0, 0, 1), k=None, s0=0., side=(1, 0, 0), l0=0., along=None, cut=False, edge=None):
        """An egg with half sizes r = (across, along `axis`, along `face`). With `edge` it is a block with rounded edges.

        `cut=True` hollows out instead of adding: an eye socket, the inside of a bowl, a straight hem.
        """
        r = (r, r, r) if np.isscalar(r) else tuple(r)
        u = unit(axis)
        n = _off(face, u)
        kind, dims = ("egg", r) if edge is None else ("box", tuple(max(q - edge, .01) for q in r) + (edge,))
        self.solids.append(Solid(kind, c, [np.cross(u, n), u, n], dims, self.k if k is None else k, cut, *self._guide(c, u, along, side, s0, l0)))

    def _guide(self, o, u, along, side, s0, l0):
        if along is None and self.along is not None:
            o, along, side, s0, l0 = (0, 0, 0), self.along, self.side, 0., 0.
        g = u if along is None else unit(along)
        return o, g, _off(side, g), s0, l0, self.bend

    def limb(self, form, k=None):
        """Add another form. k=0 for something that only touches: a second hand, a held bird, a coat."""
        self.limbs.append((form, self.k if k is None else k))
        return form

    def mark(self, pts, w=1.7, taper=.7, **kw):
        """A crease, lash or seam: a line lying on the surface, in model units. See `drape`.

        `w` is its width in pixels on a form drawn at 34 pixels to the unit; it follows the size, and faint ones drop out when small.
        """
        self.marks.append((np.asarray(pts, float), w, taper, kw))

    def drape(self, pts, down):
        """Drop points onto the surface along the direction `down`. For marks that must follow the form."""
        P, down = np.array(pts, float), np.broadcast_to(np.asarray(down, float), np.shape(pts))
        down = down / np.linalg.norm(down, axis=1, keepdims=True)
        for _ in range(60):
            P = P + down * np.clip(self.dist(*P.T), -.5, 4)[:, None] * .9
        return P

    def flowing(self, fn):
        """Lines that follow something else: hair, grain, feathers. fn(x, y, z) -> (count, count across) in model units."""
        self.flow = fn, np.eye(3), np.zeros(3), 1.
        return self

    def folded(self, fn, high):
        """Relief on the own solids: folds in cloth, bark, scales. fn(x, y, z) -> height in model units, never above `high`."""
        self.bump = fn, np.eye(3), np.zeros(3), 1., high
        return self

    def moved(self, M=np.eye(3), t=(0, 0, 0), s=1.):
        """A copy, turned by the rotation M, scaled by s and then shifted by t."""
        t = np.asarray(t, float)
        F = Form(self.k * s, self.tall * s, dark=self.dark)
        if self.flow:
            f, M0, t0, k = self.flow
            F.flow = f, M @ M0, M @ t0 * s + t, k * s
        if self.bump:
            f, M0, t0, k, h = self.bump
            F.bump = f, M @ M0, M @ t0 * s + t, k * s, h * s
        F.solids = [q.moved(M, t, s) for q in self.solids]
        F.limbs = [(f.moved(M, t, s), k * s) for f, k in self.limbs]
        F.marks = [(p @ M.T * s + t, w * s ** .6, *rest) for p, w, *rest in self.marks]
        F.bones = [(M @ a * s + t, ra * s, M @ b * s + t, rb * s) for a, ra, b, rb in self.bones]
        F.points = {n: M @ np.asarray(q, float) * s + t for n, q in self.points.items()}
        return F

    def mirrored(self):
        """The same body with left and right exchanged."""
        return self.moved(np.diag([-1., 1, 1]))

    def every(self, what):
        """All `marks` or `bones` of the form and its limbs; or, for a name, all points called that: every("index")[0]."""
        own = getattr(self, what) if what in ("marks", "bones") else [self.points[what]] if what in self.points else []
        return own + [q for f, _ in self.limbs for q in f.every(what)]

    # ---------------------------------------------------------------- measuring

    def seal(self):
        """Bounding balls, in picture space."""
        self.balls = [q.bound() for q in self.solids]
        B = [b for q, b in zip(self.solids, self.balls) if not q.cut] + [f.seal() for f, _ in self.limbs]
        self.lo, self.hi = np.min([c - r for c, r in B], 0), np.max([c + r for c, r in B], 0)
        self.mid = (self.lo + self.hi) / 2
        self.rad = max(np.linalg.norm(c - self.mid) + r for c, r in B)
        return self.mid, self.rad

    def near(self, x, y, r, sweep=(0., 0.)):
        """The part of the form that matters inside a circle of the picture, or along the path of that circle."""
        def meets(c, R):
            t = np.clip(((c[0] - x) * sweep[0] + (c[1] - y) * sweep[1]) / max(sweep[0] ** 2 + sweep[1] ** 2, 1e-9), 0, 1)
            return math.hypot(x + sweep[0] * t - c[0], y + sweep[1] * t - c[1]) < R + r
        F = Form(self.k, dark=self.dark)
        F.flow, F.bump = self.flow, self.bump
        F.solids = [q for q, (c, R) in zip(self.solids, self.balls) if meets(c, R + q.k * 2.2 + 2)]
        F.limbs = [(g, k) for f, k in self.limbs if meets(f.mid, f.rad + k * 2.2 + 2) for g in [f.near(x, y, r, sweep)] if g.solids or g.limbs]
        return F

    def dist(self, x, y, z):
        """Distance to the surface (negative inside)."""
        D = None
        for q in self.solids:
            d = q.dist(x, y, z)
            if D is None:
                D = d if not q.cut else np.full_like(d, FAR)
            else:
                D = -_melt(-D, d, q.k) if q.cut else _melt(D, d, q.k)
        if D is None:
            D = np.full_like(x, FAR)
        if self.bump:
            D = self._relief(D, x, y, z)
        out = D
        for f, k in self.limbs:
            out = np.minimum(out, _melt(D, f.dist(x, y, z), k))
        return out

    def _relief(self, D, x, y, z):
        fn, M, t, k, high = self.bump
        D, m = D - high, np.flatnonzero(D < high * 3)
        if m.size:
            D[m] += high - fn(*_back(x[m], y[m], z[m], M, t, k)) * k
        return D

    def lines(self, x, y, z, ways, soft):
        """For surface points: weight; a line count for each direction in `ways`, then the darkness of the stuff; distance.

        Solids and melted limbs blend; a limb that only touches (k=0) keeps its own lines to its edge.
        """
        W, S, D = np.zeros(x.shape, np.float32), np.zeros((len(ways) + 1, x.size), np.float32), np.full(x.shape, FAR, np.float32)
        for q in self.solids:
            d = q.dist(x, y, z)
            D = -_melt(-D, d, q.k) if q.cut else _melt(D, d, q.k)
            if q.cut:
                continue
            w = np.exp(-np.maximum(d, 0) / soft)
            f = np.array([0, 0, 1.]) - q.u * q.u[2]                    # the way to the viewer, square to the limb: bends the lines
            f = f / np.linalg.norm(f) if np.linalg.norm(f) > .15 else f * 0
            for i, (a, b, e) in enumerate(ways):
                g = q.u * a + q.v * b + f * (q.bend if e is None else e)
                g0, g1, g2, c = float(g[0]), float(g[1]), float(g[2]), float(q.s0 * a + q.l0 * b - g @ q.o)
                S[i] += w * (g0 * x + g1 * y + g2 * z + c)
            W += w
        if self.bump:
            D = self._relief(D, x, y, z)
        if self.flow:
            fn, M, t, k = self.flow
            u, v = fn(*_back(x, y, z, M, t, k))
            for i, (a, b, _) in enumerate(ways):
                S[i] = W * (a * u + b * v) * k
        S[-1] = W * self.dark
        for f, k in self.limbs:
            w, s, d = f.lines(x, y, z, ways, soft)
            if k > 0:
                W, S, D = W + w, S + s, np.minimum(D, d)
            else:
                m = d < D
                W, S, D = np.where(m, w, W), np.where(m, s, S), np.minimum(D, d)
        return W, S, D


# ------------------------------------------------------------------ looking at it

class View:
    """What is seen of a form through a box of the picture: depth, light and shade for every sample."""

    def __init__(self, F, box, q=1., light=LIGHT, reach=.05, tile=112, shade=True, sharp=9.):
        """`q` samples per pixel, `reach` how far occlusion looks, as a share of the form's height, `sharp` the edge of cast shadows."""
        self.F, self.box, self.q, self.L, self.sharp = F, box, q, unit(light), sharp
        self.W, self.H = max(8, int((box[2] - box[0]) * q)), max(8, int((box[3] - box[1]) * q))
        self.size = float(np.linalg.norm((F.hi - F.lo)[:2]))
        self.reach, self.far = self.size * reach, float(np.linalg.norm(F.hi - F.lo)) * .6
        shape = self.H, self.W
        self.z, self.hit = np.full(shape, -FAR, np.float32), np.zeros(shape, bool)
        self.Lam, self.Rim, self.Sun, self.Occ = (np.zeros(shape, np.float32) for _ in range(4))
        for r in range(0, self.H, tile):                                # tile by tile, each with the few solids that matter there
            for c in range(0, self.W, tile):
                self._tile(r, c, min(r + tile, self.H), min(c + tile, self.W), shade)
        self.i = np.flatnonzero(self.hit)
        self.x = ((self.i % self.W + .5) / q + box[0]).astype(np.float32)
        self.y = ((self.i // self.W + .5) / q + box[1]).astype(np.float32)

    def _tile(self, r0, c0, r1, c1, shade, cell=4, steps=70):
        q, h, w = self.q, r1 - r0, c1 - c0
        at = lambda i, o: ((i + .5) / q + o).astype(np.float32)
        mx, my, mr = (c0 + w / 2) / q + self.box[0], (r0 + h / 2) / q + self.box[1], math.hypot(w, h) / 2 / q
        F = self.F.near(mx, my, mr)
        if not (F.solids or F.limbs):
            return
        top, low = float(self.F.hi[2]) + self.F.k + 2, float(self.F.lo[2]) - 2
        gh, gw = -(-h // cell), -(-w // cell)
        X, Y = (g.ravel() for g in np.meshgrid(at(np.arange(gw) * cell + c0 + cell / 2 - .5, self.box[0]), at(np.arange(gh) * cell + r0 + cell / 2 - .5, self.box[1])))
        cone, Z, seen, live = cell * .8 / q, np.full(X.size, top, np.float32), np.zeros(X.size, bool), np.arange(X.size)
        for _ in range(steps):                                          # first a coarse look with fat rays
            d = F.dist(X[live], Y[live], Z[live])
            near = d < cone
            seen[live[near]] = True
            Z[live] -= np.where(near, 0, d * .92 - cone * .5)
            live = live[~near & (Z[live] > low)]
            if not live.size:
                break
        seen[live] = True
        if not seen.any():
            return
        up = lambda a: np.repeat(np.repeat(a.reshape(gh, gw), cell, 0), cell, 1)[:h, :w].ravel()
        z, live = up(Z) + cone, np.flatnonzero(up(seen))
        X, Y = (g.ravel() for g in np.meshgrid(at(np.arange(c0, c1), self.box[0]), at(np.arange(r0, r1), self.box[1])))
        hit = np.zeros(w * h, bool)
        for _ in range(steps):                                          # then every sample
            d = F.dist(X[live], Y[live], z[live])
            z[live] -= d * .92
            hit[live[d < .12]] = True
            live = live[(d >= .12) & (z[live] > low)]
            if not live.size:
                break
        if live.size:
            hit[live[F.dist(X[live], Y[live], z[live]) < 1.2]] = True
        i, box = np.flatnonzero(hit), (slice(r0, r1), slice(c0, c1))
        if not i.size:
            return
        out = lambda v, fill=0.: _put(w * h, i, v, fill).reshape(h, w)
        self.hit[box], self.z[box] = hit.reshape(h, w), out(z[i], -FAR)
        if not shade:
            return
        x, y, z = X[i], Y[i], z[i]
        n, e = np.zeros((3, i.size), np.float32), .8
        for s in ((1, -1, -1), (-1, -1, 1), (-1, 1, -1), (1, 1, 1)):
            d = F.dist(x + e * s[0], y + e * s[1], z + e * s[2])
            for k in range(3):
                n[k] += s[k] * d
        n /= np.maximum(np.sqrt((n * n).sum(0)), 1e-6)
        L = [float(v) for v in self.L]
        lam = n[0] * L[0] + n[1] * L[1] + n[2] * L[2]
        run = (np.diff(i, prepend=-9) != 1) | (i % w == 0)                # shade is soft: every second sample is enough, and both ends of a run
        k = np.flatnonzero(run | np.append(run[1:], True) | (np.arange(i.size) % 2 == 0))
        X, Y, Z, N = x[k], y[k], z[k], n[:, k]
        F, occ = self.F.near(mx, my, mr + self.reach), np.zeros(k.size, np.float32)
        for j in range(1, 5):
            r = self.reach * j / 4
            occ += np.clip(r - F.dist(X + N[0] * r, Y + N[1] * r, Z + N[2] * r), 0, r) / r * .5 ** (j - 1) * .55
        sun, m = np.ones(k.size, np.float32), np.flatnonzero(lam[k] > .02)
        if m.size:
            F = self.F.near(mx, my, mr, (L[0] * self.far, L[1] * self.far))
            t, X, Y, Z = np.full(m.size, 4., np.float32), X[m] + N[0][m] * 2, Y[m] + N[1][m] * 2, Z[m] + N[2][m] * 2
            live = np.arange(m.size)
            for _ in range(28):
                d = F.dist(X[live] + L[0] * t[live], Y[live] + L[1] * t[live], Z[live] + L[2] * t[live])
                sun[m[live]] = np.minimum(sun[m[live]], np.clip(d * self.sharp / t[live], 0, 1))
                t[live] += np.maximum(d, 3)
                live = live[(d > .3) & (t[live] < self.far)]
                if not live.size:
                    break
        full = np.arange(i.size)
        self.Lam[box], self.Sun[box], self.Occ[box] = out(lam), out(np.interp(full, k, sun)), out(np.clip(np.interp(full, k, occ), 0, 1))
        self.Rim[box] = out(np.clip(-(n[0] * L[0] + n[1] * L[1]) * .9 - .25, 0, 1) * np.clip(1 - n[2], 0, 1))

    def lines(self, ways, soft, tile=112):
        """Line counts at every sample, one row for each direction in `ways`, then the darkness of the stuff."""
        S = np.zeros((len(ways) + 1, self.H, self.W), np.float32)
        for r in range(0, self.H, tile):
            for c in range(0, self.W, tile):
                box = (slice(r, min(r + tile, self.H)), slice(c, min(c + tile, self.W)))
                i = np.flatnonzero(self.hit[box])
                if not i.size:
                    continue
                h, w = self.hit[box].shape
                x = ((i % w + c + .5) / self.q + self.box[0]).astype(np.float32)
                y = ((i // w + r + .5) / self.q + self.box[1]).astype(np.float32)
                F = self.F.near((c + w / 2) / self.q + self.box[0], (r + h / 2) / self.q + self.box[1], math.hypot(w, h) / 2 / self.q + soft * 7)
                W, s, _ = F.lines(x, y, self.z[box].ravel()[i], ways, soft)
                for k in range(len(S)):
                    S[k][box] = _put(w * h, i, s[k] / np.maximum(W, 1e-12), 0.).reshape(h, w)
        return S.reshape(len(S), -1)[:, self.i]

    def tone(self, rim=.35, fill=.1):
        """0 paper .. 1 black. `rim` is light thrown back into the shadow side, which is what makes a form look round."""
        lam, back, sun, occ = (a.ravel()[self.i] for a in (self.Lam, self.Rim, self.Sun, self.Occ))
        return 1 - np.clip(np.clip(lam, 0, 1) * (.18 + .82 * sun) * 1.08 + fill + back * rim, 0, 1) * (1 - .62 * occ)

    def big(self, v, grow=3):
        """Per-sample values enlarged to ink size. They are carried a little over the edge first, so the edge stays clean."""
        a = _put(self.H * self.W, self.i, v, 0.).reshape(self.H, self.W)
        m = self.hit.copy()
        for _ in range(grow):
            for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)):
                t = _slide(m, d, ax, False) & ~m
                a = np.where(t, _slide(a, d, ax, 0), a)
                m |= t
        return self._up(a)

    def _up(self, a, how=Image.BILINEAR):
        x0, y0, x1, y1 = self.box
        return np.asarray(Image.fromarray(a).resize(((x1 - x0) * SS, (y1 - y0) * SS), how))

    def shape(self):
        return self._up((self.hit * 255).astype(np.uint8)) > 127


def _put(n, i, v, fill):
    a = np.full(n, fill, np.float32)
    a[i] = v
    return a


def _slide(a, d, ax, fill):
    """Shift a picture by d samples along an axis without wrapping round."""
    out, n = np.full_like(a, fill), a.shape[ax]
    if abs(d) < n:
        src, dst = [slice(None)] * 2, [slice(None)] * 2
        src[ax], dst[ax] = slice(max(0, -d), n - max(0, d)), slice(max(0, d), n - max(0, -d))
        out[tuple(dst)] = a[tuple(src)]
    return out


# ------------------------------------------------------------------ cutting it

def place(p, F, x, y, size, turn=0, nod=0, lean=0, by=None):
    """The form in picture space, and the box of the plate that holds it (None if it lies outside)."""
    M, at = np.diag([1., -1, 1]) @ pose(turn, nod, lean), np.array([x, y, 0.])
    if by:                                                             # that point lands on x, y instead of the origin
        at[:2] -= (M @ np.asarray(F.every(by)[0], float) * size / F.tall)[:2]
    G = F.moved(M, at, size / F.tall)
    G.seal()
    box = tuple(int(v) for v in (max(0, G.lo[0] - 9), max(0, G.lo[1] - 9), min(p.w, G.hi[0] + 9), min(p.h, G.hi[1] + 9)))
    return G, box if box[2] - box[0] > 4 and box[3] - box[1] > 4 else None


def carve(p, F, x, y, size, turn=0, nod=0, lean=0, pitch=6., light=LIGHT, way=(1, .16, None), across=(1, 1.15, .2), lo=.15, dark=1.,
          cross=.55, w=2.2, dots=True, white=False, finish=None, tone=None, rim=.35, marks=1., sharp=9., q=None, by=None, paper=None):
    """Print a form on plate p: its origin at x, y (pixels), `size` pixels for its full height, turned by `pose`.

    by      a named point of the form, such as "grip" or "index", that lands on x, y instead of its origin
    pitch   distance between lines: 4 to 5 for small figures, 5 to 6 for a hand or head, 7 and more for a giant one
    light   where the light comes from; (-.5, -.5, .85) is kind to faces, (-.4, -.75, .5) rakes over folds and tendons
    white   the lines are the light instead of the shade, for CHALK ink on CYANOTYPE or NIGHT. The shaded half is then only an
            outline, so turn `light` until it falls on what matters
    finish  f(x, y) -> 1 finished .. 0 bare paper; `fade(a, b)` makes one. Put `sketch` under what is left open
    tone    f(x, y, T) -> T, to darken or clear a place by hand (0 paper .. 1 black)
    way, across   the two line directions: (along the form, across it, how far they bend; None: as each `Form` has it).
            cross: the tone at which the second starts, 1 for none
    marks   strength of creases, lashes and seams, 0 for none. sharp: the edge of cast shadows, 9 as by day, 40 as by a candle
    paper   a colour. Ink behind the body is hidden anyway; with this, pencil and tints behind it are too
    q       samples per pixel. .35 is quick, for composing; 1 is for the last print. Left alone it is 820 across the body

    Returns the form in pixels, so that G.every("index")[0] is the tip of the index finger on the plate.
    """
    G, box = place(p, F, x, y, size, turn, nod, lean, by)
    if box and p.window:                                               # nothing is worked out that `inside` would crop
        x0, y0, x1, y1 = (int(v) for v in p.window)
        box = max(box[0], x0 - 9), max(box[1], y0 - 9), min(box[2], x1 + 9), min(box[3], y1 + 9)
    if not box or box[2] - box[0] < 5 or box[3] - box[1] < 5:
        return G
    p.fine = True
    V = View(G, box, q or min(1., 820 / max(box[2] - box[0], box[3] - box[1])), light, sharp=sharp)
    if not V.i.size:
        return G
    S = V.lines((way, across, (0, 1, 0)), V.size * .011)
    T = V.tone(rim)
    T = T + S[-1] * (1 - T * .6)
    if not white:                                                      # the deepest shade stays open: lines, never a black patch
        T = T - np.maximum(T - .6, 0) * .4
    if tone is not None:
        T = tone(V.x, V.y, T)
    T = np.clip(np.clip(1.02 - T, 0, 1) ** 1.25 if white else T, 0, 1)
    T, S1, S2, U, shape = V.big(T), V.big(S[0]), V.big(S[1]), V.big(S[2]), V.shape()
    BH, BW = T.shape
    X, Y = np.meshgrid(np.arange(BW, dtype=np.float32) / SS + box[0], np.arange(BH, dtype=np.float32) / SS + box[1])
    done = None if finish is None else np.clip(finish(X, Y), 0, 1).astype(np.float32)
    warp = (p.field(BW, BH, 150) - .5) * pitch * 1.3
    A, v1, g1 = _cut(p, S1 + warp, T, U, pitch, lo, dark, done)
    ink = A
    if cross < 1:
        B, v2, g2 = _cut(p, S2 - warp, (T - cross) / (1 - cross) * .8, U, pitch * 1.06, .1, dark, done, g1)
        ink = np.maximum(A, B)
    if dots and cross < 1:                                             # a dot in the middle of each white lozenge
        r = np.clip((T - .42) * .5, 0, .17) * (1 if done is None else done) * (T < cross + .12)
        d = np.hypot(v1 - np.round(v1), v2 - np.round(v2))
        ink = np.maximum(ink, np.where(r > .02, np.clip((r - d) * pitch * SS * .5 + .5, 0, 1), 0))
    edge = _contour(V, w, min(V.size * .02, 14.))
    if done is not None:                                               # and the outline runs dry before the shading does
        edge = edge * (done + (p.field(BW, BH, 60) - .5) * .5 > .22) * (done > .03)
    ink = np.maximum(ink * shape, edge)
    body = Image.fromarray(((shape | (edge > .02)) * 255).astype(np.uint8))
    p.hide(body, *box[:2])
    if paper:
        p.ground.paste(paper, box, body.resize((box[2] - box[0], box[3] - box[1]), Image.BOX))
    p.ink.paste(Image.fromarray((ink * 255).astype(np.uint8)), (box[0] * SS, box[1] * SS), body)
    if marks:
        if white:                                                      # a crease is a line without light
            lit, p.ink = p.ink, Image.new("L", p.ink.size, 0)
            p.d = ImageDraw.Draw(p.ink)
        _marks(p, G, V, finish, float(marks))
        if white:
            p.ink = ImageChops.subtract(lit, p.ink)
            p.d = ImageDraw.Draw(p.ink)
    return G


def _cut(p, S, T, U, pitch, lo, dark, done, under=None):
    """Lines at every step of S / pitch, as wide as the tone asks. They stop where they would run along the lines `under` them."""
    gy, gx = np.gradient(S)
    g = np.hypot(gx, gy)
    if under is not None:
        T = T * np.clip(8.5 - 8 * np.abs(gx * under[0] + gy * under[1]) / np.maximum(g * under[2], 1e-9), 0, 1)
    slope, g = (gx, gy, g), g * SS                                     # above 1 the lines crowd: every second one stops
    L = np.clip(np.ceil(np.log2(np.maximum(g, 1e-3) / 1.55)), 0, 4)
    v = S / pitch / 2 ** L
    idx = np.floor(v).astype(np.int32)
    idx -= idx.min()
    m = int(idx.max()) + 1
    jit = p.R.uniform(-.07, .07, m).astype(np.float32)[idx]             # every line has its own weight
    pos = U / (pitch * 8) + p.R.uniform(0, 99, m).astype(np.float32)[idx]
    cell = p.R.uniform(-.1, .1, 4096).astype(np.float32)
    k = np.floor(pos).astype(np.int32)
    f = pos - k
    brk = cell[(k + idx * 31) % 4096] * (1 - f) + cell[(k + 1 + idx * 31) % 4096] * f        # and stops where it likes
    tone = np.clip((T + jit + brk - lo) / (1 - lo), 0, 1) ** .9 * dark
    if done is not None:                                               # each line gives up at its own place
        tone = tone * np.clip((done + jit * 4 + brk * 1.5 - .5) * 5 + .5, 0, 1) * (done > .03)
    far = np.clip(g * 2, .2, 1) * np.clip(g * 14 - .3, 0, 1)           # where they lie far apart they stay thin, and no blot at a pole
    half, aa = tone * .86 * far, 2 * np.maximum(g / 2 ** L, .2) / (pitch * SS)
    return np.where(tone > .03, np.clip((half - np.abs(v - np.floor(v) - .5) * 2) / aa + .5, 0, 1), 0), v, slope


def _contour(V, w, gap):
    """Ink where the surface behind drops away: thin or lost on the lit side, heavy on the other."""
    Z = np.where(V.shape(), V.big(V.z.ravel()[V.i]), np.float32(-FAR))
    edge = np.zeros(Z.shape, np.float32)
    lx, ly = -V.L[0], -V.L[1]
    ll = math.hypot(lx, ly) or 1
    for a in np.linspace(0, 2 * math.pi, 16, endpoint=False):
        c, s = math.cos(a), math.sin(a)
        reach = w * SS * .5 * (1 + .75 * (c * lx + s * ly) / ll)
        for r in (reach, reach * .5):
            front = _slide(_slide(Z, int(round(s * r)), 0, -FAR), int(round(c * r)), 1, -FAR)
            edge[front - Z > gap] = 1
    return edge


def _marks(p, G, V, finish, much=1.):
    """The creases and lashes, wherever they are on the visible side."""
    t = np.linspace(0, 1, 60)
    for P, w, taper, kw in G.every("marks"):
        w *= 34 ** -.6 * much
        if w < .5:
            continue
        C = np.stack([np.interp(t, np.linspace(0, 1, len(P)), P[:, i]) for i in range(3)], 1)
        i, j = ((C[:, 0] - V.box[0]) * V.q).astype(int), ((C[:, 1] - V.box[1]) * V.q).astype(int)
        see = (i >= 0) & (i < V.W) & (j >= 0) & (j < V.H)
        z = V.z[np.clip(j, 0, V.H - 1), np.clip(i, 0, V.W - 1)]
        see &= (C[:, 2] > z - min(V.size * .012, 8.)) & (z > -FAR / 2)
        if finish is not None:
            see &= np.broadcast_to(finish(C[:, 0], C[:, 1]), len(C)) > .3
        for a, b in _runs(see):
            if b - a > 5:
                p.stroke(C[a:b, :2], max(w, .9), taper=taper, wob=.3, smooth_path=False, **kw)


def _runs(on):
    e = np.flatnonzero(np.diff(np.concatenate([[0], on.astype(int), [0]])))
    return list(zip(e[::2], e[1::2]))


# ------------------------------------------------------------------ other hands

def fade(a, b):
    """For `finish`: finished at point a, nothing left at point b."""
    d = float(b[0] - a[0]), float(b[1] - a[1])
    n = d[0] ** 2 + d[1] ** 2
    return lambda x, y: np.clip(1.15 - 1.15 * ((x - float(a[0])) * d[0] + (y - float(a[1])) * d[1]) / n, 0, 1)


def one_line(p, bodies, radius=480, pitch=8.4, light=LIGHT, thin=.15, thick=.85, rim=.4):
    """One or more forms in one single line that is never lifted; all the shade is in its width. After Claude Mellan, 1649.

    bodies: [(form, x, y, size), ...] or (form, x, y, size, turn, nod, lean), from left to right. The line comes in from the left
    edge, winds to the middle of the first one (a head: the tip of the nose) and out again, runs on to the next, and leaves at the
    right edge. Give each a clear disc of `radius` pixels.
    """
    path, tones = [], []
    for i, (F, x, y, size, *turned) in enumerate(bodies):
        G, box = place(p, F, x, y, size, *turned)
        V = View(G, box, min(1., 820 / max(box[2] - box[0], box[3] - box[1])), light)
        T = _put(V.H * V.W, V.i, np.clip(V.tone(rim) + V.lines(((1, 0, 0),), V.size * .011)[-1], 0, 1), 0.).reshape(V.H, V.W)
        T = np.maximum(V._up(T), _contour(V, 2.6, min(V.size * .02, 14.)) * .95)
        lines = Image.new("L", (T.shape[1], T.shape[0]), 0)             # the creases are only a thicker place in the line
        for P, w, *_ in sorted(G.every("marks"), key=lambda m: m[1]):
            w *= 34 ** -.6 / 4
            if w > .2:
                ImageDraw.Draw(lines).line([((a - box[0]) * SS, (b - box[1]) * SS) for a, b in P[:, :2]], fill=int(255 * min(1, .25 + .75 * w)),
                                           width=int(pitch * SS * min(1., .55 + .45 * w)))
        T = np.maximum(T, np.asarray(lines.filter(ImageFilter.GaussianBlur(2)), np.float32) / 255 * .95 * V.shape())
        cx, cy = G.points["nose"][:2] if "nose" in G.points else ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)
        tones.append((box, T, cx, cy))
        s = -1 if i % 2 else 1                                         # in at the top and out below, then the other way round
        n = int(radius ** 2 * math.pi / pitch / 5.2)
        r = np.sqrt(np.linspace(0, 1, n)) * radius
        a = r / pitch * math.pi
        a = -s * (a - a[-1])
        arm = lambda q: np.stack([cx + r * np.cos(a + q), cy + r * np.sin(a + q)], 1)
        path += [arm(-s * math.pi / 2)[::-1], arm(s * math.pi / 2)[1:]]
    first, last = path[0][0], path[-1][-1]
    P = [np.array([[-30, first[1] + p.r(10)], [first[0] * .4, first[1] + p.r(6)]])] + path + [np.array([[(last[0] + p.w) / 2, last[1] + p.r(6)], [p.w + 30, last[1] + p.r(10)]])]
    P = np.vstack([P[0]] + [_joined(u, v) for u, v in zip(P, P[1:])])
    n = len(P)
    P = P + normals(P) * ((p.wave(n, 700) * .22 + p.wave(n, 60) * .05) * pitch)[:, None]
    t = np.zeros(n)
    for box, T, cx, cy in tones:
        i, j = ((P[:, 1] - box[1]) * SS).astype(int), ((P[:, 0] - box[0]) * SS).astype(int)
        on = (i >= 0) & (i < T.shape[0]) & (j >= 0) & (j < T.shape[1]) & (np.hypot(P[:, 0] - cx, P[:, 1] - cy) < radius - pitch * .6)
        t[on] = np.maximum(t[on], T[i[on], j[on]])
    w = np.maximum(pitch * (thin + (thick - thin) * np.clip((t - .08) / .92, 0, 1) ** .9), 1.25) * (1 + .1 * p.wave(n, 25))
    p.ribbon(P, w)
    return P


def _joined(u, v):
    """The points v, reached from the end of u by a smooth piece of line."""
    d = np.hypot(*(v[0] - u[-1]))
    if d < 6:
        return v
    a, b = unit(u[-1] - u[-2]) * d / 3, unit(v[1] - v[0]) * d / 3
    t = np.linspace(0, 1, int(d / 3) + 2)[1:-1, None]
    return np.vstack([(1 - t) ** 3 * u[-1] + 3 * (1 - t) ** 2 * t * (u[-1] + a) + 3 * (1 - t) * t ** 2 * (v[0] - b) + t ** 3 * v[0], v])


def silhouette(p, F, x, y, size, turn=0, nod=0, lean=0, smooth=3, by=None):
    """The outlines of the form as polygons in pixels, the largest first. Give them to `cut`, `crayon`, `torn` or `stroke`."""
    G, box = place(p, F, x, y, size, turn, nod, lean, by)
    if box is None:
        return []
    q = min(1., 700 / max(box[2] - box[0], box[3] - box[1]))
    m = np.pad(View(G, box, q, shade=False).hit, 2)
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))) > 127
    H, W = m.shape
    nxt = {}                                                           # walk along the pixel edges, inside always on the right
    for (r, c), a, b in [(k, a, b) for dr, dc, a, b in ((-1, 0, (0, 0), (0, 1)), (0, 1, (0, 1), (1, 1)), (1, 0, (1, 1), (1, 0)), (0, -1, (1, 0), (0, 0)))
                         for k in np.argwhere(m & ~_slide(_slide(m, -dr, 0, False), -dc, 1, False))]:
        nxt.setdefault((int(r) + a[0], int(c) + a[1]), []).append((int(r) + b[0], int(c) + b[1]))
    out = []
    while nxt:
        s = c = next(iter(nxt))
        path = []
        while c in nxt:
            path.append(c)
            t = nxt[c].pop()
            if not nxt[c]:
                del nxt[c]
            c = t
            if c == s:
                break
        if len(path) > 40:
            P = np.array(path, float)[:, ::-1]
            k = np.exp(-np.arange(-3 * smooth, 3 * smooth + 1) ** 2 / (2. * smooth ** 2))
            pad = np.concatenate([P[-3 * smooth:], P, P[:3 * smooth]])
            P = np.stack([np.convolve(pad[:, i], k / k.sum(), "valid") for i in (0, 1)], 1)
            out.append((P[::3] - 2) / q + box[:2])
    return sorted(out, key=len, reverse=True)


def sketch(p, F, x, y, size, turn=0, nod=0, lean=0, color=SEPIA, alpha=.62, w=1.5, least=6, by=None):
    """The pencil drawing under the engraving: axes that overshoot, circles at the joints, a second try beside the first.

    Draw it before `carve(..., finish=fade(a, b))`, with the same placing, and it shows wherever the work was left open.
    """
    G, _ = place(p, F, x, y, size, turn, nod, lean, by)
    paths = []
    for a, ra, b, rb in G.every("bones"):
        a, b = a[:2], b[:2]
        L = float(np.hypot(*(b - a)))
        if max(ra, rb) < least or L < 4:
            continue
        u = (b - a) / L
        n = np.array([-u[1], u[0]])
        o = p.r(.12, .3) * L
        paths.append([a - u * o + n * p.r(1.5), (a + b) / 2 + n * p.r(2), b + u * p.r(.1, .3) * L + n * p.r(1.5)])
        for s in (-1, 1):
            paths.append([a + n * s * ra * p.r(.96, 1.06) - u * p.r(0, 9), b + n * s * rb * p.r(.96, 1.06) + u * p.r(0, 9)])
        for c, r in ((a, ra), (b, rb)):
            t = p.r(0, 6.3) + np.linspace(0, 2 * math.pi * p.r(1.05, 1.6), 46)
            k = r * (1 + .035 * p.wave(46, 14)) + np.linspace(-1, 1, 46) * p.r(1.8)
            paths.append(np.stack([c[0] + k * np.cos(t), c[1] + k * np.sin(t)], 1))
    p.pencil(paths, w, color, alpha)
    return G
