"""We Must Pace the Frontier, plate 3 ("Pacing Within Democracies", "Global Pacing").

Sentence   Two clocks that hang from one beam come to keep one pace.
Sheets     1 lilac and 2 straw: two clocks by different makers, on different walls. 3 night: smoked paper, on which
           each pendulum has drawn its own line.
Object     Christiaan Huygens, ill in bed in 1665, saw two pendulum clocks on a common beam fall into step, always
           swinging opposite ways, and called it an odd sympathy. The beam carries the news from one to the other.
Repeats    on the smoked paper, scarlet discs at one distance from each other, as on plate 1: an agreed step.
Breaks     nothing on the right half; the disorder is all on the left, before the two lines have found each other.
Crosses    the beam, over the seam between the walls; the lines, under both.
Papers     LILAC and STRAW (quiet), NIGHT (loud); one accent, SCARLET.
"""
from common import *

p = Plate(2000, 1125, paper=LILAC, seed="pace-3")
r = p.r
MID, FLOOR = 1000, 762
p.tile(0, 0, .5, FLOOR / 1125, LILAC)
p.tile(.5, 0, 1, FLOOR / 1125, STRAW)
p.tile(0, FLOOR / 1125, 1, 1, NIGHT, ink=CHALK)
SWING, BOB = math.radians(13.5), 40


def circle(cx, cy, q, w, wob=.3, dry=0.0):
    E = ellipse(cx, cy, q, q, 0, 150)
    p.stroke(np.vstack([E, E[:4]]), w, taper=0, wob=wob, dry=dry, smooth_path=False)


def numeral(n, cx, cy, q, a, h):
    """A Roman hour, its foot to the middle of the dial."""
    text = {1: "I", 2: "II", 3: "III", 4: "IIII", 5: "V", 6: "VI", 7: "VII", 8: "VIII", 9: "IX", 10: "X", 11: "XI", 12: "XII"}[n]
    wide = {"I": h * .26, "V": h * .56, "X": h * .56}
    x = -sum(wide[c] for c in text) / 2
    u, v = np.array([math.cos(a), math.sin(a)]), np.array([math.sin(a), -math.cos(a)])            # along the ring, outward
    g = lambda X, Y: np.array([cx, cy]) + v * (q + Y) + u * X
    for c in text:
        w = wide[c]
        m = x + w / 2
        if c == "I":
            p.stroke([g(m, -h / 2), g(m, h / 2)], 3.4, taper=0, wob=.2)
        elif c == "V":
            p.stroke([g(m - w * .36, h / 2), g(m, -h / 2)], 3.6, taper=0, wob=.2)
            p.stroke([g(m + w * .36, h / 2), g(m, -h / 2)], 1.7, taper=0, wob=.2)
        else:
            p.stroke([g(m - w * .36, h / 2), g(m + w * .36, -h / 2)], 3.6, taper=0, wob=.2)
            p.stroke([g(m + w * .36, h / 2), g(m - w * .36, -h / 2)], 1.7, taper=0, wob=.2)
        x += w


def dial(cx, cy, q):
    p.engrave(ellipse(cx, cy, q + 13, q + 13, 0, 160), pitch=4, angle=-.7, depth=.35, lo=.1, cross=1, outline=3,
              tone=lambda X, Y: .16 * np.ones_like(X))
    p.knock(ellipse(cx, cy, q, q, 0, 160))
    circle(cx, cy, q, 2.6)
    circle(cx, cy, q - 11, 1.5)
    circle(cx, cy, q - 45, 1.8)
    for k in range(60):
        a = math.pi * k / 30
        c, s = math.sin(a), -math.cos(a)
        p.stroke([(cx + (q - 1) * c, cy + (q - 1) * s), (cx + (q - 11) * c, cy + (q - 11) * s)], 3 if k % 5 == 0 else 1.4, taper=0, wob=.1)
    for n in range(1, 13):
        numeral(n, cx, cy, q - 28, math.pi * n / 6, 25)
    p.burst(cx, cy, 13, 34, 12, 1.5)
    for a, ln, w in ((math.radians(304), q * .5, 9), (math.radians(48), q * .86, 6)):                   # eight past ten, on both
        u = np.array([math.sin(a), -math.cos(a)])
        n = np.array([-u[1], u[0]])
        c = np.array([cx, cy])
        H = np.array([c - u * 20 - n * 2.5, c - u * 20 + n * 2.5, c + u * ln * .62 + n * 2.6, c + u * ln * .7 + n * w, c + u * ln,
                      c + u * ln * .7 - n * w, c + u * ln * .62 - n * 2.6])
        p.knock(c + (H - c) * 1.05 + 0)
        p._poly(H)
    p.engrave(ellipse(cx, cy, 8, 8, 0, 40), pitch=3, angle=.3, depth=.8, outline=2)


