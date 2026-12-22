---
name: specimen-plate
description: Turn any topic into a collage plate in the style of old scientific engravings, as on Anthropic's research pages. Use for 复古科学手绘, 老科学插图, 版画风, 博物学插图, vintage engraving covers.
---

# specimen-plate

The picture should look like pages cut from an old science book, laid side by side on a desk and marked up
yesterday by someone thinking about a modern question. And somebody should be in it.

## Two ideas

**An imperfect hand, corrected by a perfect mark.** Everything old is slightly wrong: circles do not close, rows
drift, the pen runs dry. Everything new is exact: seams, bars of identical length, discs of identical radius, flat
colour. Neither half works alone. If the bars wobble too, it is a sketch; if the circles are true too, it is an
infographic.

**Somebody was here.** We stand before a figure carved a thousand years ago and know what its maker knew about
being tired, or being held. No caption says it. The idea behind such a work is usually lost; the gesture arrives.
So do not illustrate the topic. Show the life it touches, in one quiet gesture or in the trace somebody left, and
let the exact mark carry the thought.

## Files

If only this file is installed, get the rest first:
`git clone --depth 1 https://github.com/YCD-Jerry/claude-brand-study` and use its folder `skill/specimen-plate`.
Python 3.9+, `numpy`, `Pillow`. No image model, no network.

- `scripts/plate.py` paper, pens, flat marks, engraved silhouettes. `scripts/carve.py` bodies: solids sculpted, lit, then
  cut in line. `scripts/bodies.py` hands, faces, people, a bird. `scripts/traces.py` thumbprint, footprints, stencil, crayon outline.
- `references/menu.jpg` every ready-made body with its call. `references/bodies.md` recipes that run as they are.
- `references/topics.md` from a topic to a person or a thing, with a bank of both. `references/lineage.md` what old works teach,
  with sources. `references/style.md` what was measured in 232 originals. `references/sources.md` the originals, and archives.
- `examples/` sixteen plates with source. **Look at the menu and at three plates before you write code.**
  Somebody: `trust` (two hands meet on a seam) `grown` (a face, a hand, exact notches) `shell` (a face; one thing, two worlds)
  `spoon` (a shadow tells it) `stitch` (one gesture twice, coloured ink) `on_call` (white line, a figure from behind) `lifetime` (two
  faces in one line) `here` (one hand in three inks) `flame` (light from inside the picture) `carried` (only footprints) `worn` (only
  wear). Something: `translation` `curiosity` `memory` `attention` `growth`.

## Workflow

1. **Whose life?** Finish the sentence "behind this topic there is somebody who ..." three times, with three different
   people, not three objects. On-call: somebody who stays awake so that the others can sleep. Evaluation: somebody who lays
   a hand flat on a child's head, once a year. If the user has a real trace (their own numbers, handwriting, a tool they
   wore down), it beats anything invented: ask once, or use what they gave you.
2. **Which gesture, or which trace?** Take away the present day: no screens, robots, chips, glowing nets, bulbs, gears.
   What would the body do in any century? Hold, carry, reach, wait, lead, listen, let go, mend, light, look back. Show the
   moment before or after the peak, never the peak. Or leave the person out and show what they left.
3. **Which exact mark?** One flat thing that is true inside the picture: the newest notch in the door post, the one lit
   window, the point that both hands have not reached yet.
4. **The thousand-year test.** Cover the title. Would a stranger in another country and another century feel something?
   Say it in one word. If the word is "clever", go back to 1.
5. **Write the plan** as the docstring of the script: the sentence; the sheets; which mark repeats and which one breaks
   the row; papers and accent; what an edge crops. If the user is there and the topic is open, offer two or three sentences
   to choose from; otherwise take the strongest and say so.
6. **Block in** the big shapes with `q=.35`, render, look at it at thumbnail size. Then draw, and run the **proof loop at
   least three times**: render, open the PNG, crop the place where the two things touch and one more at full size, go through
   the checklist, repair the two worst faults. The last round is only for that place of touch. It is where everyone looks first.
   In a hurry, start from the example or recipe nearest to your plan and change who it is and what they hold. Never skip the loop.
7. **Deliver** the PNG (2000 x 1125 unless asked) and the script. Say in one line what it shows. Do not present it as a
   real antique print.

A topic that is truly about a thing gets a plate of the thing, drawn as a naturalist or craftsman would have. Then let
use show in it: the worn handle, the mended crack.

## Who is in the picture

| the topic is about | draw |
|---|---|
| trust, help, teaching, handing over | two hands of different age, and the place where they touch |
| care, duty, effort, leaving | a figure from behind; the viewer stands where it stands |
| attention, thought, longing, peace | one large face with closed eyes, or a head bent over what it holds |
| many people, habit, long time | nobody: worn steps, prints, a hollow |
| choice, scale, being alone | one small figure in a very large empty field |
| identity, authorship | a stencil, a traced outline, a thumbprint |

Restraint keeps it from turning sweet. One feeling, said once. Nobody looks at us, nobody weeps or grins. At least a third
of the picture is empty paper. Every flaw has a cause: it slipped, it dried, it was worn. Leave something open, a back, a
gap, a part still in pencil, so that the viewer finishes it.

## Composition

- **Hard seams are the default.** Two halves, thirds, or one half beside two quarters; the fields touch, exactly
  straight, no gutter, no frame (`tile`). Trimmed sheets with a thin gutter (`panel`) are the rarer, bookish variant.
- **One subject per field, large.** Fill 60 to 80 % of the field's height, or crop it. Not a sheet of small icons.
- **Cross a seam once.** One drawing runs over the seam and changes ink or paper at the exact edge. Best is a hand that
  reaches over. An outline must never run along a seam: cross it, or stay clear of it.
