# From a topic to a plate

There are two roads. Try the first one first.

- **Somebody.** Behind the topic there is a person who does or suffers something. Show the gesture, or what it left.
- **Something.** The topic is about a thing or a process. Show the thing as a naturalist or craftsman would have.

## Somebody

1. "Behind this topic there is somebody who ..." Three endings, three different people. Write them down before you choose. The
   first is usually the idea everyone has.
2. Take the present day away. What would the body do about it in any century?
3. The quiet moment: before the rope goes tight, after the door has closed.
4. The exact mark: one flat thing that belongs to the scene and carries the modern half.

| topic | somebody who ... | picture | exact mark |
|---|---|---|---|
| evaluation, benchmarks, progress | lays a hand flat on a child's head, once a year | the head, the hand, the door post | the newest notch |
| backup, insurance, prevention | holds a hand under the spoon at every meal | a full spoon, and below it an open palm with the spoon's shadow | the spoonful, cut from the next sheet |
| distillation, apprenticeship | showed it once and let go | a large hand in red chalk, a small one sews on | the first stitch, no better than the others |
| agents, autonomy | has let go, and the child does not know it yet | a small figure walks, two large hands still open behind it | the gap, exactly one step long |
| prompting, asking | shows with both hands how big it was | two hands in the air, the palms facing | the bar between them, the only true length |
| interpretability | lays an ear on a back | one head bent to a broad back | the dot where the heart is |
| hallucination, false memory | follows the river with a finger, past the edge of the map | the finger, the line running on over bare table | the short bar where the river really ends |
| long context | carries the first word to the very end | someone walks across all sheets with a thread | the knot at its beginning, still in the hand |
| on-call, reliability | stays awake so that the others can sleep | a back, a sleeping child on the shoulder | one lit window among many |
| open source, teaching | gives a thing away and still has it | one candle lights another | two equal flames |
| guidance, alignment | points, while the other holds on | an old hand, an infant's round its finger | the disc neither has reached |
| support, accessibility | carries for a while | two tracks, the small one stops and starts again | the small prints, all alike |
| identity, authorship | wanted to leave a hand somewhere | stencil, engraving, crayon outline | a thumbprint |
| versions, memory | was two and is eighty | two faces, one unbroken line | the distance of the line, always the same |
| data, habit, scale | took away less than a grain | stone steps, hollowed | the mason's string along the old edge |
| privacy, secrets | closes the hands over something | two hands shut round a light | the thin bar of light between the fingers |
| handover, succession | lets go at the right moment | two hands of different age on one staff | the length of staff between them |
| waiting, latency | sits and has nothing to do but that | a seated figure at the side of a very wide field | a strip of sun, moved, moved, moved |
| listening, research | bends down to hear | a tall figure stooped to a small one | the dot between the two mouths |
| review, feedback | feels the flaw with a thumb | a thumb on the rim of a bowl | the one notch |
| craft, practice | did it ten thousand times | a handle worn to one hand | the outline it had when new |
| shutdown, loss, archive | still lays the place | a table edge, bowls, one missing | a flat disc where it stood |
| welcome, onboarding | leaves a gap in the row | backs in a row, shoulder to shoulder | the gap, cut from colour |
| safety | sleeps because someone holds the line | a sleeping face, large | the line, taut, leaving the picture |
| collaboration | pulls the same rope and never sees the other | a hand at each edge, one rope over the seam | the knot in the middle |
| failure, repair | mends the bowl | a cracked bowl in two hands | the crack, filled in flat gold |
| launch, letting go | opens the hands | hands, still cupped, and a bird above them | the bird, cut from paper |
| search, exploration | goes out with one lamp | a tiny figure in a night field | the disc of light, no larger than the feet |
| translation | says one word to another ear | two profiles, face to face, one thread between | the seam, where the thread changes ink |
| attention | has stopped hearing everything else | a bent head | the one thing under it |

### When the topic is a feeling

Do not draw the feeling. Draw what somebody does with it, on an ordinary day, when nobody is looking.