def pendulum(cx, top, side):
    """The rod is drawn; the bob is cut from scarlet paper. The other places it passes are only compass marks."""
    L = 412
    at = lambda a: np.array([cx + L * math.sin(a), top + L * math.cos(a)])
    a = np.linspace(-SWING * 1.28, SWING * 1.28, 60)
    p.stroke(np.stack([cx + L * np.sin(a), top + L * np.cos(a)], 1), 1.9, taper=.3, wob=.3, dry=.25, smooth_path=False)
    for k in (-side, 0):
        c = at(k * SWING)
        p.stroke([(cx, top), tuple(c)], 1.5, taper=.1, wob=.3, dry=.55)
        p.compass(*c, BOB, 2.2, dry=.35)
    c = at(side * SWING)
    rod(p, (cx, top), c + (c - [cx, top]) / L * (BOB + 13), [(0, 4.6), (1, 4.6)], pitch=3, w=2)
    p.cut(ellipse(*c, BOB, BOB, 0, 140), SCARLET)


def weight(x, y0, y1, h):
    p.stroke([(x, y0), (x + r(1), y1)], 1.9, taper=0, wob=.3)
    p.stroke(np.stack([x + 6 * np.cos(np.linspace(0, 2 * math.pi, 20)), y1 + 5 + 6 * np.sin(np.linspace(0, 2 * math.pi, 20))], 1), 2.2, taper=0, wob=.2, smooth_path=False)
    rod(p, (x, y1 + 10), (x, y1 + 10 + h), [(0, 8), (.06, 16), (.12, 17), (.9, 17), (.96, 15), (1, 9)], pitch=3.6, w=2.4)


def box(x0, y0, x1, y1, tone, ang=0.0, pitch=4.4, w=2.6):
    p.facet([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], tone, ang, pitch, w)


# ------------------------------------------------------------------ the beam
BT, BB = 84, 142
edge = lambda y, amp: np.stack([np.linspace(-6, 2006, 200), y + amp * p.wave(200, 30)], 1)
up, mid_, low = edge(BT - 20, 1.4), edge(BT, 1.0), edge(BB, 1.6)
p.engrave(np.vstack([up, mid_[::-1]]), pitch=5, angle=.004, depth=0, bend=0, lo=.05, cross=1, outline=2.6, tone=lambda X, Y: .12 - .37)
knots = [(214, 112), (816, 116), (1188, 108), (1742, 118)]


def grain(X, Y):
    v = .5 + .24 * (Y - BT) / (BB - BT)
    for kx, ky in knots:
        v = v + .3 * np.exp(-((X - kx) ** 2 / 900 + (Y - ky) ** 2 / 90))
    return v - .37


p.engrave(np.vstack([mid_, low[::-1]]), pitch=4.8, angle=.006, depth=0, bend=0, lo=.05, cross=.9, outline=3, tone=grain)
for kx, ky in knots:
    for q in (1, .62, .3):
        E = ellipse(kx, ky, 30 * q, 10 * q, .03, 50)
        p.stroke(np.vstack([E, E[:3]]), 1.9, taper=0, wob=.4, smooth_path=False)


def hang(cx, y):
    """An iron strap round the beam, a ring, and a hook."""
    box(cx - 15, BT - 24, cx + 15, BB + 7, .5, 1.5, 3.6, 2.6)
    for yy in (BT + 12, BB - 12):
        p.engrave(ellipse(cx, yy, 5.5, 5.5, 0, 30), pitch=3, angle=.4, depth=.9, outline=2)
    for q, w in ((17, 7.5), (17, 3)):
        E = ellipse(cx, BB + 24, q, q, 0, 60)
        for i in range(0, 60, 6):
            ribbon(p, np.vstack([E, E])[i:i + 9], w, 255 if w > 5 else 0)
    p.stroke([(cx, BB + 38), (cx, y)], 6, taper=0, wob=.2)


# ------------------------------------------------------------------ the left clock: arched hood, turned columns
cx = 500
hang(cx, 214)
a = np.linspace(math.pi, 2 * math.pi, 60)
pendulum(cx, 296, -1)
weight(cx - 141, 545, 560, 54)
weight(cx + 141, 545, 572, 54)
hood = np.vstack([[(cx - 176, 276)], np.stack([cx + 150 * np.cos(a), 268 + 74 * np.sin(a)], 1), [(cx + 176, 276)]])
p.engrave(hood, pitch=4.4, angle=.03, depth=.35, lo=.12, cross=1, outline=2.8, tone=lambda X, Y: .1 + .18 * (X - cx) / 170)
fan = [(cx + 118 * math.cos(b), 268 + 54 * math.sin(b)) for b in np.linspace(math.pi * 1.06, math.pi * 1.94, 13)]
p.knock(np.vstack([np.stack([cx + 124 * np.cos(a), 270 + 58 * np.sin(a)], 1)]))
p.stroke(np.stack([cx + 124 * np.cos(a), 270 + 58 * np.sin(a)], 1), 2, taper=0, wob=.3, smooth_path=False)
for q in fan:
    p.stroke([(cx, 268), q], 1.8, taper=.5, wob=.3)
