# BWAPI / OpenBW / Python ecosystem — feasibility report

Date: 2026-05-13
Purpose: decide whether a Python-driven Brood War bot is viable across macOS / Linux / Windows.

## TL;DR

- **No actively maintained Python BWAPI binding exists.** Every candidate is dormant or archived.
- **OpenBW is alive but slow-moving.** Last commit Jan 2025. BWAPI compatibility fork last active 2020.
- **JBWAPI / BWAPI4J is the actively maintained cross-platform path.** This drove the rev-2 stack choice (ADR-0002).
- **No Python BWEM port** for map analysis. JVM stack inherits BWEM via BWAPI4J.
- **No active Python bots on SSCAIT/BASIL.** Production-grade bots are C++ or Java.

## 1. Python BWAPI bindings

| Binding | Last commit | OpenBW? | Verdict |
|---|---|---|---|
| [pybrood](https://github.com/neumond/pybrood) | Feb 2018 | No (Win7-32 + vanilla BWAPI only) | Dormant |
| [PyBW](https://github.com/crass/PyBW) | Pre-2015 | No | Dead |
| [TorchCraft](https://github.com/TorchCraft/TorchCraft) | Archived Jul 2022 | Yes (documented path) | Archived; ZMQ client/server design; viable to fork |
| [TorchCraftAI](https://github.com/TorchCraft/TorchCraftAI) | Archived Jul 2022 | Built on TorchCraft | Archived |
| [bwapi-c](https://github.com/RnDome/bwapi-c) | Activity unclear | Partial (`libBWAPIC.so` for Linux/OpenBW; client component unsupported on OpenBW) | C bindings only; would require writing the Python ctypes layer ourselves |

No newer entrants surfaced in GitHub topic search, BWAPI topic page, or the Awesome-Broodwar-Resources list.

## 2. OpenBW

- [`OpenBW/openbw`](https://github.com/OpenBW/openbw) — most recent commit Jan 6, 2025 (`tscmoo`, desync/build_queue fixes). Not archived.
- [`OpenBW/bwapi`](https://github.com/OpenBW/bwapi) — most recent commit Jun 11, 2020. This is the BWAPI compatibility layer to link against.
- No pre-built binaries advertised. Dockerized IDE (`OpenBW/OpenBW_IDE`) bundles toolchain.
- **Apple Silicon native build status: unverified.** Older issues note GCC 7.2+ has had linker problems. No 2024–26 confirmations.
- **Headless mode supported by design.** SDL2 is optional.
- **BW Remastered MPQ compatibility: unverified** in primary sources. Historically targets 1.16.1.

## 3. Map analysis (BWEM)

- Original BWEM is C++ on top of BWAPI. **No Python-native port exists.**
- Ports in other ecosystems: BWEM.NET (NuGet), BWEM-community (C++), and BWEM bundled in BWAPI4J (Java).
- A Python project would need C++ FFI, reimplementation, or offline preprocessing.

## 4. What active competitive bots use

- **SSCAIT rules** explicitly accept C++ and Java only, on 32-bit Windows 7.
- **BASIL ladder** (auto-mirrors SSCAIT) runs vanilla BW 1.16.1 under Wine in Docker via [`basil-ladder/sc-docker`](https://github.com/basil-ladder/sc-docker). Python content there is launcher/orchestration, not bot bindings.
- **No active Python bots on SSCAIT or BASIL in 2025–2026.**

## Implications captured in ADRs

- ADR-0001 chooses OpenBW as default engine, vanilla BWAPI on Windows as fallback.
- ADR-0002 abandons "Python everywhere" for JBWAPI-bot + Python-strategist IPC.
- Phase 0 spike (R-spike) transitively tests OpenBW on Apple Silicon by trying JBWAPI hello-world there.

## Caveats (verbatim from research agent)

- Exact pushed-at dates for some repos had to be read from commit-list pages; in a couple of cases the page didn't render a date.
- Apple Silicon native OpenBW support and BW Remastered MPQ compatibility are both unverified.
- No primary source confirms or denies that OpenBW/bwapi `develop-openbw` builds cleanly under modern Clang on macOS 14/15.
