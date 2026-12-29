"""Mathematics, 2: the rule is perfectly regular, what it leaves is not.

Relation   The numbers from 1 to 299 in rows of 23. Whatever can be divided stays a small dot; at every prime the sheet is open.
           Nobody placed the openings, and nobody knows a simple rule for where the next one comes.
Cut        one sheet, and the sky beneath it.
Material   a star field in the infrared (NASA/JPL-Caltech).
Sign       a lattice, exact; 62 round openings, computed, not arranged.
Colour     paper and night.
"""
import os
import sys

HOME = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HOME, "..", "..", "skill", "specimen-plate", "scripts"))
from plate import *
from collage import *

p = Plate(2000, 1125, paper=PAPER, seed="primes")
cols, rows = 23, 13
step = 82
x0, y0 = 1000 - step * (cols - 1) / 2, 562.5 - step * (rows - 1) / 2
prime = [n for n in range(2, cols * rows + 1) if all(n % d for d in range(2, int(n ** .5) + 1))]
at = lambda n: (x0 + (n - 1) % cols * step, y0 + (n - 1) // cols * step)
sheet(p, full(p), PAPER)
lattice(p, [at(n) for n in range(1, cols * rows + 1) if n not in prime], 6, (92, 82, 72))
material(p, full(p), "stars", (20, 22, 28), (196, 204, 208), at=(.5, .5), zoom=1.05, gain=1.5, lift=-.06, through=[disc(*at(n), 35) for n in prime])
p.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HOME, "primes.png"))
print(len(prime), "primes, the last", prime[-1])
