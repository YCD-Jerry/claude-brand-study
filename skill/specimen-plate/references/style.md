# What was measured

## 109 covers, April to December 2026

Seen one by one on 2026-12-29: the newest 120 covers of Anthropic's articles without repeats, less 11 screenshots, charts and portraits. Counted by eye,
so a few could be put elsewhere.

| fields | covers | |
|---|---|---|
| one, with or without a picture in it | 27 | 25 % |
| two | 46 | 42 % |
| three | 23 | 21 % |
| four and more, up to six | 13 | 12 % |

- **What two fields do** varies: two aspects of one thing (a machine and its diagram), one thing across both, a change, an exchange. A first reading that
  took "left turns into right" for the rule came from a single cover, and was wrong.
- **Things do appear**: key, wrench, scales, compass, flower, duck. But as found pictures, cut out, one sign among others. Roughly a quarter of the covers show no
  thing at all, only lines, discs, squares and paper.
- **What returns**: graph, ledger and chart paper; discs in rows; one line or chain through several fields; squares; sky, sea and mountain; halftone.
- **The sign follows the article.** Dark matter: field lines, a ring like the magnet of the experiment, a wave through both (inferred from the text).
- **Colour**, from the pixels in OKLCH: mean chroma .05, two families of hue in the middle case. Strong colour (chroma over .12) covers more than 15 % of the
  picture in 21 of 76 covers up to October, in 3 of 33 since November.
- Compared with the engraved plates of this skill the mean chroma is the same. The difference is where colour lies: there in the material, here on things.
- **Fullness**: of 24 covers of November and December, 38 % of the area is quiet (median); of our 18 plates 66 %.

## One picture, in numbers

Source: one 2000 x 1125 picture, the cover of "Sharing our current approach to aligning Claude", supplied by the user (grafting cuts, a trained pear tree and
two rows of circles). Numbers are from the pixels. Statements marked (inferred) are a reading, not a fact.

| part | measured |
|---|---|
| paper | about `#CAC4B1`, brightness varies by about 2 levels; short fibres, faint print showing through from the back, sparse black specks of 1 to 3 px |
| tinted sheets | about `#A2BDA6`; the same paper grain runs through them; edges soft over 1 to 2 px |
| sheet geometry | top edge drops about 6 px over 1000 px; the two lower sheets do not line up; gutter about 5 px |
| circles | 14 in 2 rows, 218 to 230 px wide; column gaps from about 261 to 322 px; rows drift up to 30 px |
| circle line | 2 to 3 px; pressure varies, some lines nearly run dry; the ends overshoot and miss each other |
| bars | all about 214 x 6 px, whatever the circle does; `#8AB192`, and 2 of 14 are `#EBB93C` and tilted 30 degrees |
| bar position | off centre by a few px, so one end crosses the circle and the other falls short |
| discs | all about 26 px radius, about `#EECD82`; ink stays visible through them, turned brown |
| letters | old-style italic, a to f, out of reading order, slightly off centre |
| engraving | lines follow the length of the branch, swell in shadow, break off towards the light; bare paper is the highlight; outlines are heavier on the shadow side |
| cropping | stems run off the bottom edge, the last circles off the right edge |

### Why it feels human

- The irregularity has causes: a compass that slipped, a pen that dried, a block that was cut by hand, a sheet
  that was trimmed by eye. Random noise on clean vectors has no cause and looks like a filter.
- The modern layer does not hide the old one. It is transparent and minimal, so the picture shows someone
  *reading* old knowledge.
- The three sheets say one thing at three distances: the pattern, the technique, the living result (inferred).

## The wider family: 232 originals

Checked on 2026-12-22 against 232 pictures from Anthropic's articles: 83 led by engravings and line drawings, 113 led
by photographs and old paper, 36 made of gridded shapes. The first draft of this skill was based on one picture; the
set corrected it in the points marked (*).

Counted by script over the 196 pictures of the first two groups (straight colour jumps; torn, dark or very low-contrast
seams are missed, so these are lower bounds):

- 106 have a full-height seam in the exact middle, 17 are cut in thirds, 64 also have a seam at half height.
- (*) Seams are exact and the fields touch. The trimmed sheets with a gutter in the first reference are an exception.

Seen in the pictures:

- (*) **One drawing crosses the seam and changes there**: a bird goes from black crayon on peach to blue ink on blue, a
  head from a halftone field to bare paper, a compass card or a protractor over two to four papers.
- (*) **White on blue.** Photograms of ferns, seaweed and leaves stand next to black drawings again and again.
- (*) **A field with no subject**: enlarged halftone, marbled endpaper, graph, dot-grid, lined or ledger paper, stone.
- (*) **Colour is bolder than old paper.** One field may be scarlet, sun yellow, clover green or cobalt; bone, about
  `#E3D9CD`, is the most frequent neighbour.
- **Several hands**: fine engraving, thick felt pen, soft pencil and crayon, coarse photocopy.
- **The exception is cut from flat colour**: one green moth among grey ones, one green dot among grey dots.
- (*) Key letters are rare. They are there when the borrowed plate had them.
- Free marks return: a looping pen line, a zigzag star, sine waves, scattered dots, dot lattices with gaps.

- **A numeral made of specimens** (Sonnet 5, Fable 5, Opus 5): one sign in the middle of an empty old page, laid out from botanical, butterfly
  or egg plates in their own colours. No seam, no flat colour. The pieces differ in size and hand, and only the path is exact.
- **People are rare** among them, and then a diagram: a head with field lines, an X-ray of a hand.

Not covered here: photographs, and the gridded transparent shapes of the third group, which are a cleaner sister style.

## Where this skill goes its own way

Sculpted bodies are not measured from the set. They come from older prints, and `carve.py` keeps their rules:

- Lines are slices through the body, so they bend with it. They swell in the shade and break off in the light.
- Where one set of lines is not dark enough a second crosses it, with a dot in the middle of each white lozenge.
- The outline is thin or missing on the lit side and heavy on the other.
- The edge of a shadow side is a little lighter than its middle: light comes back from the paper around it.
- On a dark ground all this is turned round: the line is the light.
