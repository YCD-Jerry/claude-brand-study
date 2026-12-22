"""Cosmos: whoever looks up at it is already inside it.

Sentence   The one who looks up at the sky is standing in the middle of it.
Sheets     Four, each much smaller than the last, winding inward like the thing they show: 1 night, a spiral galaxy;
           2 bone, the sun and its planets; 3 sky, the earth over the moon's horizon; 4 amber, someone at a telescope.
Repeats    one scarlet disc, the same size on every sheet: here. It breaks on the last one, where it is a person.
Crosses    the outer arm of the galaxy runs from sheet 1 into sheet 4 and becomes the sky over the telescope; a
           comet's tail runs from 2 into 1; the outermost orbit passes through all four.
Papers     NIGHT (loud), BONE and SKY (quiet), AMBER (middle); one accent, SCARLET.

Facts kept: barred spiral, the sun a little over half way out; planets are lit by the sun and a comet's tail points away
from it, so on sheet 2 the light comes from the middle; the earth is lit from the same side as the moon. Sizes
and distances of the planets are not to scale.
Coastlines: Natural Earth, public domain (../earth/land.json).
"""
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, "..", "..", "skill", "specimen-plate", "scripts"))
from plate import *

p = Plate(2000, 1125, paper=NIGHT, seed="cosmos-1")
r = p.r
X1, X2, Y1 = 1236, 1528, 695                                            # the seams
p.tile(0, 0, 1, 1, NIGHT, ink=CHALK)
p.tile(X1 / 2000, 0, 1, Y1 / 1125, BONE)
p.tile(X2 / 2000, Y1 / 1125, 1, 1, SKY)
p.tile(X1 / 2000, Y1 / 1125, X2 / 2000, 1, AMBER)
HERE_R = 14


def ribbon(P, w, v=255):
    """A line whose thickness is given point by point: how a burin swells and lifts."""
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


# ------------------------------------------------------------------ sheet 1: the galaxy
GX, GY, GR = 692, 556, 800
TILT, FLAT, WIND = math.radians(19), .6, 1 / math.tan(math.radians(15.5))


def sky(rad, th):
    x, y = rad * np.cos(th), rad * np.sin(th) * FLAT
    return np.stack([GX + x * math.cos(TILT) - y * math.sin(TILT), GY + x * math.sin(TILT) + y * math.cos(TILT)], -1)


def bright(rad, psi):
    """How much light there is at a radius, on the arm with phase psi. Two great arms, two lesser ones."""
    bump = lambda c, k: np.exp(k * (np.cos(psi - c) - 1))
    arm = bump(0, 9) + bump(math.pi, 9) + .5 * bump(1.75, 14) + .5 * bump(1.75 + math.pi, 14)
    lane = .75 * bump(-.42, 60) + .75 * bump(math.pi - .42, 60)          # dust on the inner edge
    disk = np.clip(1.12 - (rad / GR) ** 1.7, 0, 1) * np.minimum(1, rad / 95)
    return np.clip(disk * (.1 + 1.0 * arm) - lane * .4 * disk, 0, 1.2)


for _ in range(620):                                                    # the far stars
    x, y, q = r(0, X1), r(0, 1125), .55 + p.R.exponential(.55)
    p._poly(ellipse(x, y, min(q, 2.6), min(q, 2.6), 0, 10), int(r(130, 255)))
for x, y, s, rot, f in ((118, 118, 30, .5, .4), (930, 58, 24, -.7, .3), (560, 1078, 34, .2, .55), (166, 1012, 22, -.3, .8),
                        (620, 70, 14, 1.1, .35)):                       # other galaxies, very far away
    p.knock(ellipse(x, y, s, s * f, rot))
    for k in np.arange(.3, 1.01, 5 / s):
        E = np.roll(ellipse(x, y, s * k, s * k * f, rot, 60), int(r(0, 60)), 0)
        p.stroke(E[:int(r(36, 58))], 2.8 - 1.7 * k, taper=.8, wob=.3, smooth_path=False)
    p._poly(ellipse(x, y, s * .2, s * .2 * max(f, .5), rot, 24))