box(cx - 165, 276, cx + 165, 536, .3, 1.5, 4.8, 3)
dial(cx, 408, 116)
for s in (-1, 1):
    rod(p, (cx + s * 150, 288), (cx + s * 150, 526), [(0, 10), (.5, 11.5), (1, 10)], pitch=3.4, w=2.4)
    for yy in (288, 302, 514, 527):
        rod(p, (cx + s * 150 - 15, yy), (cx + s * 150 + 15, yy), [(0, 5), (.08, 6), (.92, 6), (1, 5)], pitch=3.2, w=2.2)
    rod(p, (cx + s * 160, 262), (cx + s * 160, 212), [(0, 9), (.15, 5), (.3, 11), (.55, 12), (.8, 5), (1, 1.5)], pitch=3.2, w=2.2)
box(cx - 184, 262, cx + 184, 280, .42, 0, 4, 2.6)
box(cx - 184, 532, cx + 184, 551, .55, 0, 4, 2.8)

# ------------------------------------------------------------------ the right clock: a plain gabled case, round-shouldered
cx = 1500
hang(cx, 206)
pendulum(cx, 296, 1)
weight(cx - 141, 545, 574, 54)
weight(cx + 141, 545, 562, 54)
p.engrave(np.array([(cx - 186, 274), (cx, 196), (cx + 186, 274)]), pitch=4.4, angle=.02, depth=0, bend=0, lo=.05, cross=1, outline=3, tone=lambda X, Y: .52 - .37)
p.knock([(cx - 138, 266), (cx, 208), (cx + 138, 266)])
p.stroke([(cx - 138, 266), (cx, 208)], 2, taper=0, wob=.3)
p.stroke([(cx, 208), (cx + 138, 266)], 2.4, taper=0, wob=.3)
p.stroke([(cx + 138, 266), (cx - 138, 266)], 2, taper=0, wob=.3)
p.engrave(ellipse(cx, 246, 13, 13, 0, 50), pitch=3.4, angle=.5, depth=.9, outline=2.2)
for s in (-1, 1):
    p.stroke([(cx + s * 26, 252), (cx + s * 60, 244), (cx + s * 74, 254), (cx + s * 100, 259)], 2.6, taper=.7, wob=.4)
    p.stroke([(cx + s * 26, 244), (cx + s * 44, 236), (cx + s * 40, 230)], 2.2, taper=.7, wob=.3)
box(cx - 160, 274, cx + 160, 536, .5, .02, 4.6, 3)
box(cx - 142, 288, cx + 142, 524, .08, .02, 4.6, 2)
dial(cx, 406, 114)
for sx in (-1, 1):
    for sy in (302, 510):                                               # a leaf in each corner of the plate
        for b in (.2, .75, 1.3):
            q = np.array([cx + sx * 134, sy + (4 if sy < 400 else -4)])
            d = np.array([-sx * math.cos(b), (1 if sy < 400 else -1) * math.sin(b)]) * (34 if b != .75 else 26)
            p.stroke([q, q + d * .5 + [d[1] * .12, -d[0] * .12], q + d], 2.6, taper=.8, wob=.3)
box(cx - 182, 262, cx + 182, 278, .62, 0, 4, 2.6)
box(cx - 176, 532, cx + 176, 552, .4, 0, 4, 2.8)

# ------------------------------------------------------------------ the smoked paper
YC, AMP, PER = 948, 104, 172.0
x = np.arange(-20, 2021, 2.0)
n = len(x)
lock = smooth(120, 1010, x)
free = 1 - lock
freq = 2 * math.pi / PER * (1 + free * (.42 + .5 * p.wave(n, 48)))
phi = np.cumsum(freq) * 2.0
NODE = 1000
phi -= np.interp(NODE, x, phi)
gap = free * (10.5 * free + 2.0 * p.wave(n, 60))
one = YC + AMP * (1 - free * (.4 + .5 * p.wave(n, 36))) * np.sin(phi)
two = YC - AMP * (1 - free * (.12 + .5 * p.wave(n, 44))) * np.sin(phi + gap)
for y in (806, 1078):                                                  # the drum's own faint scratches
    p.stroke([(-5, y), (1000, y + r(1.5)), (2005, y + r(1.5))], .7, taper=0, wob=.3, dry=.95)
for y, colour, w in ((one, LILAC, 5.4), (two, STRAW, 5.4)):
    C = np.stack([x, y + .7 * p.wave(n, 12)], 1)
    seg = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(C, axis=0).T))])
    u = np.arange(0, seg[-1], 3)
    C = np.stack([np.interp(u, seg, C[:, 0]), np.interp(u, seg, C[:, 1])], 1)
    m = len(C)
    ww = w * (1 + .2 * p.wave(m, 26) + .1 * p.wave(m, 4))
    mask = Image.new("L", (p.w * SS, p.h * SS), 0)
    keep, p.d = p.d, ImageDraw.Draw(mask)
    ribbon(p, C, ww + 1.5)
    p.d = keep
    ribbon(p, C, w + 5, 0)
    ribbon(p, C, ww)
    p.inks.paste(colour, mask=mask.resize((p.w, p.h), Image.BOX).point(lambda v: 255 if v > 8 else 0))
for k in range(0, 6):
    p.cut(ellipse(NODE + PER * k, YC, DOT, DOT, 0, 90), SCARLET)
p.save(out("3-clocks.png"))