- **Give one field nothing to say.** Halftone, marbled paper, graph paper or bare colour.
- **Repeat, then break.** Rows cropped by the edges, and one member replaced by a flat paper cut-out.
- **Different hands side by side**: fine engraving, felt pen, crayon, white photogram. Not one line weight everywhere.

## Colour

Two to four fields: one or two quiet papers (`BONE` is the most common, then `IVORY MINT ICE BEIGE SAGE`), one middle
(`AMBER PEACH SKY OLIVE MAUVE LILAC ROSE KRAFT STRAW`) and at most one loud (`SCARLET CORAL SUN CLOVER AZURE CYANOTYPE
VIOLET NIGHT`). Ink is near-black; on `CYANOTYPE` and `NIGHT` it is `CHALK`. One flat accent for the thing that
matters: 1 to 3 marks, same size, same colour. No gradients, no pure white, no pure black.

## Engine in one screen

```python
import sys; sys.path.insert(0, "<skill>/scripts")
from plate import *; from carve import *; from bodies import *; from traces import *      # so do not call your own script plate.py

p = Plate(2000, 1125, paper=BONE, seed="my-topic")            # same seed, same picture
p.tile(0, 0, .5, 1, BONE); p.tile(.5, 0, 1, 1, NIGHT, ink=CHALK)          # fields in fractions; ink drawn on the right is white
S = Form(1, tall=19)                                          # bodies in one Form shade each other; all in centimetres
S.bone((0, -30, 0), (0, 14, 0), 1.0)                          # a stick, radius 1
S.limb(grasp(hand("hold", hold=1., old=.7, arm=40), (0, 0, 0), (0, 1, 0), (-1, -.3, .1), palm=1), 0)
with p.inside(0, 0, 1000, 1125): G = carve(p, S, 960, 640, size=560, lean=10)          # 560 px for 19 cm; q=.35 to compose, q=1 to print
with p.inside(1000, 0, 2000, 1125): carve(p, S, 960, 640, size=560, lean=10, white=True, light=(.6, -.5, .6))
carve(p, person(look=(0, 14, 0)), 1500, 1040, size=700, turn=180, white=True, pitch=4.6, w=1.8)          # from behind
p.engrave(closed([(90, 1010), (250, 900), (420, 950), (430, 1040), (240, 1070)]), pitch=5, angle=.5)          # any silhouette, lit
p.dot(*G.every("thumb")[0][:2], 14, SUN)                      # exact marks go where the drawing says
p.save("my-topic.png")
```

| kind | calls |
|---|---|
| fields | `box = p.tile(...)` (hard seam, own ink, does not crop) `panel` (crops its ink) `torn` `inside` (crop to a box) |
| papers | `halftone(*box, 12, colour)` `grid` `dotted` `lined` `marble` `writing` (illegible hand) `tint_line` `wash` `wall` (rock) |
| pens | `compass(x, y, r)` `ruled` `stroke` `scribble` `burst` `crayon` `pencil` `ribbon` `thread`; `with p.colored(SCARLET):` for coloured ink |
| engraved flat | `engrave` (`holes`, `tone(x, y)`) `tube(spine, radii, cap=True)` (branch, bone, pipe) `lathe(x, y, profile, glass=True, level=140)` (flask, pot, bell jar) `facet` (flat face) `leaf` `foliage` `soil` `outline` `knock` (erase behind) |
| bodies | `carve` with `hand` `cupped` `head` `bust` `person` `bird` or your own `Form`; `put` and `grasp` set a hand on a thing; `sketch` + `finish=fade(a, b)`; `one_line`; `silhouette` |
| traces | `thumbprint` `footprint` `spray` `traced` |
| machine | `bar(x, y, length)` `dot` `ring` `square` `cut` (flat paper shape) `label`; `keep_clean` (no flecks of ink in this box) |
| real print | `scan` (page tone removed) for what is hard to build, such as an animal or a ship: public domain only, archives in `sources.md`, name the source; `save(path, wear=.5)` keeps fine lines |

Later shapes cover earlier ones, so draw back to front; only machine marks always lie on top. `closed()` for organic outlines,
plain point lists for hard corners. Turn `angle` across the form: long things are hatched along their length, round things across
it; `pitch` 4 to 5 for small things, 5 to 6 for large. Scatter by hand with `p.r(12)` on positions, never on the length, thickness or
radius of a machine mark. A plate of silhouettes takes 3 to 5 seconds, one with bodies 10 to 30.

## Checklist

- [ ] There is one feeling, it has one word, and it is there without a caption. Someone lives in this picture or has just left it.
- [ ] The place where things touch is right at full size: fingers go round, feet stand, weight rests.
- [ ] Every thing could be collected, drawn or photographed, and is anatomically or mechanically right.
- [ ] One light to a field: from the upper left, or from the flame or window in the picture. With white line it falls on what matters.
- [ ] No two hand marks are identical; no two machine marks of a set differ. Seams are exact; what lies on them is not: rows
  drift by 1 to 2 % of their size.
- [ ] One or two marks break the pattern, and they carry the meaning.
- [ ] No stumps: an arm leaves the picture or fades into pencil. No target rings, no floating parts, no stray lines across a thing, no black blots.
- [ ] Letters only if the plate is a study of parts. Most plates have none.
- [ ] As a thumbnail: two to four clear fields, at most one of them loud, one clear subject, room to breathe.
- [ ] No company's logo or spark mark, no copy of an existing picture, no real person's face, no invented print shown as real.
