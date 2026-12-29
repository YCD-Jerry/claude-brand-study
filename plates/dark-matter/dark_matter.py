"""Dark matter: the bough is bent by six pears, and one of them can be seen.

Sentence   Nobody has seen it. Something is known to hang there, because the bough hangs lower than one pear can pull it.
Sheets     1 bone: what can be seen, engraved and coloured. 2 night: the same bough as a white photogram.
Object     a fruiting bough of the common pear. Every fruit hangs plumb from its spur, whatever the bough does.
Repeats    the pear, six times, one size. One is carved and coloured; five are only a darker place in the dark.
           Five to one is the measured ratio of dark to ordinary matter (about 5.4 to 1).
Breaks     the red rule: from where the bough ought to be to where it is. It is all that has ever been observed.
Traces     the pencil line, drawn twice, of somebody who worked out how one pear would bend it; the stub of a side shoot, pruned.
Crosses    the bough, over the seam, from ink to white.
Papers     BONE, NIGHT; accent SCARLET.
"""
import os
import sys

HOME = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HOME, "..", "..", "skill", "specimen-plate", "scripts"))
from plate import *
from nature import *
from nature import _tint
from carve import *

Q = float(os.environ.get("Q", 1))
p = Plate(2000, 1125, paper=BONE, seed="dark-matter")
SEAM = .38
left = p.tile(0, 0, SEAM, 1, BONE)
right = p.tile(SEAM, 0, 1, 1, NIGHT, ink=CHALK)
UNSEEN = (64, 57, 57)
HIGH = 288                                                                     # every pear, stalk not counted


def bough(sag, n=700, length=2010, x=-60, y=520):
    """A beam held at the left: the same length of wood, bent more or less by what hangs on it."""
    s = np.linspace(0, 1, n)
    a = np.radians(-25 + sag * s ** 1.5 + 5 * np.sin(s * 9))
    d = length / (n - 1)
    return np.stack([x + np.cumsum(np.cos(a)) * d, y + np.cumsum(np.sin(a)) * d], 1)


REAL, OUGHT = bough(86), bough(33)
at = lambda s: REAL[int(s * (len(REAL) - 1))]
girth = lambda s: 31 - 25 * np.asarray(s) ** .8                                # half the thickness


# ------------------------------------------------------------------ the pear, once as a body and once as its outline
def pear():
    F = Form(2.2, tall=10, along=(0, 1, 0), dark=.04)
    F.ball((0, -6.5, 0), (3.45, 3.4, 3.45))
    F.ball((0, -2.6, 0), (1.75, 2.7, 1.75))
    return F


HALF = [(0, .1), (.6, .02), (1.25, -.55), (1.62, -1.7), (1.95, -3), (2.7, -4.3), (3.4, -5.7), (3.5, -7), (3, -8.6), (1.9, -9.65), (.7, -9.95), (0, -9.85)]
SHAPE = closed(HALF + [(-x, y) for x, y in HALF[-2:0:-1]], .06)
outline = lambda x, y: np.array([x, y]) + SHAPE * [HIGH / 10, -HIGH / 10]

SEEN = (.335, 74)                                                              # where on the bough, and how long its stalk
DARK = [(.487, 62), (.592, 86), (.697, 60), (.808, 78), (.925, 52)]

for s, l in DARK:                                                              # exact, all alike, and all but invisible
    x, y = at(s)
    p.ground.paste(UNSEEN, mask=p._mask(outline(x, y + l)))

# ------------------------------------------------------------------ the pencil: where one pear would leave the bough
p.bare = p.ground.copy()                                                       # what lies under a leaf: the sheet, without the pencil
for box, c, al in ((left, SEPIA, .75), (right, CHALK, .8)):
    with p.inside(*box):
        N, h = normals(OUGHT), girth(np.linspace(0, 1, len(OUGHT)))[:, None]
        for k, w in ((1, 2.6), (-1, 2.6)):                                      # its two edges, and a first try a little beside them
            p.pencil([(OUGHT + N * h * k * .8)[::6]], w, c, al)
        p.pencil([(OUGHT + [0, 9] + N * h * .8 + np.stack([0 * h[:, 0], 6 * np.sin(np.linspace(0, 7, len(h)))], 1))[90:-40:6]], 1.7, c, al * .6)


