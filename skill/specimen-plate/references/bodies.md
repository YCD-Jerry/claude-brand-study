# Hands, faces, people, and what they leave behind

`menu.jpg` beside this file shows every ready-made body and trace with the call that makes it. Look at it first.
All recipes below run as they are, after

```python
import sys; sys.path.insert(0, "<skill>/scripts")
from plate import *
from carve import *
from bodies import *
from traces import *
```

## Placing

`G = carve(p, form, x, y, size, turn, nod, lean, pitch=6, w=2.2, ...)`

- `x, y` is where the origin of the form lands: the wrist of a hand, the middle between the eyes, the ground under a person. With
  `by="grip"` it is that point instead: a fingertip by its name, "thumb", "palm"; "nose", "ear left"; "feet" of a bird; "bowl".
- `put(F, at, up, face, by)` does the same inside a `Form`: that point lies at `at`, the fingers (or the crown) go towards `up`, the
  palm (or the face) looks towards `face`. `grasp` is for a closed hand round a stick, a branch, a finger.
- `size` is the height in pixels of the whole form: hand 19 cm from wrist to fingertip, head 22, person 168. A `Form` of your own
  says it in `tall`. Everything is in centimetres, so two bodies in one form have the right proportions by themselves.
- `turn` 0 shows a palm, a face, a front; 180 the back. `nod` brings the top towards the viewer. `lean` turns clockwise in the
  picture: a hand with `lean=90` points right, `-90` left, `180` down.
- `G.every("index")[0]` is a fingertip in pixels. Put the exact mark there, not where you think it is.
- `q=.35` for a quick look while composing, `q=1` for the last print: then every pixel is looked at.
- `pitch` and `w`: 3.8 and 1.5 for a figure 300 px tall, 4.4 and 1.8 for a hand of 200, 5.4 and 2.2 for one of 600, 6.5 and 2.4
  from 900 up. A forearm that ends inside the picture is a stump: give `arm=` enough centimetres to leave it.
- `light=(-.5, -.5, .85)` is kind to faces, `(-.4, -.75, .5)` rakes over folds, veins and worn stone. With `white=True` only what is lit
  is drawn, so turn the light to what matters. `sharp=40` gives cast shadows a hard edge, `marks=.5` fainter creases.
- `with p.inside(*box):` crops all that is drawn in it, at the exact seam. `box` is what `tile` returns.

## Recipes

```python
# reach: a hand comes in from the edge, and the perfect mark lies at the tip of its finger
p = Plate(2000, 1125, paper=BONE, seed="reach"); p.tile(.5, 0, 1, 1, SKY)
G = carve(p, hand("reach", old=.4, arm=40), 640, 600, size=620, turn=150, lean=82, pitch=5.6)
p.dot(*(G.every("index")[0][:2] + (74, 4)), 40, SCARLET)
```

```python
# hold: a hand round a thing. Both are in one Form, so they cast shadows on each other, and it may run over a seam
p = Plate(2000, 1125, paper=IVORY, seed="hold"); p.tile(.5, 0, 1, 1, CYANOTYPE, ink=CHALK)
S = Form(1, tall=19, along=(0, 1, 0))
S.bone((0, -40, 0), (0, 40, 0), 1.1)                                            # a rope, a staff, a branch: radius 1.1
S.limb(grasp(hand("hold", hold=1.1, arm=44), at=(0, 0, 0), axis=(0, 1, 0), arm=(-1, -.3, .1), palm=-1), 0)
with p.inside(0, 0, 1000, 1125): carve(p, S, 1010, 560, size=520, lean=8, pitch=5.4)
with p.inside(1000, 0, 2000, 1125): carve(p, S, 1010, 560, size=520, lean=8, pitch=5.4, white=True, light=(.6, -.5, .6))
```

```python
# needle: the hand is set by what it pinches, and it has work to do, so its sleeve is rolled up
p = Plate(2000, 1125, paper=BONE, seed="needle"); p.tile(0, .5, 1, 1, AZURE)
carve(p, hand("pinch", old=.3, arm=50, wrist=(46, 0), sleeve=14), 1180, 540, size=760, turn=68, lean=80, by="grip", pitch=5.6)
p.cut([(1175, 536), (1185, 536), (1181, 860)], SCARLET, alpha=1)
```

```python
# offer: an open palm under a bowl
p = Plate(2000, 1125, paper=IVORY, seed="offer"); p.tile(.5, 0, 1, 1, AMBER)
S, B = Form(1, tall=19), Form(.4, along=(0, 1, 0), dark=.1)
B.ball((0, 0, 0), (5, 4, 5)); B.ball((0, 5, 0), (9, 5, 9), edge=.1, k=.2, cut=True); B.ball((0, 1, 0), (4.5, 4.2, 4.5), k=.2, cut=True)
S.limb(B, 0)
S.limb(put(hand("open", old=.4, arm=60), (0, -4, 0), up=(1, .1, .25), face=(-.1, 1, .1), by="palm"), 0)
carve(p, S, 1000, 520, size=860, nod=24, pitch=5.8)
```

