"""Again. A page on which somebody tried to draw a circle. (Iteration, reasoning, training, not giving up.)

Sentence:  the sixteenth is not perfect either, but it was allowed to stay.
Sheets:    two thirds of a workbook page, and one blue field. The last circle, the large one, runs over the seam and turns white.
Marks:     no two alike: open, flat, twice round, crossed out. They get better as one reads on, and not always.
Exact:     one flat disc in the middle of the last: the only place that was right from the start.
Trace:     a cup stood here, and a thumb had ink on it.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from plate import *
from traces import *

p = Plate(2000, 1125, paper=IVORY, seed="again")
page, field = p.tile(0, 0, .66, 1, IVORY), p.tile(.66, 0, 1, 1, AZURE, ink=CHALK)
p.grid(*page, 46, (120, 140, 160), .32)

for r, a in ((150, .5), (146, .35)):                                                 # where the cup stood
    n = 200
    t = np.linspace(.4, 2 * math.pi - .5, n)
    p.pencil(np.stack([330 + r * np.cos(t), 960 + r * .985 * np.sin(t)], 1), 9, (150, 104, 62), a)


def attempt(x, y, r, bad, w=3.2, dry=0.):
    """Round by free hand: `bad` 1 is the first try of all."""
    n, start = 180, p.r(-.5, .4) - 1.6
    a = start + np.linspace(0, 2 * math.pi + p.r(.5) * bad + .06, n)
    tilt = p.r(0, 3)
    rad = r * (1 + .15 * bad * np.cos(2 * (a - tilt)) + .06 * bad * np.cos(3 * a + p.r(0, 6)) + .035 * bad * p.wave(n, 26))
    rad = rad + np.linspace(0, p.r(30) * bad, n)
    p.stroke(np.stack([x + rad * np.cos(a), y + rad * np.sin(a)], 1), w, taper=.08, wob=.6, dry=dry, smooth_path=False, press=.4)


k = 0
for j, y in enumerate((170, 400, 630)):
    for i in range((6, 5, 4)[j]):
        bad = [1, .9, 1.1, .7, .85, .6, .62, .7, .4, .55, .36, .3, .5, .24, .28, .17][k]
        x, r = 140 + 196 * i + p.r(12), 78 + p.r(7)
        attempt(x, y + p.r(12), r, bad, dry=(.45 if k in (4, 9) else 0))
        if k in (2, 7):
            attempt(x + 4, y, r * .96, bad * .7)                                     # once more round
        if k in (1, 4, 12):                                                          # no
            p.stroke([(x - 70, y - 62 + p.r(9)), (x + 72, y + 60 + p.r(9))], 4, wob=1.6)
            if k != 4:
                p.stroke([(x + 66, y - 66 + p.r(9)), (x - 62, y + 70 + p.r(9))], 4, wob=1.6)
        k += 1

X, Y, R = 1320, 650, 372
p.pencil([[(X - R - 60, Y + 3), (X + R + 50, Y - 4)], [(X - 5, Y - R - 50), (X + 4, Y + R + 60)]], 2, alpha=.6)
p.knock(ellipse(X, Y, R - 4, R - 4))
attempt(X, Y, R, .035, 6.5)
attempt(X + 3, Y - 2, R - 3, .05, 3, .5)
p.dot(X, Y, 34, SCARLET, 1)
thumbprint(p, 690, 960, 170, angle=24, press=.55)
p.save(Path(__file__).with_suffix(".jpg") if len(sys.argv) < 2 else sys.argv[1])
