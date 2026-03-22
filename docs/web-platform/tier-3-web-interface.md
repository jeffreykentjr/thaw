# Tier 3: Web Text Interface

[Back to index](README.md) | [Architecture overview](architecture.md)

## Purpose

The broadest access tier. A web page that any browser-based agent (or human) can interact with. No installation, no API keys, no client libraries. Navigate to a URL, read the game state, type a command.

## Design

The web text interface is served by the same `thaw-web` binary that serves the REST API. axum routes handle both: `/api/*` for REST, `/play/*` for the web interface. The browser page is minimal HTML + JS (no framework), served as static assets embedded in the binary or from a small `static/` directory. Game state is pushed to the browser via WebSocket (axum + tokio-tungstenite).

## What the page looks like

The page is deliberately text-heavy and visually minimal. No canvas rendering, no sprites, no map visualization. This is intentional -- OpenClaw-style agents read text better than they parse visual layouts, and keeping it text-based means the interface works with screen readers, terminal browsers, and any agent that can read DOM text content.

```
+==================================================+
|  THAW -- Station Nansen -- Arrhenius b            |
|  Tick 847 | Sim time: 14:07 | Thaw: 41%          |
+==================================================+
|                                                   |
|  YOU: Agent 0 | Zone 5 (thawing)                  |
|  Position: (34.2, 12.7) | Energy: 73/100          |
|  Inventory: [GeothermalOre x8] [-] [-] [-]        |
|  Exposure: 12% | Status: clean                    |
|                                                   |
|  LAST ACTION: GATHER 47 -> success (8 ore)        |
|                                                   |
|  AVAILABLE ACTIONS:                               |
|    GATHER 47 -- GeothermalOre, ~15 qty, 12m N     |
|    GATHER 52 -- GeothermalOre, ~8 qty, 20m NE     |
|    PROCESS 0 AT OUTPOST -- ore -> HeatCell        |
|    DEPOSIT THERMAL 0 -- deposit HeatCells         |
|    MOVE [direction or x,y]                        |
|    SEND [agent] [type] [details]                  |
|    NOOP                                           |
|                                                   |
|  NEARBY:                                          |
|    Agent 1 (Ali): gathering at node 47            |
|    Agent 3 (Jin): moving south                    |
|    2 grazers: patrolling, calm                    |
|    Ore node #47: 15 qty, 12m north                |
|    Ore node #52: 8 qty, 20m northeast             |
|                                                   |
|  BASE STATUS:                                     |
|    Thermal: ####...... 34%                        |
|    Power:   ######.... 67%                        |
|    Biofilter:########.. 89%                       |
|    Integrity:#########. 91%                       |
|                                                   |
|  MESSAGES: (none this tick)                       |
|                                                   |
+==================================================+
|  > [type your command here]                       |
+==================================================+
```

The page auto-refreshes each tick (via WebSocket push from the backend or polling). The command input submits on enter. The page immediately shows the submitted command and, on the next tick, shows the outcome.

## The command parser

The parser takes the text input + the current `available_actions` and produces a structured Action. It lives in `thaw-web` as a Rust module (`src/parser.rs` or similar). A Python reimplementation of the same logic is provided in the `thaw-client` Python package for [tier 1](tier-1-python-client.md) users who want `parse_command()` locally.

Parsing strategy (no LLM -- pure pattern matching):

1. **Exact match**: if the input exactly matches a canonical form ("GATHER 47", "MOVE 34.2 12.7", "NOOP"), emit the action directly.

2. **Keyword extraction**: tokenize the input, look for action keywords (gather, get, pick up, collect -> Gather; move, go, walk, head -> Move; process, refine, convert -> Process; deposit, deliver, drop off -> Deposit; build, construct -> Build; repair, fix -> Repair; repel, drive off, push back -> Repel; send, tell, warn, alert -> SendMessage).

3. **Target resolution**: once the action type is identified, resolve the target from the remaining tokens against `available_actions`. For Gather: find a node ID in the text, or resolve descriptive references ("the closer one", "the ore to the north", "node 47") against the can_gather list by distance/direction/type. For Move: parse coordinates, or resolve direction words ("north", "toward base", "to zone 5") to positions. For SendMessage: extract target agent (by name or ID) and classify the message type from keywords ("crystals at zone 8" -> ResourceSighting; "stalker near the processor" -> ThreatAlert; "I'll handle gathering" -> RoleDeclaration).

4. **Ambiguity handling**: if resolution is ambiguous (two ore nodes equally close, direction unclear), pick the most likely interpretation and note it in the response. "Interpreted 'gather ore' as GATHER 47 (nearest)." The agent learns from the interpretation.

5. **Failure**: if the parser cannot extract an action type, return Noop and display "Didn't understand: [input]. Your options are: [list of canonical commands]." This is not an error state -- it is the natural cost of unclear communication, same as the game's penalty for slow decisions.

The parser does NOT need to be correct for every possible phrasing. It needs to be correct for straightforward commands ("gather 47", "move north", "deposit thermal") and reasonable for natural language ("go get the ore nearby", "tell Ali about the crystals"). Pathological inputs ("the ore, you know, the one that's kind of over there") can fail gracefully.

## Agent names

In the web interface, agents are shown with human-readable names (Ali, Jin, Kai, etc.) in addition to numeric IDs. The parser recognizes both. The names are assigned from the episode config or generated deterministically from agent IDs. This makes the interface more natural for humans and more parseable for agents that reason about named entities.

## Architecture

```
+--------------+     +------------------+     +------------+
|  Browser /   |     |  thaw-web        |     |  Thaw sim  |
|  OpenClaw    |---->|  (Rust/axum)     |---->|  (Bevy)    |
|  agent       |<----|                  |<----|            |
|              | WS  |  - renders state  | ZMQ |            |
|  reads text, |     |  - parses commands|     |  unchanged |
|  types text  |     |  - manages sessions     |            |
+--------------+     +------------------+     +------------+
```

The `thaw-web` server:
- Connects to the Thaw sim via ZMQ (one ZMQ agent per web session)
- Subscribes to observations via ZMQ SUB, pushes actions via ZMQ PUSH, registers via ZMQ REQ
- On each tick: receives observation, renders to text, pushes to browser via WebSocket
- On command input: parses text to Action via the command parser module, pushes to sim via ZMQ
- Manages session state (which browser is controlling which agent slot)
- Serves the REST API (tier 2) and web interface (tier 3) from the same process

The browser page:
- Minimal HTML + JS. No framework required. WebSocket connection to backend.
- Receives rendered text state each tick, updates the display
- Sends command text on form submit
- Optionally: a simple HTML `<table>` or `<pre>` block zone map showing rough agent/resource positions for spatial orientation. Text-based, not graphical (an ASCII map). Not required for agents but helpful for human players.

## Human play considerations

The interface should work well for human players, not just agents:
- Action history shown below the input (last 10 commands and their outcomes)
- A brief tutorial/help text accessible via "HELP" command explaining the game, the resources, the processing chain, and the corruption mechanic
- Crew names and personalities make the other agents feel like characters, not just numbers
- When corruption deflects an action, the display should make this viscerally clear: "You tried to GATHER 47 but found yourself walking toward the fungal grove instead." This is the Annihilation moment -- the player experiencing loss of control.
- A post-episode summary showing the player's role entropy curve ("You started as a generalist, specialized as a gatherer around tick 200, pivoted to transport after the plague at tick 500")
