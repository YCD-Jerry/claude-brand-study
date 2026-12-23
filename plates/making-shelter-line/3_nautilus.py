"""How Shelter line was made, plate 3: twenty-one rounds.

Sentence   It closes one room, moves into a slightly larger one, and the same line runs through all of them.
Sheets     1 sun: a chambered nautilus sawn in half, cut out of its own paper. 2 bone: the page where the rounds were counted.
Object     the nautilus outgrows its room, builds a wall behind itself and lives in the newest one. Every wall has one hole,
           and one cord goes through them all. The cord starts at the hole that every young nautilus has in its middle.
Data       21 closed rooms for the 21 rounds of rework; five-stroke tallies, the Chinese way, for the same 21.
Repeats    the rooms: one curve, each a constant share larger than the last.
Breaks     the last room is open and empty: the one being lived in.
Crosses    the shell, over the seam of the page. The blue line comes in from plate 2, passes behind, and leaves by the door.
Papers     SUN (loud), BONE, IVORY for the shell; the blue pen.
"""
from common import *

p = Plate(2000, 1125, paper=SUN, seed="making-3")
r = p.r
X0, Y0 = 1012, 640
p.tile(0, 0, 1, 1, SUN)
page = p.tile(X0 / 2000, Y0 / 1125, 1, 1, BONE)
p.lined(*page, 54, margin=None)

# ------------------------------------------------------------------ the spiral
CX, CY, B = 850, 700, .196
END = math.radians(-52)                                                 # the lip; the shell winds clockwise and opens to the right
REND = 668
ROOMS, STEP = 21, math.radians(24.6)
LAST = END - math.radians(128)                                          # the newest wall
FIRST = LAST - (ROOMS - 1) * STEP
START = FIRST - math.radians(118)
RO = lambda t: REND * np.exp(B * (t - END))
HOLE = 15


def RI(t):
    """The inner side of the tube: the turn before it, or in the first turn the hole in the middle."""
    t = np.asarray(t, float)
    s = np.clip((t - START) / (2 * math.pi), 0, 1)
    return np.where(t - 2 * math.pi >= START, RO(t - 2 * math.pi), HOLE + (RO(START) - HOLE) * s ** 1.4)


at = lambda t, q: np.stack([CX + q * np.cos(t), CY + q * np.sin(t)], -1)
wall = lambda t: 1.6 + .0135 * RO(t)                                    # half the thickness of the shell


def septum(t0, n=40, side=0):
    """A wall from the inner to the outer side, hollow towards the door."""
    s = np.linspace(0, 1, n)
    t = t0 - .27 * np.sin(math.pi * s) ** .9 + .10 * (s - .35) + side
    a, b = RI(t) + wall(t) * .9, RO(t) - wall(t)
    return t, a + (b - a) * s


s = np.linspace(0, 1, 40)
lip = at(END + .17 * np.sin(math.pi * s), RO(END) + (RO(END - 2 * math.pi) - RO(END)) * s)
rim = np.linspace(END - 2 * math.pi, END, 700)
sil = np.vstack([at(rim, RO(rim)), lip])
p.ground.paste(IVORY, mask=p._mask(sil, .4))

# ------------------------------------------------------------------ the blue line, first half: in from the left and under the shell
thread(p, [(-10, JOIN_2), (90, 838), (200, 872), (330, 912), (470, 896), (560, 870)])

# ------------------------------------------------------------------ the shell
p.knock(sil)
p.inks.paste(INK, mask=p._mask(sil).point(lambda v: 255 if v > 127 else 0))


def room(poly, ang, big=False):
    """A hollow: the wall nearest the light throws its shadow in, the far side is lit."""
    c, size = poly.mean(0), float(np.sqrt(np.prod(np.ptp(poly, 0))))
    f = lambda X, Y: ((X - c[0]) * .6 + (Y - c[1]) * .7) / (size * .5)
    p.engrave(poly, pitch=float(np.clip(size * .034, 3.3, 5.6)), angle=ang, depth=0, bend=0, lo=.05, cross=.78 if not big else .9, outline=0 if big else float(np.clip(size * .02, 1.5, 3)),
              tone=lambda X, Y: np.clip((.4 if not big else .27) - (.6 if not big else .55) * f(X, Y), .0 if big else .05, .74) - .37)


