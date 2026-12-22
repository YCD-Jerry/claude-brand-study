"""menu: every body and trace on one page, to choose from; also a quick test that the engine works.

    python3 menu.py out.jpg            # a minute or two. The result is kept as references/menu.jpg
"""
from __future__ import annotations

import sys

from PIL import Image, ImageDraw, ImageFont

from bodies import bird, bust, cupped, grasp, hand, head, person
from carve import Form, carve, fade, put, silhouette, sketch
from plate import BONE, CHALK, FONT, IVORY, MINT, NIGHT, PEACH, SAGE, SCARLET, SKY, Plate
from traces import footprint, spray, thumbprint, traced, wall

CW, CH, COLS = 286, 400, 7


def stick(radius=.9, **kw):
    """A hand round a stick, seen from the back of the hand or, with palm=1, from the fingers."""
    S = Form(1, tall=19)
    S.bone((0, -13, 0), (0, 13, 0), radius)
    S.limb(grasp(hand("hold", hold=radius, arm=14), (0, 0, 0), (0, 1, 0), (-1, -.35, .1), **kw), 0)
    return S


def offered():
    """A bowl on an open hand."""
    S, B = Form(1, tall=19), Form(.4, along=(0, 1, 0), dark=.1)
    B.ball((0, 0, 0), (5, 4, 5))
    B.ball((0, 5, 0), (9, 5, 9), edge=.1, k=.2, cut=True)
    B.ball((0, 1, 0), (4.5, 4.2, 4.5), k=.2, cut=True)
    S.limb(B, 0)
    S.limb(put(hand("open", "left", arm=9), (0, -4, 0), up=(-1, .1, .25), face=(.1, 1, .1), by="palm"), 0)
    return S


def two():
    """A grown person and a child of three, hand in hand."""
    S = Form(1, tall=168)
    S.limb(person(arms=(None, ((23, 110, 0), (28, 88, 3), (.9, 0, -.2), "rest"))), 0)
    S.limb(person(tall=92, young=1, arms=(((-22, 118, 2), (-25, 146, 3), (.9, 0, .2), "reach"), None)).moved(t=(46, 0, 0)), 0)
    return S


def perched():
    """A small bird on two hands."""
    S = Form(1, tall=19)
    H = S.limb(cupped(arm=9), 0)
    B = bird()
    S.limb(B.moved(t=H.points["bowl"] + [0, 0, 1.2] - B.points["feet"]), 0)
    return S


