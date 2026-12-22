"""How Shelter line was made, plate 2: seven at once, then one at a time.

Sentence   Seven hands drew seven parts at the same time, and they do not make a fish. One hand, one part after another, does.
Sheets     1 kraft: a desk with seven cards on it. 2 ice: water.
Object     the common carp, facing left as in every book of fishes. Its flank carries a real organ called the lateral line,
           a row of pores from the gill to the tail with which it feels its way.
Repeats    the carp, drawn twice. Above, each card has its own hand, its own scale and its own idea of where the middle is.
Breaks     the blue line. Above it is cut six times and gives up; below it starts again at the gill and leaves for plate 3.
Crosses    the blue line, over the seam, on its way up to the first card.
Papers     KRAFT, ICE, and scraps of quiet papers with one loud one, SUN.
"""
from common import *

p = Plate(2000, 1125, paper=KRAFT, seed="making-2")
r = p.r
SEAM = 580
p.tile(0, 0, 1, SEAM / 1125, KRAFT)
p.tile(0, SEAM / 1125, 1, 1, ICE)

# ------------------------------------------------------------------ the fish, 1000 long, nose at 0, middle line at 0
UP = [(0, 14), (6, -12), (32, -46), (84, -82), (150, -112), (222, -140), (300, -160), (390, -164), (500, -146), (620, -112), (730, -74), (815, -51), (850, -50)]
LOW = [(850, 46), (815, 48), (730, 66), (620, 104), (500, 140), (390, 156), (290, 150), (196, 132), (120, 106), (60, 80), (22, 54), (4, 34)]
BODY = np.vstack([catmull(UP, 4), catmull(LOW, 4)])
TAIL = np.vstack([catmull([(836, -48), (880, -74), (930, -122), (985, -160), (1004, -158)], 4), catmull([(1004, -158), (985, -96), (950, -40), (930, -2)], 4),
                  catmull([(930, -2), (952, 40), (984, 98), (998, 160)], 4), catmull([(998, 160), (975, 158), (925, 118), (880, 72), (836, 45)], 4)])
BACK = np.vstack([catmull([(345, -160), (360, -204), (388, -224), (430, -214), (500, -198), (590, -178), (668, -150), (706, -128), (700, -84)], 4), [(620, -108), (500, -142), (400, -160)]])
BREAST = catmull([(228, 88), (262, 108), (320, 146), (362, 188), (350, 200), (300, 192), (252, 158), (222, 120)], 4)
BELLY = catmull([(418, 146), (470, 150), (520, 168), (552, 198), (540, 208), (490, 202), (446, 180), (420, 158)], 4)
VENT = catmull([(640, 92), (700, 74), (716, 100), (728, 150), (714, 160), (680, 140), (652, 116)], 4)
GILL = catmull([(196, -128), (232, -84), (248, -20), (242, 40), (216, 92), (184, 120)], 4)
SIDE = catmull([(247, -24), (330, -8), (450, 6), (600, 4), (740, -2), (850, -2), (930, -2)], 4)      # the lateral line
top = lambda x: np.interp(x, *catmull(UP, 4).T)
low = lambda x: np.interp(x, *catmull(LOW, 4)[::-1].T)


def placed(s, ox, oy):
    return lambda P: np.asarray(P, float) * s + [ox, oy]


def rays(g, root, tip, n, w, wob=.3):
    """The spines of a fin, from its root line to its edge."""
    A, B = catmull(root, 2), catmull(tip, 2)
    for t in np.linspace(.02, .98, n):
        a, b = A[int(t * (len(A) - 1))], B[int(t * (len(B) - 1))]
        p.stroke(g([a, (a + b) / 2 + [0, -3], a + (b - a) * r(.86, .97)]), w * r(.75, 1.2), taper=.5, wob=wob, dry=.12)


FINS = [(BACK, [(352, -164), (500, -146), (690, -92)], [(364, -204), (398, -222), (500, -198), (600, -174), (704, -124)], 30, 1.25),
        (BREAST, [(230, 92), (228, 116)], [(362, 188), (350, 200), (300, 192)], 9, .6),
        (BELLY, [(420, 148), (424, 160)], [(552, 198), (540, 208), (490, 202)], 9, .6),
        (VENT, [(642, 94), (694, 78)], [(655, 118), (714, 160), (728, 148)], 8, 1.2)]
TAILRAYS = [([(848, -40), (850, -6)], [(1000, -156), (985, -96), (936, -6)], 14), ([(850, 0), (848, 40)], [(934, 4), (984, 98), (994, 156)], 14)]


def fins(g, k):
    for poly, root, tip, n, a in FINS:
        p.engrave(g(poly), pitch=4.2, angle=a, depth=.2, lo=.3, cross=1, outline=2.4)
        rays(g, root, tip, n, 1.9)
    p.engrave(g(TAIL), pitch=4.2, angle=.05, depth=.2, lo=.3, cross=1, outline=2.6)
    for a, b, n in TAILRAYS:
        rays(g, a, b, n, 1.9)


