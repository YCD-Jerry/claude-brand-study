"""Stitches. The first row was set by somebody who could. The rest is the learner's. (Teaching, distillation, practice.)

Sentence:  nobody is in the room, and one can see how the afternoon went.
Sheets:    a strip of paper with a reel on it, and the blue cloth. The thread runs over the seam: black there, white here.
Exact:     the pattern, one row of red bars, all alike.
Marks:     every stitch below is a single stroke. The first rows wander, and one was picked out and done again; the last nearly holds.
Open:      the needle was left in the cloth. Somebody means to come back.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from plate import *
from carve import *

p = Plate(2000, 1125, paper=BONE, seed="stitches")
paper, cloth = p.tile(0, 0, .3, 1, BONE), p.tile(.3, 0, 1, 1, CYANOTYPE, ink=CHALK)
X0, X1, STEP = 720, 1880, 82
for x in range(X0, X1, STEP):
    p.bar(x, 170, 50, 10, 0, SCARLET, 1)

rows = [292, 414, 536, 658, 780, 902]
last = None
for k, y in enumerate(rows):
    off = [1, .82, .55, .36, .2, .1][k]                                              # how far the hand is from the pattern
    x, drift = X0 + p.r(16) * off, p.wave(40, 7) * 26 * off
    i = 0
    while x < (X1 - 40 if k < 5 else 1330):
        length = 50 + p.r(24) * off
        a, b = drift[i], drift[i + 1] + p.r(13) * off
        picked = k == 1 and 5 <= i <= 7
        if picked:                                                                   # taken out again: only the holes are left
            for q in ((x, y + a), (x + length, y + b)):
                p.stroke([np.add(q, (-3, -1)), np.add(q, (3, 1))], 6, taper=0, smooth_path=False)
            a, b = a * .2 + 20, b * .2 + 18
        p.stroke([(x, y + a), (x + length / 2, y + (a + b) / 2 - 2), (x + length, y + b)], 10, taper=.22, wob=.7, press=.22)
        last = x + length, y + b
        x, i = x + length + (32 + p.r(20) * off), i + 1

# the reel, half used, and the thread that comes from it
R = Form(.15, tall=9, along=(0, 1, 0))
for s in (-1, 1):
    R.ball((0, s * 3.7, 0), (3.3, .62, 3.3), k=.1)
R.ball((0, 4.3, 0), (.6, 1.6, .6), cut=True, k=.1)
W = Form(.3, tall=9, along=(.05, 1, 0), dark=.16)
W.bone((0, -3, 0), (0, 3, 0), 2.1, 2.1, k=.3)
W.ball((0, -.6, 0), (2.45, 2.4, 2.45), k=1)
for s in (-1, 1):
    W.ball((0, s * 5.4, 0), (6, 2, 6), edge=.1, cut=True, k=.1)
W.folded(lambda x, y, z: .07 * np.cos(y * 13) + .07, .15)
R.limb(W, 0)
carve(p, R, 292, 560, 430, nod=22, lean=-7, pitch=5, w=2.1, q=1, light=(-.6, -.5, .62))
p.stroke([(372, 600), (430, 700), (400, 850), (290, 930), (330, 1030), (520, 1040), (690, 980), (900, 1010), (1150, 1050), (1420, 1010), (1545, 930)],
         4.2, taper=0, wob=.9, press=.2)
# the needle lies in the cloth: in, under, out
a, u = np.array([1545, 930.]), unit((-1, -.13))
nrm = np.array([-u[1], u[0]])
shape = lambda s, e, w0, w1: [a + u * s + nrm * w0, a + u * e + nrm * w1, a + u * e - nrm * w1, a + u * s - nrm * w0]
eye = a + u * 2
p.engrave(shape(-20, 98, 9, 8), pitch=3.4, angle=.12, depth=.4, holes=[ellipse(*eye, 13, 3.4, math.atan2(*u[::-1]))])
p.engrave(shape(140, 238, 7, .8), pitch=3.4, angle=.12, depth=.4)
p.save(Path(__file__).with_suffix(".jpg") if len(sys.argv) < 2 else sys.argv[1])
