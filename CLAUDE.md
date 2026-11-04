# CLAUDE.md — project guidance for llm-plays-sc

## What this project is

An LLM acts as **strategist** over a hand-coded execution layer to play StarCraft: Brood War. Bot in Java/Kotlin (JBWAPI), strategist in Python (Anthropic SDK), JSON-over-socket IPC between them.

**Status:** Draft design only. No bot code yet. Phase 0 = JBWAPI hello-world spike on Windows first, then Linux (ADR-0006).

## Read first

1. `docs/superpowers/specs/2026-05-15-llm-broodwar-strategist-design.md` — the canonical design. Architecture, phasing, LLM design, risks.
2. `docs/decisions/` — ADRs 0001–0005 lock in engine, stack, LLM role, decision vocabulary, milestone shape.
3. `docs/research/` — Phase 0 research notes that justify the stack choice.

## Design disposition (important)

**Architecture is firm. Stack is loose.** The layered split (strategist / strategic state / operational managers / engine adapter), the closed `Decision` vocabulary, the structured digest, and the IPC boundary all stand regardless of which language/engine we land on. The specific tech filling each box is the *current best guess*, not a contract.

A clunky-but-working first cut is a legitimate iteration zero — the goal is to improve from there through iteration and time, not to settle for clunky. Don't optimize prematurely against problems we haven't met yet.

## Conventions

- **No silent decisions.** Any PR that locks in or reverses a strategic choice adds or supersedes an ADR. Any PR that changes the bot↔strategist wire format bumps the protocol version. Any PR that changes behavior touches `CHANGELOG.md`.
- **Bot side never calls the LLM.** Strategist service is the only thing that touches the outside world. Bot has no API keys, no network calls.
- **LLM never issues raw commands.** It emits closed-vocabulary `Decision` JSON. Operational managers translate intent → BWAPI commands.
- **Bot side has no LLM dependencies.** Don't import the Anthropic SDK into the bot project.

## Non-goals

- Not a competitive SSCAIT entry. SSCAIT requires C++/Java DLLs on Win7. Out of scope.
- Not trying to beat hand-coded strategic logic at strength of play. LLM may be worse; that's information.
- No live stream overlay. No TTS. Post-hoc replay annotation only.

## Phase 0 next steps

The single open spike is **JBWAPI hello-world on Windows first, then Linux** (ADR-0006). Goal: a worker mines and a building constructs under our control. Time-boxed to one session per OS. First resolution item inside the spike is StarCraft client/version compatibility (classic BWAPI vs. Remastered). Runbook: `docs/setup/windows-spike-runbook.md`. Fallbacks (TorchCraft revival, C++-bot fork, sc-docker) only if JBWAPI fails. See ADR-0001, ADR-0002, ADR-0006, and Section 5 of the design doc.

## Working with the user

- Discuss tech stack/approach before scaffolding or installing anything new.
- Flag scope creep, vague criteria, and hidden assumptions before code lands.
- For exploratory decisions, a clunky working solution is fine as iteration zero — propose simplest workable first cut and frame it as such.

## Game files

StarCraft: Brood War MPQs are required at runtime but **must never be committed**. `.gitignore` blocks them. Setup path will live in `docs/setup/` once we have a runnable bot.
