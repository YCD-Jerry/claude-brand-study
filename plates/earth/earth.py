"""Earth: flat to the one who stands on it, round to everyone.

Sentence   The ground under our feet is the thin skin of a ball, and everything we know lives on it.
Sheets     1 cyanotype: the globe from outside, Asia and Australia in white line. 2 bone: the same globe cut open, its
           layers to scale, with the living world on the rim. 3 sage: the same skin close up, where it looks flat.
Repeats    the scarlet skin, one thickness everywhere: an arc on sheet 2, the horizon on sheet 3.
           Breaks: one person, cut from the same scarlet paper.
Papers     CYANOTYPE (loud), BONE (quiet), SAGE (middle); one accent, SCARLET.
Cropped    soil and strata by the right and lower edges, the moon's path by the lower edge.

Coastlines, rivers, lakes: Natural Earth, public domain (land.json 1:110m, water.json 1:50m). Layers: inner core .19, outer core .55 of the radius.
"""
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "..", "..", "skill", "specimen-plate", "scripts"))
from plate import *

p = Plate(2000, 1125, paper=BONE, seed="earth-1")
r = p.r
S1, S2 = 667, 1333
CX, CY, R = S1, 622, 418
SKIN = 8
p.tile(0, 0, S1 / 2000, 1, CYANOTYPE, ink=CHALK)
p.tile(S1 / 2000, 0, S2 / 2000, 1, BONE)
p.tile(S2 / 2000, 0, 1, 1, SAGE)


def ribbon(P, w, v=255):
    """A line whose thickness is given point by point: how a burin swells in the shadow."""
    P, w = np.asarray(P, float), np.asarray(w, float)
    N, on, i = normals(P), w > .45, 0
    while i < len(P):
        j = i
        while j < len(P) and on[j]:
            j += 1
        if j - i > 2:
            h = w[i:j, None] / 2
            p._poly(np.vstack([P[i:j] + N[i:j] * h, (P[i:j] - N[i:j] * h)[::-1]]), v)
        i = max(j, i + 1)


def lit(x, y):
    """Light on the ball at picture point x, y: 1 upper left, 0 lower right."""
    a, b = (np.asarray(x) - CX) / R, (np.asarray(y) - CY) / R
    c = np.sqrt(np.clip(1 - a * a - b * b, 0, 1))
    return np.clip(-.5 * a - .5 * b + .7 * c, 0, 1)


# ------------------------------------------------------------------ the sky: moon's path, stars
p.compass(CX, CY, 548, 2.2, dry=.45)
mx, my = CX - 548 * math.cos(.74), CY - 548 * math.sin(.74)
p.knock(ellipse(mx, my, 62, 62))
moon = ellipse(mx, my, 47, 47)
p.engrave(moon, pitch=4, angle=-.8, depth=0, bend=0, lo=.05, cross=1, outline=2.2,
          tone=lambda X, Y: np.clip(.62 - ((X - mx) + (Y - my)) / 62, 0, 1) - .37)
for dx, dy, q in ((-13, 3, 11), (9, -24, 5), (-27, -14, 4), (15, 8, 6), (-6, 27, 5), (-3, -33, 3), (27, -9, 3.5)):
    b = np.linspace(math.radians(150), math.radians(300), 20)           # a bowl is dark on the side the light comes from
    C = np.stack([mx + dx + q * np.cos(b), my + dy + q * .9 * np.sin(b)], 1)
    ribbon(C, .6 + q * .42 * np.sin(np.linspace(0, math.pi, 20)), 0)
for _ in range(64):
    x, y = r(14, S1 - 14), r(14, 1110)
    if math.hypot(x - CX, y - CY) < R + 34 or math.hypot(x - mx, y - my) < 80:
        continue
    q = r(1.2, 3.4)
    p._poly(ellipse(x, y, q, q * r(.8, 1.1), 0, 12))
    if q > 2.95:
        for a in (0, math.pi / 2):
            c, s = math.cos(a + .1) * 13, math.sin(a + .1) * 13
            p.stroke([(x - c, y - s), (x + c, y + s)], 1.8, taper=.9, wob=.2)

