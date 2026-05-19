"""End-to-end loopback: a fake bot speaks the wire protocol to the real client."""

from __future__ import annotations

import asyncio

import pytest

from strategist.client import run_client
from strategist.protocol import PROTOCOL_VERSION, Handshake, Observation
from strategist.wire import read_frame, write_frame

from tests.test_protocol import EXAMPLE_OBSERVATION


async def _fake_bot(
    server_ready: asyncio.Event,
    port_holder: list[int],
    received: list[dict],
    bot_done: asyncio.Event,
) -> None:
    """Listen, accept one connection, do handshake, send one Observation,
    read one DecisionBundle, close."""

    async def handler(
        reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        try:
            strategist_hs = await read_frame(reader)
            assert strategist_hs["type"] == "Handshake"
            assert strategist_hs["protocol_version"] == PROTOCOL_VERSION
            received.append(strategist_hs)

            await write_frame(
                writer,
                Handshake(protocol_version=PROTOCOL_VERSION, bot="stub-bot-test"),
            )

            await write_frame(writer, Observation.model_validate(EXAMPLE_OBSERVATION))

            bundle = await read_frame(reader)
            received.append(bundle)
        finally:
            bot_done.set()
            writer.close()
            try:
                await writer.wait_closed()
            except Exception:
                pass

    server = await asyncio.start_server(handler, host="127.0.0.1", port=0)
    port_holder.append(server.sockets[0].getsockname()[1])
    server_ready.set()
    async with server:
        await server.serve_forever()


@pytest.mark.asyncio
async def test_loopback_handshake_and_one_round_trip() -> None:
    server_ready = asyncio.Event()
    bot_done = asyncio.Event()
    port_holder: list[int] = []
    received: list[dict] = []

    bot_task = asyncio.create_task(
        _fake_bot(server_ready, port_holder, received, bot_done)
    )
    try:
        await asyncio.wait_for(server_ready.wait(), timeout=2.0)
        port = port_holder[0]

        exit_code = await asyncio.wait_for(
            run_client("127.0.0.1", port, one_shot=True), timeout=5.0
        )
        assert exit_code == 0

        # Wait for the bot handler to finish appending before we assert.
        await asyncio.wait_for(bot_done.wait(), timeout=2.0)

        # Bot saw the strategist's handshake first.
        assert received[0]["type"] == "Handshake"
        assert received[0].get("strategist") == "scripted-v0.1"

        # Then a DecisionBundle replying KeepCurrentPlan.
        bundle = received[1]
        assert bundle["type"] == "DecisionBundle"
        assert bundle["protocol_version"] == PROTOCOL_VERSION
        assert bundle["game_time"] == EXAMPLE_OBSERVATION["game_time"]
        actions = [d["action"] for d in bundle["decisions"]]
        assert actions == ["KeepCurrentPlan"]
    finally:
        bot_task.cancel()
        try:
            await bot_task
        except (asyncio.CancelledError, Exception):
            pass
