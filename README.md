# llm-plays-sc

An LLM acts as **strategist** over a hand-written "traditional AI" execution layer to play **StarCraft: Brood War**. The LLM doesn't see the game — it gets a small, structured digest of state from a hand-coded bot and emits decisions from a closed action vocabulary. The bot translates intent into BWAPI commands.

This is a personal, exploratory project. The goal is to see what happens when a probabilistic chatterbox tries to commit to a Terran build order — whether the LLM excels, flounders, or does something interesting in between. Each phase produces a dev-log-worthy artifact.

## Status

**Phase 0 in progress.** Wire-protocol IPC loopback works end-to-end (`scripts/loopback.sh`); JBWAPI hello-world spike still pending.

## Quick start — IPC loopback

Validates the bot↔strategist wire protocol with a stub bot and a scripted strategist. No JBWAPI, no LLM, no StarCraft install required.

```sh
# One-time: create a venv and install the strategist with dev deps
python3 -m venv .venv
.venv/bin/pip install -e ./strategist[dev]

# Run the protocol unit tests
.venv/bin/pytest strategist/tests/

# Run the end-to-end loopback (builds the Java stub bot with plain javac,
# launches both processes, asserts a clean Handshake + DecisionBundle exchange)
./scripts/loopback.sh
```

Requires JDK 17+ and Python 3.10+.

## Architecture at a glance

- **Bot** (Java or Kotlin on JBWAPI) — runs against OpenBW (macOS/Linux/Windows) or vanilla BWAPI (Windows). Hand-coded operational managers (production, workers, scouting, army, map, build).
- **Strategist service** (Python) — Anthropic SDK. Two-tier: Haiku heartbeat every 30s, Sonnet at inflection points (combat spotted, supply blocked, etc.). Emits structured `Decision` JSON; never issues raw commands.
- **IPC** between them: JSON over a local socket. Wire protocol versioned (`docs/protocol/`).

See [docs/superpowers/specs/2026-05-15-llm-broodwar-strategist-design.md](docs/superpowers/specs/2026-05-15-llm-broodwar-strategist-design.md) for the full design.

## Design disposition

Architecture is firm. Stack is loose. A clunky-but-working first cut is a legitimate iteration zero — the goal is to improve from there through iteration and time, not to settle for clunky.

## Documentation map

| Path | Purpose |
|---|---|
| [`docs/superpowers/specs/`](docs/superpowers/specs/) | Canonical design doc |
| [`docs/decisions/`](docs/decisions/) | Architecture Decision Records (one file per significant choice) |
| [`docs/protocol/`](docs/protocol/) | Versioned bot↔strategist wire protocol |
| [`docs/research/`](docs/research/) | Phase 0 research notes (BWAPI ecosystem, LLM-RTS prior art) |
| [`CHANGELOG.md`](CHANGELOG.md) | Keep-a-Changelog style, grouped by phase |
| [`CLAUDE.md`](CLAUDE.md) | Project guidance for Claude Code sessions |

## Game files

StarCraft: Brood War is a free download from Blizzard (since 2017). MPQ assets are required and **must not be committed to this repo**. The `.gitignore` blocks them. Documented setup path will live in `docs/setup/` once we have a working bot.

## License

MIT — see [LICENSE](LICENSE).

## Acknowledgments

Architecture and digest design borrow from prior LLM-in-RTS work on StarCraft 2 (TextStarCraft II, SwarmBrain, MASMP, Adaptive Command, HIVE, Vox Deorum). See [docs/research/2026-05-13-llm-in-rts-prior-art.md](docs/research/2026-05-13-llm-in-rts-prior-art.md) for the inventory.
