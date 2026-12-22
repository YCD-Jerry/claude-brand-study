"""Grown. Every year somebody laid a hand flat on that head. (Evaluation, benchmarks, progress, growing up.)

Sentence:  stands as tall as it can, and shuts its eyes to feel the hand.
Sheets:    halves, and the seam is the door post. The child stands before it; only a shoulder and three fingertips cross.
Marks:     the notches in the post, all of one length. They lie closer together from year to year, as they do.
Breaks:    the newest one is red. It is exactly as high as the underside of the hand.
Withheld:  whose hand it is. And above it the post is still empty.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from plate import *
from carve import *
from bodies import *

p = Plate(2000, 1125, paper=BONE, seed="grown")
p.tile(0, 0, .5, 1, BONE)
post = p.tile(.5, 0, 1, 1, CLOVER)
E, X, Y = 26, 640, 720                                                         # pixels to the centimetre; the point between the eyes

S = Form(1, tall=22)
S.limb(bust(look=(0, -4, 0), hair="short", young=.85, smile=1).moved(pose(-22)), 0)
flat = hand("open", old=.7, arm=60, sleeve=13, wrist=(38, 0), curl=((4, 8, 4), (3, 8, 4), (4, 9, 5), (6, 10, 6)), spread=(3, 0, -3, -8), thumb=(24, 14, 6, 8))
S.limb(put(flat, (.6, 11.75, 0), up=(1, -.02, .12), face=(0, -1, -.3), by="palm"), 0)         # the palm on the crown, the arm from above

carve(p, S, X, Y, 22 * E, pitch=5.8, q=1)
for i, grown in enumerate((0, 5.8, 12.2, 19.6)):                               # centimetres since then
    p.bar(post[0], Y - (11 - grown) * E, 190, 9, 0, CHALK if i else SCARLET, 1)
p.save(Path(__file__).with_suffix(".jpg") if len(sys.argv) < 2 else sys.argv[1])
