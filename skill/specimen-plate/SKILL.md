---
name: specimen-plate
description: Turn any topic into three collage plates in the style of old scientific engravings, as on Anthropic's research pages. Use for 复古科学手绘, 老科学插图, 版画风, 博物学插图, vintage engraving covers.
---

# specimen-plate

The picture should look like pages cut from an old science book, laid side by side on a desk and marked up
yesterday by someone thinking about a modern question. Nature and things are in it. People are not; what they left is.

## Three ideas

**An imperfect hand, corrected by a perfect mark.** Everything old is slightly wrong: circles do not close, rows
drift, the pen runs dry. Everything new is exact: seams, bars of identical length, discs of identical radius, flat
colour. Neither half works alone. If the bars wobble too, it is a sketch; if the circles are true too, it is an
infographic.

**Somebody was here, and has gone.** Do not draw the person. Draw the trace, for a trace fits everybody's hand:
- in the line: it slipped, was drawn twice, was crossed out, the colour missed the outline;
- on the thing: a worn edge, a mended crack, a notch, a knot, a needle left in the cloth;
- on the page: pencil under the ink, compass marks, a ring from a cup, one piece left over.

**Nature is the first teacher.** A leaf, a shell, a seed, a branch already does what the topic says. Observe it the way a botanist would, one
specimen at a time, coloured by hand, and lay it out with intent.

**The one exception** is the human being as a study, as Leonardo set it: one calm figure in a circle and a square, the measuring still visible. Use it
only when the topic is the human being itself, or when the user asks. No scenes, no acting hands, no faces that feel something.

## Files

If only this file is installed, get the rest first:
`git clone --depth 1 https://github.com/YCD-Jerry/claude-brand-study` and use its folder `skill/specimen-plate`.
Python 3.9+, `numpy`, `Pillow`. No image model, no network.

- `scripts/plate.py` paper, pens, flat marks, engraved silhouettes. `scripts/nature.py` leaves, flowers, twigs, ferns, and numerals to lay them
  on. `scripts/carve.py` solids sculpted, lit, then cut in line. `scripts/traces.py` thumbprint, footprints, rock.
  `scripts/bodies.py` the measured figure `study`, a bird.
- `references/menu.jpg` every ready-made piece with its call. `references/recipes.md` recipes that run as they are.
- `references/topics.md` from a topic to a plate, with a bank for each road. `references/lineage.md` what old works teach, with sources.
  `references/style.md` what was measured in 232 originals. `references/sources.md` the originals, and archives.
- `examples/` sixteen plates with source. **Look at the menu and at three plates before you write code.**
  Nature: `eight` (a numeral of leaves and flowers, two inks) `growth` `memory` `translation` `curiosity`.
  Traces: `notches` `keys` `mended` `stitches` `again` `vigil` `shell` `worn` `carried`. Study: `measure` (a figure and a leaf under one
  compass) `attention`.

## Workflow

**Every topic gets three plates**, unless the user names another number. Not one idea in three colours: three sentences, each with its own subject,
its own cut (say thirds, above and below, uneven strips) and its own colours, so that each could stand alone. One small thing may run through all
three, such as the red of the exact mark. Steps 1 to 6 hold for each of them. Example: `plates/evolution` in the repository.

1. **Which road?** Try them in this order and write one sentence for each that fits: what in nature does the same; can the topic be a sign laid
   out in specimens; what would somebody have left behind. The measured figure only for the human being itself. `topics.md` has a bank for each.
   If the user has a real trace (their own numbers, handwriting, a tool they wore down), it beats anything invented: ask once.
2. **What happened to it?** Name the trace and its cause: "the edge is round because hands held it". Two or three traces, not ten.
   Take away the present day: no screens, robots, chips, glowing nets, bulbs, gears.
3. **Which exact mark?** One flat thing that is true inside the picture: the newest notch, the metal that is gone, the centre of the circle.
4. **The thousand-year test.** Cover the title. Would a stranger in another century stop, look closer, and feel that somebody had been there?
   If the plate is only clever, or only pretty, go back to 1.
5. **Write the plan** as the docstring of the script: the sentence; the sheets; which mark repeats and which one breaks
   the row; papers and accent; the traces. Write more sentences than you need and draw the three strongest; do not stop to ask which.
6. **Block in** the big shapes with `q=.35`, render, look at it at thumbnail size. Then draw, and run the **proof loop at
   least three times**: render, open the PNG, crop the place that matters most and one more at full size, go through
   the checklist, repair the two worst faults. In a hurry, start from the nearest example or recipe. Never skip the loop.
7. **Deliver** three PNGs (2000 x 1125 unless asked) and their scripts. Say in one line each what they show. Do not present them as
   real antique prints.

## Composition

- **Hard seams are the default.** Two halves, thirds, or one half beside two quarters; the fields touch, exactly
  straight, no gutter, no frame (`tile`). Trimmed sheets with a thin gutter (`panel`) are the rarer, bookish variant.
- **One subject per field, large.** Fill 60 to 80 % of the field's height, or crop it. Not a sheet of small icons.
- **Cross a seam once.** One drawing runs over the seam and changes ink or paper at the exact edge. Best is a plant or
  a thing that is coloured on one side and white on the other. An outline must never run along a seam: cross it, or stay clear of it.
- **Give one field nothing to say.** Halftone, marbled paper, graph paper or bare colour.
- **Repeat, then break.** Rows cropped by the edges, and one member replaced by a flat paper cut-out.
- **Different hands side by side**: fine engraving, felt pen, crayon, white photogram. Not one line weight everywhere.

## Colour

