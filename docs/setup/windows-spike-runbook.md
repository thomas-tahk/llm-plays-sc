# Windows spike runbook — Phase 0 JBWAPI hello-world

**Goal of this session:** prove the engine runs under our control on Windows 11.
Concretely — get **a worker mining or a building constructing** from code we
wrote, through JBWAPI. Pass/fail is the deliverable; the code is throwaway.

**Time box:** one session. If you blow through it stuck on the same wall, stop
and write down *why* — that failure is a legitimate Phase 0 result and feeds the
fallback decision (ADR-0001/0005).

**Why Windows first:** it uses vanilla BWAPI + a real StarCraft client — the
oldest, most-documented path in the ecosystem — and avoids the unverified
OpenBW-on-Apple-Silicon question entirely (ADR-0006). Linux/OpenBW comes after.

---

## The resolved version stack (this was the open question — now closed)

| Piece | Version | Source |
|---|---|---|
| StarCraft | **1.16.1 ONLY** — Remastered is **not** supported by BWAPI | community 1.16.1 build (below) |
| BWAPI (native injector) | **4.4.0** (latest JBWAPI supports) | `github.com/bwapi/bwapi/releases` |
| JBWAPI (Java client lib) | **2.2.0** | JitPack: `com.github.JavaBWAPI:JBWAPI:2.2.0` |
| JDK | **17 (Temurin)** recommended; Java 8 is the tutorial baseline | adoptium.net |
| VC++ Redistributable | **2017** (x86) | Microsoft — required by BWAPI |