```python
# face: a head on clothed shoulders bends over the one exact thing. The edge crops it
p = Plate(2000, 1125, paper=BONE, seed="face"); p.tile(.5, 0, 1, 1, OLIVE)
carve(p, bust(look=(10, 24, 6), old=.8, smile=.2), 600, 440, size=700, turn=26, pitch=5.8)
p.dot(1290, 905, 44, SUN)
```

```python
# together: a grown person and a child of three, hand in hand, from behind. We stand where they stand
p = Plate(2000, 1125, paper=BONE, seed="together"); p.tile(.6, 0, 1, 1, SUN)
S = Form(1, tall=168)
S.limb(person(arms=(None, ((23, 110, 0), (28, 88, 3), (.9, 0, -.2), "rest"))), 0)
S.limb(person(tall=92, young=1, arms=(((-22, 118, 2), (-25, 146, 3), (.9, 0, .2), "reach"), None)).moved(t=(46, 0, 0)), 0)
carve(p, S, 640, 1080, size=900, turn=180, pitch=5, w=2)
```

```python
# lap: someone sits and holds a bowl, and the exact mark lies in it
p = Plate(2000, 1125, paper=MAUVE, seed="lap"); p.tile(0, 0, .55, 1, BONE)
S = Form(1, tall=168)
S.limb(person(sit=True, hem=12, look=(0, 24, 0), arms=[((s * 22, 74, 12), (s * 14, 63, 29), (-s, .3, .1), "rest") for s in (-1, 1)]), 0)
B = Form(1, along=(0, 1, 0), dark=.25); B.ball((0, 0, 0), (9.5, 7, 9.5)); B.ball((0, 2.2, 0), (8.6, 7.4, 8.6), cut=True, k=.4)
B.ball((0, 11, 0), (14, 8, 14), edge=.2, cut=True, k=.3); B.points["mouth"] = (0, 3, 0)
S.limb(B.moved(t=(0, 66, 41)), 0)
G = carve(p, S, 520, 1090, size=1230, turn=34, nod=14, pitch=5.2, w=2)
x, y, _ = G.every("mouth")[-1]; p.cut(ellipse(x, y + 4, 50, 14), SUN)
```

```python
# night: white line, and the light is a thing in the picture
p = Plate(2000, 1125, paper=NIGHT, seed="night"); p.tile(0, 0, 1, 1, NIGHT, ink=CHALK)
carve(p, head("knot", old=.5), 700, 520, size=760, turn=62, nod=12, white=True, light=(.8, .25, .5), pitch=5.6)
p.dot(1420, 700, 46, SUN)                                                       # light=(right, down, towards us) comes from here
```

```python
# unfinished: the pencil shows where the engraver stopped
p = Plate(2000, 1125, paper=IVORY, seed="unfinished"); p.tile(.66, 0, 1, 1, CLOVER)
H, at = hand("pinch", old=.7, arm=30), (900, 640, 700, 160, 0, 40)
sketch(p, H, *at)
carve(p, H, *at, pitch=5.6, finish=fade((1250, 200), (760, 760)))               # finished at the first point, bare at the second
```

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
# line: several faces, one unbroken line. The disc round each must fit its field
p = Plate(2000, 1125, paper=ROSE, seed="line"); p.tile(.5, 0, 1, 1, MINT)
one_line(p, [(head("short", young=.5), 500, 480, 690, 0, 4), (head("knot"), 1500, 470, 720, 0, 4)], radius=465, light=(-.45, -.45, .95))
```

```python
# someone: a body as the perfect mark. `silhouette` gives outlines for a flat paper cut
p = Plate(2000, 1125, paper=ICE, seed="someone"); p.tile(0, .62, 1, 1, KRAFT)
for i in range(7):
    one = silhouette(p, person(step=14, seed=i, look=(0, 6, 0)), 260 + 250 * i, 960, 420, turn=74)[0]
    p.cut(one, SCARLET) if i == 4 else p.engrave(one, pitch=4.6, angle=1.5)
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
| rings like a target | the surface looks straight along the lines. Turn the body 10 to 20 degrees, or give its `Form` another `along`, or `bend=-.8` |
| fingers like sausages, pointing at us | `turn` or `lean` the hand until they run across the picture |
| a hand that floats beside the thing | `at` must lie on the middle line of the thing, and `hold` must be its radius |
| a stump at the wrist | more `arm`, or `finish=fade(...)` over a `sketch` |
| a small thing lost in the hands | make it darker (`dark=.3`), or make it the flat exact mark |
| two bodies that do not belong together | put them into one `Form`; two `carve` calls cast no shadow on each other |
| a shadow that disturbs | the other way round: print the two in two calls, as `examples/spoon.py` does |
| pencil or a tint shows through a body | `carve(..., paper=BONE)` |
| grey porridge | too many lines for the size: `pitch` up, `w` up; or light from the side, `(-.8, -.4, .4)` |
| all black, or no shade at all | `tone=lambda x, y, T: T * .8`, or `T * 1.2`; `cross` lower is richer in the shadow |
| a doll | less smile, more `nod`; let the head turn towards what the hands do; let one shoulder hang (`lean=3`) |

Faces sleep, look down, or turn away: the eyes are always closed. No portraits of real people, no scenes of harm. A thumbprint
is invented; never present it as someone's.