def cells():
    """(label, paper, ink, what draws it at the middle x and the foot y of a cell)"""
    for n in ("open", "rest", "reach", "cup", "point", "pinch", "hold"):
        yield f'hand("{n}")', BONE, None, lambda p, x, y, n=n: carve(p, hand(n, arm=9), x - 8, y - 88, 210, pitch=4.4, w=1.8)
    yield 'hand("open"), turn=180', BONE, None, lambda p, x, y: carve(p, hand("open", arm=9), x + 8, y - 88, 210, turn=180, pitch=4.4, w=1.8)
    yield "young=1", BONE, None, lambda p, x, y: carve(p, hand("open", young=1, arm=9), x - 8, y - 88, 210, pitch=4.4, w=1.8)
    yield "old=1, turn=160", BONE, None, lambda p, x, y: carve(p, hand("rest", old=1, arm=9), x + 8, y - 88, 210, turn=160, pitch=4.4, w=1.8)
    yield "cupped(), nod=-35", BONE, None, lambda p, x, y: carve(p, cupped(arm=9), x, y - 96, 210, nod=-35, pitch=4.4, w=1.8)
    yield "cupped + bird", BONE, None, lambda p, x, y: carve(p, perched(), x, y - 96, 190, nod=-12, turn=-14, pitch=4.2, w=1.7)
    yield "grasp(...)", BONE, None, lambda p, x, y: carve(p, stick(), x + 20, y - 190, 210, lean=10, pitch=4.4, w=1.8)
    yield "grasp(..., palm=1)", BONE, None, lambda p, x, y: carve(p, stick(palm=1), x + 20, y - 190, 210, lean=10, pitch=4.4, w=1.8)
    yield 'put(..., by="palm")', BONE, None, lambda p, x, y: carve(p, offered(), x, y - 200, 200, nod=24, pitch=4.4, w=1.8)
    yield "sleeve=4", BONE, None, lambda p, x, y: carve(p, hand("rest", "left", arm=16, sleeve=4), x + 14, y - 130, 210, turn=160, lean=8, pitch=4.4, w=1.8)

    def sewing(p, x, y):
        p.stroke([(x + 40, y - 250), (x + 41, y - 160), (x + 40, y - 70)], 2, taper=0, wob=.3)
        carve(p, hand("pinch", arm=20, wrist=(46, 0), sleeve=8), x + 40, y - 250, 210, turn=68, lean=80, by="grip", pitch=4.4, w=1.8)
    yield 'by="grip"', BONE, None, sewing
    yield "head(young=1)", PEACH, None, lambda p, x, y: carve(p, head("short", young=1), x, y - 190, 240, nod=6, pitch=4.2, w=1.8)
    yield 'head("short")', PEACH, None, lambda p, x, y: carve(p, head("short"), x, y - 200, 240, nod=4, pitch=4.2, w=1.8)
    yield "turn=-35, nod=14", PEACH, None, lambda p, x, y: carve(p, head(), x, y - 200, 240, turn=-35, nod=14, pitch=4.2, w=1.8)
    yield "turn=90", PEACH, None, lambda p, x, y: carve(p, head(), x, y - 200, 240, turn=90, pitch=4.2, w=1.8)
    yield "old=1, smile=.6", PEACH, None, lambda p, x, y: carve(p, head(old=1, smile=.6), x, y - 200, 240, turn=20, nod=6, pitch=4.2, w=1.8)
    yield "turn=180", PEACH, None, lambda p, x, y: carve(p, head(), x, y - 200, 240, turn=180, pitch=4.2, w=1.8)
    yield "bust()", SAGE, None, lambda p, x, y: carve(p, bust(), x, y - 232, 170, turn=-18, pitch=4.2, w=1.8)
    yield "look=..., old=1", SAGE, None, lambda p, x, y: carve(p, bust(look=(12, 22, 8), hair="short", old=1), x, y - 226, 170, turn=24, pitch=4.2, w=1.8)
    yield "bust(young=1)", SAGE, None, lambda p, x, y: carve(p, bust(young=1, hair="short"), x, y - 206, 180, turn=22, nod=4, pitch=4.2, w=1.8)
    yield "white=True", NIGHT, CHALK, lambda p, x, y: carve(p, head(), x, y - 200, 240, turn=25, nod=8, pitch=4.4, w=1.6, white=True)
    yield "person()", BONE, None, lambda p, x, y: carve(p, person(look=(0, 8, 0)), x, y - 60, 310, turn=20, pitch=3.8, w=1.5)
    yield "turn=180", BONE, None, lambda p, x, y: carve(p, person(), x, y - 60, 310, turn=180, pitch=3.8, w=1.5)
    yield "step=16, turn=70", BONE, None, lambda p, x, y: carve(p, person(step=16, hem=40), x, y - 60, 310, turn=70, pitch=3.8, w=1.5)
    yield "sit=True", BONE, None, lambda p, x, y: carve(p, person(sit=True, hem=12, look=(0, 16, 0)), x - 20, y - 60, 360, turn=48, pitch=3.8, w=1.5)
    yield "old=1, arms=[...]", BONE, None, lambda p, x, y: carve(p, person(old=1, look=(0, 20, 0), arms=[((s * 21, 110, 2), (s * 6, 112, 24), (-s * .2, 1, .3), "cup") for s in (-1, 1)]), x, y - 60, 310, turn=-28, pitch=3.8, w=1.5)
    yield "a child of three", BONE, None, lambda p, x, y: carve(p, person(tall=92, young=1, hair="short"), x, y - 60, 170, turn=20, pitch=3.4, w=1.5)
    yield "two in one Form", BONE, None, lambda p, x, y: carve(p, two(), x - 32, y - 60, 310, turn=180, pitch=3.8, w=1.5)
    yield "silhouette(...)", BONE, None, lambda p, x, y: p.cut(silhouette(p, person(step=16, hem=40), x, y - 60, 310, turn=70)[0], SCARLET)
    yield "bird()", SKY, None, lambda p, x, y: carve(p, bird(), x + 26, y - 190, 150, pitch=4, w=1.7)
    yield "bird(wings=1)", SKY, None, lambda p, x, y: carve(p, bird(1), x + 22, y - 170, 140, turn=-16, pitch=4, w=1.7)

    def left_open(p, x, y):
        H, at = hand("reach", old=.6, arm=9), (x - 8, y - 88, 210, 180)
        sketch(p, H, *at)
        carve(p, H, *at, pitch=4.4, w=1.8, finish=fade((x, y - 330), (x, y - 120)))
    yield "sketch, finish=fade()", IVORY, None, left_open
    yield "spray(...)", BONE, None, lambda p, x, y: (wall(p, x - CW / 2, y - CH, x + CW / 2, y), spray(p, hand("open", arm=2), x - 8, y - 96, 210))
    yield "traced(...)", IVORY, None, lambda p, x, y: traced(p, hand("open", young=.7, arm=9), x - 8, y - 88, 210, w=6, shake=3, stop=y - 56)
    yield "footprint(...)", MINT, None, lambda p, x, y: [p.cut(q, SCARLET, cover=False) for q in footprint(x, y - 200, 230, 8)]
    yield "thumbprint(...)", IVORY, None, lambda p, x, y: thumbprint(p, x, y - 200, 230)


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
