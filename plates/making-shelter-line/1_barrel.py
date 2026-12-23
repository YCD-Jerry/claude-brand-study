"""How Shelter line was made, plate 1: the taps.

Sentence   A song goes into the machine one touch at a time, by hand.
Sheets     1 rose: the works of a musical box, comb and barrel. 2 bone: the chart it was pinned from.
Object     makers of barrel organs and musical boxes marked the tune on ruled paper, then drove a pin for every mark.
Data       the blue marks are not invented: they are the 373 taps the author made to bars 1-63 of the song, at the moment
           the finger really came down. One column is one bar, one ruled line is a sixteenth. On the barrel, the same
           373 taps after they were moved to the nearest sixteenth.
Repeats    columns, teeth, pins; every fourth bar of the intro and the drops is full. Three bars, 20, 32 and 52, were left without a tap.
Crosses    the barrel, over the seam. The blue line begins at the first tap, goes from bar to bar and leaves for plate 2.
Papers     ROSE, BONE; the only colour is the blue pen, and it is always the author's hand.
"""
import json

from common import *

p = Plate(2000, 1125, paper=ROSE, seed="making-1")
r = p.r
SEAM = 512
p.tile(0, 0, 1, SEAM / 1125, ROSE)
p.tile(0, SEAM / 1125, 1, 1, BONE)