A numeral or a single specimen may stand alone on one quiet sheet. Otherwise two to four fields: one or two quiet papers (`BONE` is the most common, then `IVORY MINT ICE BEIGE SAGE`), one middle
(`AMBER PEACH SKY OLIVE MAUVE LILAC ROSE KRAFT STRAW`) and at most one loud (`SCARLET CORAL SUN CLOVER AZURE CYANOTYPE
VIOLET NIGHT`). Ink is near-black; on `CYANOTYPE` and `NIGHT` it is `CHALK`. One flat accent for the thing that
matters: 1 to 3 marks, same size, same colour. No gradients, no pure white, no pure black.

## Engine in one screen

```python
import sys; sys.path.insert(0, "<skill>/scripts")
from plate import *; from nature import *; from carve import *; from bodies import *; from traces import *     # do not call your own script plate.py

p = Plate(2000, 1125, paper=BONE, seed="my-topic")                     # same seed, same picture
left = p.tile(0, 0, .5, 1, BONE); right = p.tile(.5, 0, 1, 1, CYANOTYPE, ink=CHALK)   # fields in fractions; ink drawn on the right is white
p.pencil([ellipse(1000, 420, 300, 300)], 1.6, alpha=.5); p.compass(1000, 420, 296)    # the line things are laid on; an unsteady circle
for box, white in ((left, False), (right, True)):                      # one twig, engraved and coloured here, white there
    with p.inside(*box):
        sprig(p, [(640, 760), (860, 560), (1120, 420), (1330, 190)], "saw", 260, 150, FOLIAGE[0], seed=3, photogram=white, w=11)
flower(p, 640, 760, 120, 5, PETALS[0], seed=1)                         # x, y, radius, petals, colour
B = Form(.4, tall=12, along=(0, 1, 0)); B.ball((0, 6, 0), (7, 6, 7)); B.ball((0, 14, 0), (12, 6, 12), edge=.1, cut=True, k=.3)
B.ball((0, 8, 0), (6.4, 6.4, 6.4), cut=True, k=.3)                     # a bowl: an egg, cut open, hollowed. All in centimetres
B.points["rim"] = (7, 8, 0)
G = carve(p, B, 290, 1075, size=330, nod=22, pitch=5, w=2, q=1)        # 330 px for `tall`; q=.35 to compose, q=1 to print
p.bar(*G.points["rim"][:2], 210, 10, 0, SCARLET, 1)                    # exact marks go where the drawing says
p.save("my-topic.png")
```

| kind | calls |
|---|---|
| fields | `box = p.tile(...)` (hard seam, own ink, does not crop) `panel` (crops its ink) `torn` `inside` (crop to a box) |
| papers | `halftone(*box, 12, colour)` `grid` `dotted` `lined` `marble` `writing` (illegible hand) `tint_line` `wash` `wall` (rock) |
| pens | `compass(x, y, r)` `ruled` `stroke` `scribble` `burst` `crayon` `pencil` `ribbon` `thread`; `with p.colored(SCARLET):` for coloured ink |
| engraved flat | `engrave` (`holes`, `tone(x, y)`) `tube(spine, radii, cap=True)` (branch, bone, pipe) `lathe(x, y, profile, glass=True, level=140)` (flask, pot, bell jar) `facet` (flat face) `leaf` `foliage` `soil` `outline` `knock` (erase behind) |
| plants | `leaf_of` `leaf_on` (along a line) `flower` `sprig` `fern`; `digit(8, x, y, high)`, `along(strokes, 14)`; `photogram=True` |
| bodies | `carve` with your own `Form`, `bird()`, `study()`; `cut=True` for wear; `sketch` + `finish=fade(a, b)` leaves a part in pencil; `silhouette` |
| traces | `thumbprint` `footprint`; `compass` or `ruled` twice; `pencil` under the ink; a `stroke` through a mistake |
| machine | `bar(x, y, length)` `dot` `ring` `square` `cut` (flat paper shape) `label`; `keep_clean` (no flecks of ink in this box) |
| real print | `scan` (page tone removed) for what is hard to build, such as an animal or a ship: public domain only, archives in `sources.md`, name the source; `save(path, wear=.5)` keeps fine lines |

Later shapes cover earlier ones, so draw back to front; only machine marks always lie on top. `closed()` for organic outlines,
plain point lists for hard corners. Turn `angle` across the form: long things are hatched along their length, round things across
it; `pitch` 4 to 5 for small things, 5 to 6 for large. Scatter by hand with `p.r(12)` on positions, never on the length, thickness or
radius of a machine mark. A plate of silhouettes takes 3 to 5 seconds, one with bodies 10 to 30.

## Checklist

- [ ] There are three plates, and side by side they differ in thought, cut and colour.
- [ ] Nobody is in the picture, unless it is the measured figure. Somebody has been: two or three traces, each with a cause.
- [ ] The reason for this plant or this thing can be said in one sentence. It is not decoration.
- [ ] The place where things touch is right at full size: weight rests, thread passes through, leaves grow from the stalk.
- [ ] Every thing could be collected, drawn or photographed, and is anatomically or mechanically right.
- [ ] One light to a field: from the upper left, or from the flame or window in the picture. With white line it falls on what matters.
- [ ] No two hand marks are identical; no two machine marks of a set differ. Seams are exact; what lies on them is not: rows
  drift by 1 to 2 % of their size.
- [ ] One or two marks break the pattern, and they carry the meaning.
- [ ] No target rings, no floating parts, no stray lines across a thing, no black blots.
- [ ] Letters only if the plate is a study of parts. Most plates have none.
- [ ] As a thumbnail: one to four clear fields, at most one of them loud, one clear subject, a third of it empty.
- [ ] No company's logo or spark mark, no copy of an existing picture, no real person's face, no tracing of Leonardo, no invented print shown as real.
