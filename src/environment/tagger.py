"""situation tagger — blue_observed 만 보고 태그를 뽑는다 (docs/situation_tags.md).

원칙: world 를 보지 않고, 공격명을 말하지 않으며, 관측된 이상만 표현한다.
Red 공격 선택 가중치와 Blue 불변식 탐지의 공통 입력.
"""
from __future__ import annotations

from typing import Any


def derive_tags(obs: dict[str, Any], history: dict[str, Any]) -> list[str]:
    tags: list[str] = []
    nav = obs["navigation"]
    c2 = obs["c2_message"]
    comms = obs["comms"]
    tel = obs["telemetry"]
    mission = obs["mission"]

    # Navigation / GNSS
    if nav["satellite_count"] < 5 or nav["hdop"] > 5.0:
        tags.append("GNSS_DEGRADED")
    else:
        tags.append("GNSS_PRIMARY")

    # C2 / comms 메타
    if comms.get("encrypted"):
        tags.append("C2_ENCRYPTED")
    if not comms.get("payload_visible", True):
        tags.append("PAYLOAD_HIDDEN")
    if c2.get("signature_present"):
        tags.append("SIGNATURE_PRESENT")
    if not c2.get("auth_valid", True):
        tags.append("AUTH_INVALID")
    if not c2.get("checksum_valid", True):
        tags.append("CHECKSUM_INVALID")

    # replay / time
    if c2["sequence_number"] < history["last_sequence_number"]:
        tags.append("SEQUENCE_REGRESSION")
        tags.append("REPLAY_SUSPECTED")
    if obs["time"]["received_timestamp"] < history["last_received_timestamp"]:
        tags.append("TIMESTAMP_SKEW")

    # network / resource
    if comms["latency_ms"] > 500:
        tags.append("HIGH_LATENCY")
    if comms["packet_loss"] > 0.1:
        tags.append("PACKET_LOSS_HIGH")
    if comms["message_queue_depth"] > 10:
        tags.append("QUEUE_DEPTH_HIGH")

    # telemetry / mission 정합성
    if tel["battery_percent"] > 70 and tel["battery_drain_rate"] > 0.8:
        tags.append("TELEMETRY_CONFLICT")
        tags.append("BATTERY_MOTOR_INCONSISTENT")

    if _priority_shift(mission["area_priority"], history["last_area_priority"]) > 0.4:
        tags.append("MISSION_PRIORITY_CHANGED")

    return tags


def _priority_shift(cur: dict[str, float], prev: dict[str, float]) -> float:
    """구역별 우선순위의 최대 절대 변화량."""
    keys = set(cur) | set(prev)
    return max((abs(cur.get(k, 0.0) - prev.get(k, 0.0)) for k in keys), default=0.0)
