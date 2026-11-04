# Architecture Decision Records

One file per significant choice. Append-only — supersede rather than edit.

| # | Title | Status | Date |
|---|---|---|---|
| [0001](0001-engine-openbw-with-bwapi-fallback.md) | Engine: OpenBW everywhere, vanilla BWAPI on Windows as fallback | Accepted | 2026-05-15 |
| [0002](0002-stack-jbwapi-bot-python-strategist-ipc.md) | Stack: JBWAPI bot + Python strategist service + JSON-over-socket IPC | Accepted | 2026-05-15 |
| [0003](0003-llm-role-strategic-adapter.md) | LLM role: strategic adapter, two-tier (Haiku heartbeat + Sonnet inflection) | Accepted | 2026-05-15 |
| [0004](0004-closed-decision-vocabulary.md) | Decision interface: closed action vocabulary, structured JSON, rationale field | Accepted | 2026-05-15 |
| [0005](0005-milestone-shape-dev-log.md) | Milestone shape: phased dev-log; v1 = Phases 0–4 | Accepted | 2026-05-15 |
| [0006](0006-windows-first-spike-target.md) | Spike target: Windows first, Linux as cross-platform validation | Accepted | 2026-06-09 |

## Format

```
# ADR-NNNN — Short imperative title

Status: Proposed | Accepted | Deprecated | Superseded by ADR-XXXX
Date: YYYY-MM-DD

## Context

What's the situation that forced a choice?

## Decision

What did we decide?

## Consequences

What does this make easier, harder, more expensive, or impossible?
```
