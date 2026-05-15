# ADR-0001 — Use OpenBW as the engine, vanilla BWAPI on Windows as fallback

Status: Accepted
Date: 2026-05-15

## Context

The project must run on macOS, Linux, and Windows. Vanilla BWAPI is Windows-only; it depends on injecting into a Windows StarCraft.exe. OpenBW is an open-source reimplementation of the Brood War engine that builds on macOS, Linux, and Windows and ships a BWAPI-compatible fork.

Phase 0 research confirmed:
- OpenBW (`github.com/OpenBW/openbw`) is alive but slow — last commit Jan 2025.
- OpenBW's BWAPI fork (`github.com/OpenBW/bwapi`) hasn't seen real activity since 2020.
- Apple Silicon native build status is unverified.

## Decision

- Default engine on macOS and Linux: **OpenBW**.
- On Windows: contributors may use either OpenBW or vanilla BWAPI + StarCraft. Both work behind the same JBWAPI surface.
- The bot's engine adapter exposes only JBWAPI-level abstractions; the choice of underlying engine is not visible above the adapter.

## Consequences

- Cross-platform development is possible from a single codebase. (Win.)
- We inherit OpenBW's maintenance state — bugs we hit may not have upstream owners. Janky workarounds are an acceptable iteration zero (see Design Disposition).
- Apple Silicon support is unverified at the time of this ADR. The Phase 0 spike transitively tests it. If OpenBW doesn't build cleanly on arm64, fallback options are TorchCraft revival, C++-bot fork, or sc-docker (Wine in Docker).
- Brood War Remastered MPQ compatibility is unverified. Tested incidentally by the spike.
- We don't run on SSCAIT/BASIL infrastructure (they expect vanilla BW under Wine in Docker). This is consistent with non-goal: not entering tournaments.
