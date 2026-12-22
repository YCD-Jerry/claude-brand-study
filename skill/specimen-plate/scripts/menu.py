"""menu: plants, things and traces on one page, to choose from; also a quick test that the engine works.

    python3 menu.py out.jpg            # a minute or two. The result is kept as references/menu.jpg
"""
from __future__ import annotations

import sys

from PIL import Image, ImageDraw, ImageFont

from bodies import bird, study
from carve import Form, carve
from nature import FOLIAGE, PETALS, digit, fern, flower, leaf_of, leaf_on, sprig
from plate import BONE, CHALK, CYANOTYPE, FONT, IVORY, MINT, NIGHT, PEACH, SAGE, SCARLET, SKY, STRAW, Plate
from traces import footprint, thumbprint, wall

CW, CH, COLS = 286, 400, 7


def pear():
    F = Form(2, tall=13, along=(0, 1, 0))
    F.ball((0, 3.6, 0), 3.8)
    F.ball((0, 8, 0), (2, 3, 2))
    F.bone((0, 10.5, 0), (.6, 13, .2), .22, .3, k=.4)
    return F


def bowl():
    F = Form(.4, tall=12, along=(0, 1, 0), dark=.06)
    F.ball((0, 6, 0), (7, 6, 7))
    F.ball((0, 8.4, 0), (6.4, 6.6, 6.4), cut=True, k=.3)
    F.ball((0, 16, 0), (12, 6.4, 12), edge=.2, cut=True, k=.3)
    F.bone((0, 0, 0), (0, .8, 0), 3.4, k=.5)
    return F


def step(worn=False):
    F = Form(.5, tall=20, along=(0, 1, 0))
    for j in range(3):
        F.ball((0, 3 + 6 * j, -8 * j), (15, 3, 8), edge=.5, k=.2)
        if worn:
            F.ball((0, 9.2 + 6 * j, 6.5 - 8 * j), (8, 6.4, 9), cut=True, k=2)
    return F


