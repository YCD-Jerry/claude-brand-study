"""We Must Pace the Frontier, plate 2 ("Embedded Evaluators").

Sentence   One of them came from outside, goes everywhere, and writes home about it.
Sheets     1 amber: inside the hive, comb and bees, cropped on every side. 2 mint: the hive as everyone else sees it.
           3 bone: the notebook of whoever is keeping the record.
Object     a straw skep and its comb; naturalists really did follow single bees by a spot of paint on the back.
Repeats    cells and bees, all alike, all heading the same way.
Breaks     one bee carries a scarlet spot and faces the other way.
Crosses    its path: from the door of the skep in through the wall, round the comb, and out again onto the page. It is
           white inside the hive and black ink outside.
Papers     AMBER (loud), MINT and BONE (quiet); one accent, SCARLET.
"""
from common import *

p = Plate(2000, 1125, paper=AMBER, seed="pace-2")
r = p.r
SX, SY = 1262, 648
p.tile(0, 0, 1, 1, AMBER)
p.tile(SX / 2000, 0, 1, SY / 1125, MINT)
x0, y0, x1, y1 = p.tile(SX / 2000, SY / 1125, 1, 1, BONE)
LEAD = 56
p.lined(x0, y0, x1, y1, LEAD)
p.writing(x0 + 168, y0 + LEAD * .6 - 3, 1964, y1 - 20, LEAD, size=12, alpha=.72)

# ------------------------------------------------------------------ the comb
D = 86.0                                                                # across the flats; corners up and down, as bees build
V = {}


def corner(x, y):
    k = (round(x / 9), round(y / 9))
    if k not in V:
        V[k] = np.array([x + r(2.6), y + r(2.6)])
    return V[k]


def cell(cx, cy, kind):
    q = D / math.sqrt(3)
    H = np.array([corner(cx + q * math.sin(a), cy - q * math.cos(a)) for a in np.arange(6) * math.pi / 3])
    c = H.mean(0)
    I = c + (H - c) * r(.8, .84)
    I = closed([tuple(v) for a, b in zip(I, np.roll(I, -1, 0)) for v in (a * .86 + b * .14, a * .14 + b * .86)], 3)
    s = lambda X, Y: ((X - c[0]) * .62 + (Y - c[1]) * .78) / (D * .42)   # -1 upper left .. 1 lower right
    if kind == "open":                                                  # deep, the near wall throws its shadow in
        p.engrave(I, pitch=4.3, angle=-.62, depth=0, bend=0, lo=.05, cross=.86, outline=2.3,
                  tone=lambda X, Y: np.clip(.38 - .72 * s(X, Y), 0, .88) - .37)
    elif kind == "honey":                                               # full: dark, with a gleam
        p.engrave(I, pitch=4.1, angle=.12, depth=0, bend=0, lo=.05, cross=.8, outline=2.3,
                  tone=lambda X, Y: np.clip(.55 - .5 * np.exp(-((X - c[0] - 9) ** 2 / 190 + (Y - c[1] - 11) ** 2 / 70)) * 1.6, 0, .9) - .37)
    else:                                                               # capped with wax
        p.engrave(I, pitch=4.6, angle=.5 + r(.2), depth=.5, lo=.36, cross=1, outline=2)
        for _ in range(5):
            x, y = c + [r(20), r(20)]
            p.stroke([(x, y), (x + r(3, 8), y - r(1, 3))], 1.4, taper=.8, wob=.2)
    for a, b in zip(H, np.roll(H, -1, 0)):
        if r(0, 1) < .62:
            p.stroke([a * .97 + b * .03, a * .03 + b * .97], 1.2, taper=.4, wob=.3)


with inside(p, 0, 0, SX, 1125):
    kinds = p.field(40, 40, 7)
    for j in range(-1, 17):
        for i in range(-1, 17):
            k = kinds[j + 2, i + 2] + r(.1)
            cell(i * D + (j % 2) * D / 2 + 20, j * D * math.sqrt(3) / 2 + 6, "capped" if k > .64 else "honey" if k < .3 else "open")

