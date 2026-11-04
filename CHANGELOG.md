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
- ADR-0006: Windows-first spike target, Linux as cross-platform validation; macOS arm64 dropped from the Phase 0 critical path.
- Windows spike runbook: `docs/setup/windows-spike-runbook.md`.
- Resolved the Windows engine stack: StarCraft 1.16.1 + BWAPI 4.4.0 + JBWAPI 2.2.0; Remastered unsupported, so the spike uses a standalone 1.16.1 build.

#### Pending
- JBWAPI hello-world spike (Windows first, then Linux — see ADR-0006).
- ADR for Java vs Kotlin (defer to spike close).
- Decision on CI matrix timing.
