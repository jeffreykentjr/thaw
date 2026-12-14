# Thaw research guide

Thaw is a continuous-time simulator for measuring how agents cooperate. Each scientist can be a trained policy, a language model, a script or a person. The team supplies Station Nansen while the reserves of heat, power and filtration run down.

The full manuscript for arXiv describes experiments with six language models. It asks how much decision time costs and when a team can survive without working together. The repository includes the manuscript source under `paper/arxiv/`.

## Start an experiment

- [Build the simulator](install.md#simulator-and-local-tools) in a local source checkout. The examples here use no hosted models.
- [Check the clock](experiments.md#check-the-clock) with synthetic responses. Inspect the gap between commands and replay the run.
- [Change a message](branches.md) from a saved state and check what each scientist could see.
- [Generate a valley](worlds.md) and change one route to test your controller.

When comparing agents after training, keep the scenario, build, seed and clock fixed. Check outcomes and events together. A crew that waits for a threat to leave can survive just as long as a crew that drives it off.

## Play a scientist

The ice on Arrhenius b is warming from below. At Station Nansen, the crew needs samples of the life spreading across the exposed ground to keep its air and water clean.

The [native game preview](install.md#native-game-preview) is under development. Take Fourier’s shift in [First supply](first-supply.md) with three local companions. Then follow the crew to [The far shore](missions.md#the-far-shore) or [choose another mission](missions.md). The playable scenarios introduce the setting and controls. Research results come from separate runs.
