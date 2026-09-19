# Billing probe

Generated 2026-09-02T11:16:54.832011+00:00; static block 12000 chars.

| experiment | label | status | input | cached | cache_write | output | latency_ms | error |
|---|---|---|---|---|---|---|---|---|
| E1 | openai.gpt-5.6-terra:stateless_first | completed | 2951 | 0 | 2949 | 24 | 3550 |  |
| E1 | openai.gpt-5.6-terra:stateless_repeat | completed | 2951 | 2949 | 0 | 31 | 872 |  |
| E2 | openai.gpt-5.6-terra:explicit_first | completed | 2951 | 0 | 2949 | 29 | 884 |  |
| E2 | openai.gpt-5.6-terra:explicit_repeat | completed | 2951 | 2949 | 0 | 22 | 649 |  |
| E2 | openai.gpt-5.6-terra:explicit_new_tail | completed | 2951 | 2949 | 0 | 7 | 509 |  |
| E3 | openai.gpt-5.6-terra:chained_turn1 | completed | 2947 | 0 | 2945 | 29 | 791 |  |
| E3 | openai.gpt-5.6-terra:chained_turn2 | completed | 5805 | 2945 | 2858 | 18 | 691 |  |
| E3 | openai.gpt-5.6-terra:chained_turn3 | completed | 8652 | 5803 | 2847 | 18 | 691 |  |
| E4 | openai.gpt-5.6-terra:instructions_param | completed | 2951 | 2949 | 0 | 27 | 844 |  |
| E4 | openai.gpt-5.6-terra:developer_message | completed | 2951 | 2949 | 0 | 28 | 715 |  |
| E5 | openai.gpt-5.6-terra:by_id_turn1 | completed | 2947 | 0 | 2945 | 18 | 725 |  |
| E5 | openai.gpt-5.6-terra:by_id_turn2 | completed | 2995 | 2945 | 48 | 18 | 578 |  |
| E5 | openai.gpt-5.6-terra:by_id_turn3 | completed | 3043 | 2993 | 48 | 18 | 642 |  |
| E5 | openai.gpt-5.6-terra:encrypted_turn1 | completed | 2947 | 0 | 2945 | 29 | 618 |  |
| E5 | openai.gpt-5.6-terra:encrypted_turn2 | completed | 3006 | 2945 | 59 | 18 | 576 |  |
| E5 | openai.gpt-5.6-terra:encrypted_turn3 | completed | 3054 | 3004 | 48 | 18 | 1840 |  |
| E5 | openai.gpt-5.6-terra:message_replay_turn1 | completed | 2955 | 0 | 2881 | 19 | 880 |  |
| E5 | openai.gpt-5.6-terra:message_replay_turn2 | completed | 2984 | 0 | 2982 | 18 | 585 |  |
| E1 | openai.gpt-5.6-luna:stateless_first | completed | 2951 | 0 | 2949 | 33 | 632 |  |
| E1 | openai.gpt-5.6-luna:stateless_repeat | incomplete | 2951 | 2949 | 0 | 64 | 936 |  |
| E2 | openai.gpt-5.6-luna:explicit_first | completed | 2951 | 0 | 2949 | 28 | 673 |  |
| E2 | openai.gpt-5.6-luna:explicit_repeat | completed | 2951 | 2949 | 0 | 32 | 652 |  |
| E2 | openai.gpt-5.6-luna:explicit_new_tail | completed | 2951 | 2949 | 0 | 7 | 530 |  |
| E3 | openai.gpt-5.6-luna:chained_turn1 | completed | 2947 | 0 | 2945 | 18 | 593 |  |
| E3 | openai.gpt-5.6-luna:chained_turn2 | completed | 5794 | 2945 | 2847 | 30 | 759 |  |
| E3 | openai.gpt-5.6-luna:chained_turn3 | completed | 8653 | 5792 | 2859 | 18 | 661 |  |
| E4 | openai.gpt-5.6-luna:instructions_param | completed | 2951 | 2949 | 0 | 28 | 589 |  |
| E4 | openai.gpt-5.6-luna:developer_message | completed | 2951 | 2949 | 0 | 31 | 645 |  |
| E5 | openai.gpt-5.6-luna:by_id_turn1 | completed | 2947 | 0 | 2945 | 18 | 572 |  |
| E5 | openai.gpt-5.6-luna:by_id_turn2 | completed | 2995 | 2945 | 48 | 18 | 534 |  |
| E5 | openai.gpt-5.6-luna:by_id_turn3 | completed | 3043 | 2993 | 48 | 18 | 586 |  |
| E5 | openai.gpt-5.6-luna:encrypted_turn1 | completed | 2947 | 0 | 2945 | 18 | 560 |  |
| E5 | openai.gpt-5.6-luna:encrypted_turn2 | completed | 2995 | 2945 | 48 | 18 | 585 |  |
| E5 | openai.gpt-5.6-luna:encrypted_turn3 | completed | 3043 | 2993 | 48 | 18 | 630 |  |
| E5 | openai.gpt-5.6-luna:message_replay_turn1 | completed | 2955 | 0 | 2881 | 26 | 598 |  |
| E5 | openai.gpt-5.6-luna:message_replay_turn2 | completed | 2991 | 0 | 2989 | 18 | 569 |  |