T = json.load(open(os.path.join(ROOT, "taps.json")))
hand, beat = np.array(T["hand"]), np.array(T["beat"])
bar = (beat // 4).astype(int)
COL = lambda i: 24 + 27 * i
END = 1742                                                              # the barrel's right end
YC, R = 428, 152                                                        # its axis and radius
Y0, U = 652, 118                                                        # the chart: first beat, one beat

# ------------------------------------------------------------------ the chart: ruled by machine, marked by hand
rules, d = layer(p)
for k in range(17):
    y = Y0 + U * k / 4
    d.line([(0, y * SS), (p.w * SS, y * SS)], fill=255 if k % 4 == 0 else 120, width=4 if k % 4 == 0 else 2)
for i in range(64):
    x = COL(i) - 13.5
    d.line([(x * SS, (Y0 - 34) * SS), (x * SS, p.h * SS)], fill=130 if i % 4 else 235, width=2)
p.ground.paste((150, 126, 112), mask=rules.resize((p.w, p.h), Image.BOX).point(lambda v: int(v * .62)))

# ------------------------------------------------------------------ the comb
base = lambda x: 58 + 82 * np.clip(x / END, 0, 1) ** .8                 # long teeth for the low notes, short for the high
TIP = YC - R - 7
for i in range(63):
    x, y = COL(i), base(COL(i)) - 4
    w = 9.2 + r(.3)
    p.facet([(x - w, y), (x + w, y), (x + w * .92, TIP - 34), (x + 3.2, TIP), (x - 3.2, TIP), (x - w * .92, TIP - 34)], 0, math.pi / 2, 4.6, 1.8)
    p.stroke([(x + w * .66, y + 4), (x + w * .62, TIP - 36), (x + 2, TIP - 4)], 3.6, taper=.1, wob=.15)
    p.stroke([(x + w * .18, y + 6), (x + w * .16, y + (TIP - y) * r(.3, .62))], 1.5, taper=.7, wob=.15)
xs = np.linspace(-8, END - 18, 90)
p.engrave(np.vstack([np.stack([xs, base(xs)], 1), [(END - 18, -8), (-8, -8)]]), pitch=4, angle=.047, depth=0, bend=0, lo=.05, cross=1, outline=3.2,
          tone=lambda X, Y: np.clip(.1 + .62 * smooth(-34, 0, Y - base(X)) + .16 * smooth(30, 0, Y), 0, 1) - .37)
for x in (150, 560, 980, 1400, 1650):                                   # the screws that hold it
    y, q = base(x) * .42, 21
    p.engrave(ellipse(x, y, q, q, 0, 80), pitch=3.6, angle=.5, depth=.55, outline=2.8)
    a = r(0, 3.1)
    u = np.array([math.cos(a), math.sin(a)])
    n = np.array([-u[1], u[0]])
    c = np.array([x, y])
    S = np.array([c - u * q * .9 - n * 3, c + u * q * .9 - n * 3, c + u * q * .9 + n * 3, c - u * q * .9 + n * 3])
    p._poly(S)

# ------------------------------------------------------------------ the arbor and its key
p.engrave([(END, YC - 22), (END + 86, YC - 22), (END + 86, YC + 22), (END, YC + 22)], pitch=4.4, angle=0, depth=0, bend=0, lo=.05, cross=1, outline=2.8,
          tone=lambda X, Y: np.clip(.1 + .8 * ((Y - YC + 6) / 28) ** 2, 0, .9) - .37)
KX = END + 142
key = closed([(KX - 62, YC - 24), (KX - 40, YC - 34), (KX - 46, YC - 74), (KX - 28, YC - 116), (KX + 14, YC - 122), (KX + 40, YC - 88), (KX + 36, YC - 44),
              (KX + 26, YC), (KX + 36, YC + 44), (KX + 40, YC + 88 - 12), (KX + 14, YC + 108), (KX - 28, YC + 104), (KX - 46, YC + 70), (KX - 40, YC + 34), (KX - 62, YC + 24)])
eyes = [ellipse(KX - 2, YC - 78, 21, 23, .1, 50), ellipse(KX - 2, YC + 68, 21, 21, -.1, 50)]
p.engrave(key, pitch=4.8, angle=.5, depth=.45, outline=3.2, holes=eyes)

# ------------------------------------------------------------------ the barrel
th = lambda Y: np.arcsin(np.clip((Y - YC) / R, -1, 1))


def brass(X, Y):
    a = th(Y)
    v = .16 + .42 * smooth(.1, 1.3, a) + .36 * smooth(-1.0, -1.5, a) - .24 * np.exp(-((a + .52) / .22) ** 2) - .1 * smooth(1.38, 1.5, a)
    return v + .22 * smooth(END - 34, END - 30, X) * (1 - smooth(END - 27, END - 23, X)) - .37


p.engrave([(-12, YC - R), (END, YC - R), (END, YC + R), (-12, YC + R)], pitch=4.2, angle=.002, depth=0, bend=0, lo=.05, cross=.92, outline=3.4, tone=brass)
ANG = lambda b: math.radians(-74 + 148 * b / 4)
for b, k in zip(beat, bar):
    a, x = ANG(b - 4 * k), COL(k)
    y, y2 = YC + R * math.sin(a), YC + (R + 13) * math.sin(a)
    q = 5.4
    p.knock(ellipse(x, (y + y2) / 2, q + 2.6, q + 2.6, 0, 30))
    p._poly(np.array([(x - 3.4, y), (x + 3.4, y), (x + 2.6, y2), (x - 2.6, y2)]))
    p._poly(ellipse(x, y2, q, q * max(.6, math.cos(a)), 0, 30))
    p._poly(ellipse(x - 1.7, y2 - 1.6, 1.7, 1.4, 0, 12), 0)
p.engrave([(-12, YC + R + 2), (END - 6, YC + R + 2), (END - 22, YC + R + 28), (-12, YC + R + 28)], pitch=4.6, angle=0, depth=0, bend=0, lo=.05, cross=1, outline=0,
          tone=lambda X, Y: .62 * (1 - smooth(YC + R, YC + R + 28, Y)) + .04 - .37)                      # its shadow on the paper

# ------------------------------------------------------------------ the hand
m, d = layer(p)
first = {}
for h, k in zip(hand, bar):
    x, y = COL(k) + r(1.6), Y0 + U * (h - 4 * k)
    first.setdefault(k, (x, y))
    q = 7.2 * (1 + r(.16))
    a = np.linspace(0, 2 * math.pi, 12, endpoint=False)
    rad = q * (1 + .13 * p.R.uniform(-1, 1, 12))
    B = closed(np.stack([x + rad * np.cos(a), y + rad * np.sin(a) * 1.06], 1), 1.5) * SS
    d.polygon([tuple(map(float, c)) for c in B], fill=255)
blue(p, m)
way = [first[k] for k in sorted(first)]
thread(p, way + [(1748, way[-1][1] + 6), (1830, 640), (1912, 566), (2010, JOIN_1)], gap=0)
p.save(out("1-barrel.png"))
