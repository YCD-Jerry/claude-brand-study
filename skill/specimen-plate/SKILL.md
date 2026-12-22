---
name: specimen-plate
description: Turn any topic into an editorial collage plate in the manner of an 18th/19th-century scientific engraving, as seen on Anthropic's research pages - black hatched engravings and unsteady compass circles on tinted old paper, marked up with a few perfectly flat colour bars and dots. Use for article covers, slide art or a series on one theme, and whenever the user asks for "复古科学手绘", "老科学插图", "版画风", "博物学插图", "Anthropic 官网那种插图", vintage scientific illustration, engraving or specimen-plate style.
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
- `examples/` three finished plates with source: `attention.py` (two sheets), `memory.py` (three), `growth.py`
  (a strip over a scene). **Read the one nearest to your layout before you start.**
- `references/style.md` what was measured in the reference picture. `references/topics.md` how to get from a topic
  to objects, with a bank of metaphors. `references/sources.md` where the style comes from, and archives of real
  public-domain engravings.

If only this file is installed, get the rest from https://github.com/YCD-Jerry/claude-brand-study
(folder `skill/specimen-plate`).

## Workflow

1. **Find the object, not the symbol.** Say the topic as one sentence with a verb ("attention picks one thing out
   of many"). Then ask what a naturalist, instrument maker or craftsman before 1900 would have drawn to show that
   verb. See `references/topics.md`. Never draw a brain, robot, chip, network of nodes, light bulb or gear.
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

- **One to four sheets** with a gutter of 5 to 10 px, never quite parallel. Layouts that work: two sheets side by
  side; a strip above two sheets; one tall sheet beside two; one object crossing from one paper to another.
- **Each sheet shows the same idea at a different distance**: a diagram, a specimen, the whole organism.
- **Join the sheets once.** A line that starts as a pen stroke on graph paper and goes on as something else next
  door (a ray, a river, a thread) is the strongest device in the family.
- **Repeat, then break.** A row of near-identical things where one or two carry the other accent. Under 20 %.
- **Crop with confidence.** Let at least one thing run off the edge. Leave a third of the area empty.

## Colour

Two or three papers, one ink, two accents. Papers: `BEIGE BONE SAGE ROSE SKY STRAW CLAY SLATE LILAC`. Accents:
`LEAF OCHRE BRICK INDIGO BUTTER`. One accent belongs to the family of a paper (green bars with a green sheet); the
other is warm and scarce, and always means "look here". No gradients, no pure white, no pure black.

## Engine in one screen

```python
import sys; sys.path.insert(0, "<skill>/scripts")
from plate import *

p = Plate(2000, 1125, paper=BEIGE, seed="my-topic")      # same seed, same picture
with p.panel(5, 562, 1012, 1140, SAGE):                  # tinted sheet; ink inside is cropped to it
    p.engrave(closed([(300, 700), (420, 760), (380, 900), (240, 880)]), pitch=5, angle=.5, depth=.7)
    p.tube([(600, 1200), (610, 900), (650, 700)], [30, 26, 18], cap=True)     # branch, bone, pipe, stem
    p.lathe(840, 700, [(0, 18), (60, 18), (190, 80), (230, 66)], glass=True, level=140)   # flask, pot, bell jar
with p.torn([(1100, 600), (1900, 580), (1860, 1090), (1140, 1080)], SKY):     # torn scrap
    p.foliage([(1200, 1000), (1500, 850), (1800, 640)], every=30, size=52); p.tube([(1200, 1000), (1500, 850), (1800, 640)], [8, 5, 2])
p.compass(160, 150, 112); p.bar(56, 151, 214, color=LEAF)
p.label("a", 700, 640)
p.save("my-topic.png")
```

| kind | calls |
|---|---|
| sheets | `panel` `torn` |
| paper marks | `grid` `tint_line` `writing` (illegible hand) `wash` (off-register tint) |
| hand | `compass` `ruled` `stroke` |
| engraving | `engrave` (any silhouette becomes a lit solid; `holes`, `tone(x, y)`) `facet` (flat face) `tube` `lathe` `leaf` `foliage` `soil` `outline` `knock` (erase behind) |
| machine | `bar` `dot` `ring` `square` `label` |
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
- [ ] Every object is something that existed before 1900, and is anatomically or mechanically right.
- [ ] Light comes from the upper left everywhere; heavy outlines and dense lines are at the lower right.
- [ ] No two hand marks are identical; no two machine marks of a set differ.
- [ ] Rows and sheets are visibly out of line, by about 1 to 2 % of their size, not chaotic.
- [ ] One or two marks break the pattern, and they carry the meaning.
- [ ] No floating parts, no stray lines crossing an object, no solid black blobs without lines in them.
- [ ] Labels touch nothing important; the only words are single key letters.
- [ ] At thumbnail size: two or three calm colour fields and one clear subject.
- [ ] No company's logo, wordmark or spark mark, and no copy of an existing illustration.
