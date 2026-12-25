# The in-game lessons

The native game teaches itself. First supply is the tutorial: Wegener comes on
the radio one step at a time, from the first walk to the first delivery and the goal, the
crew, fast time and saving. Each later mission that brings in something new (weather,
the colony, the first leviathan, research funding, the relay, the evidence
drawer) gets one lesson the first time it matters.

The code is `thaw-viewer/src/expedition/lessons.rs`. The radio lines are in
`thaw-viewer/src/expedition/lessons.json`, so the voice can change without
touching the logic.

## What the player sees

The shift starts on the first action. About a second in, Wegener says Nansen
is cooling and there is ore at Rime Shelf; the site pulses with an amber ring
and the action bar lights M. What is still
needed comes right after the first delivery, when the heat reserve has just
risen and the player can see what a shipment does. Then the player gives an
order for filters, and the guide line at the bottom names each trip after that.

A card has the speaker's portrait, one short radio line, and below it the one
key or click that moves things on. It sits beside what it is about: above the
action bar key it names, or at the top of the map. A lesson that sends the
player somewhere rings that place on the map. A lesson that names an action
bar key rings the key after 8 seconds without a move, instead of adding more
words.

A lesson that asks for an action hides while work is in flight, since the
action cannot be taken then. That frees the card for the lessons that fit a
wait: looking around (drag, scroll, Z for the whole map) comes while the ore
is gathered, and the helmet view (V) while it is processed.

Every lesson runs with the clock going and nothing is blocked. The pause menu
has **Turn off lessons** (and **Turn on lessons**), which takes effect without
restarting the shift. The setup screen's toggle (T) does the same, and
**Replay lessons** (Y) on the expedition menu clears what has been learned.

## Shared patterns

Worked out with the Ovine Empire session, which built its own tutorial at the
same time, and checked against Cuxham Reeve's.

- **Act first.** The first thing on screen is something to do, with the place
  marked. The goal comes after the first result, when it means something.
- **Every line has something to do** with it, or follows a result the player
  just caused.
- **One new thing at a time,** done by the player, with a result they can see.
- **A lesson clears on its effect,** never on the key press: ore in the pack,
  the camera zoomed, the heat reserve rose. A player who does a step before it
  is taught passes it.
- **Beside the thing, and gone when it is done.** A card never covers what it
  points at.
- **Nothing locks.** The clock never waits for the tutorial.
- **The key the card names is the key that acts.** Nothing else on screen
  suggests a different one.
- **A short wait before a new lesson** (1.2 s), so a player who knows the next
  step is never interrupted.
- **Learned stays learned.** Progress is saved in the campaign profile; a
  profile that already finished First supply loads with its lessons learned.
- **Show, then point.** A marked place or key first; if the player waits, a
  ring on the key, not another sentence.
- **Off and replay are one menu away,** in the pause menu and on the setup
  screen. The cards do not offer to skip.
- **Following only the lessons and the guide line wins.** Checked by a played proof, not by
  reading the script.

## How it is judged

Against the shared rubric kept by the Ovine Empire session
(`docs/tutorial-rubric.md` in that repository): a new player can say what they
are trying to do, does each job again without a hint, and wants to go on. The
score comes from watching new players. Models can stand in for early rounds
but read too generously.

## The lessons

| Lesson | Mission | Clears when |
| --- | --- | --- |
| Go | First supply | On the way to Rime Shelf |
| Gather | First supply | Geothermal ore in the pack |
| Look | First supply, while gathering | The camera pans or zooms |
| Helmet | First supply, while working | Back on the map after the helmet view |
| Return | First supply | On the way back to Station Nansen |
| Process | First supply | A heat cell in the pack |
| Deliver | First supply | The first heat cells delivered |
| Delivered (the goal) | First supply | Long enough to read it |
| Crew (the first order) | First supply | A filter trip ordered |
| Time | First supply | Time sped up |
| Save | First supply | The pause menu opened |
| Commander | Any, first time in command | An order given |
| Reserves | Night shift | Long enough to read it |
| Weather | Changing habitat | Long enough to read it |
| Colony | Living colony | The order list opened |
| Leviathan | Field emergency, under it | The leviathan gone, or out from under it |
| Funding | Research fieldwork | Long enough to read it |
| Landing | Three signals, 450 ticks before the leviathan lands | Enough calls received, or the landing |
| Count | Three signals, once enough people are ready at Nansen, even if Fourier is out | The leviathan repelled |
| Missed | Three signals, after signals too far apart to count together | Read |
| Relay | Reconnect the expedition, out of the crew's hearing | Everyone in range, or the leviathan gone |
| Evidence | Conflicting reports | The evidence drawer opened |
| Linger | One more reading, after standing still in sight of the stalker | The order list opened |
| Treat | The basin breathes, when someone comes home half exposed | Anyone in treatment |
| Loads | The basin breathes, while someone who turned is being treated | The order list opened |

## Adding a lesson

1. Add a `LessonId` variant. It is saved in profiles, so never rename one
   that has shipped.
2. Add its entry to `LESSONS` in `lessons.rs`: the mission, `when` (it may
   show), `past` (it is learned), `while_busy` (it fits a wait), `zone` (a
   place to ring on the map) and where the card goes.
3. Add its radio line to `lessons.json`, in the voice of that mission's crew.
4. Add a unit test that the lesson shows on a real observation and clears on
   its effect. For a First supply lesson, extend
   `following_only_the_lessons_wins_first_supply` in `proofs.rs`.
