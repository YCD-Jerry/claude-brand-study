---
name: motion-lab
description: Directed, frame-exact motion design with code (HTML/CSS/SVG/Canvas, GSAP, Three.js, Remotion, HyperFrames). Use whenever the user wants an animation, motion graphic, animated logo/title, product film, launch video, looping GIF/MP4, or "Apple-keynote-style" 2D/3D animation, or asks to fix timing, easing, loop seams, sound sync or export for X. Covers the directed prompt template, the render contract, motion numbers, the render-look-fix QA loop, sound, loops and export.
---

# Motion Lab

Distilled from Florence (@flxrnc), "Opus 5.5 Motion Lab: Make Claude Animate Like a Studio"
(https://x.com/flxrnc/status/2105311836190978392, 2026-09-30) and 23 more animation/design posts in the
user's X bookmarks (`references/sources.md`), plus aesthetic notes for this user.
Detail lives in `references/`; ready-to-use code in `scripts/`.

## Core idea

Claude does not generate pixels; it writes a program that paints frames. So:
- every frame is a pure function of time `t` (reproducible, checkable, cheap to edit);
- every adjective the user gives must become a number. Adjectives are where the generic "AI look" lives;
- the first render is a draft. Quality comes from 2-4 rounds of render -> look at stills -> notes with frame numbers -> fix.

## Workflow (follow in order)

0. **Story and references** (for anything that tells something): script along an emotion curve, self-critique it, get a storyboard approved; gather real references and assign each one a job. See `references/directing.md`. For bigger pieces keep BRIEF.md / STYLE.md / STORYBOARD.md in the project so work survives context loss.
1. **Direct before building.** Turn the request into the brief template below. If GOAL can't be said in one sentence, ask. Pick canvas, fps, duration, style (`references/styles-and-assets.md`) and engine first; every other number hangs off the frame count. Name effects and camera moves precisely (`references/motion-vocabulary.md`).
2. **Build** one self-contained file that obeys the render contract (say so explicitly if a framework like Remotion/HyperFrames is wanted; otherwise plain HTML + seek(t)).
3. **Render stills** at named frames (hits, transitions, 0 and N-1) with `scripts/render.mjs` or the `?t=` freeze snippet; make a contact sheet.
4. **Critique in a fresh context**: judge rendered frames against the brief only (a subagent works well); notes with frame numbers, ordered by impact; measure instead of guessing. Fix 1-2 notes per round locally, re-render only what changed. Set a retry budget; ask when blocked.
5. **Sound last** (optional): synthesize in code against frame numbers, verify by decoding the final MP4.
6. **Export** (MP4 / GIF; separate compositions per aspect ratio, never crop), loop-check the seam, report prompt + every follow-up. Turn recurring fixes into rules here.

## Brief template (fill every line)

```
GOAL:    what the viewer should feel or do, one sentence
OUTPUT:  engine + file, W x H            (e.g. one HTML file, three.js 0.160.0 via importmap, 1080x1080)
TIME:    seconds x fps = frames; loop yes/no; BPM if music (frames/beat = fps*60/BPM)
LOOK:    palette in hex (one accent), type family/weight/size/tracking, materials & lights for 3D
MOTION:  easings as cubic-bezier, springs as damping ratio + Hz, durations in frames, stagger
SHOTS:   frame ranges; ONE hero move per shot; handoff (cut on beat / match cut / mask wipe; default = cut)
CAMERA:  (3D) fov, distance, orbit range, push-ins with easing; camera never fully parked
KEEP:    what must not change (character proportions, logo geometry, brand colors)
BANNED:  named defaults to avoid (see list below), extended after every first render
QA:      stills at named frames, contact sheet, frame N-1 flows into frame 0
```

## Render contract (append to every motion build)

- One self-contained file. Only libraries named in the brief, pinned to exact versions. No network except those and fonts.
- Every frame is a pure function of `t` (seconds). If JS drives motion, expose `window.renderAt(t)`; with `?t=` in the URL never start requestAnimationFrame; set `window.__ready = true` after fonts/assets load.
- No `Date.now`, no timers, no CSS transitions, no unseeded `Math.random` (use a seeded PRNG; seed grain by frame index).
- Loops: render frames 0..N-1 only; drive cyclic motion from `phase = frame / N` with whole-number cycles; noise sampled on a circle so it returns.
- Fonts: `display=block`, wait for `document.fonts.ready` before frame 0.
- Animate transform/opacity only in DOM; snap resting text to whole pixels.
- When a fix works, add it to this contract.

## Default ban list (extend per project)

purple/blue gradients, glow orbs, bloom-everywhere, neon, lens flares, decorative floating particles, generic spinning turntable, dark-space backgrounds unless chosen, made-up taglines/text, everything fading in at once, fade-and-slide-up on every element, centered-everything layouts, text moving while being read, linear easing on moves.

## Hierarchy rules

- One hero move at a time. Secondary moves: 50-70% of hero travel, start 100-200 ms later. Ambient: <5% of hero travel, slow sine, never stops.
- Start the next element when the previous is 30-50% done.
- Cut on the beat; change layout on the bar (every 4 beats), not every beat.
- Exaggerate key poses 10-30% more than feels right for phone-size viewing.

## Aesthetic direction for this user (Apple-keynote calm, "art that feels good")

The user wants animation that is elegant and joyful to watch, in the spirit of Apple's iPhone 11 pre-event
animation: restraint over spectacle.
- Generous negative space; one idea per shot; let holds breathe (text >= 0.3 s/word + 0.5 s).
- Soft, physical motion: ease-out-quint/expo entrances, springs at damping 0.7-0.85, no overshoot on text, opacity/color never bounce.
- Limited palettes (2-3 colors + one accent), considered typography, light that feels real (key/fill/rim with named colors).
- Transitions as ideas (match cuts, shapes becoming the next shape), not as effects.
- Seamless loops whose seam is invisible; a composed frame 0.
- Sound sparse and musical, each hit 1 frame after its picture.

## Human warmth (companion skill)

For anything for the user's personal brand, a launch/teaser short, an opener or end card, or any brief
that says warm / human / "like Claude's videos" / not AI-looking: also load the `human-warmth` skill
(~/.claude/skills/human-warmth) and apply its eight rules and pre-delivery checks on top of this
workflow. Its decisions about the user's own word, motif and palette live in
`human-warmth/references/user-brand.md`; never substitute Anthropic's colours, spark or wordmark.

## References

- `references/numbers.md`: easing table, springs, durations, stagger, beat grid, holds, camera, contrast, X export limits.
- `references/qa-loop.md`: ready follow-up prompts, feeling-to-number translations, fixes table.
- `references/case-studies.md`: the three lab pieces (liquid chrome, A/B earbuds, voxel mascot) and the 12-principles mapping.
- `references/sound-and-export.md`: Web Audio scoring rules, loudness, loop seams, ffmpeg commands.
- `references/engines.md`: when to use plain HTML, GSAP, Three.js, Remotion, HyperFrames, Motion; install commands.
- `references/directing.md`: story/script method, five-department studio workflow, director's brief skeleton, references, state-list spec, camera & editing language, explainer rules, effort.
- `references/motion-vocabulary.md`: triggers, motion types, text reveals, camera names, "Claude feel" micro-interaction numbers, named-effect libraries.
- `references/styles-and-assets.md`: 13 code-drawn styles, asset/voice/music sources, hybrid generative-video route.
- `references/aesthetics.md`: taste principles, how to train taste with AI, inspiration sites, the Apple-keynote north star.
- `references/ecosystem.md`: every skill/repo/MCP from the bookmarks with install commands.
- `references/sources.md`: which bookmarked post each idea came from.
- `scripts/render.mjs`, `scripts/motion.js`, `scripts/freeze.html`: renderer, motion tokens, `?t=` freeze snippet.