# ------------------------------------------------------------------ sheet 1: the globe from outside
LON, LAT = math.radians(148), math.radians(16)


def project(lon, lat):
    lon, lat = np.radians(lon) - LON, np.radians(lat)
    x = np.cos(lat) * np.sin(lon)
    y = math.cos(LAT) * np.sin(lat) - math.sin(LAT) * np.cos(lat) * np.cos(lon)
    z = math.sin(LAT) * np.sin(lat) + math.cos(LAT) * np.cos(lat) * np.cos(lon)
    return x, y, z


p.knock(ellipse(CX, CY, R, R, n=240))
for lat in np.arange(-88, 89, 1.55):                                    # the sea is written in parallels
    lon = np.linspace(-40, 150, 420)
    x, y, z = project(lon, np.full_like(lon, lat + r(.12)))
    k = z > .02
    if k.sum() < 8:
        continue
    X, Y = CX + R * x[k], CY - R * y[k]
    n = len(X)
    t = lit(X, Y) + .10 * p.wave(n, 26) + .05 * p.wave(n, 6)
    ribbon(np.stack([X, Y], 1) + r(.5), np.clip((t - .3) * 3.6, 0, 2.7))
for lon in range(-30, 160, 15):                                         # meridians, by hand
    lat = np.linspace(-80, 80, 200)
    x, y, z = project(np.full_like(lat, lon), lat)
    k = z > .02
    if k.sum() > 20:
        p.stroke(np.stack([CX + R * x[k], CY - R * y[k]], 1), 1.6, taper=0, wob=.4, dry=.25, smooth_path=False)

lands = []
for ring in json.load(open(os.path.join(ROOT, "land.json"))):
    q = np.array(ring, float)
    d = [np.linspace(a, b, max(2, int(np.hypot(*(b - a)) / 1.5) + 1))[:-1] for a, b in zip(q[:-1], q[1:])]
    q = np.vstack(d)
    x, y, z = project(q[:, 0], q[:, 1])
    if (z > 0).sum() < 4:
        continue
    m = np.hypot(x, y)
    f = np.where(z < 0, 1 / np.maximum(m, 1e-6), 1)                     # what lies behind slides onto the rim
    poly = np.stack([CX + R * x * f, CY - R * y * f], 1)
    if poly[:, 0].min() < S1:
        lands.append(poly)
for poly in lands:                                                      # a band of bare water along the coast
    p.d.line([(a * SS, b * SS) for a, b in np.vstack([poly, poly[:2]])], fill=0, width=11 * SS, joint="curve")
for poly in lands:
    p.engrave(poly, pitch=4.6, angle=-.8, depth=0, bend=0, lo=.05, cross=1, outline=2.4,
              tone=lambda X, Y: np.clip(.42 + .75 * lit(X, Y), 0, 1.1) - .37)
water = json.load(open(os.path.join(ROOT, "water.json")))                # rivers and lakes are the bare paper


def visible(line):
    q = np.array(line, float)
    x, y, z = project(q[:, 0], q[:, 1])
    return np.stack([CX + R * x, CY - R * y], 1)[z > .12]


for line in water["rivers"]:
    q = visible(line)
    if len(q) > 3 and np.ptp(q, 0).max() > 9:
        q = catmull(q, 2)
        ribbon(q, 2.5 + .6 * p.wave(len(q), 30), 0)
for line in water["lakes"]:
    q = visible(line)
    if len(q) > 3:
        p._poly(q, 0)
