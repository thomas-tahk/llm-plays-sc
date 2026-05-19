"""Strategist client — connects to the bot, handshakes, and answers Observations.

Iteration zero policy: emit `KeepCurrentPlan` for every Observation. Real LLM
calls are wired in Phase 3 per the design doc.
"""

from __future__ import annotations

import asyncio
import logging

from .protocol import (
    PROTOCOL_VERSION,
    Decision,
    DecisionBundle,
    Handshake,
    Observation,
)
from .wire import FrameError, read_frame, write_frame

log = logging.getLogger(__name__)

STRATEGIST_NAME = "scripted-v0.1"


def decide(obs: Observation) -> list[Decision]:
    """Iteration-zero policy: pass-through KeepCurrentPlan."""
    return [Decision(action="KeepCurrentPlan")]


async def run_client(
    host: str,
    port: int,
    *,
    one_shot: bool = False,
    connect_timeout: float = 5.0,
) -> int:
    """Connect to the bot and run the observation/decision loop.

    Returns a process exit code: 0 on clean close, 2 on protocol mismatch.
    """
    reader, writer = await asyncio.wait_for(
        asyncio.open_connection(host, port), timeout=connect_timeout
    )
    try:
        await write_frame(
            writer,
            Handshake(
                protocol_version=PROTOCOL_VERSION, strategist=STRATEGIST_NAME
            ),
        )
        bot_hs = Handshake.model_validate(await read_frame(reader))
        if bot_hs.protocol_version != PROTOCOL_VERSION:
            log.error(
                "protocol mismatch: bot=%d strategist=%d",
                bot_hs.protocol_version,
                PROTOCOL_VERSION,
            )
            return 2
        log.info("handshake ok with bot=%s", bot_hs.bot)

        while True:
            try:
                raw = await read_frame(reader)
            except (asyncio.IncompleteReadError, ConnectionError, FrameError) as e:
                log.info("read loop ended: %s", type(e).__name__)
                return 0
            obs = Observation.model_validate(raw)
            bundle = DecisionBundle(
                protocol_version=PROTOCOL_VERSION,
                game_time=obs.game_time,
                decisions=decide(obs),
                rationale="iteration zero: scripted KeepCurrentPlan",
                model="scripted",
            )
            await write_frame(writer, bundle)
            log.info(
                "obs t=%d -> %d decision(s)", obs.game_time, len(bundle.decisions)
            )
            if one_shot:
                return 0
    finally:
        writer.close()
        try:
            await writer.wait_closed()
        except Exception:
            pass