def scales(g, k, x0=180, x1=846):
    """Laid like tiles from the tail forward, the front one always on top; thirty-odd along the side, as on the living fish."""
    before = p.ink.copy()
    step, rows = 17.4, 13
    for i in range(int((x1 - x0) / step), -1, -1):
        for j in range(rows):
            x = x0 + step * (i + (j % 2) * .5)
            v = -1 + 2 * (j + .5) / rows
            a, b = top(x), low(x)
            m = np.interp(x, SIDE[:, 0], SIDE[:, 1])
            y = m + v * (m - a if v < 0 else b - m) * .985
            hh = (b - a) / rows * .98
            ln = step * 1.42
            q = np.linspace(-1.35, 1.35, 13)
            S = np.stack([x + ln * .42 * np.cos(q) + ln * .32, y + hh * .98 * np.sin(q) / math.sin(1.35)], 1)
            S = np.vstack([[(x - ln * .3, y - hh * .8)], S, [(x - ln * .3, y + hh * .8)]])
            shade = np.clip(.5 - .42 * v - .55 * math.exp(-((v + .5) / .3) ** 2) + .5 * max(0, v - .55), .03, .66)
            P = g(S + [r(.5), r(.5)])
            p.engrave(P, pitch=3.7, angle=.12 + r(.1), depth=0, bend=0, lo=.05, cross=1, outline=0,
                      tone=lambda X, Y, c=g([(x + ln * .1, y)])[0], q=k * ln: np.clip(shade * (1.25 - .95 * (X - c[0]) / q), 0, .9) - .37)
            p.stroke(P[1:-1], 2.1 * r(.8, 1.2), taper=.25, wob=.2, smooth_path=False)
    m, d = layer(p)
    d.polygon([tuple(map(float, c)) for c in g(BODY) * SS], fill=255)
    p.ink = Image.composite(p.ink, before, m)
    p.d = ImageDraw.Draw(p.ink)


def head(g, k):
    H = np.vstack([catmull(UP, 4)[catmull(UP, 4)[:, 0] < 197], GILL, catmull(LOW, 4)[catmull(LOW, 4)[:, 0] < 184]])
    p.engrave(g(H), pitch=4.3, angle=.35, depth=.55, outline=2.6, cross=.72, tone=lambda X, Y: -.1 + .22 * smooth(g([(0, -30)])[0][1], g([(0, -130)])[0][1], Y))
    p.stroke(g(GILL), 4.4, taper=.3, wob=.3, smooth_path=False)
    p.stroke(g(GILL - [9, 0])[10:-10], 1.6, taper=.4, wob=.3, dry=.2, smooth_path=False)
    p.stroke(g([(150, -78), (172, -30), (172, 30), (146, 76)]), 2.6, taper=.4, wob=.3)                       # the cheek plate
    c = g([(98, -40)])[0]
    for q, v in ((19, 0), (0, 0)):
        if q:
            p.knock(ellipse(*c, q * k, q * k, 0, 50))
    p.compass(*c, 18 * k, 2.6, dry=0)
    p._poly(ellipse(*c, 10.5 * k, 11 * k, 0, 40))
    p._poly(ellipse(c[0] - 3.4 * k, c[1] - 3.8 * k, 3 * k, 2.6 * k, 0, 20), 0)
    p.stroke(g([(2, 26), (24, 30), (44, 46)]), 3.6, taper=.4, wob=.3)                                      # mouth, nostril, barbels
    p.stroke(g([(8, 8), (28, 12), (48, 28)]), 1.8, taper=.5, wob=.3)
    p._poly(g(ellipse(50, -38, 5, 3.2, -.5, 20)))
    p.stroke(g([(44, 48), (54, 80), (42, 108)]), 3.4, taper=.7, wob=.3)
    p.stroke(g([(20, 40), (20, 60), (6, 76)]), 2.6, taper=.7, wob=.3)


def carp(g, k):
    fins(g, k)
    p.knock(g(BODY))
    scales(g, k)
    p.outline(g(catmull(UP, 4)), 2.4)
    p.outline(g(catmull(LOW, 4)), 4.6)
    head(g, k)


