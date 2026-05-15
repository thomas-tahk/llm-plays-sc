# ADR-0002 — Stack: JBWAPI bot + Python strategist service + JSON-over-socket IPC

Status: Accepted
Date: 2026-05-15
Supersedes: an earlier "Python everywhere" plan that did not survive Phase 0 research.

## Context

The original recommendation was Python for both the bot and the LLM strategist, talking to OpenBW through a Python BWAPI binding. Phase 0 research showed:

- No actively maintained Python BWAPI binding exists. Every candidate (`pybrood`, `PyBW`, `TorchCraft`, `bwapi-c` + ctypes wrapper) is dormant or archived.
- JBWAPI / BWAPI4J is actively maintained as of 2026, cross-platform via JVM, and used by current open-source bots.
- The Anthropic SDK is canonical in Python (prompt caching, latest features first).

The architecture already drew a clean Strategist↔Strategic-State boundary. Crossing that boundary as IPC (JSON over local socket) instead of an in-process call adds little complexity and lets us use the right language on each side.

## Decision

- **Bot:** Java or Kotlin on JBWAPI (language choice deferred to a small ADR at Phase 0 close).
- **Strategist:** Python service using the Anthropic SDK.
- **IPC:** JSON over local socket. Schema versioned under `docs/protocol/`. Two message types: `Observation` (bot → strategist) and `DecisionBundle` (strategist → bot).
- Bot side has no LLM dependencies, no API keys, no internet calls.
- Strategist service is the only component that touches the outside world.

## Consequences

- Two languages instead of one. Each side carries its own build system and tests.
- Cross-platform is solved by JVM on the bot side (one binding works on all three OSes) plus pure Python on the strategist side.
- The wire protocol becomes a first-class contract that needs versioning. Acceptable cost for the language separation.
- Scripted strategist exists as a peer service speaking the same protocol — A/B between LLM and scripted is a CLI flag.
- The Phase 0 spike transitively tests OpenBW on Apple Silicon (JBWAPI on non-Windows links to native BWAPI built from OpenBW's fork). If JBWAPI fails on arm64, we pivot — see ADR-0001's fallback list.