levels = ((22, 58, 0), (22, 135, 1), (44, 250, 1), (88, 470, 1))        # more lines begin as the arms spread
for count, start, odd in levels:
    for k in range(count):
        psi = 2 * math.pi * (k + (.5 if odd else 0)) / count + r(.012)
        rad = np.exp(np.arange(math.log(start), math.log(GR * 1.04), .0085))
        n = len(rad)
        th = psi + WIND * np.log(rad / 100) + .035 * p.wave(n, 60)
        P = sky(rad * (1 + .006 * p.wave(n, 40)), th)
        lit = bright(rad, psi + .22 * p.wave(n, 70)) + .2 * p.wave(n, 9) + .13 * p.wave(n, 28)
        d = np.gradient(P, axis=0)
        squeeze = .62 + .38 * np.abs(math.cos(TILT) * d[:, 1] - math.sin(TILT) * d[:, 0]) / np.hypot(d[:, 0], d[:, 1])
        w = np.clip(lit - .17, 0, 1) * 6.4 * squeeze * np.clip((rad - start) / (start * .22), 0, 1)
        ribbon(P, w)
m = 15000                                                               # and star by star, where a line is too coarse
rad = GR * 1.06 * np.sqrt(p.R.uniform(.004, 1, m))
psi = p.R.uniform(0, 2 * math.pi, m)
pick = p.R.uniform(0, 1, m) < bright(rad, psi) * .8 + .035
pts = sky(rad, psi + WIND * np.log(rad / 100) + p.R.normal(0, .05, m))[pick]
for x, y in pts:
    q = .6 + min(2.4, p.R.exponential(.5))
    p._poly(ellipse(x, y, q, q, 0, 9))
for _ in range(60):                                                     # bright knots along the great arms
    rad = r(150, 700)
    q = 1.8 + min(2.4, p.R.exponential(.8))
    p._poly(ellipse(*sky(rad, p.R.choice([0, math.pi]) + r(.24) + WIND * math.log(rad / 100)), q, q, 0, 16))
bar = lambda a, b: sky(np.hypot(*(e := ellipse(0, 0, a, b, 0, 90)).T), np.arctan2(e[:, 1], e[:, 0]) + .15)
p.knock(bar(112, 47))
for k in np.arange(1, .28, -.085):                                      # the bar and the bulge
    p.stroke(np.vstack([(q := bar(112 * k, 50 * k ** .8)), q[:4]]), 5.4 - 3.1 * k, taper=0, wob=.7, dry=.25 * k, smooth_path=False)
p._poly(bar(40, 27))
p.knock([(X1, 0), (2000, 0), (2000, Y1), (X1, Y1)])                     # sheet 2 lies on top of the galaxy, sheet 4 does not

# ------------------------------------------------------------------ sheet 2: the sun and its planets
SX, SY = 1640, 350
ORB = dict(mercury=100, venus=134, earth=172, mars=212, jupiter=300, saturn=378, uranus=456)
for name, q in ORB.items():
    p.compass(SX, SY, q, 2.3 if q < 440 else 2.0, dry=.12 if q < 440 else .3)
for _ in range(430):                                                    # the small bodies between Mars and Jupiter
    a, q = r(0, 2 * math.pi), 254 + p.R.normal(0, 9)
    s = .7 + min(1.9, p.R.exponential(.5))
    p._poly(ellipse(SX + q * math.cos(a), SY + q * math.sin(a), s, s * .8, r(3), 9))


def at(name, deg):
    a = math.radians(deg)
    return SX + ORB[name] * math.cos(a), SY + ORB[name] * math.sin(a)


def ball(x, y, q, pitch=3.8, gap=5, **kw):
    p.knock(ellipse(x, y, q + gap, q + gap, 0, 60))
    to = np.array([SX - x, SY - y]) * (-1 if x < X1 else 1)              # lit by the sun (chalk writes light, ink shade)
    p.engrave(ellipse(x, y, q, q, 0, 90), light=tuple(to / np.hypot(*to)), pitch=pitch, angle=kw.pop("angle", .35), depth=.95, outline=kw.pop("outline", 2.2), **kw)


