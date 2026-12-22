"""Shell. Somebody lives a long way inland and has kept it. (Homesickness, distance, belonging, what one carries along.)

Sentence:  it has lain on this table for sixty years, and it still sounds.
Sheets:    halves. Dry paper, with nothing else on it. Night: calm water up to the horizon.
Seam:      it runs through the shell. Here it is a thing, black line on paper; there it is the sea, white line on blue.
Breaks:    a few roofs on the far shore, all drawn by hand, all a little different; one is cut from yellow paper. That one.
Trace:     pencil lines on the paper: somebody has drawn round it, twice, and it was not lying in quite the same place.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from plate import *
from carve import *

SEAM, HORIZON, E, DEEP = 1000, 520, 31, (30, 66, 116)                          # E: pixels to the centimetre


def whelk(dark):
    """16 long, the tip up, the mouth towards -x; like almost every whelk it winds to the right."""
    tip, whole, step = 10.5, 12.6, .6                                          # each turn is .6 of the one before
    F = Form(1.6, tall=18, along=(0, 1, 0), dark=dark)
    F.bone((0, 2.2, 0), (0, 10.2, 0), 3.35, .16, k=1.2)
    F.ball((0, .3, 0), (4.35, 4.3, 4.2))
    F.bone((0, -1.2, 0), (1.3, -5, 0), 3.1, 1.2, k=1.8)

    def relief(x, y, z):
        a = np.arctan2(x, z)
        w = -np.log(np.maximum(tip - y, .05) / whole) / math.log(1 / step) - a / (2 * math.pi)
        n, f = np.floor(w), w - np.floor(w)                                    # which turn it is, and how far up in it
        belly = np.where((w < 1) & (f <= .5), 1, np.sin(np.pi * f) ** .55)     # it swells between two seams; the last turn has only one
        knobs = np.maximum(np.cos((a + 2 * math.pi * n) * 9.4), 0) ** 1.5 * np.exp(-((f - .62) / .16) ** 2)
        size = np.clip((tip - y) / 7.5, .02, 1) * (.15 + .85 * smooth(-6, -2, y))
        return (.66 * belly + .5 * knobs + .03 * (1 + np.cos(f * 14 * math.pi))) * size

    def winding(x, y, z):                                                      # and the graver follows it
        a = np.arctan2(x, z)
        return -(tip - y) * step ** (-a / (2 * math.pi)) + .35 * np.hypot(x, z), a * 4
    return F.folded(relief, 1.3).flowing(winding)


def sea(p, lamp):
    """The lines lie close at the horizon and part towards us; where the light lies on them they swell."""
    n, y, gap = 420, HORIZON, 3.4
    x = np.linspace(SEAM - 4, p.w + 4, n)
    p.ribbon(np.stack([x, HORIZON + .5 * p.wave(n, 60)], 1), 2.1)
    while y < p.h + 30:
        y, gap = y + gap, gap * 1.075
        d = (y - HORIZON) / (p.h - HORIZON)
        off = x - lamp + p.r(7 + 10 * d)
        reach = np.where(off < 0, p.r(.6, 1.45), p.r(.6, 1.45)) * (13 + 100 * d)
        light = np.exp(-(off / reach) ** 2) * np.clip(.75 + 1.1 * p.wave(n, 7), 0, 1.3)
        w = .5 + 2.2 * np.clip(p.wave(n, p.r(22, 48)) + .12, 0, 1) * (.62 - .3 * d) + light * (3.2 + 5.5 * d)
        p.ribbon(np.stack([x, y + p.wave(n, 44 - 20 * d) * (.8 + 6 * d)], 1), np.where(w < 1.05, 0, w))


def roofs(p, home):
    land = catmull([(1430, 521), (1520, 511), (1610, 502), (1700, 498), (1790, 503), (1880, 513), (1960, 521)], 4)
    p.knock(land)
    p.stroke(land, 1.7, taper=.5, wob=.8, smooth_path=False)
    for i, (x, s) in enumerate(((1572, .84), (1650, 1.02), (1722, -.92), (1786, .76))):
        at = lambda *q: np.array([(x + (a - 28) * s, HORIZON - 3 - b * abs(s)) for a, b in q])
        house = at((0, 0), (0, 17), (-3, 15), (11, 36), (34, 36), (34, 45), (41, 45), (41, 36), (46, 36), (58, 15), (54, 15), (54, 0))
        if i == home:
            p.cut(house, SUN, alpha=1)
            continue
        p.knock(house)
        p.facet(at((11, 36), (46, 36), (58, 15), (24, 15)), .62, math.copysign(.35, s), 4.2, 1.5)
        for part in (at((0, 0), (0, 17), (11, 34), (22, 17), (22, 0), (0, 0)), at((22, 0), (22, 15), (54, 15), (54, 0), (22, 0)),
                     at((34, 36), (34, 45), (41, 45), (41, 36))):
            p.stroke(part, 1.6, taper=0, wob=.4, smooth_path=False)


p = Plate(2000, 1125, paper=BONE, seed="shell")
dry, night = p.tile(0, 0, .5, 1, BONE), p.tile(.5, 0, 1, 1, DEEP, ink=CHALK)
at = dict(x=930, y=590, size=960, turn=20, nod=8, lean=52)
with p.inside(*night):
    sea(p, 1660)
    roofs(p, 1)
    carve(p, whelk(0), light=(.75, -.45, .5), white=True, cross=1, pitch=6.2, w=2.4, q=1, **at)
with p.inside(*dry):
    for dx, dy, turn in ((-26, 20, 0), (-62, -14, 3)):                               # drawn round, a long time ago
        for q in silhouette(p, whelk(0), at["x"] + dx, at["y"] + dy, 990, 20, 8, 52 + turn, smooth=5):
            p.pencil(q, 2.4, alpha=.5)
    carve(p, whelk(.06), light=(-.5, -.6, .7), pitch=6.2, w=2.4, q=1, paper=BONE, **at)
p.save(Path(__file__).with_suffix(".jpg") if len(sys.argv) < 2 else sys.argv[1])
