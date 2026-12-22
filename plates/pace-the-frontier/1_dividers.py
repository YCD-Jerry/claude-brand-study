"""We Must Pace the Frontier, plate 1 (opening, "Why Pace?").

Sentence   Go into the unknown in steps of one length.
Sheets     1 bone: a map of country already walked. 2 azure: nothing drawn yet.
Object     a pair of dividers, the tool that paces out a chart, one point on the map and one beyond its edge.
Repeats    scarlet discs, one for every step, the distance between them always the same.
Breaks     a crayon line that feeds on itself: every loop larger than the last, until it leaves the sheet.
Crosses    the dividers stand over the seam; a river runs a little way past the edge of the map and is lost.
Papers     BONE (quiet), AZURE (loud); one accent, SCARLET.
"""
from common import *

p = Plate(2000, 1125, paper=BONE, seed="pace-1")
r = p.r
S = 1040
p.tile(0, 0, S / 2000, 1, BONE)
p.tile(S / 2000, 0, 1, 1, AZURE)

STEP = 338
A = math.radians(-5.5)
steps = [np.array([92 + STEP * math.cos(A) * k, 938 + STEP * math.sin(A) * k]) for k in range(4)]
hinge = (steps[2] + steps[3]) / 2 + np.array([math.sin(A), -math.cos(A)]) * 752


# ------------------------------------------------------------------ the map
def coast(pts, side, rows=5):
    """A shore with the sea written in lines that fade outward."""
    C = catmull(pts, 4)
    n = len(C)
    C = C + normals(C) * (3.2 * p.wave(n, 9) + 1.6 * p.wave(n, 3))[:, None]
    N = normals(np.stack([np.convolve(np.pad(C[:, i], 8, mode="edge"), np.ones(17) / 17, "valid") for i in (0, 1)], 1)) * side
    for k in range(rows):
        q = 6 + 7.5 * k + 1.3 * k * k
        ribbon(p, C + N * (q + .8 * p.wave(n, 14))[:, None], np.clip(2.2 - .3 * k + .8 * p.wave(n, 18), 0, 3))
    p.stroke(C, 3.1, taper=0, wob=.2, smooth_path=False)
    return C


def river(pts, w0, w1, dash=False):
    C = catmull(pts, 3)
    n = len(C)
    C = C + normals(C) * (4 * p.wave(n, 16) + 1.5 * p.wave(n, 5))[:, None]
    w = np.linspace(w0, w1, n)
    ribbon(p, C, w + 7, 0)
    if dash:
        for i in range(0, n - 8, 13):
            p.stroke(C[i:i + 8], 2.6 * (1 - i / n) + .7, taper=.5, wob=.2, smooth_path=False)
        return
    ribbon(p, C, w)
    ribbon(p, C, np.maximum(w - 3.6, 0), 0)


def hill(x, y, w, h):
    """A mountain as map engravers cut it: open to the light, close strokes down the shaded side."""
    k = r(-.06, .1)
    L = catmull([(x - w * .5, y), (x - w * .3, y - h * .42), (x - w * .14, y - h * .66), (x + w * k, y - h)], 3)
    Q = catmull([(x + w * k, y - h), (x + w * .16, y - h * .7), (x + w * .28, y - h * .36), (x + w * .5, y + 1)], 3)
    p.knock(np.vstack([L, Q]))
    p.stroke(L, 1.8, taper=.2, wob=.5, smooth_path=False)
    p.stroke(Q, 2.7, taper=.1, wob=.4, smooth_path=False)
    for i in range(3, len(Q) - 1, 2):
        t = i / len(Q)
        x0, y0 = Q[i]
        ln = (y - y0) * r(.55, .95)
        p.stroke([(x0, y0), (x0 - w * .07 * (1 - t), y0 + ln * .55), (x0 - w * .12 * (1 - t), y0 + ln)], 2.2 - .8 * t, taper=.7, wob=.25)
    p.stroke([(x + w * k, y - h), (x + w * (k - .02), y - h * .72), (x + w * (k + .05), y - h * .45)], 1.5, taper=.7, wob=.4)
    for t in (.34, .56, .76):
        if r(0, 1) < .8:
            i = int(len(L) * (1 - t))
            p.stroke([L[i] + [3, 5], L[i] + [w * .03, h * .14], L[i] + [w * .02, h * r(.2, .3)]], 1.4, taper=.8, wob=.2)


def wood(x, y, s):
    """One round tree with its trunk and the shadow it throws."""
    a = np.linspace(0, 2 * math.pi, 44, endpoint=False)
    q = s * (1 + .1 * np.abs(np.sin(a * 3.5 + r(3))) + .05 * p.wave(44, 6))
    C = np.stack([x + q * np.cos(a), y - s * .75 + q * .92 * np.sin(a)], 1)
    p.stroke([(x, y + s * .1), (x + r(.8), y + s * .95)], 2.6, taper=.1, wob=.2)
    p.stroke([(x + 1, y + s * .95), (x + s * 1.3, y + s * .85)], 1.5, taper=.8, wob=.2)
    p.engrave(C, pitch=3.5, angle=1.1, depth=.9, lo=.3, outline=1.9, cross=1)


with inside(p, 0, 0, S, 1125):
    for k in range(-1, 6):                                              # the graticule leans with the sheet
        p.ruled((k * 210 + 96, -10), (k * 210 + 66, 1140), 1.2, dry=.25)
    for k in range(6):
        p.ruled((-10, k * 212 + 66), (S + 10, k * 212 + 42), 1.2, dry=.25)
    sea = [(-20, 1000), (60, 1006), (128, 1050), (214, 1034), (300, 1062), (388, 1052), (540, 1082), (640, 1064), (800, 1090), (930, 1070), (1060, 1088)]
    body = np.vstack([catmull(sea, 4), [(1070, 1140), (-30, 1140)]])
