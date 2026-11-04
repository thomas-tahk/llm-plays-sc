# Design — LLM Strategist over a hand-coded Brood War bot

**Date:** 2026-05-15
**Status:** Approved (rev 2.1). Phase 0 spike pending.

## 1. Goals, non-goals, documentation

### Goals

- Build a StarCraft: Brood War bot where an LLM acts as **strategist** over a hand-written execution layer.
- Optimize for *learn by doing* and *dev-log content*: every phase produces something concretely demonstrable.
- LLM reasoning is legible — its decisions are first-class outputs.
- **Cross-platform**: macOS, Linux, Windows. Any contributor on any of those three can run and develop the bot.

### Non-goals

- Not a competitive SSCAIT entry. SSCAIT requires C++/Java DLLs on Win7; we don't target that infra.
- Not aiming to *beat* a hand-coded strategic layer at strength of play. The LLM may well be worse; that's information.
- No live stream overlay. No TTS narration. Post-hoc replay annotation only.

### Living documentation

- `docs/decisions/` — one ADR per significant choice.
- `CHANGELOG.md` — Keep-a-Changelog style, grouped by phase.
- `docs/superpowers/specs/` — design docs.
- `docs/protocol/` — versioned bot↔strategist wire format.
- `README.md` — short, points at the above.

**Update rules:** any PR that changes behavior touches `CHANGELOG.md`. Any PR that locks in or reverses a strategic choice adds or supersedes an ADR. Any PR that changes the bot↔strategist wire format bumps the protocol version. No silent decisions.

### Design disposition

**Architecture is firm. Stack is loose.** The layered split, closed `Decision` vocabulary, structured digest, and IPC boundary all stand regardless of which language/engine we land on. The specific tech filling each box is the *current best guess*, not a contract.

A clunky-but-working first cut is a legitimate iteration zero — the goal is to improve from there through iteration and time, not to settle for clunky.

## 2. Phased roadmap

Each phase is a gate, not an estimate. We don't move on until the gate criteria pass.

### Phase 0 — Investigation & feasibility spike

Output: research notes under `docs/research/`, ADRs locking in choices, and a working JBWAPI hello-world.

- Research already complete (committed at scaffold time): BWAPI/OpenBW ecosystem, LLM-RTS prior art.
- **Single spike**: JBWAPI hello-world on two OSes — **Windows first, then Linux** (revised by ADR-0006; macOS arm64 dropped from the critical path). Goal is a worker mining or building constructing under our control. Time-boxed to one session per OS.
- Pick Java vs. Kotlin (small ADR).
- Gate: hello-world runs on two OSes. If it doesn't, pick one fallback (TorchCraft revival, C++-bot fork, sc-docker) — decision made then, not now.

### Phase 1 — Hello-world plumbing

Output: a worker mining + a building constructing, plus a Python strategist service speaking JSON to the bot over a socket (even if messages are no-ops).

- Repo scaffold: Gradle or Maven for the bot, `pyproject.toml` for the strategist service.
- Bot-side: engine adapter wrapping JBWAPI; one worker mining; one structure built; clean exit.
- Strategist-side: minimal Python service that connects, exchanges a no-op handshake, prints incoming digests.
- Bot drives the loop; strategist is passive. No real LLM call yet — placeholder returns `KeepCurrentPlan`.

### Phase 2 — Minimum playable bot

Output: a full game vs. built-in CPU on one map, no crashes.

- One race (Terran).
- Worker management, supply, one canned build order, basic scouting, basic army composition, attack-move.
- Game completes (win or loss) without hangs.
- Scripted strategist (still no LLM) emits the same `Decision` JSON the LLM eventually will. This is the A/B baseline.

### Phase 3 — LLM strategist injected

Output: a recording where the LLM's decisions visibly cause the bot to do different things across multiple games on the same map/matchup.

- Strategist service swaps scripted → LLM client.
- Heartbeat tick (every 30s wall-clock): Haiku 4.5.
- Inflection points (event-triggered): Sonnet 4.6.
- Closed-vocabulary JSON decisions; rationale logged.
- All LLM calls logged with prompt, response, latency. **Decision log is the dev-log primary artifact.**

### Phase 4 — Visibility & polish

Output: a recording you'd actually post (post-hoc).

- Readable timeline of LLM decisions you can scrub.
- Side-by-side: same opening, LLM strategist vs. scripted strategist, what diverged.
- No live overlay, no TTS.

