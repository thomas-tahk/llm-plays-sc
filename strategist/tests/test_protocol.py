"""Round-trip the v0 protocol example payloads through Pydantic."""

from __future__ import annotations

from strategist.protocol import (
    PROTOCOL_VERSION,
    DecisionBundle,
    Handshake,
    Observation,
)

EXAMPLE_OBSERVATION = {
    "type": "Observation",
    "protocol_version": 0,
    "game_time": 188,
    "wall_time": 12.4,
    "digest": {
        "identity": {"our_race": "T", "enemy_race": "Z", "map": "Fighting Spirit"},
        "economy": {"supply": "14/19", "workers": 14, "minerals": 250, "gas": 0},
        "production": [{"what": "Barracks", "eta_s": 22, "progress": 0.7}],
        "defense": {"bunkers": 0, "walled": False, "choke_covered": False},
        "army_own": {"Marine": 0, "SCV": 14},
        "army_seen": [
            {
                "type": "Zergling",
                "count": 6,
                "region": "natural_choke",
                "last_seen": 188,
            }
        ],
        "position": {
            "posture": "greedy_econ",
            "build": "14CC FE",
            "target_comp": "marine+medic",
        },
        "events_recent": ["T+2:14 scouted enemy: no pool visible"],
    },
    "events": [
        {"type": "EnemyCombatSpotted", "unit": "Zergling", "count": 6, "eta_s": 22}
    ],
}

EXAMPLE_DECISION_BUNDLE = {
    "type": "DecisionBundle",
    "protocol_version": 0,
    "game_time": 188,
    "decisions": [
        {"action": "SetPosture", "value": "defensive"},
        {"action": "EmergencyBuild", "what": "Bunker", "where": "natural_choke"},
        {"action": "PullWorkers", "count": 4, "role": "militia"},
    ],
    "rationale": "6 lings at 3:08 with no Zerg econ implies all-in 5-pool.",
    "model": "claude-sonnet-4-6",
    "latency_ms": 1834,
}


def test_protocol_version_matches_doc() -> None:
    assert PROTOCOL_VERSION == 0


def test_handshake_round_trip() -> None:
    hs = Handshake(protocol_version=0, strategist="scripted-v0.1")
    payload = hs.model_dump_json(exclude_none=True)
    parsed = Handshake.model_validate_json(payload)
    assert parsed.protocol_version == 0
    assert parsed.strategist == "scripted-v0.1"
    assert parsed.bot is None


def test_observation_example_validates() -> None:
    obs = Observation.model_validate(EXAMPLE_OBSERVATION)
    assert obs.game_time == 188
    assert obs.digest.identity.our_race == "T"
    assert obs.digest.army_own == {"Marine": 0, "SCV": 14}
    assert obs.digest.production[0].what == "Barracks"
    assert obs.events[0]["type"] == "EnemyCombatSpotted"


def test_observation_round_trip_preserves_fields() -> None:
    obs = Observation.model_validate(EXAMPLE_OBSERVATION)
    again = Observation.model_validate_json(obs.model_dump_json())
    assert again == obs


def test_decision_bundle_example_validates() -> None:
    bundle = DecisionBundle.model_validate(EXAMPLE_DECISION_BUNDLE)
    assert len(bundle.decisions) == 3
    actions = [d.action for d in bundle.decisions]
    assert actions == ["SetPosture", "EmergencyBuild", "PullWorkers"]
    assert bundle.decisions[0].model_extra == {"value": "defensive"}


def test_observation_rejects_unknown_top_level_field() -> None:
    bad = dict(EXAMPLE_OBSERVATION, surprise="oops")
    try:
        Observation.model_validate(bad)
    except Exception:
        return
    raise AssertionError("expected validation error for unknown field")