for chain, size in ((((73, 36), (77, 33.5), (81, 30.5), (85, 28.6), (89, 28.2), (93, 28.8), (96, 29)), 11),   # Himalaya
                    (((77, 37), (82, 36.6), (87, 36.6), (92, 36.2), (97, 35.6)), 8),                       # Kunlun
                    (((72, 41.5), (77, 42), (82, 43), (87, 43.6)), 8), (((86, 49.5), (90, 48), (95, 46.5)), 7),    # Tien Shan, Altai
                    (((120, 65), (127, 64), (133, 68), (138, 64)), 7), (((146, -22), (150, -29), (149, -35)), 6)):  # Verkhoyansk, Dividing Range
    q = visible(chain)
    q = catmull(q, 1)
    i = 0
    while i < len(q):
        x, y = q[i] + [r(1), r(1.4)]
        h = size * r(.8, 1.2)
        p._poly([(x - h * .55, y + h * .3), (x, y - h * .62), (x + h * .6, y + h * .3)], 235)
        ribbon(catmull([(x - h * .55, y + h * .3), (x, y - h * .62)], 1), np.full(max(3, len(catmull([(x - h * .55, y + h * .3), (x, y - h * .62)], 1))), 1.3), 0)
        p._poly([(x, y - h * .66), (x + h * .62, y + h * .32), (x + h * .12, y + h * .3)], 0)
        i += int(h * r(1.05, 1.35))
rim = ellipse(CX, CY, R, R, n=360)
p.stroke(np.vstack([rim, rim[:3]]), 2.6, taper=0, wob=.5, smooth_path=False)

# ------------------------------------------------------------------ sheet 2: the same globe cut open


def half(rad, n=160):
    a = np.linspace(-math.pi / 2, math.pi / 2, n)
    return np.stack([CX + rad * np.cos(a), CY + rad * np.sin(a)], 1)


p.knock(np.vstack([half(R + 3), [(S1, CY + R + 3), (S1, CY - R - 3)]]))
IC, OC = .19 * R, .55 * R


def arcs(r0, r1, pitch, base, gain, rough=.5, swing=0):
    rad = r0
    while rad < r1:
        n = int(rad * 1.6) + 30
        a = np.linspace(-math.pi / 2, math.pi / 2, n)
        q = rad + rough * p.wave(n, 24) + swing * np.sin(a * 9 + rad * .05)
        P = np.stack([CX + q * np.cos(a), CY + q * np.sin(a)], 1)
        shade = base + gain * np.sin(a - .1) + .5 * p.wave(n, 30) + .25 * p.wave(n, 6)
        P[:, 0] = np.maximum(P[:, 0], S1)
        ribbon(P, np.clip(shade, 0, pitch * .8))
        rad += pitch * r(.88, 1.12)


arcs(OC + 9, R * .895, 7.2, 1.5, 1.5)                                   # mantle: slow, wide rings
arcs(IC + 6, OC - 5, 5.2, 2.9, .8, swing=3.2)                           # outer core: dense and moving
a = -math.pi / 2                                                        # upper mantle: short radial cuts
while a < math.pi / 2:
    k = .5 + .5 * math.sin(a)
    r0, r1 = R * r(.905, .925), R * r(.955, .98)
    p.stroke([(CX + r0 * math.cos(a), CY + r0 * math.sin(a)), (CX + r1 * math.cos(a + .006), CY + r1 * math.sin(a + .006))],
             1.5 + 1.7 * k, taper=.7, wob=.3)
    a += r(.0105, .0165)
for rad, w in ((IC, 2.6), (OC, 3.4), (R * .9, 2.2)):
    p.stroke(half(rad), w, taper=0, wob=.8, smooth_path=False)
arcs(8, IC - 4, 6, .5, 1.3, rough=.3)
p.stroke(half(R), 2.4, taper=0, wob=.4, smooth_path=False)

# ------------------------------------------------------------------ things that stand on the ground


