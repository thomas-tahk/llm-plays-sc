# ADR-0003 — LLM role: strategic adapter, two-tier (Haiku heartbeat + Sonnet inflection)

Status: Accepted
Date: 2026-05-15

## Context

Brood War runs at ~24 frames per second. LLM API latency is measured in hundreds of ms to seconds. An LLM cannot live in the per-frame decision loop. We considered four positions for the LLM:

1. Pre-game strategist only.
2. Strategic adapter (periodic + event-driven during play).
3. Strategist + tactician (engagement-level decisions too).
4. LLM as orchestrator, script as library.

User goal: as close to real-time as cheap budget allows, with LLM decisions visible in the dev log. Pre-game-only would hide the LLM during gameplay. Tactician-level and orchestrator add latency-bound failure modes the project doesn't need on day one.

## Decision

- LLM is a **strategic adapter** running on a background thread, decoupled by the IPC queue from the bot's per-frame loop.
- **Two-tier model selection:**
  - **Heartbeat tick** — every 30s wall-clock — **Haiku 4.5**. Cheap, fast, fine for "anything changed?"
  - **Inflection points** — event-triggered (e.g., `EnemyCombatSpotted`, `SupplyBlocked`, `BaseUnderAttack`, `ExpansionCompleted`) — **Sonnet 4.6**.
- **Opus 4.7** not used by default. Reserved as an escape hatch if Sonnet flops repeatedly on a specific decision type. This ADR records the constraint so we don't drift into casual use.
- Heartbeat gates on **wall-clock**, not game-clock, so OpenBW headless running faster than realtime doesn't multiply API calls.

## Consequences

- LLM latency never blocks a game frame.
- Per-game cost target: soft cap $0.15, hard cap $0.50. Cap breach falls back to scripted strategist for the rest of that game and surfaces a warning.
- Frame-level reflexes (units flee, marines auto-shoot from bunker) stay hand-coded on the bot side. The strategist owns medium-term framing only.
- Decision log is the project's primary dev-log artifact. Every API call records prompt, response, rationale, latency, and outcome.
- A scripted strategist service (same protocol, hardcoded rules) provides a baseline for A/B comparison from Phase 2 onward.
