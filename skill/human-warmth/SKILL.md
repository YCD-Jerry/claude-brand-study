---
name: human-warmth
description: Make motion pieces, launch-style shorts, title cards and personal-brand visuals feel human-made and calm, using the verified craft logic behind Anthropic/Claude's films (Sonnet 5.5, Opus 5.5, IPO film, Keep thinking, Hard questions, Super Bowl, F1) rather than copying their surface. Use with motion-lab whenever the user wants something "warm", "human", "not AI-looking", "like Claude's videos", "顺", "有人味", a launch/teaser short, a brand opener/end card, or anything for the user's personal brand. Also use to judge or fix a render that looks generic or machine-made.
---

# Human warmth

Distilled from a 14-track research sweep (2026-12, primary sources: studio case studies, credit lists,
Anthropic's live CSS, font files) plus frame-by-frame measurement of the films. Full report:
https://claude.ai/artifact/TKvoTyZLkADhY7fHrLpwS8 . Details in `references/`.

## The one idea

Warmth is not a palette. It is visible evidence of human decisions: one idea carried everywhere,
one constant shape or sentence through the piece, real materials and voices, scarce accent colour.
Copying Anthropic's surface (cream + serif + #D97757 terracotta, spark marks, backslash wordmarks)
now reads as "Claude clone" - Anthropic's own frontend-design skill lists it as generic AI design.
Never use those for the user. Derive the user's own equivalents.

## Eight rules (each is checkable on a contact sheet)

1. **One word everywhere.** Every piece ends on, or returns to, the brand's single idea
   (Anthropic: "thinking" - end lines, the cap, "Official Thinking Partner"). Ask for the user's word
   if it is not in `references/user-brand.md` yet; do not invent one.
2. **Shape rhyme: fix one thing, vary one thing.** Opus 5.5 keeps an arc at the same screen height
   while material changes every cut; Sonnet 5.5 keeps a circle; the IPO film keeps one sentence and
   swaps one word. Put the motif's coordinates and the text anchor in constants; shots differ only in
   texture/colour. Hard cuts, no dissolves.
3. **Accelerate, then stop.** Measured Opus 5.5: 1.2s -> 0.5s -> 0.3s shots, then a 4s still hold on
   the name/logo. At 30fps: first shot 36f, multiply by 0.8 per shot, floor 9f, end hold 100-120f.
4. **Scarce accent, earned warmth.** One accent colour in at most three places (mark, one key word,
   end card); none in the first third. Cold before warm (Keep thinking: 21s of cold screens, then warm
   daylight). On anthropic.com neutrals outnumber the accent about 800:12.
5. **Serif speaks, sans informs.** Chinese: Source Han Serif (思源宋体) for voice lines, MiSans or
   Source Han Sans for data/labels, LXGW WenKai (霞鹜文楷) only for handwriting; Latin: Source Serif 4.
   Supers are small, whole sentences with a full stop. No giant slogans.
6. **Borrowed human artefacts, never AI clichés.** Engravings, manuscripts, microscopy, chalk lines,
   halftone, the user's own scanned handwriting and paper. Data shown through a "physical screen"
   (hex dot sampling + 1-2px chromatic offset + depth blur). Banned: glowing brains, neural nets,
   robots, sparkles, purple gradients, glass, bloom.
7. **Human sound and silence.** Licensed human-played music or the user's own field recordings; at
   least one 1s full silence; hits 1 frame after picture. Keep one long-term music source.
8. **Product as supporting actor.** Tools/UI appear once or not at all; the finished work and the
   person's judgement are the subject.

## Every texture needs a source

Grain luminance-weighted and re-seeded per frame; halation thresholded (>0.8), red-tinted, Screen,
<=15%; gate weave <=0.6px judged on playback; order: image -> halation -> grain. Animate hand-drawn
lines on twos. A filter without a physical reason is the new cliché.

## Before delivery, check

- Contact sheet: does one thing stay fixed while one thing changes?
- Cut-length list: does it accelerate and end in a hold?
- Accent count <= 3 places; first third accent-free.
- Every texture traceable to a real object or process.
- No banned item; nothing that resembles Anthropic/Claude marks.
- Vertical: important content inside the 840x960 box (1080x1920, margins top 288 / left 48 /
  right 192 / bottom 672); each aspect ratio composed separately.
- Fonts free for commercial monetised video (never FounderType/Hanyi without a licence).

## References

- `references/films.md`: measured breakdowns of each film (shots, timings, colours sampled).
- `references/makers.md`: who made what, verified credits, what not to claim.
- `references/user-brand.md`: the user's own word, materials, motif, palette (fill as decided).
