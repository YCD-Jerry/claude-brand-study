"""Shell. Somebody old, a long way inland, holds the sea to one ear. (Homesickness, distance, belonging, what one carries along.)

Sentence:  left the coast when young, and still holds it to the ear at eighty.
Sheets:    halves. Dry paper: a bowed head, the eyes shut. Night: calm water up to the horizon, which lies at the height of the ear.
Seam:      it runs through the shell. Here it is a thing in a hand, black line on paper; there it is the sea, white line on blue.
           The body is left out over there on purpose.
Breaks:    a few roofs on the far shore, all drawn by hand, all a little different; one is cut from yellow paper. That one.
Withheld:  the light is behind the one who longs for it. It is heard, not seen.
True:      what one hears in a shell is not the sea, but the room one is sitting in.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from plate import *
from carve import *
from bodies import *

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


def held(ear, out, dark):
    """The shell with its mouth on the ear, and the hand that has it there."""
    S, u, s = Form(1.5, tall=22), unit((.7, .7, .1)), 1.32
    x = unit(out - u * (out @ u))
    mid = ear + x * 4.7 * s + u * .3 * s
    S.limb(whelk(dark).moved(np.stack([x, u, np.cross(x, u)], 1), mid, s), 0)
    h = hand("hold", "left", old=.85, hold=3.5 * s, wrist=(30, -24), arm=40)
    S.limb(grasp(h, mid - u * 1.4 * s, (.97, .22, .1), (.6, -.75, .35), palm=1, roll=-40), 0)
    S.points["shell"] = mid
    return S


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
who = bust(look=(-6, 11, 13), hair="knot", old=1, smile=.15, dark=.15).moved(pose(-34))
ear = who.points["ear right"]
out = unit(ear - who.points["ear left"])
S = held(ear, out, 0)
at = 900 - S.points["shell"][0] * E, HORIZON + ear[1] * E, 22 * E
with p.inside(*night):
    sea(p, 1660)
    roofs(p, 1)
    carve(p, S, *at, light=(.75, -.45, .5), white=True, cross=1, pitch=5.8, w=2.3, q=1)
S = held(ear, out, .3)
S.limb(who, 0)
with p.inside(0, 850, 330, p.h):                                               # the shoulder was never finished
    sketch(p, who, *at, least=100)
with p.inside(*dry):
    carve(p, S, *at, light=(-.5, -.5, .8), finish=fade((330, 850), (70, 1070)), pitch=5.8, w=2.3, q=1,
          tone=lambda x, y, T: T + .32 * smooth(850, 1010, x) * smooth(800, 900, y))       # the forearm turns away from the light
p.keep_clean(330, 180, 700, 760)
p.save(Path(__file__).with_suffix(".jpg") if len(sys.argv) < 2 else sys.argv[1])