| feeling | somebody who ... | picture | exact mark |
|---|---|---|---|
| homesickness | holds the sea to one ear | an old head bent to a shell, the seam through it | one roof on the far shore |
| grief | still sets out two cups | a hand, a cup, and where the other always stood | the ring it left on the table |
| hope | keeps the best seed back in a lean year | a fist, not quite closed | the one grain that shows |
| love that has lasted | sits where the draught comes in | two backs on one bench, leaning a little | the strip of sun they share |
| courage | has only one lamp, and goes | a very small figure at the edge of a night field | the light, no larger than two steps |
| loneliness | lights the window all the same | one seated figure, a great many dark squares | the lit one |
| gratitude | turns round once more at the bend | a small figure, looking back | the open door, still warm |
| joy | throws it up and does not look where it lands | two open hands at the lower edge | the thing in the air |

The banks are a start. A person or a thing from the user's own story is better than any row of them.

### How to build them

Hold: `grasp`, or `hand(..., hold=radius)`. Give, shelter, let go: `cupped`. Reach, point, feel: `hand("reach")`, `hand("point")`,
`hand("pinch")`. Lay a hand on something: `put(hand("open"), ..., by="palm")`. Carry, lead, wait: `person(arms=..., sit=True)` and a
child (`tall=92, young=1`) in one `Form`. Think, sleep, listen: `bust(look=(turn, nod, lean))`. Wear: `ball(..., cut=True)` into a
solid. Absence: `silhouette` + `cut`. See `bodies.md`.

## Something

1. **Verb.** One sentence with a verb. "Memory" is not drawable; "memory keeps every layer" is.
2. **Old equivalent.** Who dealt with that verb before 1900? Gardeners graft, navigators take bearings, weavers
   follow a card, chemists distil, astronomers wait. Take their objects.
3. **Three distances.** Pattern (circles, squares, lines), specimen (its parts), whole (the living or working thing).
4. **The exception.** What is the one that differs? That is where the warm accent goes.

| topic | sentence | objects |
|---|---|---|
| attention | picks one out of many | specimens on graph paper, one candle, rays, eye in section |
| memory | keeps every layer | ammonite, tree rings, a ledger with a few lines marked |
| growth, patience | nothing, then all at once | moon phases, a bean dug up six times |
| fine-tuning, transfer | join a new shoot to an old root | grafting cuts, trained fruit tree |
| reasoning | one step holds the next | arch with its centring, knots in stages, a proof of string and pegs |
| scale | same shape, new problem | leg bones of mouse and elephant, nested shells, lenses |
| search | many paths, one arrives | root systems, river delta, bearings on a chart |
| evaluation, measurement | compare with something fixed | balance, plumb line, sundial, graduated flask |
| alignment, steering | keep a course | compass rose, rudder, stake and climbing plant, loom card |
| safety | fails without falling | diver's bell, cork float, double knot, lightning rod |
| collaboration | many hands, one form | honeycomb in stages, rope laid from strands, bell ringers' lines |
| interpretability | open it and look | flower in section, watch movement laid out, cutaway shell |
| failure, iteration | the bad ones teach | row of cracked pots and one whole, crooked and straight seedlings |
| translation | the same thing in another ink | one fern, engraved then as a white photogram; marbled paper |
| curiosity | one leaves the row | a tray of eggs, one cut from yellow paper, its line wandering off |
| language | marks that carry a voice | tongue and larynx in section, type sorts, bird tracks |
| time | the same light, moved | shadow of a stick through a day, hourglass, tide marks |
| emergence | parts do not know the whole | starlings as dots, crystal growing in a dish, coral |
| economy, trade | things change hands | scales, tally sticks, sacks and ledgers, coin rubbings |

## Traps

- Gears, bulbs, robots and glowing networks are symbols. They tell the reader what to think at once and give them
  nothing to look at. A brain is the first idea everyone has.
- Two hands about to touch over a gap, a handshake, a hand with a seedling, a heart: seen too often to be felt. Change
  who holds whom, or what is held.
- The idea in costume. "Collaboration" as three people round a gear is still a diagram. Ask what one of them feels in
  the arms.
- Pity. Show strength and care, not misery. People in the picture keep their dignity, and nobody is a type.
- A long list of objects is a sticker sheet. One subject, its parts and its pattern.
- Factual slips show: the moon grows from the right in the northern hemisphere, a convex lens turns the picture upside
  down, seed leaves come before true leaves, a carried child looks over the shoulder. Look it up before drawing it.