# ------------------------------------------------------------------ the path
path = [(1262, 436), (1218, 300), (1130, 204), (1000, 172), (884, 256), (926, 388), (1056, 380), (1064, 262),
        (930, 150), (700, 118), (520, 214), (560, 372), (690, 420), (640, 560), (440, 520), (270, 420), (160, 560), (236, 744), (420, 770),
        (470, 900), (640, 978), (800, 890), (740, 740), (820, 640), (962, 660), (1090, 690), (1100, 800), (1010, 900), (1080, 1012), (1262, 946)]


def chalk_line(pts, w=7.5, case=16):
    """A white line in a dark bed: ink laid broad, and the pen's track left light."""
    C = catmull(pts, 4)
    n = len(C)
    C = C + normals(C) * (1.2 * p.wave(n, 24))[:, None]
    m = Image.new("L", (p.w * SS, p.h * SS), 0)
    keep, p.d = p.d, ImageDraw.Draw(m)
    core = w * (1 + .16 * p.wave(n, 20) + .07 * p.wave(n, 4))
    for i in range(0, n - 3, 8):
        ribbon(p, C[i:i + 11], core[i:i + 11])
    p.d = keep
    for i in range(0, n - 3, 8):
        ribbon(p, C[i:i + 11], case * (1 + .05 * p.wave(n, 9))[i:i + 11])
    p.inks.paste(CHALK, mask=m.resize((p.w, p.h), Image.BOX))


with inside(p, 0, 0, SX, 1125):
    chalk_line(path)