### Future phases (named, not scheduled)

- **Phase 5 — Other races.** Protoss, then Zerg. Race logic stays behind a `Race` interface in v1.
- **Phase 6 — Map portfolio.** Multiple maps + map-aware strategy.
- **Phase 7 — Bot vs bot.** Play against another open-source SSCAIT bot.
- **Phase 8 — Reinforcement learning.** Decision logs are already structured as (digest, action, outcome) tuples — directly usable as training data.

## 3. Architecture

Two processes connected by a JSON socket. Inside each process, a layered architecture.

```
┌────────────── Process: strategist (Python) ────────────────────┐
│  LLM client (Anthropic SDK)                                     │
│   • Heartbeat tick (Haiku 4.5)                                  │
│   • Inflection-point reasoner (Sonnet 4.6)                      │
│  Decision policy / fallback (scripted strategist for tests)     │
└──────────────────────────┬──────────────────────────────────────┘
                           │  JSON-over-localhost-socket
                           │  ↓ Decision{...}   ↑ Observation{digest, events}
                           ▼
┌────────────── Process: bot (Java or Kotlin on JBWAPI) ─────────┐
│  Strategic state (mirror of intent)                             │
│  Operational managers                                           │
│   Production │ Workers │ Scouting │ Army │ Map │ Build          │
│  Engine adapter (JBWAPI)                                        │
└──────────────────────────┬──────────────────────────────────────┘
                           │  JBWAPI / JNI
                           ▼
┌────────────── Engine ───────────────────────────────────────────┐
│  OpenBW             (macOS, Linux, Windows headless)            │
│   – OR –                                                        │
│  vanilla BWAPI + StarCraft   (Windows native, GUI replays)      │
└─────────────────────────────────────────────────────────────────┘
```

### Why this shape

- **JBWAPI is the only actively maintained cross-platform BWAPI binding.** Confirmed by Phase 0 research (no maintained Python binding exists).
- **Python remains the strategist language** because the Anthropic SDK is canonical there (prompt-caching ergonomics, latest features first).
- **IPC is not new complexity.** It's the same Strategist↔Strategic-State boundary we drew on paper, across a process line. The wire format *is* the `Decision` / `Observation` schema.
- **Bot is the only OS-aware code.** Strategist service is pure portable Python.
- **OpenBW dependency on non-Windows is unavoidable.** JBWAPI on macOS/Linux uses native BWAPI built from OpenBW's BWAPI fork. The Phase 0 spike transitively verifies OpenBW on Apple Silicon. Windows users can use vanilla BWAPI + StarCraft.

### Key design rules

- **Strategist never sees raw game state.** It receives a small, stable digest in `Observation` messages.
- **Strategist never issues commands.** It emits `Decision` objects with a fixed vocabulary. Operational managers translate intent → commands.
- **Operational managers never call the LLM.** Real-time path stays deterministic; LLM path is async, decoupled by the socket queue.
- **Scripted strategist exists as a peer service** with the same protocol. A/B is `--strategist=scripted` vs `--strategist=llm`.
- **Bot side stays narrow.** No LLM, no API keys, no internet calls.

### Concurrency model

- Bot per-frame loop runs synchronously against JBWAPI.
- Each frame, bot drains incoming `Decision` messages from the socket and applies them to strategic state. Non-blocking.
- Bot sends `Observation` messages at wall-clock 1Hz baseline and on notable events.
- Strategist runs an asyncio loop reading observations, calling the API, posting decisions back. **LLM latency never blocks a frame.**

### Worked example: Terran vs. early zergling rush

**Setup at T+3:00.** `posture = greedy_econ`, `current_build = 14CC FE`. Strategist idle.

**Flavor A — scout spots lings at T+3:08.** Bot fires `EnemyCombatSpotted(type=Zergling, count=6, eta_seconds=22, enemy_econ_seen=minimal)` and includes it in the next `Observation`. Strategist preempts the heartbeat, calls Sonnet, returns a `DecisionBundle` ~1–2s later:

```json
{
  "decisions": [
    {"action": "SetPosture",     "value": "defensive"},
    {"action": "EmergencyBuild", "what":  "Bunker", "where": "natural_choke"},
    {"action": "PullWorkers",    "count": 4, "role": "militia"},
    {"action": "RallyMarines",   "where": "natural_choke"},
    {"action": "CancelBuild",    "what":  "CommandCenter"}
  ],
  "rationale": "6 lings at 3:08 with no Zerg econ implies all-in 5-pool. 22s
  window enough for bunker + 4 SCV militia; first marine arrives at choke
  as lings do. Cancelling FE buys 400 minerals for the bunker."
}
```

