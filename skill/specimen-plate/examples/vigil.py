"""Vigil. One candle, five times, on the night somebody sat up. (On-call, care, waiting, reliability.)

Sentence:  whoever it was, they stayed until it was light.
Sheets:    four fifths of night in white line, one fifth of morning in black. The foot of the wall runs through.
Marks:     the candle is carved, and what ran down it is another shape every time.
Exact:     four flames, cut with one knife, all alike. The fifth is out, and only its smoke is drawn by hand.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from plate import *
from carve import *

p = Plate(2000, 1125, paper=NIGHT, seed="vigil")
night, morning = p.tile(0, 0, .8, 1, NIGHT, ink=CHALK), p.tile(.8, 0, 1, 1, PEACH)
FOOT, CM = 905, 30


def candle(tall, burnt):
    """`tall` centimetres are left of it; `burnt` 0..1 says how much has run down."""
    F = Form(.35, tall=10, along=(0, 1, 0), dark=-.05)
    F.bone((0, .3, 0), (p.r(.1), tall, 0), 1.75, 1.7, k=.2)
    F.ball((0, tall + 1.4, 0), (1.32, 2, 1.32), cut=True, k=.4)                      # the hollow at the top
    F.ball((p.r(.9), tall + .9, 1.6), (.8, 1.1, .9), cut=True, k=.5)                 # and where it ran over
    for _ in range(int(2 + 7 * burnt)):
        a, top = p.r(-1.5, 1.5), tall * p.r(.72, 1.)
        end = max(top - p.r(.35, .95) * tall * (.5 + burnt), .4)
        s, c = 1.72 * math.sin(a), 1.72 * math.cos(a)
        F.bone((s, top, c), (s * 1.06, end, c * 1.06), .2, .34, k=.5)
        F.ball((s * 1.08, end, c * 1.08), (.4, .55, .4), k=.4)
    if burnt:                                                                        # what lies round its foot
        for a in np.linspace(0, 2 * math.pi, 9)[:-1]:
            r = (1.6 + 1.9 * burnt) * p.r(.75, 1.15)
            F.ball((r * math.cos(a), .15, r * math.sin(a) * .8), (1.3 * burnt + .5, .35 + .35 * burnt, 1.1), k=.8)
    F.bone((0, tall - .8, 0), (.12, tall + .75, 0), .1, .09, k=0)
    F.ball((0, -6, 0), (14, 6, 14), edge=.05, cut=True, k=.05)                       # it stands on a table
    F.points["wick"] = (.12, tall + .8, 0)
    return F


for box in (night, morning):
    with p.inside(*box):
        p.ruled((-20, FOOT + 6), (2020, FOOT + 2), 2.6, dry=.2)
for i, (tall, burnt) in enumerate(((21, 0), (16, .3), (10.6, .6), (5.8, .85), (2.2, 1))):
    x = 210 + 395 * i
    day = i == 4
    with p.inside(*(morning if day else night)):
        F = candle(tall, burnt)
        G = carve(p, F, x, FOOT, 10 * CM, nod=12, pitch=5, w=2.1, q=1, white=not day, light=(-.6, -.5, .62) if day else (.5, -.72, .5))
    wx, wy = G.points["wick"][:2]
    if day:
        t = np.linspace(0, 1, 160)
        for s in (1, -1):
            p.stroke(np.stack([wx + (10 + 62 * t) * np.sin(t * 9 + .4) * t ** .7 + s * 7 * np.sin(t * 6), wy - 6 - 620 * t], 1),
                     2.4, taper=.7, wob=1, dry=.25, smooth_path=False)
    else:
        q = closed([(wx, wy + 16), (wx + 19, wy - 14), (wx + 13, wy - 52), (wx + 1, wy - 98), (wx - 12, wy - 52), (wx - 19, wy - 14)])
        p.cut(q, SUN, 1)
p.save(Path(__file__).with_suffix(".jpg") if len(sys.argv) < 2 else sys.argv[1])
