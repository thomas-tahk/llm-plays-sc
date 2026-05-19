"""Length-prefixed JSON frame codec.

Frame layout: 4-byte big-endian unsigned length, then UTF-8 JSON payload.
See docs/protocol/v0.md.
"""

from __future__ import annotations

import asyncio
import json
from typing import Any

from pydantic import BaseModel

MAX_FRAME_BYTES = 1 << 20  # 1 MiB sanity cap; digest target is <2KB


class FrameError(Exception):
    """Raised when an incoming frame violates the wire contract."""


async def read_frame(reader: asyncio.StreamReader) -> dict[str, Any]:
    header = await reader.readexactly(4)
    length = int.from_bytes(header, "big", signed=False)
    if length == 0 or length > MAX_FRAME_BYTES:
        raise FrameError(f"invalid frame length: {length}")
    payload = await reader.readexactly(length)
    try:
        obj = json.loads(payload.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as e:
        raise FrameError(f"malformed JSON payload: {e}") from e
    if not isinstance(obj, dict):
        raise FrameError("frame payload must be a JSON object")
    return obj


async def write_frame(
    writer: asyncio.StreamWriter, obj: BaseModel | dict[str, Any]
) -> None:
    if isinstance(obj, BaseModel):
        payload = obj.model_dump_json(exclude_none=True).encode("utf-8")
    else:
        payload = json.dumps(obj, separators=(",", ":")).encode("utf-8")
    if len(payload) > MAX_FRAME_BYTES:
        raise FrameError(f"frame too large: {len(payload)} bytes")
    writer.write(len(payload).to_bytes(4, "big") + payload)
    await writer.drain()
