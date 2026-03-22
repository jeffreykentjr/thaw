# Thaw: Public Platform Roadmap

Future work -- after the core sim ships (all 14 phases complete).

This document set describes a follow-on effort to make the Thaw benchmark accessible beyond its primary use as a NeurIPS competition benchmark. It is not part of the current build. It depends on the core sim being complete.

## Contents

- [Background](background.md) -- what Thaw is, why a public platform, what we are not doing
- [Architecture](architecture.md) -- thaw-web, thaw-protocol, tick rate scaling, three interface tiers
- [Tier 1: Python client library](tier-1-python-client.md) -- `thaw-client` package for MARL researchers
- [Tier 2: REST API](tier-2-rest-api.md) -- JSON over HTTP for LLM agent builders
- [Tier 3: Web text interface](tier-3-web-interface.md) -- browser-based play for autonomous agents and humans
- [Hosted instance](hosted-instance.md) -- infrastructure, scheduling, leaderboard, moderation
- [Staging](staging.md) -- implementation stages
- [Technical decisions](technical-decisions.md) -- rationale for major design choices
- [Open questions](open-questions.md) -- decisions to make before implementation

## Audiences

**Autonomous agent frameworks** (OpenClaw, Manus, Devin, Claude computer use, etc.) -- agents that interact with software through web interfaces, reading rendered text and typing responses. These agents cannot install client libraries or speak ZMQ. They need a web page to look at and a text box to type into.

**LLM agent researchers** who want to test coordination hypotheses but do not want to learn the typed schema. They want to pip install something, point it at Thaw, and start getting results. They'll write a prompt, call an LLM API, and parse the response into actions.

**Humans** who want to play. Once you have a web interface for autonomous agents, humans can use it too. A human playing Thaw and experiencing the corruption mechanic firsthand -- "why did my character go to the wrong node? I typed GATHER 47..." -- is the most visceral demonstration of what the benchmark tests. Human play should be explicitly supported, not accidental.
