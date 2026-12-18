# Local playtest handoff

The owner deferred human feedback to a later milestone on October 3, 2026.
These checks do not block the current engineering delivery. Engineering and
scripted wins do not establish human playability; no human sessions are
reported as completed yet.

## Five novice introduction sessions

Give five people the [player guide](../../play/continuous_play.md), with no agent or author
operating their seat. Start each from the same admitted introduction:

```sh
.venv/bin/python tools/seat/continuous.py --mission first_supply --pace 10
```

Ask them to start the mission, supply all three resource chains, switch
scientists, try the helmet view, and read the debrief. They may consult the
guide. Record the first attempt, completion, elapsed time, where they needed
help, and any misleading receipt, menu, goal, or camera behavior. At least
four of the five must finish. A scripted win or an author-operated seat does
not count. Keep the local action and seat recording for a reported failure.

## Separate emergency session

```sh
.venv/bin/python tools/seat/continuous.py --mission field_emergency --pace 10
```

Use the single scientist and the same observed offers. Check whether the player
understands the heat task, notices the arriving threat, can find the repel
action, and uses an observed strike window before the deadline. Record the
outcome and whether the urgent action was readable and reachable. A legal
scripted solution establishes solvability only.

## Fresh creator walkthrough

Have someone who did not build these tools follow the
[creator guide](../../../tools/worlds/README.md):

1. Generate a 12-site valley and a larger ridge with a different seed.
2. Launch an experimental config with `.venv/bin/python tools/seat/continuous.py --config PATH
   --seed SEED`, and inspect it in isometric and helmet views.
3. Add a registered material or fauna appearance using the documented registry
   and presentation pack. Load a relative external GLB on native and the web.
4. Make an offline material preview and compare it at real camera distances.
5. Retain a legal action record, replay it, and capture an honest screenshot.

Record any missing prerequisite or ambiguous step. Experimental configurations
do not become admitted human missions merely because they load or render.

## Results to record

Use a short table with date, anonymous participant label, mission/config and
seed, pace, viewer build, outcome, assistance, confusing step, and recording
path. Preserve the actual result, including failures. Update
[richer worlds](../../play/richer_worlds.md) and the status board when these checks have
real evidence. Accounts, public rooms, and microphones are separate work.