for i in range(84):                                                     # the sun: rays by hand, long and short
    a = 2 * math.pi * i / 84 + r(.014)
    q0, q1 = 52 + r(1.5), (86 if i % 4 == 0 else 72 if i % 2 == 0 else 63) + r(4)
    p.stroke([(SX + q0 * math.cos(a), SY + q0 * math.sin(a)), (SX + q1 * math.cos(a + r(.012)), SY + q1 * math.sin(a))],
             2.6 if i % 2 == 0 else 1.7, taper=.9, wob=.25)
p.knock(ellipse(SX, SY, 45, 45))
p.stroke(np.vstack([(E := ellipse(SX, SY, 45, 45, 0, 120)), E[:3]]), 3, taper=0, wob=.4, smooth_path=False)
for q in (40.5, 36, 31, 25.5):                                          # it has no dark side: only a dimmer rim
    a0 = r(3)
    while a0 < 2 * math.pi + 2.6:
        a = np.linspace(a0, a0 + r(.25, .9) * (q / 40) ** 2, 14)
        p.stroke(np.stack([SX + q * np.cos(a), SY + q * np.sin(a)], 1), 2.5 - (40.5 - q) * .08, taper=.7, wob=.2, smooth_path=False)
        a0 = a[-1] + r(.05, .2) + (40.5 - q) * .035
ball(*at("mercury", -28), 7, 3.2)
ball(*at("venus", 118), 11, 3.4)
ball(*at("mars", 249), 10, 3.4)
jx, jy = at("jupiter", -47)
belts = lambda X, Y: .3 * (np.sin((Y - jy + .12 * (X - jx)) / 30 * 8.2) > .25) * (np.abs(Y - jy) < 24)
ball(jx, jy, 31, 3.7, angle=.12, tone=belts)
p._poly(ellipse(jx + 9, jy + 11, 5.5, 3.4, .1, 20))
sx, sy = at("saturn", 152)
p.knock(ellipse(sx, sy, 55, 22, -.35))
ring = lambda a, b: ellipse(sx, sy, a, b, -.35, 120)
for a, b, w in ((50, 15, 2.4), (45.5, 13, 1.5), (42, 11.6, 1.5), (36, 9.4, 2)):
    p.stroke(np.vstack([ring(a, b), ring(a, b)[:3]]), w, taper=0, wob=.25, smooth_path=False)
ball(sx, sy, 22, 3.6, gap=2, angle=-.35)
for a, b, w in ((50, 15, 2.6), (45.5, 13, 1.6), (42, 11.6, 1.6), (36, 9.4, 2)):         # the near half passes in front
    f = ring(a, b)[2:59]
    if a == 50:
        p.knock(np.vstack([f, ring(35, 9)[2:59][::-1]]))
for a, b, w in ((50, 15, 2.6), (45.5, 13, 1.6), (42, 11.6, 1.6), (36, 9.4, 2)):
    p.stroke(ring(a, b)[1:60], w, taper=0, wob=.25, smooth_path=False)
ball(*at("uranus", 176), 10, 3.4)

hx, hy = 1424, 258                                                      # the comet; its tail points away from the sun
away = math.atan2(hy - SY, hx - SX)
for i in range(44):
    f = r(-1, 1)
    a, ln = away + f * .13, (450 - 210 * abs(f)) * r(.5, 1.05)
    s0 = r(8, 70) if i % 3 else r(60, 200)
    t = np.linspace(s0, max(ln, s0 + 40), 26)
    b = a - .00016 * t                                                  # it lags a little behind
    P = np.stack([hx + t * np.cos(b), hy + t * np.sin(b)], 1) + normals(np.stack([np.cos(b), np.sin(b)], 1) * t[:, None]) * f * 9
    ribbon(P, np.linspace(.62, 1, 26) * (2.3 - .9 * abs(f)) * np.linspace(1, .1, 26) ** .6)
p.knock(ellipse(hx, hy, 17, 17))
for q in (15, 10.5):
    a = np.linspace(away + math.pi - 1.75, away + math.pi + 1.75, 40)
    p.stroke(np.stack([hx + q * np.cos(a), hy + q * np.sin(a)], 1), 2.2, taper=.7, wob=.2, smooth_path=False)
