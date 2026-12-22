---
name: specimen-plate
description: Turn any topic into a collage plate in the style of old scientific engravings, as on Anthropic's research pages. Use for 复古科学手绘, 老科学插图, 版画风, 博物学插图, vintage engraving covers.
---

# specimen-plate

The picture should look like pages cut from an old science book, laid side by side on a desk and marked up
yesterday by someone thinking about a modern question.

## The one idea

**An imperfect hand, corrected by a perfect mark.** Everything old is slightly wrong: circles do not close, sheets
are not square, rows drift, letters sit off centre. Everything new is exact: bars of identical length, discs of
identical radius, flat colour, crisp edges. Neither half works alone. If the bars wobble too, it is a sketch; if the
circles are true too, it is an infographic.

## Files

- `scripts/plate.py` the drawing engine (Python 3.9+, `numpy`, `Pillow`). No image model and no network.
- `examples/` five finished plates with source. **Read the one nearest to your layout before you start.**
  `translation.py` (thirds, one drawing changes ink at a seam), `curiosity.py` (loud half, dot grid, halftone),
  `memory.py` (one tall field beside two), `attention.py` and `growth.py` (trimmed sheets with a gutter, key letters).
- `references/style.md` what was measured in 232 originals. `references/topics.md` how to get from a topic to
  objects, with a bank of metaphors. `references/sources.md` where the style comes from, and archives of real
  public-domain engravings.

If only this file is installed, get the rest from https://github.com/YCD-Jerry/claude-brand-study
(folder `skill/specimen-plate`).

## Workflow

1. **Find the object, not the symbol.** Say the topic as one sentence with a verb ("attention picks one thing out
   of many"). Then ask what a naturalist, instrument maker or craftsman before 1900 would have drawn to show that
   verb. See `references/topics.md`. No robots, chips, glowing nets, light bulbs or gears. A brain or a head only as
   an anatomical plate, and only when the topic is thinking itself.
2. **Write the plate plan** (five lines, at the top of the script as a docstring):
   the sentence; the sheets and what each one shows; which mark repeats and which single one breaks the pattern;
   papers and accents; what is cropped by an edge. If the user is there and the topic is open, offer two or three
   sentences to choose from; otherwise pick the strongest and say so.
3. **Block in** with the big shapes only, render, and look at it at thumbnail size.
4. **Draw the detail**, then run the **proof loop at least three times**: render, open the PNG, crop two areas at
   full size, go through the checklist, fix the two worst things.
5. **Deliver** the PNG (2000 x 1125 unless asked) and the script. Say in one line what the plate shows. Do not
   present it as a real antique print.

## Composition

- **Hard seams are the default.** Two halves, thirds, or one half beside two quarters; the fields touch, exactly
  straight, no gutter, no frame (`tile`). Trimmed sheets with a thin gutter (`panel`) are the rarer, bookish variant.
- **One subject per field, large.** Fill 60 to 80 % of the field's height, or crop it. Not a sheet of small icons,
  unless the row itself is the subject.
- **Cross a seam once.** The strongest device in the family: one drawing runs over the seam and changes ink or paper
  at the exact edge, or a pen line goes on as something else next door (a ray, a river, a thread).
- **Give one field nothing to say.** Halftone, marbled paper, graph paper or bare colour. It rests the eye.
- **Repeat, then break.** Rows cropped by the edges, and one member replaced by a flat paper cut-out.
- **Different hands side by side**: fine engraving, thick felt pen, soft crayon, white photogram. Not one line
  weight everywhere.

## Colour

Two to four fields: one or two quiet papers (`BONE` is the most common, then `IVORY MINT ICE BEIGE SAGE`), one middle
(`AMBER PEACH SKY OLIVE MAUVE LILAC ROSE KRAFT STRAW`) and at most one loud (`SCARLET CORAL SUN CLOVER AZURE CYANOTYPE
VIOLET NIGHT`). Ink is near-black; on `CYANOTYPE` and `NIGHT` it is `CHALK`. One flat accent for the thing that
matters: 1 to 3 marks, same size, same colour. No gradients, no pure white, no pure black.

## Engine in one screen

```python
import sys; sys.path.insert(0, "<skill>/scripts")
from plate import *

p = Plate(2000, 1125, paper=BONE, seed="my-topic")       # same seed, same picture
p.tile(0, 0, .5, 1, BONE)                                # fields in fractions of the picture
p.tile(.5, 0, 1, .5, CYANOTYPE, ink=CHALK)               # ink drawn here comes out white
box = p.tile(.5, .5, 1, 1, MINT); p.halftone(*box, 12, (52, 84, 82))
p.engrave(closed([(820, 300), (1180, 180), (1300, 420), (1000, 520), (760, 460)]), pitch=5, angle=.5)   # crosses the seam
p.tube([(300, 1200), (310, 900), (350, 640)], [40, 34, 28], cap=True)      # branch, bone, pipe, stem
p.lathe(620, 700, [(0, 18), (60, 18), (190, 80), (230, 66)], glass=True, level=140)   # flask, pot, bell jar
p.compass(160, 250, 112); p.bar(56, 250, 214, color=LEAF)
p.dot(1500, 800, 40, SCARLET)
p.save("my-topic.png")
```

| kind | calls |
|---|---|
| fields | `tile` (hard seam, own ink, does not crop) `panel` (crops its ink; `skew=0, soft=0` for a hard edge) `torn` |
| papers | `grid` `dotted` `lined` `halftone` `marble` `writing` (illegible hand) `tint_line` `wash` |
| hand | `compass` `ruled` `stroke` `scribble` `burst` `crayon`; `grain=.5` turns a pen into crayon |
| engraving | `engrave` (any silhouette becomes a lit solid; `holes`, `tone(x, y)`) `facet` (flat face) `tube` `lathe` `leaf` `foliage` `soil` `outline` `knock` (erase behind) |
| machine | `bar` `dot` `ring` `square` `cut` (flat paper shape) `label` |
| real print | `scan` (a public-domain scan, page tone removed) |

Practical notes: later shapes cover earlier ones, so draw back to front. Use `closed()` for organic outlines and
plain point lists for hard corners. Turn `angle` across the form: long things are hatched along their length, round
things across it. `pitch` 4 to 5 for small objects, 5 to 6 for large. Scatter by hand with `p.r(12)` on positions, but
never on the length, thickness or radius of a machine mark. One render takes about 3 to 5 seconds.

**Real engravings are welcome.** When the network allows it and a subject is hard to build from shapes (animals,
hands, faces, ships), take a scan from an archive in `references/sources.md`, check that it is public domain, place it
with `scan`, and list its source next to the picture. Large placements keep their fine lines; try `save(path, wear=.5)`.

## Checklist

- [ ] The sentence can be guessed from the picture without a caption.
- [ ] Every object is a real thing someone could collect, draw or photograph, and is anatomically or mechanically right.
- [ ] Light comes from the upper left everywhere; heavy outlines and dense lines are at the lower right.
- [ ] No two hand marks are identical; no two machine marks of a set differ.
- [ ] Seams are exact; what lies on them is not. Rows drift by about 1 to 2 % of their size, not chaotically.
- [ ] One or two marks break the pattern, and they carry the meaning.
- [ ] No floating parts, no stray lines crossing an object, no solid black blobs without lines in them.
- [ ] Key letters only if the plate is a study of parts. Most plates have no letters at all.
- [ ] At thumbnail size: two to four clear colour fields, at most one of them loud, and one clear subject.
- [ ] No company's logo, wordmark or spark mark, and no copy of an existing illustration.
