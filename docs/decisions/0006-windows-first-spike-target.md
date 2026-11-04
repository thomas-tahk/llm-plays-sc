# ADR-0006 — Spike target: Windows first, Linux as cross-platform validation

Status: Accepted
Date: 2026-06-09
Refines: ADR-0001 (engine), ADR-0005 (Phase 0 milestone). Does not supersede either.

## Context

ADR-0005 and the design doc framed the Phase 0 spike as "JBWAPI hello-world on
**macOS arm64** + one other OS." macOS-on-arm64 is also the project's single
biggest unknown: on non-Windows, JBWAPI links to native BWAPI built from
OpenBW's BWAPI fork, which has been dormant since 2020 and whose Apple Silicon
build status is unverified (R-spike, R-OpenBW).

Available hardware is now known:
- A Windows 11 laptop.
- An old desktop that can be converted to Linux for testing.
- No reason to use macOS as a primary game/runtime host.

ADR-0001 already established that on Windows the bot can run against **vanilla
BWAPI + a real StarCraft client** — the original, most-documented, most-tested
path in the BWAPI ecosystem — behind the same JBWAPI surface used everywhere
else. That path does not depend on OpenBW at all.

## Decision

- **Primary Phase 0 spike target: Windows 11**, using JBWAPI over vanilla BWAPI
  + StarCraft. This is the lowest-risk path to clearing the Phase 0 gate.
- **Second target: Linux** (the converted desktop), using JBWAPI over OpenBW.
  This is where OpenBW gets validated and where the cross-platform claim is
  proven.
- **macOS arm64 is dropped as a required Phase 0 target.** It may be revisited
  later but is not on the v1 critical path. The R-spike Apple-Silicon risk is
  thereby deferred, not resolved.
- The Phase 0 gate from ADR-0005 ("hello-world runs on two OSes") is unchanged;
  the two OSes are now **Windows and Linux**.

## Consequences

- The scariest unknown in the project (OpenBW on Apple Silicon) is off the
  critical path. Phase 0 starts on the most battle-tested configuration.
- OpenBW is still exercised — on Linux — so the cross-platform architecture
  claim is still tested before v1 closes, just not on macOS.
- Windows-first introduced one reconciliation, now **resolved** (2026-06-09): the
  stack is **StarCraft 1.16.1 + BWAPI 4.4.0 + JBWAPI 2.2.0**. Remastered is *not*
  supported by BWAPI, so the spike uses a standalone 1.16.1 build (the standard
  AIIDE/SSCAIT community build) and does **not** need the Battle.net/Remastered
  download. Full setup in `docs/setup/windows-spike-runbook.md`.
- If the Windows spike fails, the fallback list from ADR-0001/0005 still
  applies (TorchCraft revival, C++-bot fork, sc-docker), decided then.
- The ADR-0005 Phase 0 output "research notes + ADRs + working hello-world"
  is unchanged.