walls = [FIRST + i * STEP for i in range(ROOMS)]
for i, t1 in enumerate(walls):
    b_t, b_q = septum(t1)
    if i:
        a_t, a_q = septum(walls[i - 1], side=.056)
        o = np.linspace(a_t[-1], b_t[-1], 40)
        n = np.linspace(b_t[0], a_t[0], 40)
        P = np.vstack([at(a_t, a_q), at(o, RO(o) - wall(o)), at(b_t, b_q)[::-1], at(n, RI(n) + wall(n) * .9)])
    else:                                                               # the first room, where it hatched
        o = np.linspace(START + .1, b_t[-1], 60)
        n = np.linspace(b_t[0], START + .1, 60)
        P = np.vstack([at(o, RO(o) - wall(o)), at(b_t, b_q)[::-1], at(n, RI(n) + wall(n) * .9)])
    room(P, t1 - .27 + (.25 if i % 2 else -.1) + r(.06))
a_t, a_q = septum(walls[-1], side=.05)
o = np.linspace(a_t[-1], END, 200)
n = np.linspace(END, a_t[0], 200)
room(np.vstack([at(a_t, a_q), at(o, RO(o) - wall(o)), lip[2:-2], at(n, RI(n) + wall(n) * .9)]), -.5, True)
p.stroke(at(a_t, a_q), 3, taper=0, wob=.4, smooth_path=False)
p.stroke(at(o, RO(o) - wall(o)), 2, taper=0, wob=.4, smooth_path=False)
p.stroke(at(n, RI(n) + wall(n) * .9), 2.6, taper=0, wob=.4, smooth_path=False)
edge = at(rim, RO(rim))
p.outline(edge, 4.4)
p.stroke(lip, 1.7, taper=.2, wob=.5, dry=.75, smooth_path=False)           # the doorway: no wall, only the edge of the cut
p.compass(CX, CY, HOLE - 1, 2.4, dry=0)

# ------------------------------------------------------------------ the blue line, second half: through every room and out
t = np.linspace(START - 1.9, END - .16, 1400)
C = at(t, (RI(t) + (RO(t) - RI(t)) * .47) * smooth(START - 2.3, START + .8, t))
d1 = (C[-1] - C[-6]) / np.hypot(*(C[-1] - C[-6]))
tail = catmull([tuple(C[-1] - d1 * 60), tuple(C[-1]), tuple(C[-1] + d1 * 110 + [0, 26]), tuple(C[-1] + [290, 128]), (1560, 372), (1790, 268), (2012, 300)], 3)
P = np.vstack([C[:-1], tail[np.argmin(np.hypot(*(tail - C[-1]).T)):]])
seg = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
u = np.arange(0, seg[-1], 3)
P = np.stack([np.interp(u, seg, P[:, 0]), np.interp(u, seg, P[:, 1])], 1)
thread(p, P, w=np.interp(u, [0, 700, 1500], [4.4, 6.4, LINE]), gap=3.4, smooth_path=False)

# ------------------------------------------------------------------ the count
m, d = layer(p)


def pen(a, b, w=12.5):
    C = catmull([a, ((a[0] + b[0]) / 2 + r(2.5), (a[1] + b[1]) / 2 + r(2.5)), b], 3)
    n = len(C)
    ribbon(d, C + normals(C) * (.8 * p.wave(n, 20))[:, None], w * (1 + .16 * p.wave(n, 14)))
    for q in (C[0], C[-1]):
        d.ellipse([(q[0] - w * .5) * SS, (q[1] - w * .5) * SS, (q[0] + w * .5) * SS, (q[1] + w * .5) * SS], fill=255)


H = 124
STROKES = [((-.42, -.48), (.44, -.52)), ((.02, -.5), (.02, .5)), ((.04, -.03), (.38, -.06)), ((-.27, -.1), (-.26, .5)), ((-.54, .51), (.56, .48))]
for i in range(21):
    g5, k = divmod(i, 5)
    x, y = 1330 + 218 * (g5 % 3), 780 + 206 * (g5 // 3)
    (a, b), (c, e) = STROKES[k]
    j = lambda q: q * H + r(4.5)
    pen((x + j(a), y + j(b)), (x + j(c), y + j(e)))
blue(p, m)
p.save(out("3-nautilus.png"))