Next frame the bot drains the queue. Operational managers act on intent — *the strategist never picks which SCV or where exactly.*

**Flavor B — lings already at the bunker, no warning.** Hand-coded reflexes carry the load *this frame*: marines auto-shoot from bunker, SCVs flee mineral line, nearest 2 idle SCVs auto-repair. Strategist returns 1–2s later with a heavier pull and backup bunker. Strategist owns medium-term framing; reflexes own the next 30 frames.

**Latency hierarchy.** Frame reflexes (~16ms, bot) → tactical decisions (1–2s, strategist) → strategic re-plans (5–30s, strategist).

### How the LLM gets data

The LLM never sees the game visually. The bot is its eyes; observations travel over the socket.

- **Pull (heartbeat)** — every ~30s wall-clock, strategist takes the most recent `Observation`, sends digest to Haiku.
- **Push (event)** — when the bot emits a notable event (`EnemyCombatSpotted`, `SupplyBlocked`, `BaseUnderAttack`, `ExpansionCompleted`), the next `Observation` carries it and triggers Sonnet immediately.

Not in v1: screenshots (AVA shows this underperforms structured text on SC2); raw game-state JSON (token-heavy, not cacheable).

## 4. LLM design

### Digest schema

Small, stable, text-shaped. Mirrors TextStarCraft II's Chain-of-Summarization. Same field order every call (cache-friendly). Variable portion target ≤1000 tokens, ceiling 1500.

```
identity      — game_time, our_race, enemy_race, map_name
economy       — supply_used/cap, worker_count, minerals, gas
production    — buildings in progress with ETA, unit queue
defense       — bunkers/cannons/sunkens, wall status, choke coverage
army_own      — counts by unit type only (no positions)
army_seen     — enemy units seen by region with last-seen timestamp
position      — current posture, build name, target composition
events_recent — last N events, one line each
```

### Decision vocabulary

Closed action menu. Each decision is typed JSON validated by Pydantic on the strategist side and by the bot's equivalent on the bot side (both contracts versioned).

| Category | Examples |
|---|---|
| Posture | `SetPosture(defensive | aggressive | teching | greedy_econ | all_in)` |
| Build | `StartBuild(Bunker, choke_natural)`, `CancelBuild(CommandCenter)`, `SwitchBuildPlan(1rax_FE → 2rax_pressure)` |
| Composition | `SetTargetComposition(marine:8, medic:2, tank:1)` |
| Workers | `PullWorkers(count=4, role=militia)`, `ReturnWorkers(all)` |
| Army | `RallyArmy(point=natural_choke)`, `AttackMove(target=enemy_main)`, `Hold` |
| Expansion | `Expand(slot=natural)`, `Cancel(Expansion)` |
| Meta | `KeepCurrentPlan`, `RequestReplan(reason="…")` |

Posture-level entries (defensive / aggressive / teching / greedy_econ / all_in) are deliberately coarser than what most prior LLM-RTS work uses (verb-level). This is our actual differentiation, alongside being the first LLM on Brood War.

### Prompt-cache strategy

```
[cached: system]   persona, rules, action-vocabulary schema   ── stable across games
[cached: per-game] game's race, map, opening, posture; history of prior decisions
[cached: rolling]  last N digest snapshots (~3–5)
[NOT cached]       current digest + triggering event
```

Cache TTL is 5 minutes; 30s heartbeat keeps it warm. Expected cache hit rate **>85%** of input tokens after the first call.

### Cost ceilings

| Channel | Model | Frequency | Cost/call (post-cache) | Cost/game |
|---|---|---|---|---|
| Heartbeat | Haiku 4.5 | every 30s (~40 calls) | ~$0.0005 | **~$0.02** |
| Inflection | Sonnet 4.6 | ~5–10 calls | ~$0.01–0.02 | **~$0.10** |

Per-game soft cap **$0.15**, hard cap **$0.50**. Hitting the hard cap falls back to scripted strategist and surfaces a warning. Knob in config.

### Failure handling