p._poly(ellipse(hx, hy, 6, 6, 0, 30))

# ------------------------------------------------------------------ sheet 3: the earth over the moon's horizon
EX, EY, ER = 1778, 846, 98
p.knock(ellipse(EX, EY, ER + 9, ER + 9, 0, 160))
LON, LAT = math.radians(86), math.radians(20)


def project(lon, lat):
    lon, lat = np.radians(lon) - LON, np.radians(lat)
    x = np.cos(lat) * np.sin(lon)
    y = math.cos(LAT) * np.sin(lat) - math.sin(LAT) * np.cos(lat) * np.cos(lon)
    z = math.sin(LAT) * np.sin(lat) + math.cos(LAT) * np.cos(lat) * np.cos(lon)
    c, s = math.cos(.41), math.sin(.41)                                 # the axis leans
    return x * c + y * s, y * c - x * s, z


def shade(X, Y):
    a, b = (X - EX) / ER, (Y - EY) / ER
    return 1 - np.clip(-.52 * a - .52 * b + .68 * np.sqrt(np.clip(1 - a * a - b * b, 0, 1)), 0, 1)


p.engrave(ellipse(EX, EY, ER, ER, 0, 160), pitch=4.2, angle=.41, depth=0, bend=0, lo=.05, cross=.86, outline=0,
          tone=lambda X, Y: np.clip(.3 + .75 * shade(X, Y), 0, 1.05) - .37)
lands = []
for line in json.load(open(os.path.join(ROOT, "..", "earth", "land.json"))):
    q = np.array(line, float)
    q = np.vstack([np.linspace(a, b, max(2, int(np.hypot(*(b - a)) / 2) + 1))[:-1] for a, b in zip(q[:-1], q[1:])])
    x, y, z = project(q[:, 0], q[:, 1])
    if (z > .05).sum() < 5:
        continue
    f = np.where(z < 0, 1 / np.maximum(np.hypot(x, y), 1e-6), 1)
    poly = np.stack([EX + ER * x * f, EY - ER * y * f], 1)
    if np.ptp(poly, 0).max() > 5:
        lands.append(poly)
for poly in lands:
    p.d.line([(a * SS, b * SS) for a, b in np.vstack([poly, poly[:2]])], fill=0, width=5 * SS, joint="curve")
for poly in lands:
    p.engrave(poly, pitch=4, angle=-.8, depth=0, bend=0, lo=.1, cross=1, outline=1.8,
              tone=lambda X, Y: np.clip(1.25 * shade(X, Y) - .42, 0, .85) - .37)
p.outline(np.vstack([(E := ellipse(EX, EY, ER, ER, 0, 200)), E[:2]]), 2.6)

x = np.linspace(X2 - 6, 2006, 120)                                      # the moon's edge, with low mountains on it
hor = 986 + .00042 * (x - 1770) ** 2 - 9 * np.maximum(0, p.wave(120, 7)) - 5 * np.maximum(0, p.wave(120, 3))
moon = np.vstack([np.stack([x, hor], 1), [(2006, 1140), (X2 - 6, 1140)]])


@contextmanager
def inside(x0, y0, x1, y1):
    """Ink drawn here stays inside the box: a drawing cropped exactly at its seam."""
    keep = p.ink.copy()
    yield
    box = tuple(int(v * SS) for v in (x0, y0, x1, y1))
    keep.paste(p.ink.crop(box), box[:2])
    p.ink.paste(keep)


