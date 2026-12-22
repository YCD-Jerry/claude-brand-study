"""Worn. Stone steps, hollowed by everyone who ever went up or down them.

Sentence:  nobody took more than a grain, and look what is gone.
Sheets:    halves: morning, lit from the left, and evening, lit from the right. The same flight of steps runs through both.
Marks:     the stone is engraved, and its lines are contour lines, so the hollow shows like a valley on a map.
Breaks:    one mason's string, stretched along an edge as it was cut. Between string and stone: all those people.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from plate import *
from carve import *

p = Plate(2000, 1125, paper=PEACH, seed="worn")
p.tile(0, 0, .5, 1, PEACH)
p.tile(.5, 0, 1, 1, CYANOTYPE, ink=CHALK)

S = Form(k=.6, tall=60, along=(0, 1, 0))                                            # nine steps, 12 high and 16 deep
for j in range(9):
    S.ball((0, 6 + 12 * j, -16 * j), (95, 6, 16), edge=.9, k=.3)
for j in range(9):                                                                  # and what the feet did, more on the lower ones
    S.ball((p.r(3), 18.4 + 12.35 * j, 13 - 16 * j), (28 + p.r(2.5), 13, 26), cut=True, k=4)
S.points.update(a=(-86, 36, -16), b=(74, 36, -16))                                  # an edge as the mason left it

way = dict(turn=20, nod=27, pitch=6.2, w=2.4, across=(1, .8, .2))
with p.inside(0, 0, 1000, 1125):
    carve(p, S, 1040, 1200, 660, light=(-.62, -.58, .5), **way)
with p.inside(1000, 0, 2000, 1125):
    G = carve(p, S, 1040, 1200, 660, light=(.62, -.58, .5), white=True, **way)

a, b = G.points["a"][:2], G.points["b"][:2]
p.cut([a + (0, -5), b + (0, -5), b + (0, 5), a + (0, 5)], SCARLET)
for q in (a, b):
    p.cut(ellipse(*q, 19, 19), SCARLET)
p.save(Path(__file__).with_suffix(".jpg") if len(sys.argv) < 2 else sys.argv[1])
