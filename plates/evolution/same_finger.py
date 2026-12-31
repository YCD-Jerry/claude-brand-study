"""Evolution, 1 of 3. The same finger.

Sentence:  nothing was invented; one old hand was drawn out into a wing, a leg and a paddle.
Nature:    the forelimbs of a bat, a horse and a dolphin, hung up side by side with their wrists on one line, as anatomists have
           compared them since the nineteenth century. A horse stands on its middle finger; the thin bones beside it are what is
           left of the second and the fourth. In a bat the third finger is the longest. A dolphin has more joints in the second and
           third finger than any land mammal.
Sheets:    three uneven fields: night, dry paper, sky. The bat is drawn in light, the other two in ink.
Mark:      the third finger, cut from the same red paper three times.
Traces:    the line through the wrists, ruled twice, for the first one was not level; the skin only guessed at, in pencil.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skill/specimen-plate/scripts"))
from plate import *
from carve import *

Q = float(sys.argv[2]) if len(sys.argv) > 2 else 1
A, B, WRIST = 900, 1340, 452                                        # the two seams, and the line on which all wrists hang


class Limb:
    """Bones given in pixels from the wrist, y down. The third finger is kept apart."""

    def __init__(self):
        self.all, self.third = Form(0, tall=10), Form(0, tall=10)

    def add(self, F, red=False):
        (self.third if red else self.all).limb(F, 0)

    def long(self, a, b, r, heads=(1.3, 1.25), red=False, flat=.8):
        """A long bone: a shaft that narrows in the middle and flares to a knuckle at either end."""
        a, b = np.array([a[0], -a[1], 0]) / 10, np.array([b[0], -b[1], 0]) / 10
        r, u, L = r / 10, unit(b - a), np.linalg.norm(b - a)
        n, h0, h1 = np.array([-u[1], u[0], 0]), r * heads[0], r * heads[1]
        at = lambda t: a + u * (h0 * .9 + t * (L - (h0 + h1) * .9)) + n * r * .22 * math.sin(math.pi * t)
        F, s, flare = Form(r * .9, tall=10, along=u, side=n, bend=.12), 0, min(.24, 2.4 * r / L)
        for t0, t1, w0, w1 in ((0, flare, h0 * .92, r * .9), (flare, .55, r * .9, r * .78), (.55, 1 - flare, r * .78, r * .9), (1 - flare, 1, r * .9, h1 * .92)):
            F.bone(at(t0), at(t1), w0, w1, flat=flat)
        for c, h in ((at(0), h0), (at(1), h1)):
            for q in (1, -1):                                       # two condyles to a joint
                F.ball(c + n * q * h * .52, (h * .6, h * .62, h * .7), axis=u)
        self.add(F, red)

    def pebble(self, x, y, w, h, turn=0, red=False, edge=.34):
        F = Form(.2, tall=10)
        t = math.radians(turn)
        F.ball((x / 10, -y / 10, 0), (w / 10, h / 10, min(w, h) / 13), axis=(math.sin(t), math.cos(t), 0), edge=min(w, h) / 10 * edge)
        self.add(F, red)

    def draw(self, p, x, white=False, **kw):
        kw = dict(dict(pitch=4.6, w=2, q=Q), **kw)
        carve(p, self.all, x, WRIST, 100, white=white, light=(-.55, -.45, .7), **kw)
        for F, _ in self.third.limbs:                               # bone by bone, so that the joints stay open
            for q in silhouette(p, F, x, WRIST, 100, smooth=2):
                p.knock(q)
                p.cut(q, SCARLET, 1)


def chain(L, start, angle, lengths, r, curve=0, red=False, gap=3, taper=.8, heads=(1.3, 1.25)):
    """A finger: bone after bone, each a little thinner. Degrees, 90 is down. Returns its joints."""
    P, a = [np.asarray(start, float)], angle
    for l in lengths:
        d = np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
        L.long(P[-1] + d * gap, P[-1] + d * (l - gap * .2), r, heads, red)
        P.append(P[-1] + d * l)
        a, r = a + curve, r * taper
    return P


def bat():
    L = Limb()
    L.long((-120, -560), (44, -340), 17)                             # upper arm, forearm: long and light
    L.long((44, -332), (0, -20), 13, (1.45, 1.4))
    L.long((64, -330), (36, -170), 5, (1.5, .8))                  # what is left of the ulna
    for x, y, w, h in ((-13, -8, 11, 9), (9, -9, 10, 9), (-3, 9, 12, 8), (17, 7, 9, 8)):
        L.pebble(x, y, w, h, x)
    chain(L, (-20, 6), 140, (44, 40), 6, -22)                       # thumb
    F = [chain(L, (-8, 18), 94, (350, 64), 6, 2, taper=.7),
         chain(L, (3, 20), 84, (300, 150, 130, 56), 8.5, -4, True),
         chain(L, (15, 16), 56, (330, 160, 140), 7.4, 9),
         chain(L, (24, 8), 21, (340, 130, 130), 7.4, 19)]
    return L, F


def horse():
    L = Limb()
    L.long((96, -640), (-4, -390), 38, (1.4, 1.35))
    L.long((0, -382), (2, -40), 31, (1.4, 1.5))
    L.long((66, -452), (36, -170), 12, (1.9, .7))                   # elbow
    for x, y, w, h in ((-28, -21, 17, 15), (3, -22, 15, 15), (32, -20, 15, 14), (-21, 10, 22, 13), (21, 10, 20, 13)):
        L.pebble(x, y, w, h, x * .1)
    L.long((-37, 26), (-29, 236), 7, (1.6, .8))                     # second and fourth finger, shrunk to splints
    L.long((37, 26), (28, 222), 7, (1.6, .8))
    L.long((0, 26), (0, 322), 23, (1.3, 1.35), True)
    L.long((-3, 332), (-28, 446), 23, (1.3, 1.15), True)
    L.long((-31, 455), (-44, 512), 25, (1.15, 1.15), True)
    H = Form(.6, tall=10)                                           # the last joint carries the hoof
    H.bone((-4.9, -54.6, 0), (-6.6, -59.2, 0), 2.7, 4.7, flat=.8)
    H.ball((-5.8, -65.6, 0), (12, 3.4, 9), edge=.1, cut=True, k=.3)
    L.add(H, True)
    return L


def dolphin():
    L = Limb()
    H = Form(1.6, tall=10, along=(-.45, 1, 0), side=(1, 0, 0), bend=0)                                          # a short thick upper arm with a round head
    H.ball((3.4, 37.6, 0), (5.4, 5, 4.6))
    H.bone((2, 34, 0), (0, 22, 0), 3.4, 4.6, flat=.7)
    L.add(H)
    for x0, x1, w in ((-30, -40, 27), (34, 42, 22)):                # forearm: two flat plates
        P = Form(1.2, tall=10)
        P.bone((x0 / 10, 17.6, 0), (x1 / 10, 5.4, 0), w / 10, w * 1.22 / 10, flat=.5)
        L.add(P)
    for x, y, w, h in ((-52, -12, 20, 15), (-12, -14, 18, 16), (27, -12, 18, 15), (61, -8, 14, 14), (-32, 17, 18, 12), (8, 17, 18, 12), (46, 18, 17, 12)):
        L.pebble(x, y, w, h, -x * .15, edge=.6)
    F = []
    for start, a, n, l, r, c, red in (((-60, 12), 102, 2, 50, 11, -4, False), ((-36, 34), 92, 9, 80, 18, -4, False), ((8, 34), 80, 7, 80, 17, -3.4, True),
                                      ((46, 34), 66, 4, 62, 14, -4, False), ((68, 14), 44, 2, 50, 12, -6, False)):
        F.append(chain(L, start, a, [l * .93 ** i for i in range(n)], r, c, red, 4, .88, (1.16, 1.12)))
    return L, F


p = Plate(2000, 1125, paper=BONE, seed="same finger")
night, dry, sky = p.tile(0, 0, A / 2000, 1, NIGHT, ink=CHALK), p.tile(A / 2000, 0, B / 2000, 1, BONE), p.tile(B / 2000, 0, 1, 1, SKY)
X = 240, 1130, 1610
at = lambda x, q: np.asarray(q, float) + (x, WRIST)

def bow(a, b, to, sag, n=60):
    """From a to b, hanging through towards `to`."""
    a, b, to = (np.asarray(q, float) for q in (a, b, to))
    t = np.linspace(0, 1, n)[:, None]
    m = (a + b) / 2
    return a + (b - a) * t + (to - m) / np.hypot(*(to - m)) * sag * 4 * t * (1 - t) * np.hypot(*(b - a))


with p.inside(*night):
    L, F = bat()
    wrist, flank = at(X[0], (0, 0)), at(X[0], (590, -520))
    ribs = [np.vstack([wrist[None], catmull([at(X[0], q) for q in f], 3)]) for f in F]
    arm = catmull([wrist, at(X[0], (30, -170)), at(X[0], (46, -330)), at(X[0], (-40, -450)), at(X[0], (-130, -570))], 3)
    ends = [r[-1] for r in ribs]
    hems = [bow(ends[0], ends[1], wrist, .1), bow(ends[1], ends[2], wrist, .17), bow(ends[2], ends[3], wrist, .17), bow(ends[3], flank, wrist, .16)]
    skin = np.vstack([arm[::-1], ribs[0], *hems, arm[-1:]])
    p.wash(skin, (72, 62, 58), .95)
    for h in hems:
        p.stroke(h, 2.6, taper=.1, wob=.8, dry=.15, smooth_path=False)
    for a, b, n in ((ribs[1], ribs[2], 9), (ribs[2], ribs[3], 9), (ribs[3], None, 9)):      # fibres in the skin
        for t in np.linspace(.3, .92, n) + p.R.uniform(-.015, .015, n):
            end = at(X[0], (40 + 550 * t, -520)) if b is None else b[int(t * (len(b) - 1))]     # behind the last finger it runs up to the body
            q = bow(a[int(t * (len(a) - 1))], end, wrist, .1 + .05 * t)
            p.stroke(q[int(p.r(4, 12)):int(p.r(46, 56))], 1.4, taper=.8, wob=1.2, dry=.55, smooth_path=False)
    L.draw(p, X[0], True, pitch=4, w=1.9)
with p.inside(*dry):
    hoof = [(-94, 512), (-118, 590), (-136, 632), (20, 632), (26, 580), (14, 520)]
    p.pencil([at(X[1], hoof)], 2.4, alpha=.7)
    horse().draw(p, X[1])
with p.inside(*sky):
    L, F = dolphin()
    edge = [(-160, -480), (-124, -260), (-116, -60), (-112, 120), (-92, 300), (-28, 470), (90, 590), (232, 648), (268, 640), (250, 560), (216, 420), (188, 270),
            (166, 130), (142, 0), (134, -130), (160, -280), (216, -480)]
    for d, w in ((0, 2.6), (9, 1.7)):
        p.pencil([catmull(at(X[2], edge) + (d, d * .4), 4)], w, alpha=.75)
    L.draw(p, X[2])
for dy, slope, w in ((0, 0, 2.6), (7, -9, 1.6)):                      # ruled twice
    for x0, x1, c in ((0, A, CHALK), (A, 2000, SEPIA)):
        y = lambda x: WRIST + dy + slope * x / 2000
        p.pencil([(x0, y(x0)), (x1, y(x1))], w, c, .7)
p.save(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).with_suffix(".png"))
