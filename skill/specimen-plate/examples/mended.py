"""Mended. A bowl broke, and somebody sat down and put it together again. (Failure, repair, incidents, forgiving.)

Sentence:  it was easier to buy another one.
Sheets:    halves. Paper, and the dark. The bowl stands across the seam and changes from black line to white line.
Exact:     the joints, filled with flat gold. They follow the break, which nobody planned.
Trace:     the rim is chipped where people drank; one sherd was never found and is gold altogether.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from plate import *
from carve import *

p = Plate(2000, 1125, paper=BONE, seed="mended")
left, right = p.tile(0, 0, .5, 1, BONE), p.tile(.5, 0, 1, 1, NIGHT, ink=CHALK)

B = Form(.4, tall=12, along=(0, 1, 0), dark=.06)
B.ball((0, 0, 0), (9, 8, 9))
B.ball((0, 7.2, 0), (14, 5, 14), edge=.1, k=.35, cut=True)
B.ball((0, 1.2, 0), (8.35, 7.9, 8.35), k=.25, cut=True)
B.bone((0, -8.4, 0), (0, -7.2, 0), 3.7, 3.4, k=.5)                                   # the foot
B.folded(lambda x, y, z: .022 * np.sin(y * 4.4 + np.arctan2(x, z)) + .022, .06)        # turned on a wheel
B.ball((-5.2, 2.6, 7.3), (.8, .5, .8), cut=True, k=.3)                               # chips

deg = lambda a, y: (9.6 * math.sin(math.radians(a)), y, 9.6 * math.cos(math.radians(a)))
breaks = [[(8, 2.1), (3, 1.2), (6, .2), (-2, -1), (1, -2.2), (-7, -3.4), (-4, -4.6)],
          [(-4, -4.6), (-20, -4.0), (-32, -4.7), (-46, -4.1), (-58, -4.9)],
          [(-4, -4.6), (8, -5.6), (6, -6.6)],
          [(1, -2.2), (17, -2.0), (29, -2.9), (41, -2.3), (50, -.6), (47, .8), (54, 2.1)],
          [(29, -2.9), (33, -4.4), (28, -5.8)]]
wide = [(1.0, .5), (.55, .3), (.45, .2), (.6, .8), (.4, .2)]
sherd = [(-49, 1.75), (-44, .6), (-37, -.5), (-29, .2), (-24, 1.75), (-36, 1.72)]


def lie(path, step=.22):
    """Points on the outside of the bowl, close together and a little unsteady: clay does not break in curves."""
    P = np.array([deg(*q) for q in path])
    n = np.maximum((np.linalg.norm(np.diff(P, axis=0), axis=1) / step).astype(int), 1)
    P = np.vstack([P[i] + (P[i + 1] - P[i]) * np.linspace(0, 1, k, endpoint=False)[:, None] for i, k in enumerate(n)] + [P[-1:]])
    P[1:-1] += np.array([(p.r(.05), p.r(.07), 0) for _ in P[1:-1]])
    return B.drape(P, -P * (1, 0, 1))


lines = [lie(b) for b in breaks]
hole = lie(sherd + sherd[:1])
for i, L in enumerate([*lines, hole]):
    for j, q in enumerate(L):
        B.points[i, j] = q
way = dict(x=1000, y=560, size=690, nod=20, pitch=6.2, w=2.4, q=1)
with p.inside(*left):
    carve(p, B, light=(-.6, -.55, .58), **way)
with p.inside(*right):
    G = carve(p, B, light=(.62, -.5, .58), white=True, **way)
flat = lambda i, L: np.array([G.points[i, j][:2] for j in range(len(L))])
for i, (L, (a, b)) in enumerate(zip(lines, wide)):
    P = flat(i, L)
    N, h = normals(P), np.linspace(a, b, len(P))[:, None] * 8
    p.cut(np.vstack([P + N * h, (P - N * h)[::-1]]), SUN, 1)
    p.cut(ellipse(*P[0], h[0, 0], h[0, 0]), SUN, 1)
p.cut(flat(len(lines), hole), SUN, 1)
p.save(Path(__file__).with_suffix(".jpg") if len(sys.argv) < 2 else sys.argv[1])
