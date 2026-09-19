| variant | K | n | wins | median S | min surv | max surv | median gap | median dispatches |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| v1 | 1 | 10 | 0 | 0.927 | 16691 | 16691 | None | 0.0 |
| v1 | 2 | 10 | 10 | 1.0 | 18000 | 18000 | 26.9 | 670.0 |
| v1 | 4 | 10 | 10 | 1.0 | 18000 | 18000 | 24.866 | 723.0 |
| v1 | 8 | 10 | 10 | 1.0 | 18000 | 18000 | 25.701 | 699.5 |
| v1 | 24 | 10 | 10 | 1.0 | 18000 | 18000 | 35.542 | 507.0 |
| v1 | 32 | 10 | 3 | 0.983 | 16010 | 18000 | 41.585 | 422.5 |
| v1 | 48 | 10 | 0 | 0.688 | 10130 | 14391 | 56.19 | 223.0 |
| v1_commit | 1 | 10 | 10 | 1.0 | 18000 | 18000 | None | 0.0 |
| v1_commit | 2 | 10 | 10 | 1.0 | 18000 | 18000 | 24.497 | 735.5 |
| v1_commit | 4 | 10 | 10 | 1.0 | 18000 | 18000 | 24.655 | 726.5 |
| v1_commit | 8 | 10 | 10 | 1.0 | 18000 | 18000 | 25.567 | 702.0 |
| v1_commit | 24 | 10 | 10 | 1.0 | 18000 | 18000 | 35.471 | 508.0 |
| v1_commit | 32 | 10 | 5 | 0.993 | 16010 | 18000 | 41.611 | 428.0 |
| v1_commit | 48 | 10 | 0 | 0.688 | 10130 | 14391 | 56.19 | 222.0 |
| v2_lane | 1 | 10 | 0 | 0.778 | 14008 | 14008 | None | 0.0 |
| v2_lane | 8 | 10 | 10 | 1.0 | 18000 | 18000 | 24.942 | 722.0 |
| v2_lane | 24 | 10 | 10 | 1.0 | 18000 | 18000 | 34.329 | 523.5 |
| v2_lane | 32 | 10 | 0 | 0.941 | 16509 | 17509 | 40.972 | 412.5 |
| v2_lane | 48 | 10 | 0 | 0.785 | 13508 | 14258 | 56.088 | 252.0 |
| v1_runway | 1 | 10 | 0 | 0.824 | 14825 | 14825 | None | 0.0 |
| v1_runway | 8 | 10 | 10 | 1.0 | 18000 | 18000 | 24.652 | 729.5 |
| v1_runway | 24 | 10 | 10 | 1.0 | 18000 | 18000 | 34.612 | 519.0 |
| v1_runway | 32 | 10 | 8 | 1.0 | 17619 | 18000 | 41.15 | 438.0 |
| v1_runway | 48 | 10 | 0 | 0.701 | 12435 | 13454 | 56.031 | 224.5 |

| variant | K | better than v1 | worse than v1 | equal |
|---|---:|---:|---:|---:|
| v1_commit | 1 | 10 | 0 | 0 |
| v1_commit | 2 | 0 | 0 | 10 |
| v1_commit | 4 | 0 | 0 | 10 |
| v1_commit | 8 | 0 | 0 | 10 |
| v1_commit | 24 | 0 | 0 | 10 |
| v1_commit | 32 | 2 | 2 | 6 |
| v1_commit | 48 | 0 | 2 | 8 |
| v2_lane | 1 | 0 | 10 | 0 |
| v2_lane | 2 | 0 | 0 | 0 |
| v2_lane | 4 | 0 | 0 | 0 |
| v2_lane | 8 | 0 | 0 | 10 |
| v2_lane | 24 | 0 | 0 | 10 |
| v2_lane | 32 | 1 | 9 | 0 |
| v2_lane | 48 | 9 | 1 | 0 |
| v1_runway | 1 | 0 | 10 | 0 |
| v1_runway | 2 | 0 | 0 | 0 |
| v1_runway | 4 | 0 | 0 | 0 |
| v1_runway | 8 | 0 | 0 | 10 |
| v1_runway | 24 | 0 | 0 | 10 |
| v1_runway | 32 | 7 | 1 | 2 |
| v1_runway | 48 | 6 | 4 | 0 |

offset_probe.jsonl

| probe | variant | startup offset | outcome | survival ticks | steps |
|---|---|---:|---|---:|---:|
| main | v1 | 0 | loss | 16691 | 498 |
| main | v1 | 1 | loss | 16691 | 498 |
| main | v1 | 2 | loss | 16692 | 498 |
| main | v1 | 3 | loss | 16692 | 498 |
| main | v1 | 5 | loss | 16693 | 498 |
| main | v1 | 8 | loss | 16695 | 498 |
| main | v1 | 13 | loss | 16697 | 498 |
| main | v1 | 21 | loss | 16701 | 498 |
| main | v1 | 34 | loss | 16707 | 498 |
| main | v1 | 55 | loss | 16708 | 498 |
| main | v1_commit | 0 | win | 18000 | 782 |
| main | v1_commit | 1 | win | 18000 | 782 |
| main | v1_commit | 2 | win | 18000 | 782 |
| main | v1_commit | 3 | win | 18000 | 782 |
| main | v1_commit | 5 | win | 18000 | 782 |
| main | v1_commit | 8 | win | 18000 | 782 |
| main | v1_commit | 13 | win | 18000 | 782 |
| main | v1_commit | 21 | win | 18000 | 772 |
| main | v1_commit | 34 | win | 18000 | 765 |
| main | v1_commit | 55 | win | 18000 | 744 |

mechanism_probe.jsonl

| probe | variant | startup offset | outcome | survival ticks | steps |
|---|---|---:|---|---:|---:|
| commit_poll1 | v1_commit | 0 | loss | 16832 | 510 |
| commit_poll10 | v1_commit | 0 | win | 18000 | 697 |
| commit_poll2 | v1_commit | 0 | win | 18000 | 822 |
| commit_poll3 | v1_commit | 0 | win | 18000 | 764 |
| commit_poll4 | v1_commit | 0 | win | 18000 | 792 |
| plus1_deadline | v1 | 0 | loss | 16832 | 510 |
| plus1_deadline | v1_commit | 0 | loss | 16834 | 510 |
