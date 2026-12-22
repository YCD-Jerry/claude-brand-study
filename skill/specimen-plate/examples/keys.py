"""Keys. Two were cut on the same day. One of them has been used. (Backup, redundancy, what is kept for the day that never came.)

Sentence:  the second one is still as sharp as the day it was cut.
Sheets:    halves. Paper: the key of every day, its bow thin, its bit rounded. Yellow: its double, which has hung on a nail.
Seam:      only the string runs over it. Somebody tied them together, and the knot is not a good one.
Exact:     cut from red paper, the metal that is gone. It lies in ten thousand turns of a lock.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from plate import *
from carve import *

p = Plate(2000, 1125, paper=BONE, seed="keys")
p.tile(0, 0, .5, 1, BONE)
p.tile(.5, 0, 1, 1, SUN)

TOP, FOOT, OUT = -5.2, -8.1, 3.5                                                     # the bit, in centimetres
gone = (9.62, -8.6, 7.6, 4.6)                                                        # an egg that takes a bite out of it: x, y, half sizes


def key(worn):
    F = Form(.22, tall=13, along=(0, 1, 0), dark=.1)
    F.ball((0, 3.1, 0), (2.75, 2.35, .5), k=.1)                                       # the bow; thinnest where the thumb was
    F.ball((.1, 3.22, 0) if worn else (0, 3.1, 0), (2.2, 1.83, 2) if worn else (1.9, 1.52, 2), cut=True, k=.25)
    F.ball((0, .75, 0), (.86, .3, .86))
    F.ball((0, .1, 0), (.66, .24, .66))
    F.bone((0, .8, 0), (0, -8.7, 0), .47 if worn else .52)
    F.ball((1.9, (TOP + FOOT) / 2, 0), (OUT - 1.9, (TOP - FOOT) / 2, .3), edge=.12 if worn else .05, k=.1)
    F.ball((2.5, -6.1, 0), (.62, .17, 1), edge=.04, cut=True, k=.05)                 # the wards
    F.ball((3.2, -7.2, 0), (.95, .17, 1), edge=.04, cut=True, k=.05)
    F.ball((1.35, -7.2, 0), (.17, .5, 1), edge=.04, cut=True, k=.05)
    if worn:
        F.ball((gone[0], gone[1], 0), (gone[2], gone[3], 9), cut=True, k=.12)
        y = np.linspace(TOP, FOOT, 30)
        x = np.minimum(gone[0] - gone[2] * np.sqrt(np.clip(1 - ((y - gone[1]) / gone[3]) ** 2, 0, 1)), OUT)
        for i in range(30):
            F.points["edge", i] = (x[i], y[i], 0)
        F.points["foot"], F.points["top"] = (OUT, FOOT, 0), (OUT, TOP, 0)
    return F


one, two = dict(x=560, y=430, size=860, lean=13), dict(x=1420, y=400, size=860, lean=-9)
string = [(470, 250), (560, 120), (760, 60), (1000, 92), (1240, 52), (1420, 96), (1480, 210)]
p.stroke(string, 6, taper=0, wob=1.2, press=.2)                                      # behind the bows
G = carve(p, key(1), pitch=5, w=2.1, q=1, light=(-.55, -.55, .62), **one)
carve(p, key(0), pitch=5, w=2.1, q=1, light=(-.55, -.55, .62), **two)
p.thread([(470, 250), (520, 190), (640, 128), (830, 128), (985, 100)], 6, 3)         # and in front of them
p.thread([(1480, 210), (1400, 160), (1230, 128), (1080, 122), (985, 100)], 6, 3)
p.thread([(985, 100), (960, 66), (1000, 50), (1030, 82), (992, 116), (958, 160), (930, 232)], 6, 3)
p.thread([(985, 104), (1024, 150), (1016, 216), (1050, 270)], 6, 3)
E1 = [G.points["edge", i][:2] for i in range(30)]
p.cut([*E1, G.points["foot"][:2], G.points["top"][:2]], SCARLET, 1)
p.save(Path(__file__).with_suffix(".jpg") if len(sys.argv) < 2 else sys.argv[1])