# ------------------------------------------------------------------ seven cards
CARDS = [                                                               # the part of the fish, its scale, the card, how far off the middle is
    ("fine", BONE, 0, 240, 1.42, 78, 488, 0),
    ("pen", IVORY, 236, 372, 1.26, 26, 478, -4),
    ("screen", STRAW, 372, 490, 1.0, 92, 506, 34),
    ("shadow", SUN, 490, 610, 1.16, 34, 468, 34),
    ("crayon", ROSE, 610, 716, 1.12, 104, 512, -16),
    ("blocks", MINT, 716, 822, 1.9, 40, 452, -16),
    ("sketch", BEIGE, 822, 1010, 1.34, 74, 512, 24),
]
thread(p, [(-10, JOIN_1), (30, 546), (70, 520), (100, 470), (150, 420)])
right = 128
for kind, paper, u0, u1, k, y0, y1, off in CARDS:
    pad, x0 = 10, right
    x1 = x0 + (u1 - u0) * k + 2 * pad
    right = x1 + 27
    g = placed(k, x0 + pad - u0 * k, (y0 + y1) / 2 + off * .8)
    poly = [np.asarray(g(q)) for q in (BODY, TAIL, BACK, BREAST, BELLY, VENT)]
    p.engrave([(x0 + 9, y0 + 10), (x1 + 9, y0 + 10), (x1 + 9, y1 + 10), (x0 + 9, y1 + 10)], pitch=4.6, angle=.75, depth=0, bend=0, lo=.05, cross=1,
              outline=0, tone=lambda X, Y: .5 - .37)                    # each card's shadow on the desk
    with p.panel(x0, y0, x1, y1, paper, skew=7, soft=.6):
        if kind == "fine":
            carp(g, k)
        elif kind == "pen":
            for q in poly[1:]:
                p.stroke(np.vstack([q, q[:2]]), 9, taper=0, wob=1.4, smooth_path=False)
            p.knock(poly[0])
            p.stroke(poly[0], 11, taper=0, wob=1.8, smooth_path=False)
            for x in range(236, 380, 44):
                for y in range(-104, 130, 50):
                    p.stroke(g([(x + r(4), y - 18), (x + 26, y - 8), (x + 26, y + 12), (x + r(4), y + 22)]), 7, taper=.2, wob=1.2)
        elif kind == "screen":
            m, d = layer(p)
            for q in poly:
                d.polygon([tuple(map(float, c)) for c in q * SS], fill=255)
            M = np.asarray(m.resize((p.w, p.h), Image.BOX))
            for a in range(-60, 60):
                for b in range(-60, 60):
                    x, y = (x0 + x1) / 2 + (a - b) * 6.6, (y0 + y1) / 2 + (a + b) * 6.6
                    if 0 <= y < p.h and 0 <= x < p.w and M[int(y), int(x)] > 127:
                        v = (y - g([(0, 0)])[0][1]) / (160 * k)
                        q = 6.6 * np.clip(.78 - .5 * math.exp(-((v + .35) / .3) ** 2) - .28 * smooth(.1, .8, v), .2, .95)
                        p._poly(ellipse(x, y, q, q, 0, 18))
        elif kind == "shadow":
            for q in poly:
                p._poly(q)
        elif kind == "crayon":
            for q in poly[1:]:
                p.crayon(q, .5, .3, 9)
            p.crayon(poly[0], .75, -.6, 10, 3)
        elif kind == "blocks":
            p.grid(x0 - 5, y0 - 5, x1 + 5, y1 + 5, 27, color=(70, 104, 110), alpha=.6)
            m, d = layer(p)
            for q in poly[:2]:
                d.polygon([tuple(map(float, c)) for c in q * SS], fill=255)
            M = np.asarray(m.resize((p.w, p.h), Image.BOX))
            for i in range(12):
                for j in range(18):
                    x, y = x0 + 13 + i * 27, y0 + 13 + j * 27
                    if x < p.w and y < p.h and M[int(y), int(x)] > 127:
                        t = .62 if (i + j) % 2 else .28
                        p.facet([(x - 12, y - 12), (x + 12, y - 12), (x + 12, y + 12), (x - 12, y + 12)], t, 0 if (i + j) % 2 else 1.57, 4.5, 2.4)
        else:                                                           # barely begun
            for q in poly[:2]:
                p.stroke(q, 2.2, taper=0, wob=1.2, dry=.95, smooth_path=False)
            p.ruled(g([(800, -160)])[0], g([(1010, -160)])[0], 1.5, dry=.4)
            p.ruled(g([(800, 160)])[0], g([(1010, 160)])[0], 1.5, dry=.4)
            p.ruled(g([(1002, -190)])[0], g([(1002, 190)])[0], 1.5, dry=.4)
            p.compass(*g([(930, -2)])[0], 72 * k, 1.6, dry=.4)
    if kind == "shadow":
        p.inks.paste(INK, (int(x0), int(y0), int(x1), int(y1)))
    if u0:
        thread(p, g(SIDE[(SIDE[:, 0] >= u0 - 12) & (SIDE[:, 0] <= u1 + 12)]), box=(x0 + 2, y0, x1 - 2, y1), gap=5 if kind != "sketch" else 3)

# ------------------------------------------------------------------ one fish
K = 1.36
g = placed(K, 262, 830)
carp(g, K)

# ------------------------------------------------------------------ the blue line
S = g(SIDE)
thread(p, np.vstack([S[4:], catmull([tuple(S[-1]), (1610, 846), (1720, 866), (1860, 862), (2012, JOIN_2)], 4)[1:]]), smooth_path=False)
p.save(out("2-carp.png"))
