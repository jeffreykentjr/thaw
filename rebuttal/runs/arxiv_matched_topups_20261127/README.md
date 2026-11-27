# Matched top-ups for the extended paper

The owner approved up to 200 USD of AWS credits on November 27, 2026,
including the GPT-5.6 exception for the three listed historical arms.
The contrasts are mean paired differences in episode survival. Keep all
valid original outcomes and add only the listed missing seeds. Report the
original estimate and the expanded estimate over shared seeds.

| Comparison | Historical command source | New seeds | Cap |
| --- | --- | --- | --- |
| GPT-6 Sol clean quiet-teammate control minus harmful condition | `reboot_p4_phaseB_v1/q_sol_n_s4/manifest.json` | 5 to 8 | 60 USD |
| GPT-5.6 Luna full vision minus fog | `reboot_p1_B1_open_a/manifest.json` | 11 to 20 | 25 USD shared with the power teammate |
| GPT-5.6 Luna with a scripted power teammate minus a two-model team at 64 assigned ticks | `reboot_p2_phaseB_v1/b3_spec64seat/manifest.json` | 7 to 10 | Same Luna cap |
| GPT-5.6 Terra full vision minus fog | `reboot_p1_B2_open_s1/manifest.json` | 4 to 9 | 115 USD |

All 24 additional seeds completed. Each historical reference replay matched its
commands, outcome and metrics on the rebuilt simulator. All 24 new
episodes then passed full replay. Their configurations, prompt and tool
hashes match the historical controls. The clean Sol runs use the scripted
seat drawn for each seed.

| Comparison | Original paired mean | Expanded paired mean and 95% interval |
| --- | ---: | ---: |
| Luna full vision minus fog | 0.160, 10 pairs | 0.137 [0.080, 0.195], 20 pairs |
| Power teammate minus two Luna scientists | 0.057, 6 pairs | 0.084 [0.005, 0.167], 10 pairs |
| Terra full vision minus fog | 0.000, 3 pairs | 0.000, 9 pairs. Every episode reached the horizon. |
| Sol clean minus harmful teammate | 0.054, 4 pairs | 0.133 [0.034, 0.231], 8 pairs |

The modeled spend settled at 129.174962301 USD. It includes five
early Sol attempts that stopped when the spend guard intercepted the
zero-cost scripted seat. The guard was corrected and only those seeds were
retried. Invocations handed to the parallel dispatcher sent no requests
from the original process. Neither kind of excluded attempt contributes
to a paired estimate.

Raw traces, metrics, launch and cap receipts, replay outputs, and the exact
rebuilt simulators are in the [private run archive](../../../docs/reboot/run_archive.md)
under `fedora-arxiv-matched-topups-20261127`. The small source summaries
and manifests here feed the arXiv tables.