river([(640, -10), (596, 96), (520, 190), (560, 300), (470, 402), (380, 470), (330, 590), (226, 680), (232, 800), (180, 900), (206, 1050)], 4, 16)
river([(300, 120), (352, 230), (440, 300), (506, 372)], 3, 7)
river([(S + 34, 548), (S - 40, 560), (860, 540), (740, 624), (560, 610), (452, 690), (352, 664), (262, 640)], 5, 9)
river([(S + 34, 548), (S + 96, 520), (S + 170, 556), (S + 262, 500), (S + 330, 520)], 5, 4, dash=True)
with inside(p, 0, 0, S, 1125):
    p.knock(body)
    coast(sea, 1, 8)
    peaks = []
    for (ax, ay), (bx, by), n, w in (((40, 210), (330, 60), 8, 112), ((90, 330), (290, 260), 5, 96), ((700, 170), (1010, 330), 8, 118),
                                     ((770, 90), (1010, 160), 6, 104), ((660, 300), (840, 440), 5, 92)):
        for k in range(n):
            t = (k + r(.25)) / max(1, n - 1)
            peaks.append((ax + (bx - ax) * t + r(14), ay + (by - ay) * t + r(12), w * r(.8, 1.15), w * r(.72, .98)))
    for x, y, w, h in sorted(peaks, key=lambda q: q[1]):
        hill(x, y, w, h)
    trees = [(x + r(12), y + r(8)) for cx, cy, nx, ny in ((44, 440, 6, 5), (330, 770, 8, 3), (560, 720, 6, 3), (850, 660, 6, 5), (585, 430, 4, 3), (470, 960, 9, 2))
             for x in np.arange(cx, cx + nx * 33, 33) for y in np.arange(cy, cy + ny * 30, 30) if r(0, 1) < .82]
    for x, y in sorted(trees, key=lambda q: q[1]):
        wood(x, y, r(10, 13))
    for x, y in ((430, 556), (508, 716), (240, 420), (660, 676)):                     # settlements
        p.knock(ellipse(x, y, 11, 11))
        p.stroke(np.vstack([(E := ellipse(x, y, 6.5, 6.5, 0, 30)), E[:3]]), 2.4, taper=0, wob=.2, smooth_path=False)
        p._poly(ellipse(x, y, 2, 2, 0, 12))

# ------------------------------------------------------------------ the line that feeds on itself
t = np.linspace(0, 1.16, 3400)
g = np.exp(4.1 * (t - 1))
cx, cy = 1172 + 640 * t ** 1.15 + 280 * g, 968 - 70 * t - 500 * g
turn = 2 * math.pi * 9 * t ** .82
rad = 6 + 400 * g
loop = np.stack([cx + rad * np.cos(turn + 2), cy + rad * np.sin(turn + 2) * .92], 1)
s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(loop, axis=0).T))])
u = np.arange(0, s[-1], 3)
loop = np.stack([np.interp(u, s, loop[:, 0]), np.interp(u, s, loop[:, 1])], 1)
n = len(loop)
loop += normals(loop) * (1.3 * p.wave(n, 30))[:, None]
w = (3 + 9 * np.interp(u, s, g ** .55)) * (1 + .2 * p.wave(n, 22) + .1 * p.wave(n, 4))
for i in range(0, n - 3, 8):                                            # in short pieces, so that it may cross itself
    ribbon(p, loop[i:i + 11], w[i:i + 11])

# ------------------------------------------------------------------ the paces, then the dividers over them
for a, b in zip(steps[:-1], steps[1:]):
    k = np.linspace(0, 1, 90)
    q = a + (b - a) * k[:, None] + np.array([math.sin(A), -math.cos(A)]) * (58 * (1 - (2 * k - 1) ** 2))[:, None]
    ribbon(p, q, 9, 0)
    p.stroke(q, 2.3, taper=.05, wob=.5, dry=.2, smooth_path=False)
for q in steps:
    p.knock(ellipse(*q, DOT + 6, DOT + 6))
leg = [(0, 32), (.06, 33), (.2, 29), (.42, 24), (.455, 22), (.462, 32), (.482, 35), (.502, 32), (.509, 21), (.535, 26), (.56, 21), (.75, 13), (.93, 5.6), (1, 1.4)]
for foot in (steps[3], steps[2]):
    d = (foot - hinge) / np.hypot(*(foot - hinge))
    rod(p, hinge + d * 10, foot, leg, pitch=4, w=2.8)
knob = lambda y, q: (hinge[0] + math.sin(-A) * y * -1, hinge[1] - y)
rod(p, hinge + [0, -46], hinge + [0, -104], [(0, 17), (.2, 10), (.35, 9), (.5, 19), (.72, 22), (.92, 14), (1, 5)], pitch=3.8, w=2.6)
p.engrave(ellipse(*hinge, 58, 58, 0, 140), pitch=4.2, angle=-.7, depth=.5, outline=3)
for q, w in ((45, 2), (18, 2.4)):
    p.stroke(np.vstack([(E := ellipse(*hinge, q, q, 0, 80)), E[:3]]), w, taper=0, wob=.3, smooth_path=False)
p.stroke([hinge + [-12, 9], hinge + [12, -9]], 5, taper=0, wob=.2)

for q in steps:
    p.dot(*map(float, q), DOT, SCARLET, 1)
p.save(out("1-dividers.png"))