class Ground:
    """Local coordinates: u along the ground, v upward, whether the ground is an arc or a line."""

    def __init__(self, theta=None, x=0, y=0, k=1.0):
        self.t, self.x, self.y, self.k = theta, x, y, k

    def __call__(self, pts):
        q = np.asarray(pts, float) * self.k
        if self.t is None:
            return np.stack([self.x + q[:, 0], self.y - q[:, 1]], 1)
        a, rad = self.t + q[:, 0] / R, R + SKIN / 2 + q[:, 1]
        return np.stack([CX + rad * np.sin(a), CY - rad * np.cos(a)], 1)


def clump(g, u, v, s, pitch):
    """A ball of leaves: a leafy edge, and rows of leaf inside it that thicken towards the shade."""
    n = int(r(15, 20)) if s * g.k > 40 else int(r(8, 11))
    a = np.linspace(0, 2 * math.pi, n * 8, endpoint=False) + r(1)
    warp = a + .16 * p.wave(len(a), 14)
    q = s * (1 + .13 * np.abs(np.sin(warp * n / 2)) ** .8 + .1 * p.wave(len(a), 22))
    P = g(np.stack([u + q * np.cos(a) * 1.12, v + q * np.sin(a) * .88], 1))
    p.engrave(P, pitch=pitch, angle=.5 + r(.3), depth=.8, lo=.3, outline=max(1.5, min(2.6, s * g.k * .035)))
    e, row = max(3.4 / g.k, s * .085), 0
    z = v + s * .74
    while z > v - s * .74:
        half = math.sqrt(max(0, 1 - ((z - v) / (s * .88)) ** 2)) * s * 1.0
        c = u - half + r(0, e * 2)
        while c < u + half:
            shade = .5 + .42 * (c - u) / s - .5 * (z - v) / s
            if p.R.random() < .22 + .75 * shade:
                t = np.linspace(-.35, math.pi + .2, 9) - r(.3)
                k = e * r(.75, 1.2)
                p.stroke(g(np.stack([c + k * np.cos(t), z + k * .85 * np.sin(t)], 1)), 1.3 + 1.1 * shade, taper=.6, wob=.2,
                         smooth_path=False)
            c += e * r(1.7, 2.9)
        z -= e * 1.55


def tree(g, h, pitch):
    """A broad oak: trunk, limbs, then clumps from the back to the front."""
    p.tube(g([(0, 0), (-.012 * h, .2 * h), (.012 * h, .42 * h), (0, .6 * h)]),
           [.088 * h * g.k, .056 * h * g.k, .047 * h * g.k, .043 * h * g.k, .041 * h * g.k, .037 * h * g.k, .031 * h * g.k,
            .024 * h * g.k], w=max(1.6, .007 * h * g.k))
    for u, v in ((-.22, .56), (.24, .58), (-.1, .7), (.12, .72)):
        p.tube(g([(0, .3 * h), (u * h * .45, .43 * h), (u * h, v * h)]), [.022 * h * g.k, .009 * h * g.k],
               w=max(1.4, .005 * h * g.k))
    for u, v, s in ((-.05, .9, .1), (.1, .87, .115), (-.19, .82, .115), (.24, .79, .11), (-.32, .7, .1), (.37, .67, .1),
                    (.02, .77, .13), (-.38, .57, .085), (.4, .54, .08), (-.2, .66, .12), (.2, .65, .125), (-.27, .53, .085),
                    (.27, .51, .09), (.0, .62, .105)):
        clump(g, u * h + r(.01) * h, v * h, s * h, pitch)


def conifer(g, u, h, pitch=3.6):
    p.tube(g([(u, 0), (u, .25 * h)]), [2.6, 2.2], w=1.4)
    for k in range(4):
        b, w = .14 * h + k * .2 * h, .25 * h * (1 - k * .2)
        p.engrave(g([(u - w, b), (u - w * .45, b + .05 * h), (u, b - .02 * h), (u + w * .5, b + .05 * h), (u + w, b),
                     (u + r(.6), b + .32 * h)]), pitch=pitch, angle=1.2 + (g.t or 0), depth=.6, outline=1.6)


