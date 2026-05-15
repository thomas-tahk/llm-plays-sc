# LLM-as-strategist in RTS — prior work inventory

Date: 2026-05-13
Purpose: characterize the design space and identify what would make this project distinct.

## TL;DR

- **No public LLM agent on Brood War / BWAPI / OpenBW exists.** All LLM-on-StarCraft work targets SC2 via PySC2 or DeepMind environments.
- **In-loop strategist is dominant.** Pre-game-only is rare.
- **Closed vocabulary + scripted execution layer beats raw actions.** Multiple projects independently converge here.
- **Structured text digests dominate observation channels.** Vision-only agents underperform.

## Papers (2023–2026)

| # | Title | Game | LLM Role | Action Interface | Observation |
|---|---|---|---|---|---|
| 1 | [TextStarCraft II / Chain of Summarization](https://arxiv.org/abs/2312.11865) (Ma et al., NeurIPS 2024) | SC2 Protoss | In-loop, periodic; beats built-in AI L5 | Closed macro vocab | Structured text + CoS |
| 2 | [SwarmBrain](https://arxiv.org/abs/2401.17749) (Shao et al., 2024) — independent authors, **not Microsoft Research** | SC2 Zerg | LLM "Overmind" + scripted "ReflexNet" | Closed strategic vocab | Structured |
| 3 | [LLM-PySC2](https://arxiv.org/abs/2411.05348) (NKAI 2024, NeurIPS 2025) | SC2 benchmark | In-loop; full PySC2 action space; multi-agent | Raw (reports hallucinations, weak coordination) | Multimodal + wiki RAG |
| 4 | [SC-Phi2](https://arxiv.org/abs/2409.18989) (Khan et al., 2024) | SC2 | Phi-2 + ViT predicting build orders / global state | N/A (predictor) | Replay frames + text |
| 5 | [Adaptive Command](https://arxiv.org/abs/2508.16580) (2025) | SC2 co-play | LLM advisor over BT; human-AI co-play | BT triggers via NL | State + voice |
| 6 | [AVA — Attentive VLM Agent](https://arxiv.org/abs/2503.05383) (2025) | SC2 | VLM reads screen, picks actions | Closed | Screenshots (vision, underperforms text) |
| 7 | [MASMP — Memory-Augmented State Machine Prompting](https://arxiv.org/html/2510.18395v1) (2025) | SC2 vs Lv7 AI | LLM emulates FSM/BT; 60% vs Lv7 | State-machine transitions | Structured + memory |
| 8 | [HIVE](https://arxiv.org/html/2412.11761v1) (2024) | RTS-like multi-agent | NL commands → per-unit BT + waypoint | BT assignment | NL + state |
| 9 | [LLM-SMAC](https://arxiv.org/html/2410.16024v1) (2024) | SC2 SMAC micro | LLM writes decision-tree code offline | Decision tree drives actions | Task description |
| 10 | [Vox Deorum](https://arxiv.org/abs/2512.18564) (2025) | Civ V | LLM macro + algorithmic tactics | Closed vocab | Structured |
| 11 | [Think in Games](https://arxiv.org/html/2508.21365v1) (2025) | MOBA | RL-trained LLM reasoning for team coord | Closed | Structured |
| 12 | [VillagerAgent](https://arxiv.org/abs/2406.05720) (ACL 2024) | Minecraft | DAG task decomposer, multi-agent | Skill calls | Structured |

Adjacent (LLMs as commanders in mil-sim/wargames; useful for posture-setting design): Geo-Commander (Sci. Reports 2026), [WarAgent](https://arxiv.org/html/2403.13433v1), [Snow Globe / Open-Ended Wargames](https://arxiv.org/html/2404.11446v1), [Human vs. Machine](https://arxiv.org/html/2403.03407v1).

## Open-source / community

- [histmeisah/Large-Language-Models-play-StarCraftII](https://github.com/histmeisah/Large-Language-Models-play-StarCraftII) — TextStarCraft II implementation.
- [ramsayxiaoshao/SwarmBrain](https://github.com/ramsayxiaoshao/SwarmBrain).
- [NKAI-Decision-Team/LLM-PySC2](https://github.com/NKAI-Decision-Team/LLM-PySC2).
- [sonpiaz/4x-game-agent](https://github.com/sonpiaz/4x-game-agent) — 4X mobile-game agent (RoK/Evony/AoE Mobile): OCR → FSM → world model → workflows → LLM-vision; claims "99% cheaper than pure LLM."
- [SiegeEngineers/sun_tzu](https://github.com/SiegeEngineers/sun_tzu) — GPT-3.5 fine-tuned on AoE2 corpus; coach/chatbot, *not* a player.
- [kachayev/pyage2](https://github.com/kachayev/pyage2) — AoE2 learning env (no LLM agent yet).
- [ancorso/LLMWargaming](https://github.com/ancorso/LLMWargaming), [MilaSong/TIDE2024_LLMwargame](https://github.com/MilaSong/TIDE2024_LLMwargame).

**Brood War specifically:** none found, neither on GitHub Topics `starcraft-bot`, nor in SSCAIT entries, nor in 2024–26 hobby write-ups.

## Patterns

- **In-loop dominates.** TextSC2, SwarmBrain, LLM-PySC2, MASMP, AVA, Adaptive Command all in-loop. Pre-game-only is rare (LLM-SMAC, which code-generates a decision tree).
- **Closed vocabulary + scripted execution layer.** SwarmBrain, MASMP, Adaptive Command, HIVE, Vox Deorum converge here. LLM-PySC2 exposing the raw action space explicitly reports hallucinations and weak multi-agent collaboration — negative result validating closed vocabularies.
- **Structured text digests dominate.** TextSC2's Chain-of-Summarization is the canonical pattern. Vision-only (AVA, LLM-PySC2 multimodal) underperforms structured text on the same tasks.

## Gaps this project fills

1. **No public LLM agent on Brood War / BWAPI.** Every result is SC2/PySC2. BW has a richer competitive-bot ecosystem (SSCAIT) than SC2 does, making it a richer testbed.
2. **Cross-platform Python around a BW execution layer.** TorchCraft is archived; BWAPI is Windows-C++. A clean Python strategist talking to a JVM execution layer is new infrastructure.
3. **Posture/intent vocabularies are under-explored.** Most SC2 work uses verb-level vocabularies. Adaptive Command and HIVE hint at posture but tie it to BT triggers. A posture-level interface (defensive_macro, tech_switch, all_in_timing) directly maps to BW pro-vocabulary and is unclaimed.

## Don't redo

- Macro-LLM + micro-script split (SwarmBrain): borrow.
- CoS-style summarization (TextSC2): borrow.
- BT triggering (Adaptive Command, HIVE): cite, differentiate at posture granularity.
- Full-action-space exposure (LLM-PySC2): they report it fails; don't repeat.
- Screenshot-only observation (AVA): underperforms text; not in v1.

## Caveats

- I had initially mis-attributed SwarmBrain to Microsoft Research. Authors are independent (Shao et al.). Worth double-checking before citing in any external write-up.
- No Dota/LoL paper found where an LLM is the in-game strategist. Think-in-Games is RL-trained reasoning, not a live commander.