def cells():
    """(label, paper, ink, what draws it at the middle x and the foot y of a cell)"""
    for i, n in enumerate(("lance", "ovate", "round", "saw", "oak", "willow")):
        yield f'"{n}"', BONE, None, lambda p, x, y, n=n, i=i: leaf_of(p, n, x - 14, y - 70, -84, 238, FOLIAGE[(0, 1, 2, 3, 5, 4)[i]], 14, i)
    yield "photogram=True", CYANOTYPE, CHALK, lambda p, x, y: leaf_of(p, "oak", x - 14, y - 70, -84, 238, bend=14, seed=4, photogram=True)
    yield "flower(petals=5)", IVORY, None, lambda p, x, y: flower(p, x, y - 205, 104, 5, PETALS[0], seed=1)
    yield "petals=6, slim=.8", IVORY, None, lambda p, x, y: flower(p, x, y - 205, 104, 6, PETALS[1], PETALS[0], 2, slim=.8)
    yield "petals=13, slim=1.6", SAGE, None, lambda p, x, y: flower(p, x, y - 205, 104, 13, PETALS[2], seed=3, slim=1.6)
    yield "photogram=True", CYANOTYPE, CHALK, lambda p, x, y: flower(p, x, y - 205, 104, 5, seed=4, photogram=True)
    way = lambda x, y: [(x - 40, y - 66), (x - 24, y - 190), (x + 30, y - 320)]
    yield "sprig(...)", BONE, None, lambda p, x, y: sprig(p, way(x, y), "ovate", 100, 74, FOLIAGE[0], 3)
    yield "berries=4", BONE, None, lambda p, x, y: sprig(p, way(x, y), "willow", 120, 74, FOLIAGE[2], 5, 4)
    yield "fern(...)", BONE, None, lambda p, x, y: fern(p, way(x, y), 104, FOLIAGE[1], 2)

    def numeral(p, x, y):
        S = digit(7, x, y - 210, 270)
        leaf_on(p, "saw", S[0], 0, 1, color=FOLIAGE[0], seed=2)
        leaf_on(p, "lance", S[1], 1, 0, color=FOLIAGE[2], seed=3)
        flower(p, *S[1][0], 34, 5, PETALS[0], seed=4)
    yield "digit(7), leaf_on(...)", IVORY, None, numeral
    yield "study()", BONE, None, lambda p, x, y: carve(p, study(), x, y - 70, 262, pitch=3.2, w=1.4, marks=.3)
    yield "study(raised=True)", BONE, None, lambda p, x, y: carve(p, study(raised=True), x, y - 70, 262, pitch=3.2, w=1.4, marks=.3)
    yield "bird()", SKY, None, lambda p, x, y: carve(p, bird(), x + 26, y - 190, 150, pitch=4, w=1.7)
    yield "bird(wings=1)", SKY, None, lambda p, x, y: carve(p, bird(1), x + 22, y - 170, 140, turn=-16, pitch=4, w=1.7)
    yield "your own Form", PEACH, None, lambda p, x, y: carve(p, pear(), x, y - 90, 250, turn=30, pitch=4.4, w=1.8)
    yield "white=True", NIGHT, CHALK, lambda p, x, y: carve(p, pear(), x, y - 90, 250, turn=30, pitch=4.4, w=1.7, white=True)
    yield "hollow: cut=True", BONE, None, lambda p, x, y: carve(p, bowl(), x, y - 130, 185, nod=24, pitch=4.2, w=1.8)
    yield "new", STRAW, None, lambda p, x, y: carve(p, step(), x, y - 130, 160, turn=20, nod=26, pitch=4, w=1.7)
    yield "worn: cut=True, k=2", STRAW, None, lambda p, x, y: carve(p, step(True), x, y - 130, 160, turn=20, nod=26, pitch=4, w=1.7)

    def tried(p, x, y):
        p.pencil([[(x - 120, y - 210), (x + 122, y - 214)], [(x, y - 330), (x + 3, y - 90)]], 1.6)
        p.compass(x, y - 212, 96, 2.6, .4)
        p.compass(x + 5, y - 207, 99, 2.8, 0)
        p.dot(x, y - 212, 9, SCARLET, 1)
    yield "pencil, compass twice", IVORY, None, tried
    yield "footprint(...)", MINT, None, lambda p, x, y: [p.cut(q, SCARLET, cover=False) for q in footprint(x, y - 200, 230, 8)]
    yield "thumbprint(...)", IVORY, None, lambda p, x, y: thumbprint(p, x, y - 200, 230)
    yield "wall(...)", BONE, None, lambda p, x, y: wall(p, x - CW / 2, y - CH, x + CW / 2, y - 44)


def main(out="menu.jpg"):
    todo = list(cells())
    rows = -(-len(todo) // COLS)
    p = Plate(CW * COLS, CH * rows, paper=BONE, seed="menu")
    at = [(CW * (i % COLS), CH * (i // COLS)) for i in range(len(todo))]
    for (_, paper, ink, _), (x, y) in zip(todo, at):
        p.tile(x / p.w, y / p.h, (x + CW) / p.w, (y + CH) / p.h, paper, ink=ink)
    for (label, _, _, draw), (x, y) in zip(todo, at):
        with p.inside(x, y, x + CW, y + CH - (0 if label.startswith(("spray", "foot")) else 44)):
            draw(p, x + CW / 2, y + CH)
    p.save(out)
    im = Image.open(out).convert("RGB")
    d, f = ImageDraw.Draw(im), ImageFont.truetype(FONT, 27)
    for (label, _, ink, _), (x, y) in zip(todo, at):
        d.text((x + CW / 2, y + CH - 24), label, font=f, fill=CHALK if ink else (40, 36, 34), anchor="mm")
    im.save(out, quality=88)


if __name__ == "__main__":
    main(*sys.argv[1:2])
