"""Why choose to go to the moon? 2: from here the moon is a small disc; from there we are.

Relation   An exchange. What is the ground on one side is the disc on the other. Only who has gone there knows the second half.
Cut        two equal fields, for it is the same distance both ways.
Material   the earth: clouds over the Indian Ocean from the Space Station, 2014. The moon: its near side from Apollo 11,
           1969, for only from there is the earth ever seen (both NASA). Ground and disc are each time the same photograph.
Sign       two discs at one height, true to each other: seen from the moon the earth is 3.67 times as wide as the moon seen from here.
Colour     grey-blue is the earth, warm grey the moon, on both sides the same two inks.
"""
import os
import sys

HOME = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HOME, "..", "..", "skill", "specimen-plate", "scripts"))
from plate import *
from collage import *

p = Plate(2000, 1125, paper=PAPER, seed="looking back")
here, there = cut_up(p, "two")
EARTH, MOON = ((44, 72, 94), (206, 212, 206)), ((66, 60, 55), (214, 205, 188))
r = 58
R = r * 12742 / 3474                                                    # the two diameters in kilometres
material(p, here, "wake", *EARTH, at=(.26, .36), zoom=1.15, gain=1.05, lift=-.3)
material(p, there, "moon", *MOON, at=(.47, .52), zoom=1.75, gain=1.2, lift=-.24)
box = lambda x, y, q: (x - q - 2, y - q - 2, x + q + 2, y + q + 2)
material(p, box(500, 562, r), "moon", *MOON, at=(.5, .49), zoom=1.03, gain=1.1, lift=.14, through=[disc(500, 562, r)])
material(p, box(1500, 562, R), "wake", *EARTH, at=(.3, .4), zoom=1.7, gain=1.4, lift=-.12, through=[disc(1500, 562, R)])
p.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HOME, "looking-back.png"))