**The headline finding:** BWAPI attaches to **StarCraft 1.16.1**, a specific old
patch level. The free Battle.net download is **Remastered (1.18+)**, which BWAPI
does **not** support yet. So for this spike you **do not need the Battle.net /
Remastered download at all** — you install a standalone 1.16.1 build. (1.16.1 can
coexist with Remastered if you happen to have both; they don't conflict.)

> Sourcing note: Brood War is a free Blizzard download since 2017. The academic
> StarCraft-AI community (AIIDE/SSCAIT) distributes a ready-to-run **1.16.1**
> build that the entire bot ecosystem uses — that's the standard path below. The
> MPQ data files still must **never** be committed to this repo (`.gitignore`
> blocks them); the non-redistribution rule is about *our repo*, not your disk.

---

## Step 0 — Prerequisites

- [ ] Windows 11 laptop, admin rights.
- [ ] **JDK 17 (Adoptium Temurin)** installed — `java -version` / `javac -version`
      both print 17. (Java 8 is the tutorial's baseline; JBWAPI 2.2.0 runs on 17.
      If you hit a weird JVM error later, a very new JDK is a suspect — falling
      back to Temurin 17 or 8 is the fix.)
- [ ] **Git** installed.
- [ ] **Microsoft Visual C++ 2017 Redistributable (x86)** installed — BWAPI is a
      32-bit native DLL and needs the **x86** redist, not just x64.
- [ ] A JVM build tool — **Gradle** (recommended; matches Phase 1's likely
      choice). IntelliJ Community bundles one.

**Gate 0:** `java -version` prints 17, and the VC++ 2017 **x86** redist is
installed. Both are silent-failure traps if missing — confirm them now.

---

## Step 1 — Install StarCraft 1.16.1

- [ ] Download a 1.16.1 build (either mirror):
  - David Churchill (Memorial Univ. of Newfoundland, runs the AIIDE SC-AI comp):
    `http://www.cs.mun.ca/~dchurchill/starcraftaicomp/files/Starcraft_1161.zip`
  - ICCup mirror: `http://files.theabyss.ru/sc/starcraft.zip`
- [ ] Unzip to **`C:\starcraft\`** (the tutorial's canonical path — bwapi.ini and
      Chaoslauncher configs assume it; deviating means editing more paths).
- [ ] Launch `StarCraft.exe` once by hand. In **Help → About**, confirm it reads
      **1.16.1**. The MPQ data files (`StarDat.mpq`, `BrooDat.mpq`, `patch_rt.mpq`)
      live in this folder.

**Gate 1:** StarCraft launches standalone and **About says 1.16.1**. If it's any
other version, BWAPI won't attach — stop and fix the version before going on.

---

## Step 2 — Install BWAPI 4.4.0 + Chaoslauncher

- [ ] Download the **BWAPI 4.4.0** installer from
      `github.com/bwapi/bwapi/releases` and run it. It installs the BWAPI runtime
      and bundles **Chaoslauncher** (the injector that hooks StarCraft).
- [ ] Confirm `C:\starcraft\bwapi-data\` now exists (created by the installer or
      on first injected run).
- [ ] Open **Chaoslauncher** (run as admin). In the injection list, enable:
  - ✅ **BWAPI 4.X.Y Injector [RELEASE]**
  - ✅ **W-MODE 1.02** (windowed mode — far easier to watch than fullscreen)
  - (optional) APMAlert
- [ ] Settings → uncheck **"Warn about missing admin privileges"**.

**Gate 2:** Chaoslauncher lists the BWAPI 4.x injector and launches StarCraft
without error. (The native side is now proven independent of any Java code.)

---

## Step 3 — Configure auto-start (`bwapi.ini`)

Edit **`C:\starcraft\bwapi-data\bwapi.ini`** so a game starts itself instead of
you clicking through menus every run:

```ini
[auto_menu]
auto_menu = SINGLE_PLAYER
map = maps/BroodWar/(2)Astral Balance.scm   ; any installed melee map
game_type = MELEE
race = Terran
enemy_race = Random
```

Use a map that actually exists under `C:\starcraft\maps\`. Pick a small 2-player
melee map.

**Gate 3:** launching via Chaoslauncher drops you straight into a Terran game on
that map, no manual menu clicks.

---

## Step 4 — Run JBWAPI's example bot UNMODIFIED first

Before writing your own code, prove the **Java ↔ BWAPI** bridge with stock code.

- [ ] New Gradle project. Add JBWAPI 2.2.0 (it's on **JitPack**, not Maven
      Central):

  ```gradle
  repositories {
      mavenCentral()
      maven { url 'https://jitpack.io' }
  }
  dependencies {
      implementation 'com.github.JavaBWAPI:JBWAPI:2.2.0'
  }
  ```

- [ ] Drop in the JBWAPI example bot from the repo README
      (`github.com/JavaBWAPI/JBWAPI`) — a `BWClient` with a `DefaultBWListener`.
- [ ] Start order each run: **Chaoslauncher (injector on) → then run your Java
      `main`**. The Java client connects to the injected game over shared memory.

**Gate 4:** the **unmodified** example bot connects and the game runs under it.
This isolates "environment wrong" from "my code wrong" — do not skip it.

---

## Step 5 — Write the hello-world

Throwaway. Smallest thing that proves *our* control. In `onStart`/`onFrame`:

- [ ] Find one of your workers (SCV) and either:
  - issue **gather** on the nearest mineral patch, **or**
  - issue **build** for one Supply Depot on buildable terrain near the base.
- [ ] Make it unambiguous it's *your* code acting — e.g. do it on a specific
      frame, or an action the built-in AI wouldn't take that early.

One file. No managers, no IPC, none of the layered architecture — that's Phase 1.

**Gate 5 (the spike gate):** a worker mines **or** a building constructs under
your command, observably. ✅ → Phase 0 Windows half is cleared.

---

## Step 6 — Record the result

The dev-log artifact Phase 0 owes, pass or fail:

- [ ] `CHANGELOG.md`: note the spike outcome under Phase 0.
- [ ] **Passed** → promote the exact working steps/versions/gotchas into a real
      `docs/setup/windows.md`. This runbook becomes that page.
- [ ] **Failed** → write down where it broke and why → triggers the fallback
      decision (TorchCraft revival / C++-bot fork / sc-docker), made *then*.
- [ ] Hold the **Java-vs-Kotlin** ADR until after both OSes (R-lang, Phase 0
      close) — don't decide it off one session unless you formed a real opinion.

---

## After Windows: the Linux leg

Phase 0's gate is **two** OSes (ADR-0005). Once Windows passes, the second leg is
the converted desktop running **JBWAPI over OpenBW** on Linux — that's where
OpenBW actually gets validated. Separate session, separate (future) runbook.
Converting the desktop to Linux is prep and does **not** block the Windows spike.

---

## Quick reference — the gates

| Gate | Pass condition |
|---|---|
| 0 | JDK 17 works **and** VC++ 2017 **x86** redist installed |
| 1 | StarCraft launches standalone, About says **1.16.1** |
| 2 | Chaoslauncher's BWAPI 4.x injector launches the game cleanly |
| 3 | `bwapi.ini` auto-starts a Terran melee game, no menu clicks |
| 4 | JBWAPI **stock example** bot connects and runs |
| 5 | **A worker mines or a building builds, under your code** ← the spike |
| 6 | Outcome recorded in CHANGELOG (pass *or* fail) |

---

## Sources (verified 2026-06-09)

- JBWAPI Setup tutorial — `github.com/JavaBWAPI/Java-BWAPI-Tutorial/wiki/Setup`
- BWAPI official site / requirements — `bwapi.github.io`
- BWAPI releases (4.4.0) — `github.com/bwapi/bwapi/releases`
- JBWAPI 2.2.0 (JitPack) — `github.com/JavaBWAPI/JBWAPI`
