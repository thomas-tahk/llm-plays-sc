# Changelog

All notable changes to this project will be documented here.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Phase 0 — Investigation & feasibility spike (in progress)

#### Added
- Initial repository scaffold.
- Canonical design doc: `docs/superpowers/specs/2026-05-15-llm-broodwar-strategist-design.md`.
- ADRs 0001–0005 capturing engine, stack, LLM role, decision interface, and milestone shape.
- Wire-protocol v0 sketch: `docs/protocol/v0.md`.
- Phase 0 research notes (BWAPI/OpenBW ecosystem; LLM-RTS prior art).
- README, LICENSE (MIT), CLAUDE.md, `.gitignore`.

#### Pending
- JBWAPI hello-world spike (macOS arm64 + one other OS).
- ADR for Java vs Kotlin (defer to spike close).
- Decision on CI matrix timing.

### Phase 1 — Hello-world plumbing (in progress)

#### Added
- Python `strategist` package (`strategist/`) — Pydantic models for the v0 wire
  protocol, length-prefixed JSON frame codec, asyncio client, CLI entry point
  (`python -m strategist`). Iteration-zero policy: reply `KeepCurrentPlan` to
  every Observation. Pytest covers schema round-trip + end-to-end localhost
  loopback against a fake bot.
- Java stub bot (`bot/`) — plain `javac` build, no JSON dependency yet, runs
  as TCP server per protocol, handshakes, sends one canned Observation, prints
  the DecisionBundle, exits. Java is locked in pending the formal Java-vs-Kotlin
  ADR; revisit if Kotlin shows clear advantage during JBWAPI integration.
- `scripts/loopback.sh` — one-command end-to-end smoke test that builds the
  bot, launches both processes, and asserts the handshake + Observation →
  DecisionBundle round-trip succeeds.

#### Pending
- Bot-side schema validation (deferred until JBWAPI integration brings in a
  proper JSON library and POJOs).
- Replace stub bot with a real JBWAPI engine adapter — gated on Phase 0 spike.
- Switch Java build from `javac` to Gradle when JBWAPI deps land.