def crater(cx, cy, q, f):
    """A ring wall seen aslant: the wall nearest the light is dark inside, the far one catches it."""
    rim = ellipse(cx, cy, q, q * f, 0, 90)
    a = np.linspace(0, 2 * math.pi, 90, endpoint=False)
    wall = 1 + .035 * p.wave(90, 5)
    rim = np.stack([cx + q * wall * np.cos(a), cy + q * f * wall * np.sin(a)], 1)
    p.knock(np.stack([cx + q * 1.13 * np.cos(a), cy + q * f * 1.16 * np.sin(a)], 1))
    n = int(q * 1.5) + 8
    for i in range(n):                                                  # the far slope outside, at the lower right
        b = -.35 + 2.3 * (i + r(.4)) / n
        c, d = math.cos(b), math.sin(b) * f
        e = 1.13 + .16 * math.sin((b + .35) / 2.3 * math.pi) * r(.6, 1.2)
        p.stroke([(cx + q * 1.03 * c, cy + q * 1.03 * d), (cx + q * e * c, cy + q * e * d)], 1.9, taper=.8, wob=.2)
    for i in range(int(q * 1.3) + 6):                                   # shadow inside, falling from the upper left
        b = math.pi * (.86 + .92 * (i + r(.4)) / (int(q * 1.3) + 6))
        k = max(0, math.sin((b / math.pi - .86) / .92 * math.pi)) ** .7
        c, d = math.cos(b), math.sin(b) * f
        p.stroke([(cx + q * .98 * c, cy + q * .98 * d), (cx + q * (.98 - .5 * k) * c + q * .05, cy + q * (.98 - .5 * k) * d + 1)],
                 3.0, taper=.45, wob=.2)
    p.outline(np.vstack([rim, rim[:2]]), 2.2)
    if q > 34:                                                          # the little hill in the middle
        u = q * .27
        p.facet([(cx - u, cy + u * .34), (cx - u * .3, cy - u * .3), (cx, cy - u * .85), (cx + u * .12, cy + u * .4)], .08, 1, 4, 1.7)
        p.facet([(cx, cy - u * .85), (cx + u * .5, cy - u * .12), (cx + u * 1.05, cy + u * .3), (cx + u * .12, cy + u * .4)], .8, 1.1, 3.6, 1.7)


with inside(X2, Y1, 2000, 1125):
    p.engrave(moon, pitch=5.4, angle=.02, depth=0, bend=0, lo=.05, cross=1, outline=0,
              tone=lambda X, Y: np.clip(.2 + .3 * (X - X2) / 472 + .12 * np.sin(X / 47 + Y / 21), 0, .7) - .37)
    p.outline(moon[:120], 3, wob=.2)
    for i in range(0, 117, 3):                                          # shaded side of the hills on the skyline
        if hor[min(i + 3, 119)] - hor[i] > 1.5:
            p.stroke([(x[i], hor[i]), (x[i] + r(3, 7), hor[i] + r(6, 13))], 2.2, taper=.8, wob=.2)
    for cx, cy, q in ((1600, 1012, 15), (1688, 1003, 10), (1858, 1006, 19), (1960, 1022, 14), (1752, 1016, 12),
                      (1560, 1047, 27), (1916, 1056, 31), (1795, 1052, 14), (1684, 1072, 58), (1846, 1102, 26), (1986, 1108, 34),
                      (1566, 1112, 21)):
        crater(cx + r(4), cy + r(2), q, .24 + (cy - 990) / 125 * .2)