# ------------------------------------------------------------------ a bee, seen from above
def bee(cx, cy, ang, L=196):
    ca, sa = math.cos(ang), math.sin(ang)
    g = lambda q: np.stack([cx + L * (np.asarray(q, float)[:, 0] * ca - np.asarray(q, float)[:, 1] * sa),
                            cy + L * (np.asarray(q, float)[:, 0] * sa + np.asarray(q, float)[:, 1] * ca)], 1)
    local = lambda X, Y: (((X - cx) * ca + (Y - cy) * sa) / L, (-(X - cx) * sa + (Y - cy) * ca) / L)
    black = Image.new("L", (p.w, p.h), 0)                               # where a bee stands on the path, the ink is black again
    bd = ImageDraw.Draw(black)
    over = lambda q: bd.polygon([tuple(map(float, v)) for v in q], fill=255)
    for side in (-1, 1):                                                # legs
        for hip, knee, foot in (((.2, .07), (.33, .2), (.45, .19)), ((.1, .1), (.12, .29), (.05, .38)), ((.02, .09), (-.12, .25), (-.29, .33))):
            j = [(a + r(.018), side * (b + r(.018))) for a, b in (hip, knee, foot)]
            q = g(j)
            for w, v in ((13, 0),):
                ribbon(p, catmull(q, 3), w, v)
                bd.line([tuple(map(float, c)) for c in q], fill=255, width=13)
            p.stroke(q[:2], 6.2, taper=.1, wob=.3)
            p.stroke(q[1:], 4.2, taper=.5, wob=.4)
            e = q[2] - q[1]
            p.stroke([q[2], q[2] + e * .22 + [r(3), r(3)]], 2.2, taper=.6, wob=.2)
    for side in (-1, 1):                                                # wings: clear, with their few veins
        sp = r(-.05, .06)
        for (tip, wid), base, rot in (((.36, .105), (.03, .07), .62 + sp), ((.55, .15), (.13, .085), .47 + sp)):
            t = np.linspace(0, 1, 30)
            up = wid * .55 * np.sin(math.pi * t ** .8) ** .75
            lo = -wid * .75 * np.sin(math.pi * t ** 1.45) ** .8
            f = lambda u, v: (base[0] - (u * math.cos(rot) + v * math.sin(rot)), side * (base[1] + u * math.sin(rot) - v * math.cos(rot)))
            W = np.array([f(a * tip, b) for a, b in zip(t, up)] + [f(a * tip, b) for a, b in zip(t[::-1], lo[::-1])])
            p.knock(g(W))
            over(g(W))
            p.outline(np.vstack([g(W), g(W)[:2]]), 2.4, wob=.3)
            for v0, v1, e in ((.2, .7, .9), (-.05, .1, .8), (-.2, -.5, .72)):
                m = [f(a * tip, wid * (v0 * .3 + (v1 - v0 * .3) * a) * .62) for a in np.linspace(.04, e, 7)]
                p.stroke(g(m), 1.5, taper=.4, wob=.3)
            for a in (.42, .6, .76):
                p.stroke(g([f(a * tip, wid * .3 * a), f((a + .04) * tip, -wid * .22 * a)]), 1.3, taper=.4, wob=.2)
    ring = np.linspace(0, 2 * math.pi, 50, endpoint=False)
    for c, a, b in ((-.23, .272, .163), (.105, .152, .148), (.29, .082, .124)):         # clear ground round the body
        p.knock(g(np.stack([c + a * np.cos(ring), b * np.sin(ring)], 1)))
        over(g(np.stack([c + a * np.cos(ring), b * np.sin(ring)], 1)))
    t = np.linspace(0, 1, 40)                                           # abdomen, ringed
    h = .137 * np.sin(math.pi * np.clip(t * .93 + .06, 0, 1) ** .82) ** .62
    x = -.0 - .47 * t
    A = np.vstack([np.stack([x, h], 1), np.stack([x, -h], 1)[::-1]])

    def rings(X, Y):
        u, v = local(X, Y)
        k = (-u + .35 * v * v * 4) / .078
        return .55 * ((k % 1) > .5) - .16

    p.engrave(g(A), pitch=3.7, angle=ang + math.pi / 2, depth=.75, lo=.16, cross=.9, outline=2.8, tone=rings)
    a = np.linspace(0, 2 * math.pi, 50, endpoint=False)                 # thorax, furred
    TH = np.stack([.105 + .128 * np.cos(a), .122 * np.sin(a)], 1)
    p.engrave(g(TH), pitch=3.9, angle=ang + .9, depth=.8, lo=.2, outline=2)
    for _ in range(95):
        b, q = r(0, 2 * math.pi), r(.35, 1.0)
        c = np.array([.105 + .128 * q * math.cos(b), .122 * q * math.sin(b)])
        p.stroke(g([c, c + np.array([math.cos(b), math.sin(b)]) * r(.022, .04) + [-.008, 0]]), 1.7, taper=.8, wob=.2)
    HD = closed([(.235, .055), (.262, .1), (.3, .098), (.335, .05), (.345, 0), (.335, -.05), (.3, -.098), (.262, -.1), (.235, -.055)], .01)
    p.engrave(g(HD), pitch=3.6, angle=ang + 1.2, depth=.6, outline=2.4)
    for side in (-1, 1):
        E = np.stack([.285 + .034 * np.cos(a), side * (.083 + .021 * np.sin(a))], 1)
        p._poly(g(E))
        p._poly(g(np.stack([.292 + .01 * np.cos(a), side * (.083 + .005 * np.sin(a))], 1)), 0)
        p.stroke(g([(.335, side * .025), (.385, side * .07)]), 3.2, taper=.1, wob=.2)
        p.stroke(g([(.385, side * .07), (.45, side * (.075 + r(.02))), (.49, side * (.055 + r(.03)))]), 3, taper=.3, wob=.3)
        bd.line([tuple(map(float, c)) for c in g([(.33, side * .025), (.385, side * .07), (.49, side * .06)])], fill=255, width=9)
    p.inks.paste(INK, mask=black)
    return g([(.105, 0)])[0]


up = math.radians(-112)                                                 # the way the whole hive is going
others = [(92, 96), (352, 60), (608, 268), (826, 60), (1108, 72), (150, 330), (404, 330), (820, 470), (1160, 420), (70, 640), (330, 640), (560, 700),
          (150, 930), (330, 1010), (600, 1090), (900, 1010), (1200, 1130), (1180, 840)]
with inside(p, 0, 0, SX, 1125):
    for x, y in others:
        bee(x + r(10), y + r(10), up + r(.3), 196 * r(.96, 1.04))
    mark = bee(950, 662, math.radians(24), 208)

