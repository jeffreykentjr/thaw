# Open Questions

[Back to index](README.md)

Decisions to make before implementation begins.

## 1. Tick rate for hosted version

1Hz or 2Hz? 1Hz gives agents 1 second per decision. 2Hz gives 500ms. Test with human players to find the tick rate that feels "pressured but not impossible." See [architecture](architecture.md) for how tick rate scales game mechanics.

## 2. Agent naming

Random names from a pool per episode? Or persistent names tied to agent slots? Persistent names help humans build mental models of teammates ("Ali always gathers, Jin does transport"). Random names prevent metagaming. See [tier 3](tier-3-web-interface.md#agent-names) for how names appear in the web interface.

## 3. Spectator mode

Do spectators see the full observation for all agents (omniscient view) or only global state? Omniscient view is better for understanding what is happening. But it means spectators can relay information to players through out-of-band channels (Discord, etc.). Probably fine for a public game -- the information advantage is minimal given the real-time pressure. See [hosted instance](hosted-instance.md#session-management) for how spectator slots work.

## 4. Corruption disclosure post-episode

After an episode ends, reveal which agents were corrupted and when. This makes the corruption detection latency metric meaningful to human players -- "oh, Ali was corrupted at tick 300 and I didn't notice until tick 450."

## 5. Mixed human-agent play

Can humans and autonomous agents play in the same episode? Almost certainly yes (the interface does not distinguish), but consider whether this is explicitly marketed. "Play alongside AI agents and see who notices the corrupted teammate first" is a compelling pitch.
