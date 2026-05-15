# ADR-0005 — Milestone shape: phased dev-log; v1 = Phases 0–4

Status: Accepted
Date: 2026-05-15

## Context

Project goals are personal exploration + dev-log content. Not competition, not research. The user wants progress they can record/stream, not a polished tournament submission. Each phase should produce a concrete recordable artifact.

## Decision

v1 commits to **Phases 0 through 4**. Each phase is a gate, not an estimate — we don't advance until the gate criteria pass.

- **Phase 0** — Investigation + JBWAPI hello-world spike. Output: research notes, ADRs, working hello-world.
- **Phase 1** — Hello-world plumbing including the IPC handshake. Output: worker mines, building constructs, strategist service exchanges a no-op handshake.
- **Phase 2** — Minimum playable Terran bot vs. built-in CPU. Output: game completes without crashes on one map.
- **Phase 3** — LLM strategist injected. Output: recording where LLM decisions visibly change bot behavior across multiple games.
- **Phase 4** — Post-hoc visibility. Output: readable LLM-decision timeline; side-by-side LLM-vs-scripted opening.

**Future phases named but not scheduled:** other races (5), map portfolio (6), bot vs bot (7), reinforcement learning (8). v1 architecture must accommodate them additively but does not implement them.

**Explicitly excluded forever:** live stream overlay, TTS narration.

## Consequences

- The phase boundary is the unit of project rhythm. Each phase produces something demoable.
- Failure to clear a gate triggers a pivot decision, not a force-push. Phase 0's gate ("JBWAPI hello-world on two OSes") may force a fallback to TorchCraft revival, C++-bot fork, or sc-docker — the spike's job is to surface why and what's next.
- Phase 3's LLM cost ceiling and Phase 4's post-hoc tooling impose specific design constraints on earlier phases (logging schema, scripted-strategist parity).
- Adding a v2 milestone (Phases 5–8 or beyond) requires a new ADR.