# ------------------------------------------------------------------ the hive from outside
skx, sky, SW, SH = 1662, 520, 214, 400                                  # middle, foot, half width, height
bands = 15
for k in range(bands):
    lo, hi = k / bands, (k + 1) / bands
    R = lambda u: SW * (1 - min(u, .999) ** 2.5) ** .5 * (1 + .03 * math.sin(u * 9))
    yb, yt = sky - SH * lo, sky - SH * hi
    rb, rt = R(lo), max(R(hi), 26)
    m = (rb + rt) / 2 + 5
    a = np.linspace(math.pi, 0, 60)
    sag = lambda q: q * .13
    low = np.stack([skx + rb * np.cos(a), yb + sag(rb) * np.sin(a)], 1)
    high = np.stack([skx + rt * np.cos(a), yt + sag(rt) * np.sin(a)], 1)
    poly = np.vstack([low, [(skx + m, (yb + yt) / 2)], high[::-1], [(skx - m, (yb + yt) / 2)]])
    p.knock(poly)
    for i in range(int(rb * .56)):                                      # straw, laid slantwise and bound
        c = -.98 + 1.96 * (i + r(.4)) / int(rb * .56)
        shade = .5 + .5 * c
        x_, f = skx + c * (rb + rt) / 2, math.sqrt(max(0, 1 - c * c))
        yl, yh = yb + sag(rb) * f, yt + sag(rt) * f
        if r(0, 1) < (.26 + .62 * shade) * (.6 if k == bands - 1 else 1):
            e = r(.0, .45) * (1 - shade)
            p.stroke([(x_ - 6, yl - 1), (x_ + 5, yl + (yh - yl) * (1 - e))], 1.2 + 1.5 * shade ** 1.4, taper=.5, wob=.3)
    p.stroke(low, 3.2, taper=.1, wob=.6, smooth_path=False)
    p.stroke(poly[59:62], 2.8, taper=0, wob=.2)
    p.stroke([poly[0], poly[-1], high[0]], 1.8, taper=0, wob=.2)
top = sky - SH
p.stroke(np.stack([skx + 26 * np.cos(np.linspace(math.pi, 2 * math.pi, 20)), top + 4 + 12 * np.sin(np.linspace(math.pi, 2 * math.pi, 20))], 1), 2.6, taper=0, wob=.3, smooth_path=False)
door = np.vstack([np.stack([skx - 46 + 27 * np.cos(np.linspace(math.pi, 2 * math.pi, 24)), sky - 6 + 40 * np.sin(np.linspace(math.pi, 2 * math.pi, 24))], 1),
                  [(skx - 19, sky + 26), (skx - 73, sky + 24)]])
p.facet(door, .9, .1, 3.8, 2.8)
with inside(p, SX, 0, 2000, SY):                                        # the bench it stands on
    p.facet([(1330, 545), (1976, 545), (2010, 588), (1296, 588)], .22, .02, 5.4, 2.6)
    p.facet([(1296, 588), (2010, 588), (2010, 618), (1296, 618)], .7, .02, 4.4, 2.6)
    p.facet([(1380, 618), (1424, 618), (1420, 700), (1384, 700)], .6, 1.5, 4.2, 2.4)
    p.facet([(1872, 618), (1916, 618), (1912, 700), (1876, 700)], .6, 1.5, 4.2, 2.4)

for pts in ([(1262, 436), (1296, 500), (1370, 566), (1500, 578), (1586, 562), (1614, 530)],
            [(1262, 946), (1296, 926), (1330, 884), (1382, y0 + LEAD * 4.6 - 9)]):      # outside, the same track in ink
    C = catmull(pts, 4)
    n = len(C)
    if pts[0][1] < SY:
        ribbon(p, C, 17, 0)
    ribbon(p, C + normals(C) * (1.1 * p.wave(n, 22) * np.minimum(1, np.arange(n) / 12))[:, None], 7 * (1 + .16 * p.wave(n, 20)))

p.cut(ellipse(*map(float, mark), DOT, DOT, 0, 90), SCARLET)
p.cut(ellipse(1384, y0 + LEAD * 4.6 - 9, DOT, DOT, 0, 90), SCARLET)
p.save(out("2-hive.png"))