def house(g, u, w, h, pitch=4):
    a = g.t or 0
    p.facet(g([(u + w * .28, h * 1.25), (u + w * .28, h * 1.95), (u + w * .4, h * 1.95), (u + w * .4, h * 1.25)]), .7, a, pitch, 1.6)
    p.facet(g([(u - w / 2, 0), (u - w / 2, h), (u - w * .28, h * 1.7), (u - w * .06, h), (u - w * .06, 0)]), .12, a, pitch, 1.8)
    p.facet(g([(u - w * .06, 0), (u - w * .06, h), (u + w / 2, h), (u + w / 2, 0)]), .42, a, pitch, 1.8)
    p.facet(g([(u - w * .28, h * 1.72), (u - w * .02, h * .94), (u + w * .56, h * .94), (u + w * .34, h * 1.72)]), .72, a + 1.3, pitch, 1.8)
    for x in (.1, .3):
        p._poly(g([(u + w * x, h * .35), (u + w * x, h * .68), (u + w * (x + .1), h * .68), (u + w * (x + .1), h * .35)]))
    p._poly(g([(u - w * .34, 0), (u - w * .34, h * .55), (u - w * .22, h * .55), (u - w * .22, 0)]))


def mountains(g, peaks):
    """A range as old atlases cut it: one skyline, bare lit slopes, close strokes down each shaded one.

    `peaks` is [(u, height, half width), ...], drawn from the farthest to the nearest.
    """
    for u, h, w in peaks:
        x = np.linspace(-1, 1, 61)
        v = h * (1 - np.abs(x)) ** 1.08
        v += h * .06 * p.wave(61, 5) * np.minimum(1, (1 - np.abs(x)) * 5) * np.minimum(1, np.abs(x) * 9)
        v = np.maximum(v, 0)
        side = np.stack([u + x * w, v], 1)
        p.knock(g(side))
        spine = [(u, h), (u + w * .05, h * .82), (u - w * .04, h * .62), (u + w * .1, h * .42), (u + w * .04, h * .2), (u + w * .14, 0)]
        for t in np.arange(.02, .98, 3.7 / w):                          # from the skyline down towards the spine
            q = np.array([u + t * w, np.interp(t, x, v)])
            foot = np.array([u + w * (.02 + t * .62), q[1] * r(.0, .35)])
            c = np.linspace(q, foot, 8)
            lim = np.interp(-c[:, 1], [-n for _, n in spine], [m for m, _ in spine])
            c[:, 0] = np.maximum(c[:, 0], lim)
            p.stroke(g(c), 2.5 - .8 * t, taper=.5, wob=.25, smooth_path=False)
        p.stroke(g(spine), 1.6, taper=.4, wob=.3)
        for t, k in ((.2, .45), (.36, .5), (.52, .5), (.7, .5)):        # a few gullies in the light
            q = np.interp(-t, x, v) * r(.66, .85)
            p.stroke(g([(u - t * w, q), (u - (t + .05) * w, q * (1 - k * .5)), (u - (t + .04) * w, q * (1 - k))]), 1.5, taper=.8, wob=.3)
        p.stroke(g(side[:31]), 1.8, taper=0, wob=.2, smooth_path=False)
        p.stroke(g(side[30:]), 2.7, taper=0, wob=.2, smooth_path=False)


def ship(g, u, s):
    a = g.t or 0
    p.facet(g([(u - s * .52, s * .26), (u - s * .36, s * .02), (u + s * .34, s * .02), (u + s * .56, s * .32), (u + s * .3, s * .22)]),
            .75, a, 3.6, 1.8)
    for m, h in ((-.16, 1.05), (.2, .95)):
        p.stroke(g([(u + s * m, s * .2), (u + s * m, s * h)]), 2.4, taper=0, wob=.2)
        for lo, hi, w in ((.3, .62, .2), (.66, h - .06, .145)):
            q = g([(u + s * (m - w), s * lo), (u + s * (m - w * .8), s * hi), (u + s * (m + w * .8), s * hi),
                   (u + s * (m + w), s * lo), (u + s * m, s * (lo + .05))])
            p.engrave(q, pitch=3.8, angle=a + 1.4, depth=.7, outline=1.7)
    p.stroke(g([(u + s * .5, s * .28), (u + s * .8, s * .46)]), 1.8, wob=.2)
    p.stroke(g([(u + s * .8, s * .46), (u + s * .2, s * .92)]), 1.2, wob=.2)


