"""A lifetime. The same face at two and at eighty, in one line that is never lifted.

Sentence:  whoever you were, you still are.
Sheets:    two halves, and nothing on them but one line: in from the left, round the child, over the seam, round the old one, out.
Marks:     the line keeps its distance everywhere; only its width knows about the face. All of life is the short piece at the seam.
After:     Claude Mellan's engraving of 1649, a face in one spiral line.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from plate import *
from carve import *
from bodies import *

p = Plate(2000, 1125, paper=MINT, seed="lifetime")
p.tile(0, 0, .5, 1, PEACH)
p.tile(.5, 0, 1, 1, BONE)
one_line(p, [(head("short", young=1.), 500, 482, 690, 0, 4), (head("knot", old=1., smile=.6), 1500, 462, 740, 0, 4)],
         radius=470, pitch=8.4, light=(-.45, -.45, .95))
p.save(Path(__file__).with_suffix(".jpg") if len(sys.argv) < 2 else sys.argv[1])