# ------------------------------------------------------------------ sheet 4: someone at a telescope
with inside(X1, Y1, X2, 1125):
    x = np.linspace(X1 - 6, X2 + 6, 80)
    hill = 1046 + 16 * np.cos((x - 1400) / 108) * -1 + 2.4 * p.wave(80, 9)
    p.engrave(np.vstack([np.stack([x, hill], 1), [(X2 + 6, 1140), (X1 - 6, 1140)]]), pitch=5.4, angle=.12, depth=0, bend=0, lo=.05,
              cross=.8, outline=0, tone=lambda X, Y: np.clip(.38 + (Y - 1040) / 150, 0, .85) - .37)
    p.outline(np.stack([x, hill], 1), 2.8, wob=.2)
    u = X1 - 4
    while u < X2 + 4:
        v = float(np.interp(u, x, hill))
        p.stroke([(u, v + 2), (u + r(2), v - 6), (u + r(5), v - r(8, 16))], 1.7, taper=.8, wob=.2)
        u += r(2.5, 8)
    top, eye = np.array([1283., 806.]), np.array([1427., 933.])          # the telescope, lens to eyepiece
    d = (eye - top) / np.hypot(*(eye - top))
    n = np.array([-d[1], d[0]])                                          # points to the underside

    def barrel(s0, s1, q0, q1):
        """A brass tube between two distances along the axis, dark along its underside."""
        c = top + d * s0
        poly = np.array([top + d * s0 - n * q0, top + d * s1 - n * q1, top + d * s1 + n * q1, top + d * s0 + n * q0])
        side = lambda X, Y: ((X - c[0]) * n[0] + (Y - c[1]) * n[1]) / q0
        p.engrave(poly, pitch=3.7, angle=math.atan2(d[1], d[0]), depth=0, bend=0, lo=.05, cross=1, outline=2.4,
                  tone=lambda X, Y: np.clip(.3 + .62 * side(X, Y) + .5 * (side(X, Y) < -.72), 0, 1) - .37)

    pivot = top + d * 104
    p.knock([tuple(pivot), (1296, 1032), (1500, 1030), (1500, 935), (1462, 896), (1424, 906)])   # calm air round the observer
    p.outline(np.stack([x, hill], 1), 2.8, wob=.2)
    for u in np.arange(1298, 1500, 5.5):
        v = float(np.interp(u, x, hill))
        p.stroke([(u, v + 2), (u + r(2), v - 6), (u + r(5), v - r(8, 16))], 1.7, taper=.8, wob=.2)
    for fx, w in ((1398, 3.6), (1306, 4.4), (1420, 4.4)):
        foot = np.array([fx, float(np.interp(fx, x, hill)) + (3 if w > 4 else -3)])
        k = np.array([w, 0])
        p.facet([tuple(pivot - k + [0, 12]), tuple(pivot + k + [0, 12]), tuple(foot + k * .7), tuple(foot - k * .7)], .5, 1.5, 3.4, 2)
    p.facet([tuple(pivot + [-8, 8]), tuple(pivot + [8, 8]), tuple(pivot + [6, 28]), tuple(pivot + [-6, 28])], .75, 0, 3.4, 2)
    barrel(176, 194, 5.4, 6.4)
    barrel(140, 178, 9, 9)
    barrel(4, 142, 14.5, 13.5)
    barrel(94, 112, 17, 17)
    barrel(-10, 12, 18.5, 18.5)

# ------------------------------------------------------------------ the exact marks: here, and here, and here
hx1, hy1 = sky(GR * .53, math.radians(-33))
p.dot(float(hx1), float(hy1), HERE_R, SCARLET, 1)
p.dot(*at("earth", 41), HERE_R, SCARLET, 1)
q = np.array([104.]), np.array([33.])
ex, ey, _ = project(*q)
p.dot(EX + ER * float(ex[0]), EY - ER * float(ey[0]), HERE_R, SCARLET, 1)

PX, K = 1456, 1.2                                                       # and here: a person, looking back at sheet 1
fy = float(np.interp(PX, x, hill)) + 3
one = lambda q: np.stack([PX + np.asarray(q, float)[:, 0] * K, fy - np.asarray(q, float)[:, 1] * K], 1)
coat = [(-13, 73), (-4, 78), (5, 74), (10, 62), (11, 44), (16, 14), (17, 7), (2, 5), (-10, 7), (-8, 22), (-8, 42), (-13, 58)]
p.cut(one(closed(coat, 1.5)), SCARLET)
p.cut(one([(-6, 9), (0, 9), (-1, 2), (-1, 0), (-11, 0), (-11, 2.5), (-6, 3.5)]), SCARLET)
p.cut(one([(7, 9), (13, 9), (12, 2), (12, 0), (2, 0), (2, 2.5), (7, 3.5)]), SCARLET)
p.cut(one([(-6, 72), (-4, 62), (-23, 65), (-42, 83), (-38.5, 88), (-21, 73)]), SCARLET)              # the hand that steadies the tube
p.cut(one([(-13, 82), (-4, 74), (-2, 84), (-8, 88)]), SCARLET)
p.cut(one(ellipse(-12, 90, 9, 10.2, .25)), SCARLET)
p.cut(one([(-20, 93), (-24.5, 89), (-20, 87)]), SCARLET)
p.cut(one(ellipse(-3, 96, 5.6, 5.2)), SCARLET)

p.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "cosmos.png"))