def waves(g, u0, u1):
    """Three broken rows of swell, flatter than they are long."""
    for row, v in enumerate((3.5, 8.5, 13.5)):
        u = u0 + row * 16 + r(5)
        while u < u1 - row * 16:
            w = r(9, 17)
            t = np.linspace(0, 1, 11)
            p.stroke(g(np.stack([u + w * 2 * t, v + 2.6 * np.sin(t * math.pi * 1.7)], 1)), 2 - .3 * row, taper=.7, wob=.2,
                     smooth_path=False)
            u += 2 * w + r(2, 9)


def grass(g, u0, u1, h=9):
    u = u0
    while u < u1:
        p.stroke(g([(u, 0), (u + r(2), h * .6), (u + r(4), h * r(.7, 1.3))]), 1.5, taper=.8, wob=.2)
        u += r(2.5, 9)


deg = math.radians
for q in (6, 17, 34, 108, 146):
    grass(Ground(deg(q)), -26, 26)
house(Ground(deg(22)), 0, 58, 32)
conifer(Ground(deg(29.5)), 0, 56)
mountains(Ground(deg(50)), [(-4, 74, 74), (52, 56, 60), (-60, 50, 54), (24, 40, 46), (-32, 30, 38), (84, 27, 36)])
waves(Ground(deg(89)), -108, 108)
ship(Ground(deg(88)), 0, 86)
for q, h in ((110, 58), (115.5, 74), (121, 62), (126, 82), (131, 56)):
    conifer(Ground(deg(q)), 0, h * r(.96, 1.04))
house(Ground(deg(141)), 0, 44, 26)
house(Ground(deg(149)), 0, 52, 30)
clump(Ground(deg(158)), 0, 16, 15, 3.6)
clump(Ground(deg(163)), 0, 20, 19, 3.6)
tree(Ground(0), 172, 3.8)                                               # stands on the seam: white half, black half

for x, y, k in ((1190, 170, 1), (1236, 148, .8), (1262, 188, .7), (1216, 214, .55)):      # birds
    p.stroke([(x - 17 * k, y - 7 * k), (x - 8 * k, y - 9 * k), (x, y)], 2.4, taper=.8, wob=.2)
    p.stroke([(x, y), (x + 9 * k, y - 10 * k), (x + 19 * k, y - 6 * k)], 2.4, taper=.8, wob=.2)