| Failure | Detection | Response |
|---|---|---|
| Invalid JSON / schema violation | Pydantic + bot-side validator | Discard, keep last decision, log |
| Action references absent state | Pre-execute validation (bot) | Discard that action only, keep the rest, log |
| API timeout (5s) | asyncio timeout | Drop call, keep last decision, log |
| Socket disconnect | Bot read loop | Bot falls back to embedded scripted policy |
| 3 consecutive LLM failures | Counter | Fall back to scripted for rest of game, surface in post-game summary |

### Model choices

- **Haiku 4.5** for heartbeat — fast, cheap, fine for "anything changed?"
- **Sonnet 4.6** for inflection points — real reasoning matters when posture changes.
- **Opus 4.7** not used by default — escape hatch if Sonnet repeatedly flops. ADR records this so we don't drift into casual use.

## 5. Phase 0 risks

### Resolved

- **R3 — Game files.** Brood War is a free download from Blizzard; MPQs come with the official client. Documented "drop files here" path; no redistribution.
- **R4 — Event detection.** BWAPI's event system exposes everything needed; JBWAPI surfaces the same events.
- **R6 — Prior art.** Surveyed. No public LLM-on-Brood-War exists. Architecture validated by multiple SC2 projects converging on the same pattern.
- **R7 — Headless game speed vs. LLM latency.** Heartbeat gates on wall-clock when LLM is in the loop.
- **R8 — API tail latency.** Absorbed by 5s timeout + keep-last-decision. Latency instrumented from Phase 3.

### Open (Phase 0 must resolve)

- **R-spike — JBWAPI hello-world on macOS arm64 + one other OS.** Transitively depends on OpenBW's BWAPI fork (last active 2020) building on Apple Silicon. Single Phase 0 spike, one-session time box. If it fails, fallback decision made then.
- **R-OpenBW — Brood War Remastered MPQ compatibility.** Resolves incidentally with the spike.
- **R-lang — Java vs Kotlin.** Decided at Phase 0 close. Both work with JBWAPI; doesn't block design.
- **R-proto — Wire-protocol versioning + back-pressure.** Default: bot drops in-flight observations if more than one is pending (strategist only cares about latest).

## 6. Related work

| Project | Game | LLM role | Action interface | Observation |
|---|---|---|---|---|
| TextStarCraft II (Ma et al., NeurIPS 2024) [arXiv 2312.11865](https://arxiv.org/abs/2312.11865) | SC2 Protoss | In-loop, periodic | Closed macro vocab | Structured text + CoS |
| SwarmBrain (Shao et al., 2024) [arXiv 2401.17749](https://arxiv.org/abs/2401.17749) | SC2 Zerg | LLM Overmind + scripted reflex | Closed strategic vocab | Structured |
| LLM-PySC2 (NKAI 2024, NeurIPS 2025) [arXiv 2411.05348](https://arxiv.org/abs/2411.05348) | SC2 benchmark | In-loop; full action space | Raw verb-level (hallucinations reported) | Multimodal + wiki RAG |
| AVA (2025) [arXiv 2503.05383](https://arxiv.org/abs/2503.05383) | SC2 | VLM reads screenshots | Closed | Vision (underperforms text) |
| MASMP (2025) [arXiv 2510.18395](https://arxiv.org/html/2510.18395v1) | SC2 vs Lv7 AI | LLM emulates FSM/BT | State-machine transitions | Structured + memory |
| Adaptive Command (2025) [arXiv 2508.16580](https://arxiv.org/abs/2508.16580) | SC2 co-play | LLM advisor over BT | BT triggers via NL | State + voice |
| HIVE (2024) [arXiv 2412.11761](https://arxiv.org/html/2412.11761v1) | RTS-like | NL commands → BT + waypoint | BT assignment | NL + state |
| Vox Deorum (2025) [arXiv 2512.18564](https://arxiv.org/abs/2512.18564) | Civ V | LLM macro + algorithmic tactics | Closed vocab | Structured |

### Differentiation

1. First public LLM on Brood War (all prior work is SC2/PySC2).
2. Posture-level vocabulary granularity (most prior work is verb-level).
3. Cross-platform JVM-bot + Python-strategist scaffold with versioned IPC.

### Borrow

- TextSC2's Chain-of-Summarization for the digest pattern.
- SwarmBrain's macro/reflex split (we use the same split with IPC in place of in-process layering).

### Don't redo

- Raw-action-space exposure to LLM (LLM-PySC2 reports it fails).
- Screenshot-only input (AVA underperforms structured text).
