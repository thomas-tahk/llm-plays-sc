"""Pydantic models for the bot <-> strategist wire protocol.

Mirrors docs/protocol/v0.md exactly. Any breaking change here must bump
PROTOCOL_VERSION and edit the protocol doc in the same PR.
"""

from __future__ import annotations

from typing import Annotated, Any, Literal, Union

from pydantic import BaseModel, ConfigDict, Field

PROTOCOL_VERSION = 0


class _Frozen(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Identity(_Frozen):
    our_race: str
    enemy_race: str
    map: str


class Economy(_Frozen):
    supply: str
    workers: int
    minerals: int
    gas: int


class ProductionItem(_Frozen):
    what: str
    eta_s: int
    progress: float


class Defense(_Frozen):
    bunkers: int
    walled: bool
    choke_covered: bool


class ArmySeenItem(_Frozen):
    type: str
    count: int
    region: str
    last_seen: int


class Position(_Frozen):
    posture: str
    build: str
    target_comp: str


class Digest(_Frozen):
    identity: Identity
    economy: Economy
    production: list[ProductionItem]
    defense: Defense
    army_own: dict[str, int]
    army_seen: list[ArmySeenItem]
    position: Position
    events_recent: list[str]


class Decision(BaseModel):
    """One closed-vocabulary action.

    The exact per-action field set is intentionally not enforced at v0 —
    docs/protocol/v0.md flags this as finalized at Phase 1 close. For now
    we accept any extras alongside the required `action` field.
    """

    model_config = ConfigDict(extra="allow")
    action: str


class Handshake(_Frozen):
    type: Literal["Handshake"] = "Handshake"
    protocol_version: int
    strategist: str | None = None
    bot: str | None = None


class Observation(_Frozen):
    type: Literal["Observation"] = "Observation"
    protocol_version: int
    game_time: int
    wall_time: float
    digest: Digest
    events: list[dict[str, Any]] = Field(default_factory=list)


class DecisionBundle(_Frozen):
    type: Literal["DecisionBundle"] = "DecisionBundle"
    protocol_version: int
    game_time: int
    decisions: list[Decision]
    rationale: str | None = None
    model: str | None = None
    latency_ms: int | None = None


Message = Annotated[
    Union[Handshake, Observation, DecisionBundle],
    Field(discriminator="type"),
]
