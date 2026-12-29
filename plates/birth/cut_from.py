"""The birth of a life, 1: a piece of another, and from now on itself.

Relation   What was part of the whole now lies outside it. The place it came from stays open, and a thread still holds the two.
Cut        two thirds of cloth, one third of empty paper: where it came from, and all the room it has.
Material   woven silk, Iran or Iraq (Cleveland Museum of Art, CC0). The pattern shows that the piece fits only this place.
Sign       two equal circles, one missing, one there; the piece has already turned a little its own way. One hand-drawn thread.
Colour     clay silk, paper, near-black.
"""
import os
import sys

HOME = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HOME, "..", "..", "skill", "specimen-plate", "scripts"))
from plate import *
from collage import *

p = Plate(2000, 1125, paper=PAPER, seed="cut from")
cloth, room = cut_up(p, "two thirds")
material(p, cloth, "weave", (96, 58, 44), (216, 180, 150), at=(.45, .42), zoom=1.25, gain=1.15)
A, B, R = (610, 540), (1667, 585), 222
piece = p.ground.crop((A[0] - R - 4, A[1] - R - 4, A[0] + R + 4, A[1] + R + 4)).rotate(-17, Image.BICUBIC)
for (x, y), fill in ((A, None), (B, piece)):
    m = Image.new("L", (p.w * 4, p.h * 4), 0)
    ImageDraw.Draw(m).ellipse([(x - R) * 4, (y - R) * 4, (x + R) * 4, (y + R) * 4], fill=255)
    m = m.resize((p.w, p.h), Image.BOX)
    layer = Image.new("RGB", (p.w, p.h), PAPER)
    if fill:
        layer.paste(fill, (x - R - 4, y - R - 4))
    p.ground.paste(layer, (0, 0), m)
P = catmull([(A[0] + R + 34, A[1] + 18), (930, 632), (1060, 760), (1210, 720), (1230, 560), (1130, 520), (1090, 640), (1200, 800), (1360, 790), (1452, 690), (B[0] - R + 40, B[1] + 34)], 4)
P = P + normals(P) * (p.wave(len(P), 40) * 1.2)[:, None]
p.ribbon(P, 6.5 * (1 + .2 * p.wave(len(P), 60)))
for (x, y), a in ((P[0], .9), (P[-1], .68)):                              # sewn on at both ends, two small crossed stitches
    for b in (a, a + 1.5):
        p.ribbon(np.array([(x - 15 * np.cos(b), y - 15 * np.sin(b)), (x, y), (x + 15 * np.cos(b), y + 15 * np.sin(b))]), 6)
p.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HOME, "cut-from.png"))