def wood(white):
    N = normals(REAL)
    s = np.linspace(0, 1, len(REAL))
    R0 = np.random.default_rng(5)
    knots = sum(5 * np.exp(-((s - k) / .008) ** 2) for k in [q for q, _ in DARK + [SEEN]] + [.12, .2, .27, .41, .53, .64, .76, .87])
    rad = girth(s) + knots * (1.1 - .6 * s) - 4 * np.clip((s - .985) / .015, 0, 1) + catmull_1d(R0.uniform(-1, 1, 60), len(s)) * 1.3
    # a side shoot that somebody has pruned
    if white:
        p.ribbon(REAL, rad * 2)
        for k in np.linspace(-.55, .75, 6):                                   # a photogram keeps the grooves of the bark, here and there
            i = int(R0.uniform(290, 330))
            while i < len(s) - 40:
                j = min(len(s) - 5, i + int(R0.uniform(20, 70)))
                p.ribbon((REAL + N * (rad * k)[:, None])[i:j], 1.5 * np.sin(np.linspace(0, np.pi, j - i)) + .5, 70)
                i = j + int(R0.uniform(15, 80))
    else:
        a = at(.185)
        stub = catmull([a, a + [26, -50], a + [40, -94]], 4)
        B = np.vstack([REAL + N * rad[:, None], (REAL - N * rad[:, None])[::-1]])
        _tint(p, np.vstack([stub + normals(stub) * 18, (stub - normals(stub) * 18)[::-1]]), (170, 138, 104), .6, (3, 1))
        p.tube(stub, [22, 18, 20], cap=True)
        _tint(p, B, None, 1)
        _tint(p, B, (170, 138, 104), .6, (2, 3))
        p.tube(REAL[::12], rad[::12], bark=.9)


def spur(s, l, white):
    """A short woody spur, and the stalk below it, which hangs plumb."""
    x, y = at(s)
    g = float(girth(s))
    P = catmull([(x, y), (x + 1, y + g + 8), (x + 3, y + (g + l) / 2 + 8), (x, y + l + 7)], 2)
    below = (P[:, 1] - y - g) / (l - g)                                        # 0 at the bark, 1 at the fruit
    p.ribbon(P, 7 + 11 * np.exp(-np.maximum(below, 0) * 4) + 3 * np.maximum(below - .75, 0))


LEAVES = [(.05, -1, 215), (.10, 1, 200), (.135, -1, 215), (.215, 1, 215), (.265, -1, 235), (.295, 1, 160), (.365, -1, 225), (.395, 1, 215), (.445, -1, 215),
          (.52, -1, 230), (.53, 1, 160), (.60, -1, 205), (.655, 1, 150), (.68, -1, 215), (.76, -1, 180), (.84, -1, 190), (.90, -1, 150), (.965, -1, 150)]


def leaves(white):
    R0 = np.random.default_rng(11)
    for i, (s, side, size) in enumerate(LEAVES):
        x, y = at(s)
        d = at(min(1, s + .01)) - at(s - .01)
        a = math.degrees(math.atan2(d[1], d[0])) + side * R0.uniform(48, 72)
        leaf_of(p, "ovate", x, y, a, size * R0.uniform(.9, 1.05), FOLIAGE[(0, 1, 2, 0, 3)[i % 5]], -side * 24, i, .2, white, .92)
    d = REAL[-1] - REAL[-8]
    leaf_of(p, "ovate", *REAL[-1], math.degrees(math.atan2(d[1], d[0])), 150, FOLIAGE[1], 10, 77, .1, white, .9)


for box, white in ((left, False), (right, True)):
    with p.inside(*box):
        leaves(white)
        for s, l in [SEEN] + DARK:
            spur(s, l, white)
        wood(white)

# ------------------------------------------------------------------ the one that can be seen
x, y = at(SEEN[0])
y += SEEN[1]
O = outline(x, y)
p.knock(O)
_tint(p, O, None, 1)
_tint(p, O, (226, 178, 78), .92, (3, 2))
blush = ImageChops.multiply(p._mask(O), p._mask(ellipse(x + 66, y + 190, 42, 84, .2), 20))
p.ground.paste((206, 98, 60), mask=blush.point(lambda v: int(v * .62)))
carve(p, pear(), x, y, HIGH, turn=20, pitch=4.4, w=1.9, q=Q)
p.ribbon(catmull([(x + 3, y - 24), (x + 2, y - 8), (x, y + 8)], 2), 7)
for dx in (-9, -3, 4, 10):                                                     # what is left of the flower
    p.stroke([(x + dx * .4, y + HIGH * .985), (x + dx, y + HIGH + 9 - abs(dx) * .3)], 2.6, taper=.5)
p.keep_clean(x - 110, y - 10, x + 110, y + HIGH)

# ------------------------------------------------------------------ the exact mark: how much lower it hangs
tip, end = REAL[-1], OUGHT[-1]
X = 1900
with p.inside(*right):
    p.pencil([(end[0] - 70, end[1]), (X + 34, end[1])], 2, CHALK, .8)
    p.pencil([(tip[0] - 20, tip[1]), (X + 34, tip[1])], 2, CHALK, .8)
p.bar(X, end[1], tip[1] - end[1], 11, 90, SCARLET, 1)
print("real", tip, "ought", end)
p.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HOME, "dark-matter.png"))
