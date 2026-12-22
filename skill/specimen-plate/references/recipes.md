# Recipes: plants, numerals, things, and the measured figure

`menu.jpg` beside this file shows the ready-made pieces with the call that makes them. Look at it first.
All recipes below run as they are, after

```python
import sys; sys.path.insert(0, "<skill>/scripts")
from plate import *
from nature import *
from carve import *
from bodies import *
from traces import *
```

## Plants, laid out by hand

- `leaf_of(p, kind, x, y, angle, length, color, bend, seed)`: x, y is the cut end of the stalk; angle 0 points right, -90 up. Kinds:
  `lance ovate round saw oak willow`. `leaf_on(p, kind, strokes, a, b)` lets a leaf grow along a line between two fractions of it.
- `sprig(p, path, kind, size, every, berries=3)`, `fern(p, path, size)`, `flower(p, x, y, r, petals, color, heart, slim)`.
- Colours: `FOLIAGE[0..5]` (the last is autumn), `PETALS[0..4]`, or your own. They are washes, laid a little beside the line.
- `photogram=True` on a dark field with `ink=CHALK` leaves the plant white. The same `seed` is the same plant: draw it once
  `with p.inside(*left)` and once more, white, `with p.inside(*right)`, and it changes at the seam.
- Lay all fields before the first plant. Later pieces cover earlier ones: flowers last, they hide the joints.

```python
# numeral: leaves write it, flowers hold it together
p = Plate(2000, 1125, paper=IVORY, seed="numeral")
S = digit(3, 1000, 550, 820)                                                    # a list of strokes; 3 has two
p.pencil([q[::4] for q in S], 1.6, alpha=.5)                                    # the line it was laid on may stay
for i, (s, kind, a, b) in enumerate([(0, "saw", 0, .5), (0, "lance", 1, .48), (1, "ovate", 0, .36), (1, "oak", .74, .34), (1, "willow", .72, 1)]):
    leaf_on(p, kind, S[s], a, b, color=FOLIAGE[i % 5], seed=i, width=1.5 if kind == "willow" else 1)
for (s, f), r, c in zip(((0, .49), (0, .98), (1, .35), (1, .73)), (70, 84, 62, 78), (PETALS[0], PETALS[2], PETALS[3], PETALS[1])):
    flower(p, *S[s][int(f * (len(S[s]) - 1))], r, 5, c, seed=int(r))
```

```python
# two inks: one twig over a seam, engraved here and white there
p = Plate(2000, 1125, paper=BONE, seed="twig")
a, b = p.tile(0, 0, .5, 1, BONE), p.tile(.5, 0, 1, 1, CYANOTYPE, ink=CHALK)
for box, white in ((a, False), (b, True)):
    with p.inside(*box):
        sprig(p, [(180, 900), (700, 700), (1250, 560), (1800, 250)], "ovate", 250, 190, FOLIAGE[1], 3, 4, photogram=white, w=13)
p.bar(1500, 900, 210, 12, 0, SCARLET, 1)
```

## A person, only as a study

Nobody poses, feels or acts in these plates. When the topic is the human being itself (human values, human baselines, the body, what
is made to our measure), one figure may stand in it the way Leonardo set his about 1490: calm, facing us, inside a circle and a
square, with the lines still showing. The measuring is the subject. `examples/measure.py` is the full plate.

```python
# measured: a square 168 wide, a circle of 102 round the navel
p = Plate(2000, 1125, paper=BONE, seed="measured"); p.tile(.5, 0, 1, 1, AMBER)
cm, x, y = 4.6, 1000, 985
p.compass(x, y - 102 * cm, 102 * cm, 2.8, 0); a, b, t = x - 84 * cm, x + 84 * cm, y - 168 * cm
for q in (((a, t), (b, t)), ((b, t), (b, y)), ((b, y), (a, y)), ((a, y), (a, t))): p.ruled(*q, 2.8, over=16)
way = dict(x=x, y=y, size=168 * cm, light=(-.5, -.55, .75), pitch=3.7, w=1.5, marks=.4)
carve(p, study(raised=True), tone=lambda x, y, T: T * .62, **way)               # arms and legs opened, printed lighter
carve(p, study(), **way)                                                        # and once more, level
p.cut(ellipse(x, y - 102 * cm, 15, 15), SCARLET, 1)
```

`bodies.py` can also build hands, heads and people in coats (see its docstrings). Use them only when the user asks for them.

## Things that somebody has used

`G = carve(p, form, x, y, size, turn, nod, lean, pitch=6, w=2.2, ...)`

- `x, y` is where the origin of the form lands, `size` the height in pixels of its `tall`. One unit is a centimetre.
- `turn` about the upright axis, `nod` brings the top towards the viewer, `lean` turns clockwise in the picture.
- `S.points["edge"] = (x, y, z)`, then `G.points["edge"][:2]` is that place in pixels. Put the exact mark there, not where you think it is.
- `q=.35` for a quick look while composing, `q=1` for the last print. `pitch` and `w`: 4 and 1.6 for 300 px, 5.4 and 2.2 for 600, 6.5
  and 2.4 from 900 up.
- `light=(-.5, -.5, .85)` is soft, `(-.4, -.75, .5)` rakes over worn stone and wood. With `white=True` only what is lit is drawn, so turn the
  light to what matters. `marks=.5` makes scratches and creases fainter.

