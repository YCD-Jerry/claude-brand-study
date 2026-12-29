---
name: specimen-plate
description: Make an abstract collage plate for any topic, from old photographs, charts and papers with one exact sign on them, as on Anthropic's research pages; or, when asked, an engraved plate in the style of old scientific books. Use for 文章配图, 抽象拼贴, 官方风格插图, 复古科学手绘, 老科学插图, 版画风, 博物学插图, article covers, vintage engraving covers.
---

# specimen-plate

**Draw the relation, not the thing.** Loose or ordered, straight or bent, one or many, whole or in parts, seen or not seen. The world comes in as
found material: a sky, a chart, a ledger, cloth. On it lies one exact sign: discs, squares, a ring, a line. The material is human and worn;
the sign is thought. A drawn pear for "dark matter" is a riddle; a net that bends round an empty place is the matter itself.

There are two ways. **Collage** is the default and described here. **Engraving**, one drawn thing as a parable, is in `references/engraving.md`: for a
plant, a specimen, a print, or on request.

## Workflow

1. **Read the text** the picture is for. Write down two or three nouns that only this text has, and what happens between them. No text: do the
   same for the topic. "Dark matter" gives: light, a place where nothing is seen, bending.
2. **Say the relation in one plain sentence**, without a metaphor. "Every line goes round a place where nothing can be seen."
3. **Choose what the picture does** (table below), then the cut that this needs. Never start from the cut.
4. **Choose material** that means something or is quiet: `materials/`, or a public-domain picture found for this topic (`materials/SOURCES.md` says where).
5. **Colour**: one hue, paper, near-black. See below.
6. Write the plan as the docstring of the script, compose, look at it as a thumbnail, then crop and look at full size. At least three rounds.
7. **Check the facts of the sign.** A black disc would have been a black hole; dark matter is transparent, so nothing is drawn there.
8. Deliver the PNG (2000 x 1125 unless asked) and the script, and say in one line what it shows. If that takes three lines, go back to 2.

## What the picture does, and how it is cut

| it ... | when the thought is | cut | example |
|---|---|---|---|
| lays one sign on one ground | a method, a state, an exception | one | `measured` |
| shows through openings | a part stands for the whole | one, two | `kept` |
| lets something change on its way | before and after, expected and found | two | `../../plates/dark-matter` |
| comes nearer, or goes away | choice, attention, scale | two | `near` |
| sets two or three aspects side by side | a thing and its diagram, tool and use | two, three, one and two | |
| runs one line or thing through all | a standard, a chain, transfer | strips, four, six | `through` |
| repeats one picture, each time altered | versions, languages, points of view | three, strips, six | `../../plates/fate` (`horizon`) |
| lets two things change places | an exchange, a view from the other side | two | `../../plates/moon` (`looking_back`) |
| puts a picture in a picture | context, focus, a record of something | one or two with `inset` | |

Counted in 109 covers of April to December 2026: one field 27, two 46, three 23, four and more 13. **Two halves are common, not the rule**, and
only some of the halves are a before and an after. Look at the last plates you made: do not cut the next one the same way.

## Composition

- The material fills its field to the edge, enlarged until it is texture. Seams are exact, without gutter or frame.
- One sign, large, or one set of equal marks. Exact: same size, same distance. If one differs, that one is the point.
- Two or three elements in all. A viewer needs a second, not a minute. Take one away and see if it still speaks; then it was too many.
- A thing may appear (a key, a bird, a tool), found and cut out, as a sign among signs. It is not the hero, and nothing is told about it.
- One hand mark at most: a pen line, a scribbled square, a torn edge.

## Colour

- **The colour lives in the material**, not on things: `material` prints every picture in two inks of one muted hue, and that holds the plate together.
- One hue to a plate (`TONES`: `slate haze night pine moss clay plum`), beside paper and `SOOT`. Neighbouring fields differ in lightness first.
- One accent at most, a greyed one (`CLAY`, `OCHER`), on the sign only. No pure red, yellow, green or blue; that is a choice of this skill:
  covers from April to October often have them, those of November and December seldom.

## Engine

Python 3.9+, `numpy`, `Pillow`; no image model, no network. If only this file is installed:
`git clone --depth 1 https://github.com/YCD-Jerry/claude-brand-study`, folder `skill/specimen-plate`.

```python
import sys; sys.path.insert(0, "<skill>/scripts")
from plate import *; from collage import *

p = Plate(2000, 1125, paper=PAPER, seed="my-topic")                       # same seed, same picture
a, b, c = cut_up(p, "one and two")                                        # or a list of boxes in fractions; halves(p, .4)
material(p, a, "sky", *TONES["slate"], at=(.4, .5), zoom=1.3, gain=1.2)   # a picture in two inks; gain contrast, lift brightness
sheet(p, b, PAPER, grid=60); sheet(p, c, SAND, dots=30)                   # bare paper, ruled or dotted
lattice(p, spots(a, 5, 6), 40, CREAM, glass=True)                         # equal marks; glass lets the ground show; shape=square
run(p, [(0, 700), (500, 400), (1200, 600), (2000, 560)], 14, SOOT)        # the one line, on top of everything
p.save("my-topic.png")
```

| call | what for |
|---|---|
| `cut_up(p, name)` | `one`, `two`, `two thirds`, `upper lower`, `three`, `one and two`, `two and one`, `one over two`, `small and large`, `four`, `strips`, `six` |
| `material(..., through=[disc(x, y, r), ...])` | the picture only inside these outlines: `disc`, `square`, `rect(box)`; `inset(box)` is a field for a picture in a picture |
| `material(..., screen=12)` | the dots of an enlarged newspaper picture |
| `net(p, box, step, warp)`, `lens(x, y, r)` | coordinate lines like a photocopied chart, bent by any function of points |
| from `plate` | `p.scribble` pen line, `p.crayon` scribbled square, `p.torn` torn paper, `p.marble`, `p.writing`, `p.keep_clean(*box)` no flecks here |

Materials: `sky cloud storm sea breakers ocean stars moon craters wake dunes fern weave isotherm winds pilot`. `scripts/collage.py` has every option; `examples/` five collages (`measured kept near
through` and the plate in `plates/dark-matter`) and sixteen engraved plates. Look at three before you write code.

## Checklist

- [ ] The sentence of step 2 can be read off the picture with the title covered, or at least with the title read once.
- [ ] It is a relation. If someone would name the picture after a thing ("the pear"), start again.
- [ ] The cut follows from the thought, and is not simply left and right again.
- [ ] The fields need each other: cover one, and the other loses its sense. Two pictures side by side are not yet a relation.
- [ ] No field is a scene with a horizon or a depth that contradicts the seam. Look at the ground straight from above.
- [ ] Two or three elements; as a thumbnail still clear.
- [ ] One hue, paper, near-black, at most one greyed accent. Nothing glows.
- [ ] The marks of a set are identical; the material is not cleaned up.
- [ ] The sign is right for someone who knows the subject.
- [ ] Every found picture is public domain or the user's own, and its source is written down.
- [ ] No company's logo or spark mark, no copy or near copy of an existing cover, no real person's face, no invented print shown as real.
