# ADR-0004 — Decision interface: closed action vocabulary, structured JSON, rationale field

Status: Accepted
Date: 2026-05-15

## Context

Prior LLM-RTS work converges on the same finding: exposing a raw action space to the LLM produces hallucinations and weak performance (LLM-PySC2). Projects that constrain the LLM to a closed macro/strategic vocabulary perform meaningfully better (TextStarCraft II, SwarmBrain, MASMP, Adaptive Command).

Our project additionally wants:
- LLM decisions to be grep-able and analyzable post-game.
- The same interface to serve both the LLM strategist and the scripted baseline.
- Phase 8 (RL) to be cheap — the action space should already exist.

## Decision

- The strategist emits `DecisionBundle` messages containing 1–5 typed decisions from a **closed vocabulary** plus one free-form `rationale` string.
- Vocabulary categories: posture, build, composition, workers, army, expansion, meta. Specific actions listed in the design doc, Section 4.
- **Posture-level** entries (defensive / aggressive / teching / greedy_econ / all_in) are deliberately coarser than verb-level entries in most prior LLM-RTS work. This is one of our differentiators.
- Schema validated by **Pydantic** on the strategist side and by an equivalent validator on the bot side. Both validators reference the same versioned schema in `docs/protocol/`.
- Free-form text is allowed *only* in the `rationale` field. Free-form commands are not.

## Consequences

- The LLM cannot emit a syntactically invalid command. It can be wrong about strategy, never about syntax.
- Operational managers own translation of intent to BWAPI commands. Unit micro stays hand-coded and deterministic.
- Decision logs become trivially queryable: "all games where the LLM emitted `PullWorkers` with count > 6" is one line of jq.
- The vocabulary doubles as an RL action space. Phase 8 lands cheaply.
- Adding a new action type is a protocol-version bump (both sides validate; old bot + new strategist degrade gracefully by dropping unknown actions).