# ------------------------------------------------------------------ sheet 3: the same skin, close up
with p.panel(S2, 0, 2000, 1125, SAGE, skew=0, soft=0):
    def edge(y, amp):
        x = np.linspace(S2 - 4, 2004, 90)
        return np.stack([x, y + amp * p.wave(90, 16) + amp * .25 * p.wave(90, 4)], 1)

    E0 = np.array([(S2 - 4, CY), (2004, CY)], float)
    beds = [E0, edge(CY + 74, 7), edge(CY + 196, 13), edge(CY + 318, 10), edge(CY + 430, 16), edge(1160, 0)]
    for i, (tone, ang, pitch) in enumerate(((.62, 1.25, 5), (.26, .06, 6), (.44, -.5, 5.6), (.2, .03, 7), (.7, .75, 5.6))):
        p.engrave(np.vstack([beds[i], beds[i + 1][::-1]]), pitch=pitch, angle=ang, depth=0, bend=0, lo=.05, cross=.8,
                  outline=2.2, tone=lambda X, Y, t=tone: t - .37)
    for _ in range(46):                                                 # stones in the third bed
        x, y, s = r(S2, 2000), CY + 257 + r(40), r(7, 21)
        k = int(r(6, 9))
        P = closed([(x + s * r(.8, 1.15) * math.cos(b), y + s * .72 * r(.8, 1.15) * math.sin(b))
                    for b in np.linspace(0, 2 * math.pi, k, endpoint=False)])
        p.engrave(P, pitch=4, angle=.4 + r(.5), depth=.7, outline=2)

    g = Ground(None, 1700, CY)

    def root(P, a, length, w, depth):
        pts, q = [P], np.array(P, float)
        for _ in range(4):
            a += r(.3)
            a += (math.pi / 2 - a) * .1
            q = q + np.array([math.cos(a), math.sin(a)]) * length / 4
            pts.append(tuple(q))
        kids = []
        if depth:
            for i in (2, 3, 4):
                for s in ((-1, 1) if i == 4 else (self_side := [int(p.R.choice([-1, 1]))])):
                    kids.append((pts[i], a + s * r(.35, .85), length * r(.55, .75), w * (.58 if i > 2 else .5), depth - 1))
        for k in kids:
            root(*k)
        if w > 3.4:
            p.tube(pts, [w, w * .55], w=2)
        else:
            C = catmull(pts, 4)
            p.d.line([(x * SS, y * SS) for x, y in C], fill=0, width=int((w * 2 + 5) * SS), joint="curve")
            ribbon(C, np.linspace(w * 1.7, 1, len(C)))

    for a, ln, w in ((2.75, 190, 13), (.4, 190, 13), (2.2, 210, 15), (.95, 210, 15), (1.57, 240, 17)):
        root((1700 + 14 * math.cos(a), CY + 6), a, ln, w, 2)
    p.knock([(1662, CY - 2), (1738, CY - 2), (1724, CY + 14), (1676, CY + 14)])
    grass(g, -372, 306, 15)
    tree(g, 560, 5)

# ------------------------------------------------------------------ the exact marks
a = np.linspace(-math.pi / 2, math.pi / 2, 400)
arc = lambda rad: np.stack([CX + rad * np.cos(a), CY + rad * np.sin(a)], 1)
p.cut(np.vstack([arc(R + SKIN / 2), arc(R - SKIN / 2)[::-1]]), SCARLET)
p.cut([(S2, CY - SKIN / 2), (2000, CY - SKIN / 2), (2000, CY + SKIN / 2), (S2, CY + SKIN / 2)], SCARLET)

foot = CY - SKIN / 2 + 1                                                  # someone out walking, in a long coat
man = lambda q: np.stack([1432 + np.asarray(q, float)[:, 0] * 1.2, foot - np.asarray(q, float)[:, 1] * 1.2], 1)
coat = [(-3, 52), (4, 51), (8, 44), (9, 34), (13, 17), (4, 15), (-6, 16), (-15, 20), (-10, 34), (-8, 46)]
p.cut(man(closed(coat, 1.5)), SCARLET)
p.cut(man([(3, 20), (10, 20), (14, 3), (19, 2.6), (19, 0), (9.5, 0)]), SCARLET)
p.cut(man([(-9, 20), (-2, 20), (-10, 6), (-9, 0), (-12, 0), (-16, 5)]), SCARLET)
p.cut(man([(3, 46), (8, 45), (15, 34), (21, 33), (21, 30), (12.5, 30)]), SCARLET)     # arm and stick
p.cut(man([(19, 37), (21, 37), (26, 0), (24, 0)]), SCARLET)
p.cut(man([(-1, 50), (4, 50), (4, 57), (-1, 57)]), SCARLET)
p.cut(man(ellipse(2, 59, 5, 6)), SCARLET)
p.cut(man([(-7.5, 61.5), (11, 62.5), (11, 64.5), (6.8, 64.6), (6, 72), (-2.6, 71.4), (-3, 64), (-7.5, 63.5)]), SCARLET)

p.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "earth.png"))