```python
# worn: what use has taken away. `cut=True` hollows out; the lines become contour lines
p = Plate(2000, 1125, paper=STRAW, seed="worn-spoon"); p.tile(0, 0, .5, 1, OLIVE)
S = Form(.8, tall=30, along=(0, 1, 0), dark=.1)
S.ball((0, 6, 0), (4.6, 6.4, 1.9)); S.ball((0, 6.4, 1.9), (3.7, 5.3, 1.7), cut=True, k=.4)
S.ball((-4.6, 0, 0), (2.6, 4, 5), axis=(.5, .8, 0), cut=True, k=1)              # one side is gone: forty years against the pot
S.bone((0, 0, 0), (0, -19, 0), .9, .75, flat=.6, k=1.6)
carve(p, S, 1000, 520, size=1000, turn=-18, nod=10, lean=24, light=(-.4, -.75, .5), pitch=6)
```

```python
# page: a first attempt, a second one, a correction, a thumb with ink on it, a cup
p = Plate(2000, 1125, paper=IVORY, seed="page"); p.tile(.62, 0, 1, 1, CLOVER)
for i in range(3): p.compass(250 + 330 * i, 330, 120 + p.r(14), dry=(.5, .1, 0)[i])
p.stroke([(170, 240), (335, 415)], 5, wob=1.6); p.pencil([(470, 335), (1010, 328)], 2)
p.pencil([(330 + 150 * np.cos(t), 850 + 147 * np.sin(t)) for t in np.linspace(.4, 5.9, 200)], 9, (150, 104, 62), .5)       # where the cup stood
thumbprint(p, 900, 820, 180, angle=20, press=.6); p.dot(1620, 560, 90, SUN)
```

## Your own solids

Anything that turns in the light is made of three things: `bone(a, b, ra, rb)` a tapering limb, `ball(c, (across, along, deep))`
an egg, `ball(c, r, edge=1)` a block with rounded edges; `cut=True` takes away instead. `k` says how softly they melt together.

```python
# pear, bowl, loaf and stone
p = Plate(2000, 1125, paper=BONE, seed="solids"); p.tile(.5, 0, 1, 1, SAGE)
P = Form(2, tall=13, along=(0, 1, 0)); P.ball((0, 3.6, 0), 3.8); P.ball((0, 8, 0), (2, 3, 2)); P.bone((0, 10.5, 0), (.6, 13, .2), .22, .3, k=.4)
carve(p, P, 260, 1000, size=640, turn=30)
B = Form(1, tall=12, along=(0, 1, 0)); B.ball((0, 6, 0), (7, 6, 7)); B.ball((0, 8.4, 0), (6.4, 6.6, 6.4), cut=True, k=.3)
B.ball((0, 16, 0), (12, 6.4, 12), edge=.2, cut=True, k=.3); B.bone((0, 0, 0), (0, .8, 0), 3.4, k=.5)
carve(p, B, 780, 900, size=520, nod=24)
L = Form(1.5, tall=12, along=(1, 0, 0), side=(0, 1, 0), dark=.12); L.ball((0, 5, 0), (12, 5, 6))
for i in range(-2, 3): L.bone((i * 4 - 1.5, 9, -3), (i * 4 + 1.5, 9, 3.6), .5, cut=True, k=1)
carve(p, L, 1290, 980, size=420, turn=-20, nod=26)
R = Form(1, tall=12, along=(.2, 1, 0)); R.ball((0, 5, 0), (6, 5, 5), edge=2.4)
R.folded(lambda x, y, z: .35 * np.sin(x * 1.3 + y) * np.sin(y * 1.7 - z) + .35, .7)
carve(p, R, 1760, 980, size=440, turn=30, nod=14)
```

- `Form(along=...)` gives all solids one line direction, as on stone, cloth and heads; without it the lines run round each limb.
- `folded(fn, high)` adds relief (bark, cloth, scales), `flowing(fn)` bends the lines (hair, grain, feathers), `mark(points, w)` lays a
  crease or a seam on the surface.
- `limb(form, k=0)` for bodies that only touch. With `k` above 0 they grow together.

## When it looks wrong

| you see | do |
|---|---|
| rings like a target | the surface looks straight along the lines. Turn the body 10 to 20 degrees, or give its `Form` another `along`, or `bend=0` |
| swirls where two parts melt together | their line counts disagree: hand on what `bone` returns as `s0`, or join them with `k=0` |
| two bodies that do not belong together | put them into one `Form`; two `carve` calls cast no shadow on each other |
| a numeral that cannot be read | fewer, longer pieces; `leaf_on` for the strokes, flowers only where two pieces meet |
| small leaves turn black | larger ones, or `photogram=True`; below 78 pixels only the veins are cut |
| the colour looks like a filled shape | it should miss the line a little. Do not repair that |
| pencil or a tint shows through a body | `carve(..., paper=BONE)` |
| grey porridge | too many lines for the size: `pitch` up, `w` up; or light from the side, `(-.8, -.4, .4)` |
| all black, or no shade at all | `tone=lambda x, y, T: T * .8`, or `.2 + T * .7` for wood and cloth; `cross` lower is richer in the shadow |
| a plain, new-looking thing | nobody has used it yet: wear the edge that is touched (`cut=True`), mend it, leave it lying where it was put down |
