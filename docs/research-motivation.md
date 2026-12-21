# Research Motivation

## Why Thaw exists

Most multi-agent benchmarks assume agents have effectively unlimited decision time. The environment pauses, agents deliberate, and only then does the world advance. That assumption removes an important class of failures by construction: timing failures, stale-observation errors, and attention allocation collapse.

Thaw is built around the opposite assumption. The simulation clock need not pause. Subsystems drain, routes fail, fauna move, and corruption accumulates whether or not an agent has produced a new action. This makes latency part of the benchmark rather than an implementation detail.

Note (2026-09-28): the clock mode is a setting. The world can wait for every decision (paused), charge a fixed number of ticks per command, charge each controller its measured inference time, or charge delays sampled from a recorded pool; the simulator can also run in real time, and the standard adapters step it in lockstep. The paused clock is the latency-free reference condition, not the world's only clock. See `docs/reboot/agents.md` section 2.

## What the benchmark is meant to measure

Thaw is designed to stress three coupled capabilities:

- **Continuous-time coordination**: agents must act fast enough to sustain a multi-stage resource pipeline while the world keeps moving.
- **Forced specialization**: three subsystem drains and asymmetric resource risks push teams toward role division rather than generic round-robin behavior.
- **Trust inference under corruption**: the most valuable late-game resource sits in the most dangerous territory, where teammates can become behaviorally unreliable without an explicit alarm.

These pressures are intentionally entangled. The same late-game conditions that demand more coordination also make teammates harder to trust and observations more stale.

## Why the setting matters

The thaw front provides a built-in curriculum inside a single episode. Early-game play is mostly about resource access and throughput establishment. Mid-game play adds logistical strain and disaster recovery. Late-game play adds scarcity, corruption exposure, and risk-sensitive reallocations. Researchers do not need separate tasks for each phase of difficulty; the environment transitions through them naturally.

## Architectural implication

Thaw is a poor fit for agent designs that treat all decisions as equally deliberative. In practice, the benchmark rewards systems that can keep routine control loops cheap while reserving slower reasoning for shocks, replanning, and trust judgments. That claim is architectural rather than benchmark-marketing language: when inference is slow, the benchmark converts that slowness directly into lost throughput and missed recovery windows.

## Current evidence

The ICLR 2027 paper measures one slice of the first pressure: a single LLM controller on certified supply-chain conditions, with and without the cost of inference time. Its per-episode results are published in the [results dataset](https://github.com/jeffreykentjr/thaw/releases/tag/data-arxiv-v1). The runners also offer a stopped clock, which serves as the reference condition.

The reboot (`docs/reboot/MANIFESTO.md`) brings back the mechanics behind the other two pressures, one certified mechanic at a time. The platform built around the world since then, including interfaces, generators and datasets, is in `docs/reboot/platform_roadmap.md`, which also records how the arXiv platform paper describes it. This file stays conceptual so it does not drift every time a new run finishes.
